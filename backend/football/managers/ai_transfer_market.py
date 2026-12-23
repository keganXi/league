from django.db import IntegrityError, transaction
from django.db.models import Count
from managers.market_performance import load_market_snapshot, recent_form_averages
from managers.squad_planning import (
    can_release_player, formation_requirements, manager_formations,
    player_roles, role_depths, available_squad_players,
)

from clubs.models import Club, SeasonFixture
from managers.models import AIClubMarketRun, AIClubTransferListing, ManagerCareer
from players.models import Player, Transfer, TransferStatus, TransferStatusChoices
from players.scouting import _age, _market_valuation
from utilities.utils import season_year
from managers.loan_rules import active_loan_player_ids, player_is_on_loan


POSITION_GROUPS = {
    "goalkeeper": {"GK"},
    "defence": {"CB", "RCB", "LCB", "RB", "LB", "RWB", "LWB"},
    "midfield": {"CDM", "RCDM", "LCDM", "CM", "RCM", "LCM", "CAM", "LAM", "RAM"},
    "attack": {"ST", "LS", "RS", "LW", "RW", "LM", "RM"},
}
GROUP_LIMITS = {"goalkeeper": 2, "defence": 6, "midfield": 7, "attack": 5}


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
        candidates = [
            player for player in players
            if player.transfer_status == TransferStatusChoices.NOT_FOR_SALE
            and player.pk not in loaned_ids
            and player.pk not in already_listed_ids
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
            price = _market_price(
                candidate, overall.get(candidate.pk, 0), season_start,
                forms.get(candidate.pk, 6.5),
            )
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
                listed += 1
    return listed


def _buy_for_ai_clubs(clubs, season_start, gameweek, window_bounds):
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
    seller_clubs = list(
        Club.objects.filter(pk__in={listing.seller_club_id for listing in listings})
    )
    market_clubs_by_id = {club.pk: club for club in clubs}
    market_clubs_by_id.update({club.pk: club for club in seller_clubs})
    market_clubs = list(market_clubs_by_id.values())
    club_by_id = market_clubs_by_id
    # Include seller squads from every league so external listing ratings and
    # seller-side cached squad updates are available during this run.
    players_by_club, overall = load_market_snapshot(market_clubs)
    listing_overall = {
        listing.player_id: overall.get(listing.player_id, 0.0)
        for listing in listings
    }

    formations = manager_formations(clubs)
    for buyer in clubs:
        buyer_players = players_by_club.get(buyer.pk, [])
        requirements = formation_requirements(formations[buyer.pk])
        while True:
            if len(buyer_players) >= 40:
                break
            depths = role_depths(buyer_players, requirements)
            role_members = {
                role: [p for p in buyer_players if role in player_roles(p)]
                for role in requirements
            }
            needs = []
            for role, required_depth in requirements.items():
                members = role_members[role]
                depth = depths.get(role, 0)
                average = (
                    sum(overall.get(p.pk, 0) for p in members) / len(members)
                    if members else 0.0
                )
                if depth < required_depth:
                    # Fill genuine two-deep squad gaps first.
                    needs.append((required_depth - depth, role, max(0.0, average - 1.2)))
                    continue

                # Once depth is healthy, still pursue a clear first-team upgrade.
                starter_count = max(1, required_depth // 2)
                strongest = sorted(
                    (overall.get(p.pk, 0.0) for p in members), reverse=True
                )[:starter_count]
                if len(strongest) == starter_count:
                    upgrade_floor = min(strongest) + 1.5
                    needs.append((0, role, upgrade_floor))
            if not needs:
                break
            needs.sort(key=lambda item: (-item[0], item[1]))

            listing = None
            for _, needed_role, minimum_quality in needs:
                candidates = []
                for candidate_listing in listings:
                    if candidate_listing.status != "active" or candidate_listing.seller_club_id == buyer.pk:
                        continue
                    if needed_role not in player_roles(candidate_listing.player):
                        continue
                    player_overall = listing_overall.get(candidate_listing.player_id, 0.0)
                    # A signing should strengthen the unit, not just inflate squad size.
                    if player_overall < minimum_quality:
                        continue
                    minimum_fee = int(candidate_listing.asking_price * 0.94)
                    if buyer.transfer_budget < minimum_fee:
                        continue
                    candidates.append((player_overall, candidate_listing))
                if candidates:
                    candidates.sort(
                        key=lambda item: (-item[0], item[1].asking_price, item[1].listed_gameweek)
                    )
                    listing = candidates[0][1]
                    break
            if listing is None:
                break

            purchase_completed = False
            with transaction.atomic():
                locked_listing = AIClubTransferListing.objects.select_for_update().select_related(
                    "player", "seller_club"
                ).get(pk=listing.pk)
                if locked_listing.status != "active":
                    listing.status = locked_listing.status
                    continue
                player = Player.objects.select_for_update().prefetch_related("alt_position").get(pk=locked_listing.player_id)
                seller = Club.objects.select_for_update().get(pk=locked_listing.seller_club_id)
                locked_buyer = Club.objects.select_for_update().get(pk=buyer.pk)
                asking_price = int(locked_listing.asking_price)
                opening_offer = max(1, int(asking_price * 0.90))
                seller_counter = max(opening_offer + 1, int(asking_price * 0.98))
                buyer_ceiling = min(int(locked_buyer.transfer_budget), int(asking_price * 1.02))
                buyer_counter = min(
                    seller_counter - 1, max(opening_offer, int(asking_price * 0.94))
                )
                seller_minimum = int(asking_price * 0.94)
                if opening_offer >= seller_minimum:
                    agreed_fee = opening_offer
                elif buyer_counter >= seller_minimum and buyer_counter <= buyer_ceiling:
                    agreed_fee = buyer_counter
                elif seller_counter <= buyer_ceiling:
                    agreed_fee = seller_counter
                else:
                    agreed_fee = None

                if (
                    agreed_fee is not None and player.club_id == seller.pk
                    and not player_is_on_loan(player.pk)
                    and locked_buyer.player_club.count() < 40
                    and locked_buyer.transfer_budget >= agreed_fee
                ):
                    locked_buyer.transfer_budget -= agreed_fee
                    seller.transfer_budget += agreed_fee
                    locked_buyer.save(update_fields=("transfer_budget",))
                    seller.save(update_fields=("transfer_budget",))
                    player.club = locked_buyer
                    player.transfer_status = TransferStatusChoices.NOT_FOR_SALE
                    player.save(update_fields=("club", "transfer_status"))
                    Transfer.objects.create(
                        player=player, club_in=locked_buyer, club_out=seller,
                        cost=agreed_fee, status=TransferStatus.PERMANENT,
                        start=season_start, end=season_year()["end"],
                    )
                    locked_listing.status = "completed"
                    locked_listing.buyer_club = locked_buyer
                    locked_listing.completed_gameweek = gameweek
                    locked_listing.save(update_fields=(
                        "status", "buyer_club", "completed_gameweek", "updated_at"
                    ))
                    purchase_completed = True
                    buyer.transfer_budget = locked_buyer.transfer_budget

            if not purchase_completed:
                break
            # Keep the in-memory snapshot and budget cache coherent for this round.
            club_by_id[seller.pk].transfer_budget = seller.transfer_budget
            if player in players_by_club.get(seller.pk, []):
                players_by_club[seller.pk].remove(player)
            buyer_players.append(player)
            player.club_id = buyer.pk
            player.transfer_status = TransferStatusChoices.NOT_FOR_SALE
            listing.status = "completed"
            completed += 1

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


def process_ai_transfer_market(season_start, league, gameweek):
    """Run the AI permanent transfer market once after a full in-window league round."""
    _expire_previous_season_listings(season_start, league)
    window_bounds = _window_bounds(int(gameweek))
    if window_bounds is None:
        return {"listed": 0, "completed": 0}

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
            return {"listed": listed, "completed": completed}
    except IntegrityError:
        return {"listed": 0, "completed": 0}
