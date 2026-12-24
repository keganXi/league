from collections import defaultdict
from datetime import datetime
from types import SimpleNamespace
from unittest.mock import patch

from django.test import SimpleTestCase

from clubs.models import LeagueChoices
from managers.club_attraction import build_club_stature_profiles


class ClubStatureProfileTests(SimpleTestCase):
    def _club(self, club_id, league):
        objective = SimpleNamespace(
            start=2026,
            expectancy=1,
            real_date=datetime(2026, 7, 1),
        )
        return SimpleNamespace(
            pk=club_id,
            league=league,
            influence=5.0,
            transfer_budget=500_000_000,
            objective=SimpleNamespace(all=lambda: [objective]),
        )

    @patch("managers.club_attraction.prefetch_related_objects")
    @patch(
        "managers.club_attraction._recent_performance_scores",
        side_effect=lambda clubs, season: defaultdict(lambda: [30, 10]),
    )
    def test_championship_club_cannot_reach_elite_stature(
        self, _performance, _prefetch
    ):
        championship = self._club(1, LeagueChoices.CHAMPIONSHIP)
        player = SimpleNamespace(pk=101)
        profiles = build_club_stature_profiles(
            [championship], 2026, {1: [player]}, {101: 10.0}
        )
        self.assertEqual(profiles[1]["score"], 69.0)
        self.assertEqual(profiles[1]["category"], "major")

    @patch("managers.club_attraction.prefetch_related_objects")
    @patch(
        "managers.club_attraction._recent_performance_scores",
        side_effect=lambda clubs, season: defaultdict(lambda: [30, 10]),
    )
    def test_top_flight_club_can_reach_global_powerhouse_stature(
        self, _performance, _prefetch
    ):
        la_liga = self._club(2, LeagueChoices.LA_LIGA)
        player = SimpleNamespace(pk=202)
        profiles = build_club_stature_profiles(
            [la_liga], 2026, {2: [player]}, {202: 10.0}
        )
        self.assertGreaterEqual(profiles[2]["score"], 85.0)
        self.assertEqual(profiles[2]["category"], "global_powerhouse")
