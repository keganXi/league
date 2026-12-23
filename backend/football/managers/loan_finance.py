"""Financial rules for one-off Career Mode loan fees.

Wages are intentionally excluded. The fee is paid once at registration.
"""
from players.scouting import _age, _market_valuation


DURATION_MULTIPLIERS = {
    4: 0.50,
    8: 0.75,
    12: 1.00,
    38: 1.25,
}
PLAYING_TIME_MULTIPLIERS = {
    "prospect": 0.80,
    "squad": 1.00,
    "regular": 1.15,
    "important": 1.30,
}
BASE_LOAN_RATE = 0.05


def calculate_loan_fee(player, duration_gameweeks, playing_time, overall=None, form=5.0):
    """Calculate a one-off loan fee from live market value, term and role."""
    duration_multiplier = DURATION_MULTIPLIERS.get(int(duration_gameweeks), 1.0)
    role_multiplier = PLAYING_TIME_MULTIPLIERS.get(playing_time, 1.0)
    if overall is None:
        row = next(
            (item for item in player.__class__.objects.filter(pk=player.pk).overall()),
            None,
        )
        overall = float(row.get("overall") or 0) if row else 0.0
    age = _age(player, __import__("players.scouting", fromlist=["season_year"]).season_year()["start"])
    market_value = _market_valuation(float(overall or 0), age, float(form or 5.0))["market_value"]
    return max(0, int(round(market_value * BASE_LOAN_RATE * duration_multiplier * role_multiplier)))
