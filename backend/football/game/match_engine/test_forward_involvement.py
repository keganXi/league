import unittest
from types import SimpleNamespace
from unittest.mock import patch

from game.match_engine.core_utils import _shot_opportunity_score, player_decision
from game.match_engine.goal_target import GoalTarget
from game.match_engine.spatial import _run_in_behind_target
from game.schema.player_schema import PositionChoices, TraitChoices


class ForwardInvolvementTests(unittest.TestCase):
    def make_entry(self, group, position, anchor, previous):
        return {
            "group": group,
            "position": position,
            "role": "none",
            "movement_instruction": "balanced",
            "player": SimpleNamespace(speed=8.0, positioning=8.0),
            "anchor": anchor,
            "previous": previous,
        }

    def make_opponents(self):
        return {
            "players": [
                {"x": 85.0, "y": 45.0},
                {"x": 80.0, "y": 55.0},
            ]
        }

    def test_wide_forward_can_make_an_onside_run_in_behind(self):
        entry = self.make_entry("attack", "LW", (72.0, 15.0), (70.0, 15.0))
        carrier = {"previous": (65.0, 50.0)}

        target = _run_in_behind_target(
            entry, carrier, self.make_opponents(), direction=1.0
        )

        self.assertIsNotNone(target)
        self.assertGreater(target[0], entry["previous"][0])
        self.assertLess(target[0], 80.0)
        self.assertGreaterEqual(target[1], 28.0)
        self.assertLessEqual(target[1], 72.0)

    def test_attacking_midfielder_can_make_a_run_in_behind(self):
        entry = self.make_entry("midfield", "CAM", (63.0, 50.0), (62.0, 50.0))
        carrier = {"previous": (60.0, 50.0)}

        target = _run_in_behind_target(
            entry, carrier, self.make_opponents(), direction=1.0
        )

        self.assertIsNotNone(target)
        self.assertGreater(target[0], entry["previous"][0])

    def test_wide_attacker_shot_opportunity_uses_pitch_aspect_ratio(self):
        shooter = SimpleNamespace(id=7, club="Home FC")
        timeline = SimpleNamespace(spatial_snapshots=[{
            "teams": [{
                "club": "Home FC",
                "attacks_right": True,
                "players": [{"id": "7", "x": 80.0, "y": 30.0}],
            }]
        }])

        opportunity = _shot_opportunity_score(timeline, shooter)

        self.assertGreater(opportunity, 0.1)
        self.assertLessEqual(opportunity, 1.0)

    def test_attacking_midfielder_can_receive_shot_opportunity_near_box(self):
        shooter = SimpleNamespace(id=8, club="Home FC")
        timeline = SimpleNamespace(spatial_snapshots=[{
            "teams": [{
                "club": "Home FC",
                "attacks_right": True,
                "players": [{"id": "8", "x": 70.0, "y": 50.0}],
            }]
        }])

        opportunity = _shot_opportunity_score(timeline, shooter)

        self.assertGreater(opportunity, 0.1)
        self.assertLessEqual(opportunity, 1.0)

    def capture_decision_weights(self, position, traits):
        with patch(
            "game.match_engine.core_utils.random.choices",
            side_effect=lambda population, weights: [population[0]],
        ) as chooser:
            player_decision(position, traits)
        return chooser.call_args.kwargs["weights"]

    def test_goal_machine_increases_forward_shooting_intent(self):
        normal = self.capture_decision_weights(PositionChoices.LW, [])
        goal_machine = self.capture_decision_weights(
            PositionChoices.LW, [TraitChoices.GOAL_MACHINE]
        )

        self.assertGreater(
            goal_machine[0] / sum(goal_machine),
            normal[0] / sum(normal),
        )

    def test_creative_machine_increases_attacking_creation_intent(self):
        normal = self.capture_decision_weights(PositionChoices.CAM, [])
        creative_machine = self.capture_decision_weights(
            PositionChoices.CAM, [TraitChoices.CREATIVE_MACHINE]
        )

        self.assertGreater(
            creative_machine[2] / sum(creative_machine),
            normal[2] / sum(normal),
        )

    def test_normal_wide_forward_matches_advanced_midfielder_through_ball_probability(self):
        wide_forward = self.capture_decision_weights(PositionChoices.LW, [])
        advanced_midfielder = self.capture_decision_weights(PositionChoices.CAM, [])

        wide_through_probability = wide_forward[2] / sum(wide_forward)
        midfielder_through_probability = advanced_midfielder[2] / sum(advanced_midfielder)

        self.assertAlmostEqual(
            wide_through_probability, midfielder_through_probability, places=4
        )

    def test_shot_frequency_modifier_reduces_baseline_shooting_weight(self):
        weights = self.capture_decision_weights(PositionChoices.ST, [])
        # Speculative striker shots are reduced while clear chances still get a strong boost.
        self.assertAlmostEqual(weights[0], 4.5 * 0.72)

    def test_striker_on_target_weight_is_reduced_and_wide_roles_receive_share(self):
        striker = GoalTarget(rating_a=8.0, rating_b=7.0, position=PositionChoices.ST)
        wide_forward = GoalTarget(rating_a=8.0, rating_b=7.0, position=PositionChoices.LW)
        advanced_midfielder = GoalTarget(rating_a=8.0, rating_b=7.0, position=PositionChoices.CAM)
        baseline = GoalTarget(rating_a=8.0, rating_b=7.0)

        self.assertAlmostEqual(striker.ON_TARGET_WEIGHTS[0], 2.5 * 1.2)
        self.assertAlmostEqual(wide_forward.ON_TARGET_WEIGHTS[0], 2.5 * 1.2 * 1.12)
        self.assertAlmostEqual(advanced_midfielder.ON_TARGET_WEIGHTS[0], 2.5 * 1.2 * 1.08)
        self.assertAlmostEqual(baseline.ON_TARGET_WEIGHTS[0], 2.5 * 1.2)
        self.assertAlmostEqual(striker.OFF_TARGET_WEIGHTS[0], 0.85)


    def test_non_striker_speculative_shot_weight_is_reduced_to_offset_removed_block_lottery(self):
        weights = self.capture_decision_weights(PositionChoices.LW, [])
        self.assertAlmostEqual(weights[0], 7.25 * 0.36)

    def test_shot_resolution_distinguishes_off_target_saved_and_goal(self):
        target = GoalTarget(10.0, 0.0, shot_probability=1.0)
        with patch("game.match_engine.goal_target.random.choices", return_value=[None]):
            self.assertEqual(target.resolve(), "off_target")
        with patch("game.match_engine.goal_target.random.choices", return_value=["TL"]), patch(
            "game.match_engine.goal_target.random.random", return_value=0.99
        ):
            self.assertEqual(target.resolve(), "saved")
        with patch("game.match_engine.goal_target.random.choices", return_value=["TL"]), patch(
            "game.match_engine.goal_target.random.random", return_value=0.01
        ):
            self.assertEqual(target.resolve(), "goal")

    def test_shot_resolution_can_be_blocked_by_a_defender(self):
        target = GoalTarget(8.0, 7.0, shot_probability=1.0, block_probability=0.15)
        with patch("game.match_engine.goal_target.random.random", return_value=0.01):
            self.assertEqual(target.resolve(), "blocked")

if __name__ == "__main__":
    unittest.main()
