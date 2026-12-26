"""Date-driven AI market scans, staggered to keep each day inexpensive."""

from managers.models import ManagerCareer
from clubs.models import Club


def process_ai_market_day(current_date):
    """Evaluate one league per simulated day; rotate through every league."""
    if current_date.month not in (7, 8, 1):
        return {
            "league": None,
            "transfer_listings": 0,
            "transfer_talks_started": 0,
            "loan_listings": 0,
            "loan_talks_started": 0,
        }

    leagues = list(
        Club.objects.order_by("league").values_list("league", flat=True).distinct()
    )
    if not leagues:
        return {
            "league": None,
            "transfer_listings": 0,
            "transfer_talks_started": 0,
            "loan_listings": 0,
            "loan_talks_started": 0,
        }

    # One league-sized squad snapshot per day. Every supported league is
    # visited in rotation rather than loading the entire world every click.
    league = leagues[current_date.toordinal() % len(leagues)]
    managed_ids = ManagerCareer.objects.values_list("club_id", flat=True)
    clubs = list(
        Club.objects.filter(league=league)
        .exclude(pk__in=managed_ids)
        .order_by("name")
    )
    if not clubs:
        return {
            "league": league,
            "transfer_listings": 0,
            "transfer_talks_started": 0,
            "loan_listings": 0,
            "loan_talks_started": 0,
        }

    season_start = current_date.year if current_date.month >= 7 else current_date.year - 1
    gameweek = 20 if current_date.month == 1 else 1
    window_bounds = (20, 22) if current_date.month == 1 else (1, 4)

    from managers.ai_transfer_market import (
        _buy_for_ai_clubs,
        _expire_previous_season_listings,
        _list_surplus_players as list_transfer_surplus,
    )
    from managers.ai_loan_market import (
        _list_surplus_players as list_loan_surplus,
        _register_loans,
    )

    _expire_previous_season_listings(season_start, league)
    transfer_listings = list_transfer_surplus(
        clubs, season_start, gameweek, window_bounds
    )
    transfer_talks = _buy_for_ai_clubs(
        clubs, season_start, gameweek, window_bounds
    )
    loan_listings = list_loan_surplus(clubs, season_start, gameweek)
    loan_talks = _register_loans(clubs, season_start, gameweek)

    return {
        "league": league,
        "transfer_listings": transfer_listings,
        "transfer_talks_started": transfer_talks,
        "loan_listings": loan_listings,
        "loan_talks_started": loan_talks,
    }
