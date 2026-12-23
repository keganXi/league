from django.db import transaction

from clubs.models import Club, SeasonFixture
from managers.models import CareerLoanListing, CareerLoanOffer, ManagerCareer
from managers.models import CareerLoanAgreement, ManagerTacticsDraft
from players.models import Player, TransferStatusChoices
from players.scouting import _age


def _remove_player_from_parent_tactics(career, player_id):
    """Keep the parent club's saved XI valid while a player is registered elsewhere."""
    draft = ManagerTacticsDraft.objects.filter(career=career).first()
    if draft is None:
        return

    changed = False
    starting_xi = draft.starting_xi or []
    filtered_xi = [
        slot for slot in starting_xi
        if not isinstance(slot, dict) or str(slot.get("player_id")) != str(player_id)
    ]
    if len(filtered_xi) != len(starting_xi):
        draft.starting_xi = filtered_xi
        changed = True

    substitutes = draft.substitutes or []
    filtered_substitutes = [
        value for value in substitutes if str(value) != str(player_id)
    ]
    if len(filtered_substitutes) != len(substitutes):
        draft.substitutes = filtered_substitutes
        changed = True

    slots = draft.slots or {}
    for slot_data in slots.values():
        if not isinstance(slot_data, dict):
            continue
        xi = slot_data.get("starting_xi", [])
        filtered = [
            slot for slot in xi
            if not isinstance(slot, dict) or str(slot.get("player_id")) != str(player_id)
        ]
        if len(filtered) != len(xi):
            slot_data["starting_xi"] = filtered
            changed = True
        subs = slot_data.get("substitutes", [])
        filtered = [value for value in subs if str(value) != str(player_id)]
        if len(filtered) != len(subs):
            slot_data["substitutes"] = filtered
            changed = True

    if changed:
        draft.slots = slots
        draft.save(update_fields=("starting_xi", "substitutes", "slots", "updated_at"))


def return_career_loan(agreement, status_value="completed"):
    """Return a registered loanee to the parent club exactly once."""
    with transaction.atomic():
        locked = (
            CareerLoanAgreement.objects.select_for_update()
            .select_related("listing", "player", "parent_club", "borrower_club", "listing__career")
            .get(pk=agreement.pk)
        )
        if locked.status != "active":
            return False

        player = Player.objects.select_for_update().get(pk=locked.player_id)
        if player.club_id == locked.borrower_club_id:
            player.club = locked.parent_club
            player.transfer_status = TransferStatusChoices.NOT_FOR_SALE
            player.save(update_fields=("club", "transfer_status"))

        locked.status = status_value
        locked.save(update_fields=("status",))
        listing = locked.listing
        listing.status = "completed"
        listing.save(update_fields=("status", "updated_at"))
        return True


def process_completed_loan_returns(season_start, league, gameweek):
    """Complete due loans only after the parent club's entire league round is played."""
    fixtures = SeasonFixture.objects.filter(
        start=season_start, league=league, gw=gameweek
    )
    if not fixtures.exists() or fixtures.filter(played=False).exists():
        return 0

    due = CareerLoanAgreement.objects.filter(
        status="active",
        season_start=season_start,
        end_gameweek__lte=gameweek,
        parent_club__league=league,
    ).select_related("listing", "player", "parent_club", "borrower_club", "listing__career")

    returned = 0
    for agreement in due:
        if return_career_loan(agreement, status_value="completed"):
            returned += 1
    return returned


def process_due_loan_returns_for_career(career):
    """Catch up any due returns when the manager opens or uses the loan centre."""
    rounds = CareerLoanAgreement.objects.filter(
        status="active",
        listing__career=career,
    ).values_list(
        "season_start", "parent_club__league", "end_gameweek"
    ).distinct()

    returned = 0
    for season_start, league, end_gameweek in rounds:
        returned += process_completed_loan_returns(
            season_start, league, end_gameweek
        )
    return returned


def recall_career_loan(agreement):
    """Recall an active loan when its agreed recall clause permits it."""
    return return_career_loan(agreement, status_value="recalled")



def _loan_position_group(position):
    if position == "GK":
        return {"GK"}, 2
    if position in {"CB", "RCB", "LCB", "RB", "LB", "RWB", "LWB"}:
        return {"CB", "RCB", "LCB", "RB", "LB", "RWB", "LWB"}, 6
    if position in {"CDM", "RCDM", "LCDM", "CM", "RCM", "LCM", "CAM", "LAM", "RAM"}:
        return {"CDM", "RCDM", "LCDM", "CM", "RCM", "LCM", "CAM", "LAM", "RAM"}, 7
    return {"ST", "LS", "RS", "LW", "RW", "LM", "RM"}, 5


def process_career_loan_market_interest(season_start, league, gameweek):
    """Let AI clubs assess manager-listed loanees after subsequent completed rounds.

    Each listing is evaluated once per completed gameweek. A listing can attract
    up to three distinct clubs over time, but only clubs with a real positional
    need and a suitable quality fit can make an offer.
    """
    fixtures = SeasonFixture.objects.filter(start=season_start, league=league, gw=gameweek)
    if not fixtures.exists() or fixtures.filter(played=False).exists():
        return 0
    if not (1 <= gameweek <= 4 or 20 <= gameweek <= 22):
        return 0

    human_club_ids = set(ManagerCareer.objects.values_list("club_id", flat=True))
    listings = CareerLoanListing.objects.filter(
        season_start=season_start,
        parent_club__league=league,
        status="listed",
        listed_gameweek__lte=gameweek,
        last_interest_gameweek__lt=gameweek,
    ).select_related("player", "parent_club", "career")

    created = 0
    for listing in listings:
        listing.last_interest_gameweek = gameweek
        listing.save(update_fields=("last_interest_gameweek", "updated_at"))

        previous_buyer_ids = set(
            listing.offers.values_list("borrower_club_id", flat=True)
        )
        if len(previous_buyer_ids) >= 3:
            continue

        position_group, depth_limit = _loan_position_group(listing.player.position)
        player_overall = next(
            (
                float(row.get("overall") or 0)
                for row in listing.parent_club.player_club.all().overall()
                if row["id"] == listing.player_id
            ),
            0.0,
        )
        clubs = Club.objects.filter(
            country=listing.parent_club.country,
        ).exclude(pk=listing.parent_club_id).exclude(
            pk__in=human_club_ids | previous_buyer_ids
        )
        candidates = []
        for club in clubs:
            positional_players = club.player_club.filter(position__in=position_group)
            depth = positional_players.count()
            if depth > depth_limit:
                continue
            ratings = [
                float(row.get("overall") or 0)
                for row in positional_players.overall()
            ]
            average_quality = sum(ratings) / len(ratings) if ratings else 0.0
            if player_overall < max(4.5, average_quality - 2.0):
                continue

            need_score = (depth_limit - depth + 1) * 2
            quality_fit = max(0.0, min(3.0, player_overall - average_quality + 1.5))
            age = listing.player.age or 0
            development_fit = (
                1.5 if listing.playing_time == "prospect" and age <= 23
                else 0.5 if listing.playing_time in {"regular", "important"} and age > 23
                else 0.0
            )
            candidates.append((need_score + quality_fit + development_fit, club))

        candidates.sort(key=lambda item: (-item[0], float(item[1].influence or 0), item[1].name))
        if not candidates:
            continue

        borrower = candidates[0][1]
        CareerLoanOffer.objects.create(
            listing=listing,
            borrower_club=borrower,
            duration_gameweeks=listing.duration_gameweeks,
            playing_time=listing.playing_time,
            wage_contribution_percent=listing.wage_contribution_percent,
            recall_terms=listing.recall_terms,
            status="pending",
        )
        created += 1


    # Unsolicited approaches for unlisted players at Career Mode clubs.
    # These are enquiries only: the player stays registered at the parent club
    # and is not marked as loan-listed unless the manager accepts a deal.
    managed_careers = list(
        ManagerCareer.objects.select_related("club").filter(club__league=league)
    )
    for career in managed_careers:
        squad = list(career.club.player_club.all().order_by("position", "full_name"))
        overall_rows = {
            row["id"]: float(row.get("overall") or 0)
            for row in career.club.player_club.all().overall()
        }
        for player in squad:
            if player.transfer_status != TransferStatusChoices.NOT_FOR_SALE:
                continue
            position_group, depth_limit = _loan_position_group(player.position)
            parent_depth = career.club.player_club.filter(position__in=position_group).count()
            if parent_depth < 3:
                continue
            listing = CareerLoanListing.objects.filter(
                career=career, player=player, approach_type="unsolicited",
                season_start=season_start, status="approached",
            ).first()
            if listing is None:
                listing = CareerLoanListing.objects.create(
                    career=career, player=player, parent_club=career.club,
                    season_start=season_start, listed_gameweek=gameweek,
                    last_interest_gameweek=0, duration_gameweeks=12,
                    playing_time="prospect" if _age(player, season_start) <= 23 else "regular",
                    wage_contribution_percent=50, recall_terms="window",
                    approach_type="unsolicited", status="approached",
                )
            if listing.last_interest_gameweek >= gameweek:
                continue
            listing.last_interest_gameweek = gameweek
            listing.save(update_fields=("last_interest_gameweek", "updated_at"))
            previous_ids = set(listing.offers.values_list("borrower_club_id", flat=True))
            if len(previous_ids) >= 3:
                continue
            player_overall = overall_rows.get(player.id, 0.0)
            candidates = []
            for club in Club.objects.filter(country=career.club.country).exclude(
                pk=career.club_id
            ).exclude(pk__in=human_club_ids | previous_ids):
                if club.player_club.count() >= 40:
                    continue
                positional = club.player_club.filter(position__in=position_group)
                club_depth = positional.count()
                if club_depth > depth_limit:
                    continue
                ratings = [float(row.get("overall") or 0) for row in positional.overall()]
                average_quality = sum(ratings) / len(ratings) if ratings else 0.0
                if player_overall < max(4.5, average_quality - 2.0):
                    continue
                need_score = (depth_limit - club_depth + 1) * 2
                quality_fit = max(0.0, min(3.0, player_overall - average_quality + 1.5))
                development_fit = 1.5 if _age(player, season_start) <= 23 else 0.0
                candidates.append((need_score + quality_fit + development_fit, club))
            candidates.sort(key=lambda item: (-item[0], float(item[1].influence or 0), item[1].name))
            if candidates:
                CareerLoanOffer.objects.create(
                    listing=listing,
                    borrower_club=candidates[0][1],
                    duration_gameweeks=listing.duration_gameweeks,
                    playing_time=listing.playing_time,
                    wage_contribution_percent=listing.wage_contribution_percent,
                    recall_terms=listing.recall_terms,
                    status="pending",
                )
                created += 1
    return created
