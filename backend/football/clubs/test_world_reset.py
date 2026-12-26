from unittest.mock import patch

from django.test import TestCase

from clubs.world_reset import reset_and_regenerate_world
from clubs.models import PreSeasonCup
from managers.models import AIClubLoanMarketRun, AIClubMarketRun, CareerTransferMarketRun


class WorldResetTests(TestCase):
    @patch("clubs.world_reset.call_command")
    def test_reset_clears_all_market_run_history(self, call_command):
        AIClubMarketRun.objects.create(
            league="Premier League", season_start=2026, gameweek=1
        )
        AIClubLoanMarketRun.objects.create(
            league="Premier League", season_start=2026, gameweek=1
        )
        CareerTransferMarketRun.objects.create(
            league="Premier League", season_start=2026, gameweek=1
        )
        PreSeasonCup.objects.create(
            name="Test Pre-season Cup", season_start=2026, season_end=2027
        )

        reset_and_regenerate_world()

        self.assertFalse(PreSeasonCup.objects.exists())
        self.assertFalse(AIClubMarketRun.objects.exists())
        self.assertFalse(AIClubLoanMarketRun.objects.exists())
        self.assertFalse(CareerTransferMarketRun.objects.exists())
        self.assertEqual(call_command.call_count, 5)
