"""Shared 65/35 permanent-transfer payment handling."""
from django.db import transaction
from django.utils import timezone

from players.models import Transfer, TransferStatus
from clubs.models import Club


UPFRONT_PERCENTAGE = 65


def upfront_transfer_payment(fee):
    """Return the 65% payable when a permanent transfer completes."""
    return (max(0, int(fee or 0)) * UPFRONT_PERCENTAGE) // 100


def create_permanent_transfer(player, buyer, seller, fee, season_start, season_end):
    """Record the full fee while collecting only 65% immediately."""
    total_fee = max(0, int(fee or 0))
    upfront = upfront_transfer_payment(total_fee)
    transfer = Transfer.objects.create(
        player=player,
        club_in=buyer,
        club_out=seller,
        cost=total_fee,
        upfront_paid=upfront,
        outstanding_amount=total_fee - upfront,
        instalment_due_season=int(season_start) + 1,
        status=TransferStatus.PERMANENT,
        start=season_start,
        end=season_end,
    )
    from managers.financial_fair_play import record_transfer_commitment
    record_transfer_commitment(buyer, seller, total_fee, season_start, upfront)
    return transfer


def process_due_transfer_instalments(season_start):
    """Collect each outstanding 35% payment once at the next summer window."""
    due_ids = list(
        Transfer.objects.filter(
            status=TransferStatus.PERMANENT,
            outstanding_amount__gt=0,
            instalment_due_season__lte=int(season_start),
        ).order_by("id").values_list("id", flat=True)
    )
    paid_count = 0
    for transfer_id in due_ids:
        with transaction.atomic():
            transfer = Transfer.objects.select_for_update().filter(
                pk=transfer_id,
                status=TransferStatus.PERMANENT,
                outstanding_amount__gt=0,
                instalment_due_season__lte=int(season_start),
            ).first()
            if transfer is None:
                continue
            club_ids = sorted((transfer.club_in_id, transfer.club_out_id))
            clubs = {
                club.pk: club
                for club in Club.objects.select_for_update().filter(pk__in=club_ids).order_by("pk")
            }
            buyer = clubs.get(transfer.club_in_id)
            seller = clubs.get(transfer.club_out_id)
            if buyer is None or seller is None:
                continue
            amount = int(transfer.outstanding_amount)
            buyer.transfer_budget -= amount
            seller.transfer_budget += amount
            buyer.save(update_fields=("transfer_budget",))
            seller.save(update_fields=("transfer_budget",))
            transfer.outstanding_amount = 0
            transfer.instalment_paid_at = timezone.now()
            transfer.save(update_fields=("outstanding_amount", "instalment_paid_at"))
            paid_count += 1
    return paid_count
