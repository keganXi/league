from django.db import transaction

from clubs.models import SeasonFixture
from managers.models import CareerLoanAgreement, ManagerTacticsDraft
from players.models import Player, TransferStatusChoices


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
