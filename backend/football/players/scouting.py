"""Manager-led scouting: squad need, tactical fit, ability, upside, form and affordability."""
from statistics import mean
from heapq import nlargest
from types import SimpleNamespace
import random
from django.db import transaction
from django.db.models import Prefetch
from clubs.models import Club
from players.models import Player, PlayerForm, ScoutingRun, Shortlist, ShortlistRecommendation, TransferStatusChoices
from utilities.utils import season_year

POSITION_GROUPS = {
    "GK": ("GK",), "LB": ("LB", "LWB"), "RB": ("RB", "RWB"),
    "CB": ("CB", "LCB", "RCB"), "CDM": ("CDM", "LCDM", "RCDM"),
    "CM": ("CM", "LCM", "RCM"), "CAM": ("CAM", "LAM", "RAM"),
    "LW": ("LW", "LM", "LAM"), "RW": ("RW", "RM", "RAM"),
    "ST": ("ST", "LS", "RS"),
}
PROFILES = {
    "GK": {"gk": .65, "positioning": .20, "passing": .10, "vision": .05},
    "LB": {"tackling": .17, "positioning": .17, "crossing": .18, "interceptions": .14, "passing": .14, "speed": .12, "stamina": .08},
    "RB": {"tackling": .17, "positioning": .17, "crossing": .18, "interceptions": .14, "passing": .14, "speed": .12, "stamina": .08},
    "CB": {"tackling": .23, "positioning": .22, "interceptions": .22, "physicality": .16, "heading": .10, "passing": .07},
    "CDM": {"positioning": .20, "interceptions": .22, "passing": .18, "physicality": .16, "tackling": .14, "vision": .10},
    "CM": {"positioning": .18, "passing": .24, "vision": .22, "control": .14, "stamina": .12, "interceptions": .10},
    "CAM": {"positioning": .15, "passing": .20, "vision": .22, "control": .15, "dribbling": .13, "shooting": .08, "finishing": .07},
    "LW": {"positioning": .13, "shooting": .13, "speed": .18, "dribbling": .20, "passing": .12, "crossing": .12, "finishing": .12},
    "RW": {"positioning": .13, "shooting": .13, "speed": .18, "dribbling": .20, "passing": .12, "crossing": .12, "finishing": .12},
    "ST": {"shooting": .20, "positioning": .18, "finishing": .28, "speed": .10, "heading": .10, "physicality": .08, "control": .06},
}
WINDOWS = {"JANUARY": "January", "SUMMER": "summer"}
MAX_SHORTLIST_SIZE = 11
CANDIDATES_PER_POSITION = 3


def _rating(player, name):
    obj = getattr(player, name, None)
    try:
        return max(0.0, min(10.0, float(obj.overall()))) if obj else 5.0
    except (AttributeError, TypeError, ValueError):
        return 5.0


def _age(player, year):
    # Existing player data stores birth year in Player.age, not age-in-years.
    return max(15, year - int(player.age))


def _positions(player):
    return {player.position, *(position.title for position in player.alt_position.all())}


def _role_overall(player, position, manager=None):
    profile = dict(PROFILES[position])
    # Back-three systems ask their wide defenders to behave as wing-backs;
    # four-back systems place more weight on defensive reliability.
    if position in ("LB", "RB") and manager and manager.formation in (343, 3241):
        profile = {
            "stamina": .20, "speed": .18, "crossing": .20, "dribbling": .14,
            "positioning": .12, "tackling": .08, "passing": .08,
        }
    return round(sum(_rating(player, key) * weight for key, weight in profile.items()), 2)


def _form(player):
    # Market index prefetches form rows in descending gameweek order.
    values = [item.form for item in list(player.form.all())[:5]]
    return round(mean(values), 2) if values else 6.5


def build_market_index():
    """Load the transfer market once and reuse its expensive player data for every club."""
    attribute_fields = (
        "gk", "passing", "control", "vision", "positioning", "dribbling",
        "shooting", "finishing", "heading", "interceptions", "tackling",
        "speed", "fitness", "stamina", "crossing", "physicality",
    )
    players = list(Player.objects.select_related(*attribute_fields, "club").prefetch_related(
        "alt_position",
        Prefetch("form", queryset=PlayerForm.objects.order_by("-gw")),
    ))
    back_three = SimpleNamespace(formation=343)
    index = []
    for player in players:
        positions = {player.position, *(position.title for position in player.alt_position.all())}
        ratings = {
            position: _role_overall(player, position)
            for position in POSITION_GROUPS
            if positions.intersection(POSITION_GROUPS[position])
        }
        if not ratings:
            continue
        wingback_ratings = dict(ratings)
        if "LB" in ratings:
            wingback_ratings["LB"] = _role_overall(player, "LB", back_three)
        if "RB" in ratings:
            wingback_ratings["RB"] = _role_overall(player, "RB", back_three)
        form = _form(player)
        overall = _player_overall(player, ratings)
        index.append({
            "player": player,
            "positions": positions,
            "ratings": ratings,
            "wingback_ratings": wingback_ratings,
            "form": form,
            "overall": overall,
            "fee": _fee(player, form, overall),
        })
    by_position = {position: [] for position in POSITION_GROUPS}
    for profile in index:
        for position in profile["ratings"]:
            by_position[position].append(profile)
    elite_thresholds = {}
    for position, profiles in by_position.items():
        qualities = sorted(profile["ratings"][position] for profile in profiles)
        elite_thresholds[position] = max(8.0, qualities[min(len(qualities)-1, int((len(qualities)-1)*.90))]) if qualities else 8.0
    return {"by_position": by_position, "elite_thresholds": elite_thresholds}


def _player_overall(player, ratings):
    """Use the already-loaded primary-position rating; no extra ORM query."""
    for position, accepted in POSITION_GROUPS.items():
        if player.position in accepted and position in ratings:
            return ratings[position]
    return round(mean(ratings.values()), 2) if ratings else 5.0


def _valuation_adjustments(form, overall):
    """Return additive form and ability premiums as fractions of base value."""
    if form >= 8.4:
        form_adjustment = .25
    elif form >= 8.0:
        form_adjustment = .18
    elif form >= 7.6:
        form_adjustment = .12
    elif form >= 7.2:
        form_adjustment = .06
    elif form <= 6.0:
        form_adjustment = max(-.14, (form - 6.0) * .07)
    else:
        form_adjustment = 0.0

    if overall >= 8.5:
        overall_adjustment = .25
    elif overall >= 8.0:
        overall_adjustment = .18
    elif overall >= 7.5:
        overall_adjustment = .12
    elif overall >= 7.0:
        overall_adjustment = .06
    else:
        overall_adjustment = 0.0

    return form_adjustment, overall_adjustment


def estimated_potential(overall, age):
    """Estimate a player's ceiling from current ability and age; no stored potential field exists."""
    development_room = (
        1.6 if age <= 18 else
        1.3 if age <= 20 else
        0.9 if age <= 22 else
        0.45 if age <= 24 else
        0.0
    )
    return round(min(10.0, max(float(overall), float(overall) + development_room)), 2)


def base_market_value(overall, age, potential=None):
    """Create a consistent ability/age/potential baseline without reading Player.value."""
    ability = max(0.0, min(10.0, float(overall or 0)))
    age = max(15, int(age or 15))
    potential = max(ability, min(10.0, float(potential if potential is not None else estimated_potential(ability, age))))
    # A small share of projected upside is priced in, without treating every young
    # player as a future star. The exponential curve reflects elite-player scarcity.
    priced_ability = min(10.0, ability + (potential - ability) * 0.20)
    ability_value = 1_000_000 * (3.2 ** (priced_ability - 5.0))
    age_factor = (
        1.25 if age <= 18 else
        1.20 if age <= 20 else
        1.12 if age <= 28 else
        0.85 if age <= 30 else
        0.70 if age <= 32 else
        0.55
    )
    # Players under 31 receive an 8% market-wide uplift. Players aged 31+
    # instead receive a 10% reduction to reflect the shorter remaining horizon.
    market_age_adjustment = 0.90 if age >= 31 else 1.08
    return int(max(25_000, ability_value * age_factor * market_age_adjustment))


def _market_valuation(overall, age, form):
    """Return the same form/ability-adjusted market value used across the game."""
    base_value = base_market_value(overall, age)
    form_adjustment, overall_adjustment = _valuation_adjustments(form, overall)
    multiplier = max(.70, min(1.50, 1.0 + form_adjustment + overall_adjustment))
    market_value = int(max(0, base_value * multiplier))
    value_change = market_value - base_value
    return {
        "market_value": market_value,
        "value_change_amount": value_change,
        "value_change_percent": round(value_change / base_value * 100, 1) if base_value else 0.0,
    }


UPFRONT_MARKET_VALUE_RATE = 0.65


def _estimated_upfront(market_value):
    """Initial instalment is 65% of market value, separate from asking-price premiums."""
    return int(max(0, market_value) * UPFRONT_MARKET_VALUE_RATE)


def _fee(player, form, overall=5.0):
    age = _age(player, season_year()["start"])
    fee = _market_valuation(overall, age, form)["market_value"]
    if player.transfer_status == TransferStatusChoices.NOT_FOR_SALE:
        fee += 20_000_000
    return int(max(0, fee))


def _potential_proxy(player, current, manager, year):
    """Estimated development ceiling, not a real/persisted potential attribute."""
    age = _age(player, year)
    upside = 1.25 if age <= 18 else 1.0 if age <= 20 else .7 if age <= 22 else .35 if age <= 24 else 0
    development = _rating(manager, "player_development") if manager else 5.0
    return round(min(10.0, current + upside * (.75 + development / 20.0)), 2)


def _quality_target(club, manager):
    recruitment = _rating(manager, "recruitment") if manager else 5.0
    return round(max(6.2, min(8.8, 6.65 + club.influence * .24 + (recruitment - 5) * .035)), 2)


def _need_reason(position, count, gap, ageing, target):
    if count == 0:
        return f"No registered senior-squad cover for {position}."
    if count == 1:
        return f"Only one player can cover {position}; the squad lacks depth."
    if gap >= .35:
        return f"The leading {position} options are below the club's {target:.1f} quality expectation."
    if ageing:
        return f"The {position} group includes an ageing option and needs succession planning."
    return f"The {position} group is being monitored for future depth."


def _needs(club, manager, year, squad=None):
    if squad is None:
        squad = list(club.player_club.select_related(
            "gk", "passing", "control", "vision", "positioning", "dribbling", "shooting",
            "finishing", "heading", "interceptions", "tackling", "speed", "fitness",
            "stamina", "crossing", "physicality",
        ).prefetch_related("alt_position"))
    target = _quality_target(club, manager)
    needs = []
    squad_positions = [(player, _positions(player)) for player in squad]
    for position, accepted in POSITION_GROUPS.items():
        eligible = [player for player, positions in squad_positions if positions.intersection(accepted)]
        ratings = [_role_overall(p, position, manager) for p in eligible]
        depth_quality = mean(sorted(ratings, reverse=True)[:2]) if ratings else 0.0
        gap = max(0.0, target - depth_quality)
        ageing = any(_age(p, year) >= 31 for p in eligible)
        count = len(eligible)
        if count == 0:
            priority, score = "CRITICAL", 100.0
        elif count == 1:
            priority, score = "CRITICAL", 88.0
        elif count == 2 and (gap >= .45 or ageing):
            priority, score = "HIGH", 72.0 + min(10.0, gap * 8)
        elif gap >= .8:
            priority, score = "HIGH", 68.0 + min(12.0, gap * 8)
        elif gap >= .35 or ageing:
            priority, score = "MEDIUM", 48.0 + min(12.0, gap * 8)
        else:
            priority, score = "LOW", 25.0
        if count >= 2 and any(_age(p, year) <= 22 for p in eligible):
            score -= (_rating(manager, "player_development") if manager else 5.0) * .6
        needs.append({
            "position": position, "priority": priority, "score": score,
            "count": count, "target": target, "gap": gap,
            "reason": _need_reason(position, count, gap, ageing, target),
        })
    return needs


def _is_unattached(player):
    """A free-agent status only means unattached when the player has no club."""
    return getattr(player, "club_id", None) is None and getattr(player, "club", None) is None


def _realistic_target(profile, buyer, target_quality, budget, position):
    """Reject targets whose quality and selling-club standing make a move implausible."""
    player = profile["player"]
    seller = player.club
    # Availability can relax the selling-club influence barrier, but it must
    # never bypass the buyer's basic affordability ceiling.
    if profile["fee"] > max(budget * 2.5, 25_000_000):
        return False
    if seller is None or player.transfer_status in (
        TransferStatusChoices.TRANSFER_LISTED,
        TransferStatusChoices.LOAN_LISTED,
    ):
        return True
    influence_gap = float(seller.influence or 0) - float(buyer.influence or 0)
    best_rating = profile["ratings"].get(position, 0.0)
    if player.transfer_status == TransferStatusChoices.NOT_FOR_SALE:
        if influence_gap >= 0.75 and best_rating >= target_quality + 0.35:
            return False
        if influence_gap >= 1.5 and best_rating >= target_quality - 0.1:
            return False
    if influence_gap >= 2.0 and best_rating >= target_quality + 0.8:
        return False
    return True


def _score(player, position, fit, manager, club, current, ceiling, fee, form, year, available_budget, window):
    recruitment = _rating(manager, "recruitment") if manager else 5.0
    tactical_awareness = _rating(manager, "tactical_awareness") if manager else 5.0
    age = _age(player, year)
    score = fit * 7 + current * 2 + max(0, ceiling-current) * 3
    score += max(-3, min(3, (form-6.5)*.8)) + (recruitment-5)*.7
    score += (tactical_awareness - 5.0) * .45
    if window == "JANUARY":
        score += 4 if player.transfer_status == TransferStatusChoices.TRANSFER_LISTED else 3 if player.transfer_status == TransferStatusChoices.FREE_AGENT and _is_unattached(player) else -5 if player.transfer_status == TransferStatusChoices.NOT_FOR_SALE else 0
        score += 1.5 if form <= 6.0 else 0
    else:
        score += 2 if player.transfer_status == TransferStatusChoices.TRANSFER_LISTED or (player.transfer_status == TransferStatusChoices.FREE_AGENT and _is_unattached(player)) else -1 if player.transfer_status == TransferStatusChoices.NOT_FOR_SALE else 0
    fee_limit = max(float(available_budget) * 1.45, 15_000_000)
    score += 4 if fee <= fee_limit else -min(18, (fee/fee_limit-1)*18)
    score += 2 if age <= 23 else 0
    return round(max(0, min(100, score)), 2)


def _consolidate_recommendations(recommendations):
    """Merge multi-position candidates and enforce one 11-player club shortlist."""
    priority_rank = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
    grouped = {}
    for item in recommendations:
        existing = grouped.get(item.player_id)
        if existing is None:
            item._target_positions = [item.target_position]
            grouped[item.player_id] = item
            continue
        if item.target_position not in existing._target_positions:
            existing._target_positions.append(item.target_position)
        best_priority = min(
            (existing.priority, item.priority),
            key=lambda value: priority_rank.get(value, 4),
        )
        if (item.fit_score, -item.estimated_fee) > (existing.fit_score, -existing.estimated_fee):
            item._target_positions = existing._target_positions
            item.priority = best_priority
            grouped[item.player_id] = item
        else:
            existing.priority = best_priority

    selected = sorted(
        grouped.values(),
        key=lambda item: (
            priority_rank.get(item.priority, 4),
            -item.fit_score,
            item.estimated_fee,
        ),
    )[:MAX_SHORTLIST_SIZE]
    for item in selected:
        item.target_position = " / ".join(item._target_positions)[:30]
    return selected


@transaction.atomic
def scout_club(club, window, season_start, market_index=None, squad=None, top_influence=None):
    if window not in WINDOWS:
        raise ValueError("window must be JANUARY or SUMMER")
    manager = club.manager_club.select_related("player_development", "recruitment", "tactical_awareness").first()
    year = season_start or season_year()["start"]
    needs = _needs(club, manager, year, squad)
    shortlist, _ = Shortlist.objects.get_or_create(club=club)
    shortlist.recommendations.filter(window=window, season_start=year).delete()
    if not any(need["priority"] != "LOW" for need in needs):
        shortlist.players.set(shortlist.recommendations.filter(
            season_start=year
        ).values_list("player_id", flat=True).distinct())
        return 0, needs
    own_ids = {player.id for player in (squad if squad is not None else club.player_club.all())}
    if market_index is None:
        market_index = build_market_index()
    recommendations = []
    budget = max(0, int(club.transfer_budget or 0))
    top_influence = top_influence if top_influence is not None else (Club.objects.filter(league=club.league).order_by("-influence").values_list("influence", flat=True).first() or club.influence)
    surprise_available = (
        club.influence < top_influence
        and club.influence >= top_influence - .75
        and random.random() < (.012 if window == "JANUARY" else .035)
    )
    urgent_count = sum(1 for need in needs if need["priority"] in ("CRITICAL", "HIGH"))
    reserve_ratio = min(.45, max(0, urgent_count - 1) * .10)
    available_budget = budget * (1.0 - reserve_ratio)

    # Cache candidate ratings, form and valuation once; a player may be
    # considered for multiple positions but should not repeat relation work.
    if isinstance(market_index, list):
        market_index = build_market_index()
    position_index = market_index["by_position"]
    elite_thresholds = market_index["elite_thresholds"]
    profile_by_player_id = {
        profile["player"].id: profile
        for profiles in position_index.values()
        for profile in profiles
    }

    for need in sorted(needs, key=lambda item: item["score"], reverse=True):
        if need["priority"] == "LOW":
            continue
        position = need["position"]
        pool = []
        for profile in position_index.get(position, ()):
            player = profile["player"]
            if player.club_id == club.id or player.id in own_ids:
                continue
            role_ratings = profile["wingback_ratings"] if manager and manager.formation in (343, 3241) else profile["ratings"]
            if position not in role_ratings or not _realistic_target(profile, club, need["target"], budget, position):
                continue
            fit = role_ratings[position]
            current = fit
            form = profile["form"]
            fee = profile["fee"]
            player_age = _age(player, year)
            market_value = _market_valuation(profile["overall"], player_age, form)["market_value"]
            ceiling = _potential_proxy(player, current, manager, year)
            score = _score(player, position, fit, manager, club, current, ceiling, fee, form, year, available_budget, window)
            upfront = _estimated_upfront(market_value)
            if not available_budget or upfront > available_budget * .55 or fee > available_budget * 1.45:
                score -= 12
            pool.append((score, player, fit, current, ceiling, form, fee, upfront, False))
        # Define a top signing relative to the positional market, with an
        # absolute floor so a weak market cannot make an ordinary player elite.
        elite_threshold = elite_thresholds.get(position, 8.0)
        if surprise_available:
            elite_targets = [item for item in pool if item[3] >= elite_threshold]
            if elite_targets:
                surprise_target = max(elite_targets, key=lambda item: item[0])
                pool[pool.index(surprise_target)] = (
                    min(100.0, surprise_target[0] + 15.0), *surprise_target[1:-1], True
                )
                surprise_available = False
        limit = CANDIDATES_PER_POSITION
        top_candidates = nlargest(limit, pool, key=lambda item: (item[0], -item[6]))
        for score, player, fit, current, ceiling, form, fee, upfront, surprise in top_candidates:
            if score < 35:
                continue
            reason = need["reason"] + f" Manager role fit: {fit:.1f}/10."
            if surprise:
                reason += " Rare ambitious target: this club is close enough to the league's leading influence tier to occasionally pursue an elite signing."
            if current >= need["target"]:
                reason += f" Current ability meets the club's {need['target']:.1f} target."
            elif ceiling >= need["target"]:
                reason += " Young development option with a projected ceiling near the club's target."
            else:
                reason += " Primarily a depth option rather than an immediate first-team upgrade."
            if form >= 8.5:
                reason += " Strong recent form increases the estimated asking price."
            elif form <= 6.0:
                reason += " Poor recent form may create a more favourable valuation."
            player_age = _age(player, year)
            candidate_profile = profile_by_player_id[player.id]
            valuation_overall = candidate_profile["overall"]
            valuation = _market_valuation(valuation_overall, player_age, form)
            base_value = base_market_value(valuation_overall, player_age)
            value_adjustment = valuation["value_change_amount"]
            status_premium = fee - valuation["market_value"]
            reason += (
                f" Derived base value £{base_value:,} (ability {valuation_overall:.2f}/10, "
                f"age {player_age}, estimated potential {estimated_potential(valuation_overall, player_age):.2f}/10); "
                f"form and ability adjustments change the valuation by £{value_adjustment:+,}."
            )
            if status_premium:
                reason += f" Transfer-status premium: £{status_premium:,}."
            reason += (
                f" Market value £{valuation['market_value']:,}; estimated upfront "
                f"£{upfront:,} (65% of market value), with the remaining balance "
                f"paid in staged instalments."
            )
            recommendations.append(ShortlistRecommendation(
                shortlist=shortlist, player=player, target_position=position,
                window=window, season_start=year, priority=need["priority"], fit_score=score,
                current_overall=current, projected_ceiling=ceiling,
                estimated_fee=fee, estimated_upfront=upfront,
                market_value=valuation["market_value"],
                value_change_amount=valuation["value_change_amount"],
                value_change_percent=valuation["value_change_percent"],
                reason=reason,
            ))
    unique_recommendations = _consolidate_recommendations(recommendations)
    ShortlistRecommendation.objects.bulk_create(unique_recommendations, ignore_conflicts=True)
    # Keep the legacy players relation populated for existing consumers.
    shortlist.players.set(shortlist.recommendations.filter(
        season_start=year
    ).values_list("player_id", flat=True).distinct())
    return len(unique_recommendations), needs


@transaction.atomic
@transaction.atomic
def run_scouting(window, league, season_start, gameweek, market_index=None):
    """Run one league's scouting round once after its trigger gameweek completes."""
    if window not in WINDOWS:
        raise ValueError("window must be JANUARY or SUMMER")
    run, created = ScoutingRun.objects.get_or_create(
        league=league,
        season_start=season_start,
        gameweek=gameweek,
        defaults={"window": window},
    )
    if not created:
        return 0

    attribute_fields = (
        "gk", "passing", "control", "vision", "positioning", "dribbling",
        "shooting", "finishing", "heading", "interceptions", "tackling",
        "speed", "fitness", "stamina", "crossing", "physicality",
    )
    squad_queryset = Player.objects.select_related(*attribute_fields).prefetch_related("alt_position")
    clubs = list(Club.objects.filter(league=league).order_by("name").prefetch_related(
        Prefetch("player_club", queryset=squad_queryset)
    ))
    market_index = market_index or build_market_index()
    top_influence = Club.objects.filter(league=league).order_by("-influence").values_list("influence", flat=True).first() or 0
    club_results = []
    for club in clubs:
        squad = list(club.player_club.all())
        count, needs = scout_club(club, window, season_start, market_index, squad, top_influence)
        club_results.append((club, count, needs))

    # Scouting recommendations are surfaced only in the dedicated Shortlists screen.
    return len(club_results)
