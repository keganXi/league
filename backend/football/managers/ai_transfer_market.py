from django.db import IntegrityError, transaction
from django.db.models import Count
from datetime import timedelta
from django.utils import timezone
from managers.market_performance import load_market_snapshot, recent_form_averages
from managers.club_attraction import build_club_stature_profiles
from managers.squad_planning import (
    can_release_player, formation_requirements, manager_formations,
    player_roles, role_depths, available_squad_players,
)

from clubs.models import Club, SeasonFixture, FootballWorldCalendar
from managers.models import AIClubMarketRun, AIClubTransferListing, AIClubTransferNegotiation, ManagerCareer, AcademyProspect
from players.models import Player, Transfer, TransferStatus, TransferStatusChoices
from players.scouting import _age, _market_valuation, estimated_potential
from utilities.utils import season_year
from managers.loan_rules import active_loan_player_ids, player_is_on_loan
from managers.academy import ensure_club_academy, promote_academy_prospect
from managers.transfer_installments import upfront_transfer_payment, create_permanent_transfer


POSITION_GROUPS = {
    "goalkeeper": {"GK"},
    "defence": {"CB", "RCB", "LCB", "RB", "LB", "RWB", "LWB"},
    "midfield": {"CDM", "RCDM", "LCDM", "CM", "RCM", "LCM", "CAM", "LAM", "RAM"},
    "attack": {"ST", "LS", "RS", "LW", "RW", "LM", "RM"},
}
GROUP_LIMITS = {"goalkeeper": 2, "defence": 6, "midfield": 7, "attack": 5}

# Recruitment is assessed by the actual position, not broad defence/midfield/attack
# buckets. Related variants are grouped only where they are interchangeable.
POSITION_FAMILIES = {
    "GK": {"GK"},
    "CB": {"CB", "RCB", "LCB"},
    "LB": {"LB", "LWB"},
    "RB": {"RB", "RWB"},
    "CDM": {"CDM", "LCDM", "RCDM"},
    "CM": {"CM", "LCM", "RCM"},
    "CAM": {"CAM", "LAM", "RAM"},
    "LW": {"LW"}, "RW": {"RW"},
    "LM": {"LM"}, "RM": {"RM"},
    "ST": {"ST"}, "LS": {"LS"}, "RS": {"RS"},
}


def _position_members(players, position):
    accepted = POSITION_FAMILIES.get(position, {position})
    return [
        player for player in players
        if player.position in accepted
        or any(option.title in accepted for option in player.alt_position.all())
    ]


def _protected_position_ranks(players, ratings):
    """Rank the two best players in each exact primary position."""
    grouped = {}
    for player in players:
        grouped.setdefault(player.position, []).append(player)
    ranks = {}
    for position_players in grouped.values():
        ordered = sorted(
            position_players,
            key=lambda player: (-float(ratings.get(player.pk, 0.0)), player.pk),
        )
        for rank, player in enumerate(ordered[:2], start=1):
            ranks[player.pk] = rank
    return ranks


def _recruitment_needs(players, ratings, season_start):
    needs = []
    active_positions = {
        position
        for position, accepted in POSITION_FAMILIES.items()
        if any(player.position in accepted for player in players)
    }
    for position in POSITION_FAMILIES:
        if position not in active_positions:
            continue
        members = _position_members(players, position)
        ranked = sorted(
            members, key=lambda player: ratings.get(player.pk, 0.0), reverse=True
        )
        current = [ratings.get(player.pk, 0.0) for player in ranked]
        if len(ranked) < 2:
            needs.append((2 - len(ranked), position, 0.0, 0.0, "depth"))
            continue
        starter, backup = current[0], current[1]
        # A clear upgrade on the current starter, or a younger player who is
        # already better than the backup and has a projected starter ceiling.
        needs.append((0, position, starter + 0.2, backup, "upgrade"))
    return needs


def _candidate_fits_need(player, need, rating, season_start):
    _, position, upgrade_floor, backup_rating, need_type = need
    accepted = POSITION_FAMILIES[position]
    if player.position not in accepted and not any(
        option.title in accepted for option in player.alt_position.all()
    ):
        return False
    age = _age(player, season_start)
    potential = estimated_potential(rating, age)
    if need_type == "depth":
        return rating >= max(4.5, backup_rating)
    if rating >= upgrade_floor:
        return True
    return age <= 24 and rating > backup_rating and potential >= upgrade_floor




def _window_bounds(gameweek):
    if 1 <= gameweek <= 4:
        return 1, 4
    if 20 <= gameweek <= 22:
        return 20, 22
    return None


def _group_for(position):
    return next(
        (group for group, positions in POSITION_GROUPS.items() if position in positions),
        "attack",
    )


def _club_players(club):
    players = list(club.player_club.all().select_related(
        "gk", "passing", "control", "vision", "positioning", "dribbling",
        "shooting", "finishing", "heading", "interceptions", "tackling",
        "speed", "fitness", "stamina", "crossing", "physicality",
    ))
    overall = {
        row["id"]: float(row.get("overall") or 0)
        for row in club.player_club.all().overall()
    }
    return players, overall


def _market_price(player, overall, season_start, form_rating=None):
    age = _age(player, season_start)
    if form_rating is None:
        recent_forms = list(player.form.order_by("-gw").values_list("form", flat=True)[:5])
        form_rating = sum(recent_forms) / len(recent_forms) if recent_forms else 6.5
    valuation = _market_valuation(overall, age, form_rating)
    return max(1, int(valuation.get("market_value") or player.value or 1))


def _list_surplus_players(clubs, season_start, gameweek, window_bounds):
    listed = 0
    window_start, window_end = window_bounds
    players_by_club, overall = load_market_snapshot(clubs)
    forms = recent_form_averages(
        [player for squad in players_by_club.values() for player in squad]
    )
    existing_by_club = {}
    for club_id, player_id in AIClubTransferListing.objects.filter(
        seller_club__in=clubs, season_start=season_start,
        listed_gameweek__range=(window_start, window_end),
        status__in=("active", "completed"),
    ).values_list("seller_club_id", "player_id"):
        existing_by_club.setdefault(club_id, set()).add(player_id)
    counts = {
        row["seller_club_id"]: row["count"]
        for row in AIClubTransferListing.objects.filter(
            seller_club__in=clubs, season_start=season_start,
            listed_gameweek__range=(window_start, window_end),
            status__in=("active", "completed"),
        ).values("seller_club_id").annotate(count=Count("id"))
    }

    formations = manager_formations(clubs)
    for club in clubs:
        already_listed_ids = existing_by_club.get(club.pk, set())
        remaining_slots = max(0, 3 - counts.get(club.pk, 0))
        if not remaining_slots:
            continue
        players = players_by_club.get(club.pk, [])
        loaned_ids = active_loan_player_ids(player.pk for player in players)
        requirements = formation_requirements(formations[club.pk])
        protected_ranks = _protected_position_ranks(players, overall)
        candidates = [
            player for player in players
            if player.transfer_status == TransferStatusChoices.NOT_FOR_SALE
            and player.pk not in loaned_ids
            and player.pk not in already_listed_ids
            # Never automatically list the club's best player in an exact primary position.
            and protected_ranks.get(player.pk) != 1
            and _age(player, season_start) > 21
        ]
        candidates.sort(
            key=lambda p: (overall.get(p.pk, 0), -_age(p, season_start))
        )
        # A player listed for a loan is already committed to leaving, so cannot
        # be counted as cover when assessing permanent-transfer candidates.
        remaining_players = [
            player for player in available_squad_players(players)
            if player.pk not in loaned_ids
        ]
        selected = []
        for candidate in candidates:
            if len(selected) >= remaining_slots:
                break
            if can_release_player(remaining_players, candidate, requirements):
                selected.append(candidate)
                # A player already selected for sale must not be counted as cover
                # when deciding whether another player can leave.
                remaining_players.remove(candidate)
        for candidate in selected:
            market_value = _market_price(
                candidate, overall.get(candidate.pk, 0), season_start,
                forms.get(candidate.pk, 6.5),
            )
            protected_rank = protected_ranks.get(candidate.pk)
            # Protected first/second-choice players are only made available at
            # a premium: 40% for the best and 30% for the second-best.
            premium = 0.40 if protected_rank == 1 else 0.30 if protected_rank == 2 else 0.0
            price = int(market_value * (1.0 + premium))
            with transaction.atomic():
                locked = Player.objects.select_for_update().get(pk=candidate.pk)
                if locked.club_id != club.pk or locked.transfer_status != TransferStatusChoices.NOT_FOR_SALE:
                    continue
                try:
                    AIClubTransferListing.objects.create(
                        player=locked, seller_club=club, asking_price=price,
                        season_start=season_start, listed_gameweek=gameweek,
                    )
                except IntegrityError:
                    continue
                locked.transfer_status = TransferStatusChoices.TRANSFER_LISTED
                locked.save(update_fields=("transfer_status",))
                candidate.transfer_status = TransferStatusChoices.TRANSFER_LISTED
                existing_by_club.setdefault(club.pk, set()).add(candidate.pk)
                counts[club.pk] = counts.get(club.pk, 0) + 1
                listed += 1

    return listed



def _buy_for_ai_clubs(clubs, season_start, gameweek, window_bounds):
    # Backfill existing saves once; subsequent market rounds pay only one EXISTS query.
    if not AcademyProspect.objects.exists():
        from managers.academy import ensure_world_academies
        ensure_world_academies()
    completed = 0
    if not clubs:
        return completed
    # Buyers are processed for the current league, but their market is global:
    # AI clubs can purchase any active AI listing from another league.
    loaned_ids = active_loan_player_ids()
    listings = list(
        AIClubTransferListing.objects.filter(
            status="active", season_start=season_start,
            listed_gameweek__lte=gameweek,
        ).exclude(player_id__in=loaned_ids).select_related("player", "seller_club").prefetch_related("player__alt_position").order_by(
            "listed_gameweek", "asking_price"
        )
    )
    # Only load the current buyer league's squads. Listed-player ratings are
    # fetched separately, avoiding a full-world squad snapshot on every market day.
    players_by_club, overall = load_market_snapshot(clubs)
    listing_ids = {listing.player_id for listing in listings}
    listing_overall = {
        row["id"]: float(row.get("overall") or 0.0)
        for row in Player.objects.filter(pk__in=listing_ids).overall()
    }
    stature_profiles = build_club_stature_profiles(
        clubs, season_start, players_by_club, overall
    )

    formations = manager_formations(clubs)
    current_date = FootballWorldCalendar.objects.filter(pk=1).values_list("current_date", flat=True).first()
    if current_date is None:
        from datetime import date
        current_date = date(season_start, 7, 1)

    for buyer in clubs:
        if AIClubTransferNegotiation.objects.filter(
            buyer_club=buyer, status__in=("pending", "countered")
        ).exists():
            continue
        buyer_players = players_by_club.get(buyer.pk, [])
        requirements = formation_requirements(formations[buyer.pk])
        # A failed negotiation should not block another suitable target this
        # gameweek. Retry the unresolved listing in the next market round.
        failed_listing_ids = set()
        while True:
            if len(buyer_players) >= 40:
                break
            needs = _recruitment_needs(buyer_players, overall, season_start)
            if not needs:
                break
            # Missing position depth takes priority, then first-team upgrades.
            needs.sort(key=lambda item: (-item[0], item[1]))

            listing = None
            for need in needs:
                candidates = []
                for candidate_listing in listings:
                    if (
                        candidate_listing.pk in failed_listing_ids
                        or candidate_listing.status != "active"
                        or candidate_listing.seller_club_id == buyer.pk
                    ):
                        continue
                    player_overall = listing_overall.get(candidate_listing.player_id, 0.0)
                    if not _candidate_fits_need(
                        candidate_listing.player, need, player_overall, season_start
                    ):
                        continue
                    minimum_fee = int(candidate_listing.asking_price * 0.94)
                    minimum_upfront = upfront_transfer_payment(minimum_fee)
                    if minimum_upfront > buyer.transfer_budget:
                        continue
                    # Do not start negotiations with a club that cannot complete
                    # even the minimum realistic fee under its seasonal limits.
                    from managers.financial_fair_play import transfer_commitment_allowed
                    financially_allowed, _ = transfer_commitment_allowed(
                        buyer, season_start, minimum_upfront
                    )
                    if not financially_allowed:
                        continue
                    profile = stature_profiles.get(buyer.pk, {})
                    # Higher-stature and more ambitious clubs prioritise stronger
                    # targets when several players satisfy the same squad need.
                    priority = player_overall + (float(profile.get("score", 50.0)) - 50.0) * 0.025
                    priority += (float(profile.get("ambition", 50.0)) - 50.0) * 0.01
                    candidates.append((priority, candidate_listing))
                if candidates:
                    candidates.sort(
                        key=lambda item: (-item[0], item[1].asking_price, item[1].listed_gameweek)
                    )
                    listing = candidates[0][1]
                    break
            if listing is None:
                # If the club has lost depth in a position, promote a suitable
                # same-position academy player before abandoning the need.
                promoted = False
                for need in needs:
                    missing_count, position, _upgrade_floor, backup_rating, need_type = need
                    if need_type != "depth" or missing_count <= 0:
                        continue
                    ensure_club_academy(buyer)
                    # AcademyProspect.age stores the player's birth year,
                    # not their current age. Only include players who are at
                    # least 16 in this season (U16-U18); U15s must stay in
                    # the academy.
                    minimum_birth_year = season_start - 16
                    prospect = AcademyProspect.objects.filter(
                        club=buyer, position=position,
                        age__lte=minimum_birth_year,
                    ).order_by("-overall", "age").first()
                    if not prospect or prospect.overall < max(5.5, backup_rating):
                        continue
                    prospect_overall = float(prospect.overall)
                    academy_player = promote_academy_prospect(buyer, prospect.pk)
                    buyer_players.append(academy_player)
                    overall[academy_player.pk] = prospect_overall
                    promoted = True
                    break
                if promoted:
                    continue
                # No suitable academy player: retain the unmet need so a later
                # market round can try again when a suitable listing appears.
                break

            with transaction.atomic():
                locked_listing = AIClubTransferListing.objects.select_for_update().get(pk=listing.pk)
                if locked_listing.status != "active":
                    listing.status = locked_listing.status
                    failed_listing_ids.add(listing.pk)
                    continue
                player = Player.objects.select_for_update().get(pk=locked_listing.player_id)
                locked_buyer = Club.objects.select_for_update().get(pk=buyer.pk)
                if (
                    player.club_id != locked_listing.seller_club_id
                    or player_is_on_loan(player.pk)
                    or locked_buyer.player_club.count() >= 40
                ):
                    failed_listing_ids.add(listing.pk)
                    continue
                opening_offer = max(1, int(locked_listing.asking_price * 0.90))
                opening_upfront = upfront_transfer_payment(opening_offer)
                from managers.financial_fair_play import transfer_commitment_allowed
                financially_allowed, _ = transfer_commitment_allowed(
                    locked_buyer, season_start, opening_upfront
                )
                if opening_upfront > locked_buyer.transfer_budget or not financially_allowed:
                    failed_listing_ids.add(listing.pk)
                    continue
                try:
                    AIClubTransferNegotiation.objects.create(
                        listing=locked_listing,
                        buyer_club=locked_buyer,
                        offered_fee=opening_offer,
                        next_action_date=current_date + timedelta(days=1),
                    )
                except IntegrityError:
                    failed_listing_ids.add(listing.pk)
                    continue
                failed_listing_ids.add(listing.pk)
                completed += 1
                break

    return completed

def _expire_previous_season_listings(season_start, league):
    stale_listings = AIClubTransferListing.objects.filter(
        status="active",
        season_start__lt=season_start,
        seller_club__league=league,
    ).select_related("player", "seller_club")
    for listing in stale_listings:
        with transaction.atomic():
            locked = AIClubTransferListing.objects.select_for_update().select_related(
                "player", "seller_club"
            ).get(pk=listing.pk)
            if locked.status != "active":
                continue
            player = Player.objects.select_for_update().get(pk=locked.player_id)
            if player.club_id == locked.seller_club_id and player.transfer_status == TransferStatusChoices.TRANSFER_LISTED:
                player.transfer_status = TransferStatusChoices.NOT_FOR_SALE
                player.save(update_fields=("transfer_status",))
            locked.status = "withdrawn"
            locked.save(update_fields=("status", "updated_at"))


def process_ai_transfer_market(season_start, league, gameweek, allow_preseason=False):
    """Run once after an in-window league round or completed pre-season cup round."""
    _expire_previous_season_listings(season_start, league)
    window_bounds = _window_bounds(int(gameweek))
    if window_bounds is None:
        return {"listed": 0, "completed": 0, "negotiations_started": 0}

    if not allow_preseason:
        fixtures = SeasonFixture.objects.filter(
            start=season_start, league=league, gw=gameweek
        )
        if not fixtures.exists() or fixtures.filter(played=False).exists():
            return {"listed": 0, "completed": 0}

    try:
        with transaction.atomic():
            _, created = AIClubMarketRun.objects.get_or_create(
                league=league,
                season_start=season_start,
                gameweek=gameweek,
            )
            if not created:
                return {"listed": 0, "completed": 0}

            managed_club_ids = ManagerCareer.objects.values_list("club_id", flat=True)
            clubs = list(
                Club.objects.filter(league=league)
                .exclude(pk__in=managed_club_ids)
                .order_by("name")
            )
            if not clubs:
                return {"listed": 0, "completed": 0}

            listed = _list_surplus_players(
                clubs, season_start, gameweek, window_bounds
            )
            completed = _buy_for_ai_clubs(
                clubs, season_start, gameweek, window_bounds
            )
            return {"listed": listed, "completed": 0, "negotiations_started": completed}
    except IntegrityError:
        return {"listed": 0, "completed": 0}



def process_ai_transfer_negotiations(current_date):
    """Advance due AI-to-AI permanent transfer talks by one simulated day."""
    due = AIClubTransferNegotiation.objects.filter(
        status__in=("pending", "countered"),
        next_action_date__lte=current_date,
    ).select_related("listing", "listing__player", "listing__seller_club", "buyer_club").order_by(
        "next_action_date", "created_at"
    )
    completed = rejected = countered = 0
    for item in due:
        with transaction.atomic():
            negotiation = AIClubTransferNegotiation.objects.select_for_update().select_related(
                "listing", "buyer_club"
            ).get(pk=item.pk)
            if negotiation.status not in ("pending", "countered"):
                continue
            listing = AIClubTransferListing.objects.select_for_update().get(pk=negotiation.listing_id)
            player = Player.objects.select_for_update().get(pk=listing.player_id)
            buyer = Club.objects.select_for_update().get(pk=negotiation.buyer_club_id)
            seller = Club.objects.select_for_update().get(pk=listing.seller_club_id)
            window_open = current_date.month in (7, 8, 1)
            if (
                not window_open
                or listing.status != "active"
                or player.club_id != seller.pk
                or player_is_on_loan(player.pk)
                or buyer.player_club.count() >= 40
            ):
                negotiation.status = "rejected"
                negotiation.resolved_at = timezone.now()
                negotiation.save(update_fields=("status", "resolved_at"))
                rejected += 1
                continue

            asking = int(listing.asking_price)
            seller_minimum = max(1, int(asking * 0.94))
            buyer_ceiling = min(int(buyer.transfer_budget * 100 / 65), int(asking * 1.02))
            if negotiation.negotiation_rounds == 0:
                negotiation.seller_counter_fee = max(
                    negotiation.offered_fee + 1, int(asking * 0.98)
                )
                negotiation.negotiation_rounds = 1
                negotiation.status = "countered"
                negotiation.next_action_date = current_date + timedelta(days=1)
                negotiation.save(update_fields=(
                    "seller_counter_fee", "negotiation_rounds", "status", "next_action_date"
                ))
                countered += 1
                continue

            buyer_counter = max(negotiation.offered_fee, int(asking * 0.94))
            agreed_fee = None
            if seller_minimum <= buyer_counter <= buyer_ceiling:
                agreed_fee = buyer_counter
            elif seller_minimum <= negotiation.seller_counter_fee <= buyer_ceiling:
                agreed_fee = negotiation.seller_counter_fee

            upfront = upfront_transfer_payment(agreed_fee) if agreed_fee else 0
            from managers.financial_fair_play import transfer_commitment_allowed
            financially_allowed, _ = transfer_commitment_allowed(
                buyer, current_date.year if current_date.month >= 7 else current_date.year - 1, upfront
            )
            if agreed_fee is None or upfront > buyer.transfer_budget or not financially_allowed:
                negotiation.status = "rejected"
                negotiation.resolved_at = timezone.now()
                negotiation.save(update_fields=("status", "resolved_at"))
                rejected += 1
                continue

            buyer.transfer_budget -= upfront
            seller.transfer_budget += upfront
            buyer.save(update_fields=("transfer_budget",))
            seller.save(update_fields=("transfer_budget",))
            player.club = buyer
            player.transfer_status = TransferStatusChoices.NOT_FOR_SALE
            player.save(update_fields=("club", "transfer_status"))
            season_start = current_date.year if current_date.month >= 7 else current_date.year - 1
            create_permanent_transfer(
                player, buyer, seller, agreed_fee, season_start, season_start + 1
            )
            listing.status = "completed"
            listing.buyer_club = buyer
            listing.completed_gameweek = listing.listed_gameweek
            listing.save(update_fields=(
                "status", "buyer_club", "completed_gameweek", "updated_at"
            ))
            negotiation.agreed_fee = agreed_fee
            negotiation.status = "completed"
            negotiation.resolved_at = timezone.now()
            negotiation.save(update_fields=("agreed_fee", "status", "resolved_at"))
            completed += 1
    return {"completed": completed, "countered": countered, "rejected": rejected}
