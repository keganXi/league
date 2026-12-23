"""Shared checks for players whose registration is temporary because of a loan."""


def active_loan_player_ids(player_ids=None):
    """Return player IDs currently registered at a borrowing club."""
    from managers.models import CareerLoanAgreement, AIClubLoanListing

    career_loans = CareerLoanAgreement.objects.filter(status="active")
    ai_loans = AIClubLoanListing.objects.filter(status="active")
    if player_ids is not None:
        player_ids = set(player_ids)
        if not player_ids:
            return set()
        career_loans = career_loans.filter(player_id__in=player_ids)
        ai_loans = ai_loans.filter(player_id__in=player_ids)
    return set(career_loans.values_list("player_id", flat=True)) | set(
        ai_loans.values_list("player_id", flat=True)
    )


def player_is_on_loan(player_id):
    """Whether a player is currently away from their owning club on loan."""
    return player_id in active_loan_player_ids((player_id,))
