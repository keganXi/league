"""Lightweight club financial rules for the simulated transfer market.

There is currently no player wage/salary data, so this module regulates
transfer commitments and net spend only. Instalments are booked in the season
in which each payment falls due.
"""
from django.db import transaction

from clubs.models import Club, SeasonFixture
from managers.models import ClubFinancialSeason

GROSS_SPEND_MULTIPLIER = 1.50
NET_SPEND_MULTIPLIER = 1.00
EXCEPTION_BUFFER = 0.15


def financial_record(club, season_start, baseline_budget=None):
    starting_budget = club.transfer_budget if baseline_budget is None else baseline_budget
    return ClubFinancialSeason.objects.get_or_create(
        club=club, season_start=int(season_start),
        defaults={
            "league": club.league,
            "baseline_budget": max(1, int(starting_budget or 0)),
        },
    )[0]


def initialise_financial_season(season_start):
    """Snapshot club budgets before transfer activity begins."""
    for club in Club.objects.all().only("id", "transfer_budget").iterator():
        financial_record(club, season_start)


def transfer_commitment_allowed(buyer, season_start, upfront_amount):
    """Check a proposed payment against the buyer's remaining seasonal limits.

    Only the cash due in this season is counted here. The deferred 35% is
    recorded against the following season by record_transfer_commitment().
    Completed player sales are already included as transfer income and reduce
    net spend; an uncompleted offer never counts as income.
    """
    record = financial_record(buyer, season_start)
    baseline = max(1, int(record.baseline_budget))
    upfront = max(0, int(upfront_amount or 0))
    gross_limit = int(baseline * GROSS_SPEND_MULTIPLIER * (1 + EXCEPTION_BUFFER))
    net_limit = int(baseline * NET_SPEND_MULTIPLIER * (1 + EXCEPTION_BUFFER))
    current_gross = int(record.transfer_spend or 0)
    current_income = int(record.transfer_income or 0)
    projected_gross = current_gross + upfront
    projected_net = projected_gross - current_income
    if projected_gross > gross_limit:
        return False, "This deal would exceed the club's annual transfer-spending ceiling."
    if projected_net > net_limit:
        return False, "This deal would exceed the club's net-spending allowance."
    return True, ""


@transaction.atomic
def record_transfer_commitment(buyer, seller, fee, season_start, upfront_amount=None):
    """Record current-season cash and the deferred instalment next season."""
    total = max(0, int(fee or 0))
    upfront = max(0, int(upfront_amount if upfront_amount is not None else total))
    upfront = min(total, upfront)
    deferred = total - upfront
    # The helper is called after club budgets have been updated. Reconstruct
    # pre-deal balances if a club's record has not yet been created this season.
    buyer_now = financial_record(
        buyer, season_start, int(buyer.transfer_budget or 0) + upfront
    )
    seller_now = financial_record(
        seller, season_start, int(seller.transfer_budget or 0) - upfront
    )
    buyer_now.transfer_spend += upfront
    seller_now.transfer_income += upfront
    buyer_now.save(update_fields=("transfer_spend",))
    seller_now.save(update_fields=("transfer_income",))
    if deferred:
        buyer_next = financial_record(
            buyer, int(season_start) + 1, int(buyer.transfer_budget or 0) + upfront
        )
        seller_next = financial_record(
            seller, int(season_start) + 1, int(seller.transfer_budget or 0) - upfront
        )
        buyer_next.transfer_spend += deferred
        seller_next.transfer_income += deferred
        buyer_next.save(update_fields=("transfer_spend",))
        seller_next.save(update_fields=("transfer_income",))


def assess_season_financial_sanctions(season_start):
    """Assess each club once; deductions are stored for the following season."""
    assessed = 0
    records = ClubFinancialSeason.objects.filter(
        season_start=int(season_start), assessed=False
    ).select_related("club")
    for record in records.iterator():
        league_fixtures = SeasonFixture.objects.filter(
            start=int(season_start), league=record.league or record.club.league
        )
        if not league_fixtures.exists() or league_fixtures.filter(played=False).exists():
            continue
        baseline = max(1, int(record.baseline_budget))
        gross_allowance = baseline * GROSS_SPEND_MULTIPLIER
        net_allowance = baseline * NET_SPEND_MULTIPLIER
        net_spend = int(record.transfer_spend) - int(record.transfer_income)
        gross_excess = max(0.0, (record.transfer_spend - gross_allowance) / gross_allowance)
        net_excess = max(0.0, (net_spend - net_allowance) / net_allowance)
        excess = max(gross_excess, net_excess)
        deduction = 0 if excess <= 0 else 3 if excess <= 0.05 else 6 if excess <= 0.10 else 9
        record.points_deduction = deduction
        record.assessed = True
        record.save(update_fields=("points_deduction", "assessed"))
        assessed += 1
    return assessed
