"""Resolve manager-facing transfer and loan negotiations on simulated calendar days."""

from django.db import transaction
from django.db.models import Q, F
from django.utils import timezone

from clubs.models import Club, FootballWorldCalendar
from managers.models import (
    CareerTransferOffer, CareerLoanOffer, ManagerCareer, CareerInboxMessage,
    AIClubLoanListing,
)
from players.models import Player, TransferStatusChoices
from managers.transfer_installments import upfront_transfer_payment


def _manager_budget(club):
    career = ManagerCareer.objects.filter(club_id=club.pk).first()
    if career is None:
        return max(0, int(club.transfer_budget or 0))
    return max(0, int((club.transfer_budget or 0) * career.budget_access_percentage / 100))


def _transfer_ceiling(offer):
    overall = next(
        (float(row.get("overall") or 0) for row in
         Player.objects.filter(
             pk=offer.player_id
         ).overall()),
        0.0,
    )
    premium = 1.25 if overall >= 8.0 else 1.15 if overall >= 7.0 else 1.05
    return max(1, int((offer.market_value or offer.asking_price or 1) * premium))


def _notify(career, key, subject, body):
    CareerInboxMessage.objects.get_or_create(
        career=career,
        event_key=key,
        defaults={
            "category": "transfer",
            "sender": "Transfer Desk",
            "subject": subject,
            "body": body,
        },
    )


def process_manager_market_negotiations(current_date=None):
    """Process only manager-facing offers whose next response date has arrived."""
    if current_date is None:
        world = FootballWorldCalendar.objects.filter(pk=1).first()
        if world is None:
            return {"transfers": 0, "loans": 0}
        current_date = world.current_date

    transfer_count = 0
    due_transfers = CareerTransferOffer.objects.filter(
        next_action_date__lte=current_date,
        status__in=("pending", "manager_countered"),
    ).filter(
        Q(buyer_club__manager_careers__isnull=False)
        | Q(seller_club__manager_careers__isnull=False, status="manager_countered")
    ).distinct().select_related("player", "seller_club", "buyer_club").order_by(
        "next_action_date", "id"
    )
    for candidate in due_transfers:
        with transaction.atomic():
            offer = CareerTransferOffer.objects.select_for_update().select_related(
                "player", "seller_club", "buyer_club"
            ).get(pk=candidate.pk)
            if offer.status not in {"pending", "manager_countered"} or not offer.next_action_date or offer.next_action_date > current_date:
                continue

            buyer_is_managed = ManagerCareer.objects.filter(club_id=offer.buyer_club_id).exists()
            seller_is_managed = ManagerCareer.objects.filter(club_id=offer.seller_club_id).exists()
            ceiling = _transfer_ceiling(offer)

            if seller_is_managed and not buyer_is_managed and offer.status != "manager_countered":
                # An AI bid remains waiting for the manager until the manager counters.
                continue
            if buyer_is_managed and not seller_is_managed:
                # The manager is buying: the AI seller responds to the opening/revised bid.
                bid = int(offer.counter_amount or offer.offer_amount) if offer.status == "manager_countered" else int(offer.offer_amount)
                if bid >= int(offer.asking_price or ceiling):
                    offer.offer_amount = bid
                    offer.status = "agreed"
                    offer.counter_amount = None
                elif offer.negotiation_rounds >= 3:
                    offer.status = "rejected"
                    offer.resolved_at = timezone.now()
                else:
                    offer.counter_amount = max(int(offer.asking_price or ceiling), ceiling)
                    offer.status = "buyer_countered"
                    offer.negotiation_rounds += 1
            elif seller_is_managed and not buyer_is_managed:
                # The manager is selling: the AI buyer responds to the manager's counter.
                counter = int(offer.counter_amount or 0)
                buyer_budget = max(0, int(offer.buyer_club.transfer_budget or 0))
                if counter > 0 and counter <= ceiling and upfront_transfer_payment(counter) <= buyer_budget:
                    offer.offer_amount = counter
                    offer.buyer_counter_amount = None
                    offer.status = "agreed"
                elif offer.negotiation_rounds >= 3:
                    offer.status = "rejected"
                    offer.resolved_at = timezone.now()
                else:
                    affordable_ceiling = int(buyer_budget / 0.65) if buyer_budget else 0
                    ai_bid = min(ceiling, affordable_ceiling, max(int(offer.offer_amount) + 1, int(counter * 0.95)))
                    if ai_bid > offer.offer_amount and upfront_transfer_payment(ai_bid) <= buyer_budget:
                        offer.buyer_counter_amount = ai_bid
                        offer.status = "buyer_countered"
                        offer.negotiation_rounds += 1
                    else:
                        offer.status = "rejected"
                        offer.resolved_at = timezone.now()
            else:
                offer.status = "rejected"
                offer.resolved_at = timezone.now()

            offer.save(update_fields=(
                "offer_amount", "counter_amount", "buyer_counter_amount",
                "negotiation_rounds", "status", "next_action_date", "resolved_at",
            ))
            manager_career = ManagerCareer.objects.filter(
                club_id=offer.buyer_club_id if buyer_is_managed else offer.seller_club_id
            ).first()
            if manager_career:
                if offer.status == "agreed":
                    response_text = f"The transfer fee for {offer.player.full_name} has been agreed at £{offer.offer_amount:,}. You can now confirm the deal."
                elif offer.status == "buyer_countered":
                    counter_value = offer.counter_amount if buyer_is_managed else offer.buyer_counter_amount
                    response_text = f"The club has countered for {offer.player.full_name} at £{int(counter_value or 0):,}. Review the offer in Recruitment."
                else:
                    response_text = f"Negotiations for {offer.player.full_name} have ended without an agreement."
                _notify(
                    manager_career,
                    f"manager-transfer-response-{offer.pk}-{offer.status}-{offer.negotiation_rounds}",
                    f"{offer.player.full_name}: transfer negotiation update",
                    response_text,
                )
            transfer_count += 1

    loan_count = 0
    due_loans = CareerLoanOffer.objects.filter(
        next_action_date__lte=current_date,
        status__in=("pending", "manager_countered"),
    ).filter(
        Q(listing__career__club_id=F("borrower_club_id"), status="pending")
        | Q(status="manager_countered")
    ).select_related(
        "listing__player", "listing__career", "listing__parent_club", "borrower_club"
    ).order_by("next_action_date", "id")
    for candidate in due_loans:
        with transaction.atomic():
            offer = CareerLoanOffer.objects.select_for_update().select_related(
                "listing__player", "listing__career", "listing__parent_club", "borrower_club"
            ).get(pk=candidate.pk)
            listing = offer.listing
            if offer.status not in {"pending", "manager_countered"} or not offer.next_action_date or offer.next_action_date > current_date:
                continue
            manager_is_borrower = listing.career.club_id == offer.borrower_club_id
            if manager_is_borrower and offer.status != "pending":
                continue
            if not manager_is_borrower and offer.status != "manager_countered":
                continue
            budget = _manager_budget(offer.borrower_club) if manager_is_borrower else max(
                0, int(offer.borrower_club.transfer_budget or 0)
            )
            if manager_is_borrower:
                # AI parent club considers the manager's loan proposal.
                acceptable = (
                    offer.loan_fee <= budget
                    and offer.duration_gameweeks in {8, 12, 38}
                    and offer.wage_contribution_percent <= 70
                    and offer.recall_terms != "immediate"
                )
                if acceptable:
                    offer.status = "agreed"
                elif offer.negotiation_rounds >= 2:
                    offer.status = "rejected"
                    offer.resolved_at = timezone.now()
                else:
                    offer.duration_gameweeks = 12
                    offer.playing_time = "regular" if offer.playing_time == "important" else offer.playing_time
                    offer.wage_contribution_percent = min(70, offer.wage_contribution_percent)
                    offer.recall_terms = "window" if offer.recall_terms == "immediate" else offer.recall_terms
                    offer.loan_fee = min(budget, max(offer.loan_fee, int(offer.loan_fee * 0.9)))
                    offer.status = "buyer_countered"
                    offer.negotiation_rounds += 1
            else:
                # AI borrower responds to the manager's revised loan terms.
                acceptable = (
                    offer.loan_fee <= budget
                    and offer.duration_gameweeks in {8, 12, 38}
                    and offer.wage_contribution_percent <= 60
                    and offer.playing_time in {"prospect", "squad", "regular"}
                )
                if acceptable:
                    offer.status = "agreed"
                elif offer.negotiation_rounds >= 3 or budget <= 0:
                    offer.status = "rejected"
                    offer.resolved_at = timezone.now()
                else:
                    offer.loan_fee = min(budget, max(0, int(offer.loan_fee * 0.9)))
                    offer.wage_contribution_percent = min(60, offer.wage_contribution_percent)
                    offer.playing_time = "regular" if offer.playing_time == "important" else offer.playing_time
                    offer.status = "buyer_countered"
                    offer.negotiation_rounds += 1

            offer.save(update_fields=(
                "duration_gameweeks", "playing_time", "wage_contribution_percent",
                "recall_terms", "loan_fee", "negotiation_rounds", "status",
                "next_action_date", "resolved_at",
            ))
            manager_career = listing.career
            if manager_is_borrower and offer.status == "rejected":
                listing.status = "withdrawn"
                listing.save(update_fields=("status", "updated_at"))
                reserved = AIClubLoanListing.objects.filter(
                    player_id=listing.player_id,
                    parent_club_id=listing.parent_club_id,
                    season_start=listing.season_start,
                    status="negotiating",
                )
                if reserved.exists():
                    reserved.update(status="listed", updated_at=timezone.now())
                else:
                    Player.objects.filter(
                        pk=listing.player_id,
                        club_id=listing.parent_club_id,
                        transfer_status=TransferStatusChoices.LOAN_LISTED,
                    ).update(transfer_status=TransferStatusChoices.NOT_FOR_SALE)
            if manager_career:
                response_text = (
                    f"{listing.parent_club.name} has agreed to your loan proposal for {listing.player.full_name}."
                    if manager_is_borrower and offer.status == "agreed"
                    else f"{offer.borrower_club.name} has agreed to your loan terms for {listing.player.full_name}."
                    if not manager_is_borrower and offer.status == "agreed"
                    else f"{offer.borrower_club.name if not manager_is_borrower else listing.parent_club.name} has countered the loan terms for {listing.player.full_name}."
                    if offer.status == "buyer_countered"
                    else f"Loan negotiations for {listing.player.full_name} have ended without agreement."
                )
                _notify(
                    manager_career,
                    f"manager-loan-response-{offer.pk}-{offer.status}-{offer.negotiation_rounds}",
                    f"{listing.player.full_name}: loan negotiation update",
                    response_text,
                )
            loan_count += 1

    return {"transfers": transfer_count, "loans": loan_count}
