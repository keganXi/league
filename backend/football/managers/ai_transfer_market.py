from django.db import IntegrityError, transaction

from clubs.models import Club, SeasonFixture
from managers.models import AIClubMarketRun, AIClubTransferListing, ManagerCareer
from players.models import Player, Transfer, TransferStatus, TransferStatusChoices
from players.scouting import _age, _market_valuation
from utilities.utils import season_year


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


def _market_price(player, overall, season_start):
    age = _age(player, season_start)
    recent_forms = list(player.form.order_by("-gw").values_list("form", flat=True)[:5])
    form_rating = sum(recent_forms) / len(recent_forms) if recent_forms else 6.5
    valuation = _market_valuation(overall, age, form_rating)
    return max(1, int(valuation.get("market_value") or player.value or 1))


def _list_surplus_players(clubs, season_start, gameweek, window_bounds):
    listed = 0
    window_start, window_end = window_bounds
    for club in clubs:
        existing_listings = AIClubTransferListing.objects.filter(
            seller_club=club,
            season_start=season_start,
            listed_gameweek__range=(window_start, window_end),
            status__in=("active", "completed"),
        )
        already_listed_ids = set(existing_listings.values_list("player_id", flat=True))
        # Give the AI market a meaningful pool of targets without flooding it.
        remaining_listing_slots = max(0, 3 - existing_listings.count())
        if remaining_listing_slots == 0:
            continue

        players, overall = _club_players(club)
        grouped = {}
        for player in players:
            grouped.setdefault(_group_for(player.position), []).append(player)

        candidates = []
        for group, members in grouped.items():
            # Keep the two strongest players in each positional group. The
            # previous fixed limits (6 defenders, 7 midfielders, 5 attackers)
            # were too high for many squads and prevented any listings.
            if len(members) < 3:
                continue
            ranked = sorted(
                members,
                key=lambda player: overall.get(player.id, 0),
                reverse=True,
            )
            for player in ranked[2:]:
                if player.transfer_status != TransferStatusChoices.NOT_FOR_SALE:
                    continue
                if _age(player, season_start) < 22:
                    continue
                candidates.append(player)

        if not candidates:
            continue
        candidates = [
            player for player in candidates
            if player.id not in already_listed_ids
        ]
        candidates.sort(
            key=lambda player: (
                overall.get(player.id, 0),
                -_age(player, season_start),
            ),
        )
        for candidate in candidates[:remaining_listing_slots]:
            price = _market_price(candidate, overall.get(candidate.id, 0), season_start)
            with transaction.atomic():
                locked = Player.objects.select_for_update().get(pk=candidate.pk)
                if locked.club_id != club.id or locked.transfer_status != TransferStatusChoices.NOT_FOR_SALE:
                    continue
                try:
                    AIClubTransferListing.objects.create(
                        player=locked,
                        seller_club=club,
                        asking_price=price,
                        season_start=season_start,
                        listed_gameweek=gameweek,
                    )
                except IntegrityError:
                    continue
                locked.transfer_status = TransferStatusChoices.TRANSFER_LISTED
                locked.save(update_fields=("transfer_status",))
                listed += 1
    return listed


def _buy_for_ai_clubs(clubs, season_start, gameweek, window_bounds):
    completed = 0
    active_league = clubs[0].league if clubs else ""
    
    for buyer in clubs:
        # Keep recruiting while the club has a genuine squad need, an open
        # registration slot and enough budget. There is no per-window signing cap.
        while True:
            buyer.refresh_from_db(fields=("transfer_budget",))
            buyer_players, buyer_overall = _club_players(buyer)
            if len(buyer_players) >= 40:
                break

            grouped = {}
            for player in buyer_players:
                grouped.setdefault(_group_for(player.position), []).append(player)

            needs = []
            for group, limit in GROUP_LIMITS.items():
                members = grouped.get(group, [])
                if len(members) < limit:
                    average = (
                        sum(buyer_overall.get(player.id, 0) for player in members) / len(members)
                        if members else 0
                    )
                    needs.append((limit - len(members), group, average))
            if not needs:
                break
            needs.sort(key=lambda item: (-item[0], item[1]))

            active_listings = AIClubTransferListing.objects.filter(
                status="active",
                season_start=season_start,
                seller_club__league=active_league,
                listed_gameweek__lte=gameweek,
            ).select_related("player", "seller_club").order_by(
                "listed_gameweek", "asking_price"
            )
            listed_player_ids = list(active_listings.values_list("player_id", flat=True))
            listing_overall = {
                row["id"]: float(row.get("overall") or 0)
                for row in Player.objects.filter(pk__in=listed_player_ids).overall()
            }

            listing = None
            for need_gap, needed_group, average_quality in needs:
                candidates = []
                for candidate_listing in active_listings:
                    if candidate_listing.seller_club_id == buyer.id:
                        continue
                    if _group_for(candidate_listing.player.position) != needed_group:
                        continue
                    player_overall = listing_overall.get(candidate_listing.player_id, 0.0)
                    if average_quality and player_overall < average_quality - 1.2:
                        continue
                    # Allow a buyer to negotiate below asking price; it only
                    # needs enough budget to reach the seller's 94% acceptance floor.
                    minimum_negotiated_fee = int(candidate_listing.asking_price * 0.94)
                    if buyer.transfer_budget < minimum_negotiated_fee:
                        continue
                    candidates.append((player_overall, candidate_listing))
                if candidates:
                    candidates.sort(
                        key=lambda item: (
                            -item[0], item[1].asking_price, item[1].listed_gameweek
                        )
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
                    continue
                player = Player.objects.select_for_update().get(pk=locked_listing.player_id)
                seller = Club.objects.select_for_update().get(pk=locked_listing.seller_club_id)
                locked_buyer = Club.objects.select_for_update().get(pk=buyer.pk)
                asking_price = int(locked_listing.asking_price)

                # Resolve the AI-to-AI negotiation in this market run. The buyer
                # opens below asking, the seller counters, and the buyer gets one
                # final counter. Both sides have a bounded, deterministic range:
                # the seller will accept 94% of asking and the buyer will not go
                # above 102% (or the available budget).
                opening_offer = max(1, int(asking_price * 0.90))
                seller_counter = max(opening_offer + 1, int(asking_price * 0.98))
                buyer_ceiling = min(
                    int(locked_buyer.transfer_budget),
                    int(asking_price * 1.02),
                )
                buyer_counter = min(
                    seller_counter - 1,
                    max(opening_offer, int(asking_price * 0.94)),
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
                    agreed_fee is not None
                    and player.club_id == seller.id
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
                        player=player,
                        club_in=locked_buyer,
                        club_out=seller,
                        cost=agreed_fee,
                        status=TransferStatus.PERMANENT,
                        start=season_start,
                        end=season_year()["end"],
                    )
                    locked_listing.status = "completed"
                    locked_listing.buyer_club = locked_buyer
                    locked_listing.completed_gameweek = gameweek
                    locked_listing.save(update_fields=(
                        "status", "buyer_club", "completed_gameweek", "updated_at"
                    ))
                    purchase_completed = True

            if not purchase_completed:
                # Keep a listing available for a later market round if the buyer
                # cannot meet the seller's minimum or a transactional check fails.
                break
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
