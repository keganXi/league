"""Shared in-memory snapshots for transfer and loan market simulations.

The market runs evaluate the same squads repeatedly. Load each squad and its
calculated ratings once, then reuse those values while evaluating candidates.
"""
from django.db.models import Prefetch

from players.models import Player, PlayerForm


ATTRIBUTE_RELATIONS = (
    "gk", "passing", "control", "vision", "positioning", "dribbling",
    "shooting", "finishing", "heading", "interceptions", "tackling",
    "speed", "fitness", "stamina", "crossing", "physicality",
)


def load_market_snapshot(clubs):
    """Return players and overall ratings grouped by club, using bounded queries."""
    club_ids = [club.pk for club in clubs]
    players_by_club = {club_id: [] for club_id in club_ids}
    ratings_by_player = {}

    players = list(
        Player.objects.filter(club_id__in=club_ids)
        .select_related(*ATTRIBUTE_RELATIONS)
        .prefetch_related(\n            Prefetch("form", queryset=PlayerForm.objects.order_by("-gw")),\n            "alt_position",\n        )
        .order_by("club_id", "position", "full_name")
    )
    for player in players:
        players_by_club.setdefault(player.club_id, []).append(player)

    if players:
        ratings_by_player = {
            row["id"]: float(row.get("overall") or 0)
            for row in Player.objects.filter(pk__in=[p.pk for p in players]).overall()
        }

    return players_by_club, ratings_by_player


def recent_form_averages(players, limit=5, default=6.5):
    """Average the most recent forms from already-prefetched Player.form rows."""
    result = {}
    for player in players:
        forms = list(player.form.all()[:limit])
        result[player.pk] = (
            sum(float(item.form) for item in forms) / len(forms) if forms else default
        )
    return result
