import unittest
from types import SimpleNamespace
from unittest.mock import patch

from players.models import PositionChoices
from game.match_engine.core import advance_match_engine
from game.match_engine.player_utils import PlayerAttributes


class LiveMatchCheckpointTests(unittest.TestCase):
    def build_match(self):
        home_player = SimpleNamespace(id=1)
        away_player = SimpleNamespace(id=2)
        home = SimpleNamespace(
            goalkeeper=[], defence=[], midfield=[], attack=[home_player], subs=[],
            runtime_context={},
        )
        away = SimpleNamespace(
            goalkeeper=[], defence=[], midfield=[], attack=[away_player], subs=[],
            runtime_context={},
        )
        match = SimpleNamespace(
            stats=SimpleNamespace(
                home=SimpleNamespace(squad=home),
                away=SimpleNamespace(squad=away),
            ),
            engine_state=None,
            simulation_minute=0.0,
            simulation_limit=None,
            simulation_status="ready",
            engine_context={},
        )
        return match, home, away, home_player, away_player

    def test_player_fatigue_clock_is_serializable_between_chunks(self):
        player = SimpleNamespace(
            stamina=10.0,
            fitness=5.0,
            manager_pressing_bonus=0.0,
            fatigue_last_minute=8.0,
        )

        PlayerAttributes(player).match_stamina(minute=9.0, activity=0.0)

        self.assertEqual(player.fatigue_last_minute, 9.0)
        stamina_after_one_minute = player.stamina

        PlayerAttributes(player).match_stamina(minute=10.0, activity=0.0)

        self.assertEqual(player.fatigue_last_minute, 10.0)
        self.assertLess(player.stamina, stamina_after_one_minute)
        self.assertGreater(player.stamina, 9.9)

    def test_new_session_returns_paused_at_engine_checkpoint(self):
        match, home, away, _, _ = self.build_match()

        def stop_at_checkpoint(team_a, team_b, **kwargs):
            timeline = kwargs["timeline"]
            self.assertIs(team_a, home)
            self.assertIs(team_b, away)
            self.assertEqual(kwargs["minute"], 0.0)
            timeline.engine_state = {
                "minute": 1.2,
                "team_a_is_home": True,
                "ball_to": "ST",
            }
            timeline.simulation_minute = 1.2
            return timeline

        with patch("game.match_engine.core.match_engine", side_effect=stop_at_checkpoint):
            result = advance_match_engine(match, 1.0)

        self.assertEqual(result.simulation_status, "paused")
        self.assertEqual(result.simulation_minute, 1.2)
        self.assertIsNone(result.simulation_limit)
        self.assertEqual(result.engine_state["ball_to"], "ST")

    def test_resume_restores_possession_side_ball_and_through_ball_player(self):
        match, home, away, _, away_player = self.build_match()
        match.engine_state = {
            "minute": 12.4,
            "team_a_is_home": False,
            "ball_to": "ST",
            "through_ball": True,
            "through_ball_by_id": "2",
            "target_player_id": "2",
            "pass_from_player_id": "1",
            "pass_type": "through",
        }
        match.simulation_minute = 12.4
        away.runtime_context = {
            "_manager_last_review_minute": 35.0,
            "tactical_instruction": "creative",
        }
        match.engine_context = {
            "_pending_assist_player_id": "1",
            "_spatial_ball_carrier_id": "2",
        }

        def finish_match(team_a, team_b, **kwargs):
            self.assertIs(team_a, away)
            self.assertIs(team_b, home)
            self.assertEqual(kwargs["minute"], 12.4)
            self.assertEqual(kwargs["ball_to"], PositionChoices.ST)
            self.assertTrue(kwargs["through_ball"])
            self.assertIs(kwargs["through_ball_by"], away_player)
            self.assertEqual(kwargs["target_player_id"], "2")
            self.assertEqual(kwargs["pass_from_player_id"], "1")
            self.assertEqual(kwargs["pass_type"], "through")
            self.assertEqual(team_a.__dict__["_manager_last_review_minute"], 35.0)
            self.assertEqual(team_a.__dict__["tactical_instruction"], "creative")
            self.assertEqual(kwargs["timeline"].__dict__["_pending_assist_player_id"], "1")
            self.assertEqual(kwargs["timeline"].__dict__["_spatial_ball_carrier_id"], "2")
            return kwargs["timeline"]

        with patch("game.match_engine.core.match_engine", side_effect=finish_match):
            result = advance_match_engine(match, 13.4)

        self.assertEqual(result.simulation_status, "completed")
        self.assertIsNone(result.engine_state)
        self.assertEqual(result.simulation_minute, 92.0)


if __name__ == "__main__":
    unittest.main()
