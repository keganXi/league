"""Gameweek-driven AI interest in manager-owned permanent transfer targets."""

from django.db import IntegrityError, transaction
from django.utils import timezone

from clubs.models import Club, SeasonFixture, FootballWorldCalendar
from managers.models import (
    CareerTransferListing, CareerTransferMarketRun, CareerTransferOffer,
    ManagerCareer,
)
from players.models import Player, TransferStatusChoices
from players.scouting import _age, _market_valuation
from managers.market_performance import load_market_snapshot, recent_form_averages
from managers.loan_rules import active_loan_player_ids
from managers.transfer_installments import upfront_transfer_payment
from managers.financial_fair_play import transfer_commitment_allowed
from managers.club_attraction import build_club_stature_profiles, transfer_attraction_score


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


def _market_value(player, overall, season_start, form=None):
    if form is None:
        forms = list(player.form.order_by("-gw").values_list("form", flat=True)[:5])
        form = sum(forms) / len(forms) if forms else 6.5
    valuation = _market_valuation(overall, _age(player, season_start), form)
    return max(1, int(valuation.get("market_value") or player.value or 1))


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


def process_career_transfer_market_interest(season_start, league, gameweek, allow_preseason=False):
    """Generate AI bids after a league round or completed pre-season cup round."""
    gameweek = int(gameweek)
    _expire_previous_season_listings(season_start, league)
    world_date = FootballWorldCalendar.objects.filter(pk=1).values_list("current_date", flat=True).first()
    if not (1 <= gameweek <= 4 or 20 <= gameweek <= 22):
        return {"offers": 0}
    if not allow_preseason:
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
            # Sellers are the managed clubs in this league, but buyers are
            # global: elite clubs in other leagues must be able to approach them.
            managed_ids = set(ManagerCareer.objects.values_list("club_id", flat=True))
            clubs = list(Club.objects.all().order_by("name"))
            buyers = [club for club in clubs if club.pk not in managed_ids]
            players_by_club, ratings = load_market_snapshot(clubs)
            stature_profiles = build_club_stature_profiles(
                clubs, season_start, players_by_club, ratings
            )
            all_players = [player for squad in players_by_club.values() for player in squad]
            loaned_ids = active_loan_player_ids(player.pk for player in all_players)
            forms = recent_form_averages(all_players)

            # Precompute each buyer's positional depth and quality once. Candidate
            # evaluation below is then pure in-memory work rather than ORM traffic.
            buyer_profiles = {}
            for buyer in buyers:
                squad = players_by_club.get(buyer.pk, [])
                groups = {}
                for member in squad:
                    groups.setdefault(_position_group(member.position), []).append(
                        ratings.get(member.pk, 0.0)
                    )
                buyer_profiles[buyer.pk] = {
                    "count": len(squad),
                    "groups": {
                        group: {
                            "depth": len(values),
                            "average": sum(values) / len(values) if values else 0.0,
                            "weakest": min(values) if values else 0.0,
                        }
                        for group, values in groups.items()
                    },
                }

            active_listings = {
                (listing.career_id, listing.player_id): listing
                for listing in CareerTransferListing.objects.filter(
                    career__in=managed_careers, status="active",
                    season_start=season_start, listed_gameweek__lt=gameweek,
                    last_interest_gameweek__lt=gameweek,
                )
            }
            previous_by_player = {}
            for player_id, seller_id, buyer_id in CareerTransferOffer.objects.filter(
                seller_club_id__in=managed_ids,
            ).values_list("player_id", "seller_club_id", "buyer_club_id"):
                previous_by_player.setdefault((player_id, seller_id), set()).add(buyer_id)

            created_offers = 0
            listings_to_update = []
            for career in managed_careers:
                seller = career.club
                for player in players_by_club.get(seller.pk, []):
                    if player.pk in loaned_ids or player.transfer_status == TransferStatusChoices.LOAN_LISTED:
                        continue
                    listing = active_listings.get((career.pk, player.pk))
                    if listing:
                        listing.last_interest_gameweek = gameweek
                        listing.updated_at = timezone.now()
                        listings_to_update.append(listing)
                        asking_price = int(listing.asking_price)
                        approach_type = "listed"
                    elif player.transfer_status == TransferStatusChoices.NOT_FOR_SALE:
                        asking_price = _market_value(
                            player, ratings.get(player.pk, 0.0), season_start,
                            forms.get(player.pk, 6.5),
                        )
                        approach_type = "unsolicited"
                    else:
                        continue

                    previous_buyer_ids = previous_by_player.get((player.pk, seller.pk), set())
                    if len(previous_buyer_ids) >= 3:
                        continue

                    group = _position_group(player.position)
                    limit = GROUP_LIMITS[group]
                    player_overall = ratings.get(player.pk, 0.0)
                    candidates = []
                    for buyer in buyers:
                        if buyer.pk in previous_buyer_ids:
                            continue
                        profile = buyer_profiles[buyer.pk]
                        if profile["count"] >= 40:
                            continue
                        group_profile = profile["groups"].get(
                            group, {"depth": 0, "average": 0.0, "weakest": 0.0}
                        )
                        depth = group_profile["depth"]
                        average = group_profile["average"]
                        weakest = group_profile["weakest"]
                        if depth >= limit and player_overall < weakest + 0.8:
                            continue
                        if average and player_overall < average - 1.5:
                            continue
                        fit = max(0, limit - depth) * 2.0
                        fit += max(0.0, min(4.0, player_overall - average + 1.5))
                        bid = max(1, int(asking_price * 0.84))
                        upfront = upfront_transfer_payment(bid)
                        if upfront > buyer.transfer_budget:
                            continue
                        # Only generate an offer if the buyer can actually
                        # complete it within its gross and net seasonal limits.
                        financially_allowed, _ = transfer_commitment_allowed(
                            buyer, season_start, upfront
                        )
                        if not financially_allowed:
                            continue
                        profile = stature_profiles.get(buyer.pk, {})
                        playing_time_score = max(20.0, 100.0 - depth * 15.0)
                        attraction = transfer_attraction_score(
                            profile, player_overall, playing_time_score
                        )
                        # Squad need remains important, but stature, ambition and
                        # likely playing time can tip close recruitment decisions.
                        recruitment_priority = fit + (attraction - 50.0) * 0.04
                        candidates.append((recruitment_priority, fit, buyer, bid))

                    if not candidates:
                        continue
                    candidates.sort(key=lambda item: (-item[0], -item[1], item[2].name))
                    _, _, buyer, bid = candidates[0]
                    market_value = _market_value(
                        player, player_overall, season_start, forms.get(player.pk, 6.5)
                    )
                    try:
                        with transaction.atomic():
                            # Recheck immediately before creating the offer in case
                            # the buyer committed to another transfer meanwhile.
                            financially_allowed, _ = transfer_commitment_allowed(
                                buyer, season_start, upfront_transfer_payment(bid)
                            )
                            if not financially_allowed:
                                continue
                            CareerTransferOffer.objects.create(
                                player=player, seller_club=seller, buyer_club=buyer,
                                asking_price=asking_price, market_value=market_value,
                                approach_type=approach_type, offer_amount=bid,
                                next_action_date=world_date,
                            )
                    except IntegrityError:
                        continue
                    previous_by_player.setdefault((player.pk, seller.pk), set()).add(buyer.pk)
                    created_offers += 1

            if listings_to_update:
                CareerTransferListing.objects.bulk_update(
                    listings_to_update, ("last_interest_gameweek", "updated_at")
                )
            return {"offers": created_offers}
    except IntegrityError:
        return {"offers": 0}
