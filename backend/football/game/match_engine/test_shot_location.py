import unittest
from types import SimpleNamespace
from unittest.mock import patch

from game.match_engine.core_utils import _shot_location_probability
from game.match_engine.goal_target import GoalTarget


class ShotLocationTests(unittest.TestCase):
    def match_at(self, x, y=50.0, attacks_right=True):
        shooter = {"id": "10", "x": x, "y": y}
        return SimpleNamespace(
            spatial_snapshots=[{
                "teams": [{
                    "club": "Home FC",
                    "attacks_right": attacks_right,
                    "players": [shooter],
                }]
            }]
        ), SimpleNamespace(id=10)

    def test_shots_from_own_half_cannot_become_goals(self):
        match, shooter = self.match_at(40.0)
        self.assertEqual(_shot_location_probability(match, shooter), 0.0)

    def test_close_central_shot_has_better_probability_than_long_range(self):
        close_match, shooter = self.match_at(84.0)
        long_match, _ = self.match_at(68.0)
        self.assertGreater(
            _shot_location_probability(close_match, shooter),
            _shot_location_probability(long_match, shooter),
        )

    def test_acute_angle_reduces_shot_probability(self):
        central_match, shooter = self.match_at(82.0, 50.0)
        wide_match, _ = self.match_at(82.0, 90.0)
        self.assertGreater(
            _shot_location_probability(central_match, shooter),
            _shot_location_probability(wide_match, shooter),
        )

    def test_attacking_direction_is_respected(self):
        match, shooter = self.match_at(60.0, attacks_right=False)
        self.assertEqual(_shot_location_probability(match, shooter), 0.0)

    def test_zero_shot_probability_never_scores(self):
        target = GoalTarget(10.0, 0.0, shot_probability=0.0)
        with patch("game.match_engine.goal_target.random.random", return_value=0.5):
            self.assertFalse(target.target())


if __name__ == "__main__":
    unittest.main()
