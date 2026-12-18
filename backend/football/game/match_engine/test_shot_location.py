import unittest
from types import SimpleNamespace
from unittest.mock import patch

from game.match_engine.core_utils import _shot_location_probability, _shot_opportunity_score, player_decision
from game.schema.player_schema import PositionChoices, TraitChoices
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

    def test_close_position_has_a_strong_shooting_opportunity_score(self):
        close_match, shooter = self.match_at(90.0)
        distant_match, _ = self.match_at(65.0)
        self.assertGreater(_shot_opportunity_score(close_match, shooter), 0.8)
        self.assertEqual(_shot_opportunity_score(distant_match, shooter), 0.0)

    def test_wide_angle_reduces_shooting_opportunity(self):
        central_match, shooter = self.match_at(84.0, 50.0)
        wide_match, _ = self.match_at(84.0, 90.0)
        self.assertGreater(
            _shot_opportunity_score(central_match, shooter),
            _shot_opportunity_score(wide_match, shooter),
        )

    def test_close_opportunity_increases_forward_shooting_weight(self):
        captured_weights = []

        def capture_choice(options, weights):
            captured_weights.append(list(weights))
            return ["SHOOT"]

        with patch("game.match_engine.core_utils.random.choices", side_effect=capture_choice):
            player_decision(PositionChoices.ST, [], shot_opportunity=0.0)
            player_decision(PositionChoices.ST, [], shot_opportunity=1.0)

        self.assertGreater(captured_weights[1][0], captured_weights[0][0])

    def test_edge_of_box_wide_forward_shooting_bias_scales_with_finishing(self):
        captured_weights = []

        def capture_choice(options, weights):
            captured_weights.append(list(weights))
            return ["SHOOT"]

        with patch("game.match_engine.core_utils.random.choices", side_effect=capture_choice):
            player_decision(PositionChoices.LW, [], shot_opportunity=0.5, shooting_attribute=2.0)
            player_decision(PositionChoices.LW, [], shot_opportunity=0.5, shooting_attribute=9.0)

        self.assertGreater(captured_weights[1][0], captured_weights[0][0])

    def test_goal_machine_gets_extra_edge_of_box_shooting_bias(self):
        captured_weights = []

        def capture_choice(options, weights):
            captured_weights.append(list(weights))
            return ["SHOOT"]

        with patch("game.match_engine.core_utils.random.choices", side_effect=capture_choice):
            player_decision(PositionChoices.CAM, [], shot_opportunity=0.5, shooting_attribute=7.0)
            player_decision(PositionChoices.CAM, [TraitChoices.GOAL_MACHINE], shot_opportunity=0.5, shooting_attribute=7.0)

        self.assertGreater(captured_weights[1][0], captured_weights[0][0])

    def test_zero_shot_probability_never_scores(self):
        target = GoalTarget(10.0, 0.0, shot_probability=0.0)
        with patch("game.match_engine.goal_target.random.random", return_value=0.5):
            self.assertFalse(target.target())
        self.assertFalse(target.on_target)

    def test_saved_attempt_is_counted_as_on_target(self):
        target = GoalTarget(5.0, 8.0, shot_probability=0.0)
        with patch("game.match_engine.goal_target.random.choices", return_value="TL"):
            self.assertEqual(target.resolve(), "saved")
        self.assertTrue(target.on_target)

    def test_off_target_attempt_is_not_on_target(self):
        target = GoalTarget(10.0, 0.0)
        with patch("game.match_engine.goal_target.random.choices", return_value=None):
            self.assertEqual(target.resolve(), "off_target")
        self.assertFalse(target.on_target)

    def test_blocked_attempt_is_not_on_target(self):
        target = GoalTarget(10.0, 0.0, block_probability=1.0)
        with patch("game.match_engine.goal_target.random.random", return_value=0.0):
            self.assertEqual(target.resolve(), "blocked")
        self.assertFalse(target.on_target)


if __name__ == "__main__":
    unittest.main()
