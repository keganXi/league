"""Gameweek-driven AI interest in manager-owned permanent transfer targets."""

from django.db import IntegrityError, transaction

from clubs.models import Club, SeasonFixture
from managers.models import (
    CareerTransferListing, CareerTransferMarketRun, CareerTransferOffer,
    ManagerCareer,
)
from players.models import Player, TransferStatusChoices
from players.scouting import _age, _market_valuation
from utilities.utils import season_year


POSITION_GROUPS = {
    "goalkeeper": {"GK"},
    "defence": {"CB", "RCB", "LCB", "RB", "LB", "RWB", "LWB"},
    "midfield": {"CDM", "RCDM", "LCDM", "CM", "RCM", "LCM", "CAM", "LAM", "RAM"},
    "attack": {"ST", "LS", "RS", "LW", "RW", "LM", "RM"},
}
GROUP_LIMITS = {"goalkeeper": 2, "defence": 6, "midfield": 7, "attack": 5}


def _position_group(position):
    return next(
        (name for name, positions in POSITION_GROUPS.items() if position in positions),
        "attack",
    )


def _market_value(player, overall, season_start):
    age = _age(player, season_start)
    forms = list(player.form.order_by("-gw").values_list("form", flat=True)[:5])
    form = sum(forms) / len(forms) if forms else 6.5
    valuation = _market_valuation(overall, age, form)
    return max(1, int(valuation.get("market_value") or player.value or 1))


def _buyer_fit(buyer, player, player_overall):
    group = _position_group(player.position)
    positions = POSITION_GROUPS[group]
    squad = list(buyer.player_club.filter(position__in=positions))
    depth = len(squad)
    limit = GROUP_LIMITS[group]
    if buyer.player_club.count() >= 40:
        return None
    ratings = {
        row["id"]: float(row.get("overall") or 0)
        for row in buyer.player_club.all().overall()
    }
    qualities = [ratings.get(item.id, 0.0) for item in squad]
    average = sum(qualities) / len(qualities) if qualities else 0.0
    weakest = min(qualities) if qualities else 0.0
    # Clubs with a full positional group only pursue a clear upgrade.
    if depth >= limit and player_overall < weakest + 0.8:
        return None
    if average and player_overall < average - 1.5:
        return None
    positional_need = max(0, limit - depth) * 2.0
    upgrade_fit = max(0.0, min(4.0, player_overall - average + 1.5))
    return positional_need + upgrade_fit


def _expire_previous_season_listings(season_start, league):
    stale = CareerTransferListing.objects.filter(
        status="active", season_start__lt=season_start, seller_club__league=league,
    ).select_related("player", "seller_club")
    for listing in stale:
        with transaction.atomic():
            locked = CareerTransferListing.objects.select_for_update().get(pk=listing.pk)
            if locked.status != "active":
                continue
            player = Player.objects.select_for_update().get(pk=locked.player_id)
            if player.club_id == locked.seller_club_id and player.transfer_status == TransferStatusChoices.TRANSFER_LISTED:
                player.transfer_status = TransferStatusChoices.NOT_FOR_SALE
                player.save(update_fields=("transfer_status",))
            CareerTransferOffer.objects.filter(
                player=player, seller_club=locked.seller_club,
                status__in=("pending", "buyer_countered", "agreed"),
            ).update(status="rejected")
            locked.status = "withdrawn"
            locked.save(update_fields=("status", "updated_at"))


def process_career_transfer_market_interest(season_start, league, gameweek):
    """Generate considered AI bids for listed and unlisted career-managed players.

    Runs once after a complete league round and only in the established transfer
    windows. Each player can attract up to three distinct AI clubs over time.
    """
    gameweek = int(gameweek)
    _expire_previous_season_listings(season_start, league)
    if not (1 <= gameweek <= 4 or 20 <= gameweek <= 22):
        return {"offers": 0}
    fixtures = SeasonFixture.objects.filter(start=season_start, league=league, gw=gameweek)
    if not fixtures.exists() or fixtures.filter(played=False).exists():
        return {"offers": 0}

    try:
        with transaction.atomic():
            _, created = CareerTransferMarketRun.objects.get_or_create(
                league=league, season_start=season_start, gameweek=gameweek,
            )
            if not created:
                return {"offers": 0}

            managed_careers = list(
                ManagerCareer.objects.filter(club__league=league).select_related("club")
            )
            managed_ids = {career.club_id for career in managed_careers}
            buyers = list(
                Club.objects.filter(league=league)
                .exclude(pk__in=managed_ids)
                .order_by("name")
            )
            created_offers = 0

            for career in managed_careers:
                seller = career.club
                players = list(
                    seller.player_club.all().select_related(
                        "gk", "passing", "control", "vision", "positioning", "dribbling",
                        "shooting", "finishing", "heading", "interceptions", "tackling",
                        "speed", "fitness", "stamina", "crossing", "physicality",
                    )
                )
                overall_by_id = {
                    row["id"]: float(row.get("overall") or 0)
                    for row in seller.player_club.all().overall()
                }
                active_listings = {
                    item.player_id: item
                    for item in CareerTransferListing.objects.filter(
                        career=career, status="active", season_start=season_start,
                        listed_gameweek__lt=gameweek,
                        last_interest_gameweek__lt=gameweek,
                    )
                }
                for player in players:
                    if player.transfer_status == TransferStatusChoices.LOAN_LISTED:
                        continue
                    listing = active_listings.get(player.id)
                    is_listed = listing is not None
                    if is_listed:
                        listing.last_interest_gameweek = gameweek
                        listing.save(update_fields=("last_interest_gameweek", "updated_at"))
                        asking_price = int(listing.asking_price)
                        approach_type = "listed"
                    elif player.transfer_status == TransferStatusChoices.NOT_FOR_SALE:
                        asking_price = _market_value(
                            player, overall_by_id.get(player.id, 0.0), season_start
                        )
                        approach_type = "unsolicited"
                    else:
                        continue

                    previous_buyer_ids = set(
                        CareerTransferOffer.objects.filter(
                            player=player, seller_club=seller,
                        ).values_list("buyer_club_id", flat=True)
                    )
                    if len(previous_buyer_ids) >= 3:
                        continue

                    candidates = []
                    for buyer in buyers:
                        if buyer.id in previous_buyer_ids:
                            continue
                        fit = _buyer_fit(
                            buyer, player, overall_by_id.get(player.id, 0.0)
                        )
                        if fit is None:
                            continue
                        bid = max(1, int(asking_price * 0.84))
                        if buyer.transfer_budget < bid:
                            continue
                        candidates.append((fit, float(buyer.influence or 0), buyer, bid))

                    if not candidates:
                        continue
                    candidates.sort(key=lambda item: (-item[0], -item[1], item[2].name))
                    _, _, buyer, bid = candidates[0]
                    try:
                        with transaction.atomic():
                            CareerTransferOffer.objects.create(
                                player=player,
                                seller_club=seller,
                                buyer_club=buyer,
                                asking_price=asking_price,
                                market_value=_market_value(
                                    player, overall_by_id.get(player.id, 0.0), season_start
                                ),
                                approach_type=approach_type,
                                offer_amount=bid,
                            )
                    except IntegrityError:
                        continue
                    created_offers += 1

            return {"offers": created_offers}
    except IntegrityError:
        return {"offers": 0}
