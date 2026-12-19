import unittest
from types import SimpleNamespace
from unittest.mock import patch

from game.match_engine.core_utils import (
    _apply_in_possession_decision_weights,
    _apply_carry_decision_weights,
    _apply_in_possession_pass_weights,
    _apply_transition_decision_weights,
    pass_to,
)
from game.schema.player_schema import PositionChoices


class PossessionTacticalBehaviourTests(unittest.TestCase):
    def test_fullback_prefers_passing_when_passing_is_stronger_than_dribbling(self):
        weights = _apply_carry_decision_weights(
            [2, 76, 2, 15, 5],
            opportunity=0.8,
            position=PositionChoices.RB,
            dribbling_attribute=6.8,
            passing_attribute=8.6,
            carrier_attribute=7.2,
        )
        self.assertLess(weights[3] / weights[1], 15 / 76)

    def test_fullback_with_strong_dribbling_and_carrier_profile_is_encouraged_to_progress(self):
        weights = _apply_carry_decision_weights(
            [2, 64, 6, 19, 8],
            opportunity=0.8,
            position=PositionChoices.RWB,
            dribbling_attribute=8.8,
            passing_attribute=7.0,
            carrier_attribute=8.5,
        )
        self.assertGreater(weights[3] / weights[1], 19 / 64)

    def test_fullback_without_carrier_attributes_gets_no_open_lane_carry_boost(self):
        baseline = _apply_carry_decision_weights(
            [2, 76, 2, 15, 5],
            opportunity=0.0,
            position=PositionChoices.LB,
            dribbling_attribute=6.0,
            passing_attribute=7.5,
            carrier_attribute=5.5,
        )
        open_lane = _apply_carry_decision_weights(
            [2, 76, 2, 15, 5],
            opportunity=1.0,
            position=PositionChoices.LB,
            dribbling_attribute=6.0,
            passing_attribute=7.5,
            carrier_attribute=5.5,
        )
        self.assertAlmostEqual(open_lane[3], baseline[3])
        self.assertGreater(open_lane[1], baseline[1])


    def test_short_passing_prefers_central_support_targets(self):
        tactics = SimpleNamespace(
            passing_directness="short",
            attacking_width="balanced",
            build_up="mixed",
        )
        weights = _apply_in_possession_pass_weights(
            [1.0] * 10, PositionChoices.CM, tactics
        )
        self.assertGreater(weights[3], weights[0])
        self.assertGreater(weights[5], weights[0])

    def test_direct_passing_prefers_forward_targets(self):
        tactics = SimpleNamespace(
            passing_directness="direct",
            attacking_width="balanced",
            build_up="mixed",
        )
        weights = _apply_in_possession_pass_weights(
            [1.0] * 10, PositionChoices.CB, tactics
        )
        self.assertGreater(weights[0], weights[3])
        self.assertGreater(weights[1], weights[3])

    def test_wide_attacking_width_prefers_wide_targets(self):
        tactics = SimpleNamespace(
            passing_directness="mixed",
            attacking_width="wide",
            build_up="mixed",
        )
        weights = _apply_in_possession_pass_weights(
            [1.0] * 10, PositionChoices.CM, tactics
        )
        self.assertGreater(weights[1], weights[3])
        self.assertGreater(weights[2], weights[3])

    def test_play_out_build_up_prefers_defensive_and_midfield_outlets(self):
        tactics = SimpleNamespace(
            passing_directness="mixed",
            attacking_width="balanced",
            build_up="play_out",
        )
        weights = _apply_in_possession_pass_weights(
            [1.0] * 10, PositionChoices.GK, tactics
        )
        self.assertGreater(weights[5], weights[0])
        self.assertGreater(weights[8], weights[0])

    def test_long_kick_build_up_prefers_striker_and_wingers(self):
        tactics = SimpleNamespace(
            passing_directness="mixed",
            attacking_width="balanced",
            build_up="long_kick",
        )
        weights = _apply_in_possession_pass_weights(
            [1.0] * 10, PositionChoices.GK, tactics
        )
        self.assertGreater(weights[0], weights[3])
        self.assertGreater(weights[1], weights[3])

    def test_shoot_on_sight_increases_shooting_intent(self):
        tactics = SimpleNamespace(
            passing_directness="mixed", tempo="standard",
            chance_creation="shoot_on_sight",
        )
        weights = _apply_in_possession_decision_weights(
            [1.0] * 5, PositionChoices.CAM, tactics
        )
        self.assertGreater(weights[0], weights[1])

    def test_work_ball_into_box_reduces_non_striker_shooting(self):
        tactics = SimpleNamespace(
            passing_directness="mixed", tempo="standard",
            chance_creation="work_ball_into_box",
        )
        weights = _apply_in_possession_decision_weights(
            [1.0] * 5, PositionChoices.CM, tactics
        )
        self.assertLess(weights[0], weights[1])

    def test_specialist_roles_change_decision_preferences(self):
        neutral = _apply_in_possession_decision_weights(
            [1.0] * 5, PositionChoices.CB, None
        )
        ball_playing = _apply_in_possession_decision_weights(
            [1.0] * 5, PositionChoices.CB, None,
            player_role="ball_playing_defender",
        )
        no_nonsense = _apply_in_possession_decision_weights(
            [1.0] * 5, PositionChoices.CB, None,
            player_role="no_nonsense_centre_back",
        )
        deep_playmaker = _apply_in_possession_decision_weights(
            [1.0] * 5, PositionChoices.CM, None,
            player_role="deep_lying_playmaker",
        )
        inside_forward = _apply_in_possession_decision_weights(
            [1.0] * 5, PositionChoices.LW, None,
            player_role="inside_forward",
        )
        target_forward = _apply_in_possession_decision_weights(
            [1.0] * 5, PositionChoices.ST, None,
            player_role="target_forward",
        )

        self.assertGreater(ball_playing[2], neutral[2])
        self.assertLess(no_nonsense[2], neutral[2])
        self.assertGreater(deep_playmaker[2], deep_playmaker[3])
        self.assertGreater(inside_forward[0], neutral[0])
        self.assertGreater(inside_forward[3], neutral[3])
        self.assertGreater(target_forward[1], neutral[1])
        self.assertLess(target_forward[2], neutral[2])

    def test_specialist_roles_change_pass_target_preferences(self):
        ordinary = _apply_in_possession_pass_weights(
            [1.0] * 10, PositionChoices.CM, None
        )
        target_forward = _apply_in_possession_pass_weights(
            [1.0] * 10, PositionChoices.CM, None,
            player_role="target_forward",
        )
        ball_playing_defender = _apply_in_possession_pass_weights(
            [1.0] * 10, PositionChoices.CB, None,
            player_role="ball_playing_defender",
        )

        self.assertGreater(target_forward[0], ordinary[0])
        self.assertGreater(ball_playing_defender[3], ordinary[3])

    def test_counter_transition_increases_direct_attacking_decisions(self):
        counter = SimpleNamespace(after_possession_won="counter")
        hold = SimpleNamespace(after_possession_won="hold_shape")
        counter_weights = _apply_transition_decision_weights(
            [1.0] * 5, PositionChoices.CM, counter, True
        )
        hold_weights = _apply_transition_decision_weights(
            [1.0] * 5, PositionChoices.CM, hold, True
        )
        self.assertGreater(counter_weights[2], hold_weights[2])
        self.assertGreater(counter_weights[3], hold_weights[3])
        self.assertLess(counter_weights[1], hold_weights[1])

    def test_transition_weights_are_not_applied_during_settled_possession(self):
        counter = SimpleNamespace(after_possession_won="counter")
        original = [1.0] * 5
        self.assertEqual(
            _apply_transition_decision_weights(
                original, PositionChoices.CM, counter, False
            ),
            original,
        )

    def test_goalkeeper_distribution_changes_pass_target_weights(self):
        short = SimpleNamespace(goalkeeper_distribution="short")
        long = SimpleNamespace(goalkeeper_distribution="long")
        with patch("game.match_engine.core_utils.random.choices", side_effect=lambda options, weights: [options[0]]) as chooser:
            pass_to(PositionChoices.GK, transitions=short)
            short_weights = chooser.call_args.kwargs["weights"]
            pass_to(PositionChoices.GK, transitions=long)
            long_weights = chooser.call_args.kwargs["weights"]

        self.assertGreater(short_weights[3], long_weights[3])
        self.assertGreater(long_weights[0], short_weights[0])
        self.assertGreater(long_weights[1], short_weights[1])

    def test_fast_tempo_increases_direct_actions(self):
        fast = SimpleNamespace(
            passing_directness="mixed", tempo="fast", chance_creation="mixed"
        )
        slow = SimpleNamespace(
            passing_directness="mixed", tempo="slow", chance_creation="mixed"
        )
        fast_weights = _apply_in_possession_decision_weights(
            [1.0] * 5, PositionChoices.CM, fast
        )
        slow_weights = _apply_in_possession_decision_weights(
            [1.0] * 5, PositionChoices.CM, slow
        )
        self.assertGreater(fast_weights[2], slow_weights[2])
        self.assertGreater(fast_weights[3], slow_weights[3])


if __name__ == "__main__":
    unittest.main()
