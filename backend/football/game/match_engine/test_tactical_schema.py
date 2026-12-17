import unittest
from types import SimpleNamespace

from pydantic import ValidationError

from game.match_engine.manager_decisions import ManagerDecisionEngine
from game.schema.tactical_schema import (
    TacticalSettings,
    PlayerTacticalInstructions,
)


class TacticalSettingsTests(unittest.TestCase):
    def test_defaults_create_a_balanced_tactical_setup(self):
        tactics = TacticalSettings()

        self.assertEqual(tactics.identity, "balanced")
        self.assertEqual(tactics.in_possession.passing_directness, "mixed")
        self.assertEqual(tactics.out_of_possession.block, "mid")
        self.assertEqual(tactics.transitions.after_possession_lost, "regroup")
        self.assertEqual(tactics.player_instructions, {})

    def test_nested_defaults_are_not_shared_between_teams(self):
        home = TacticalSettings()
        away = TacticalSettings()

        home.out_of_possession.pressing_intensity = "high"
        home.player_instructions["123"] = PlayerTacticalInstructions(
            pressing="press_more"
        )

        self.assertEqual(away.out_of_possession.pressing_intensity, "standard")
        self.assertEqual(away.player_instructions, {})

    def test_team_tactics_can_combine_different_instructions(self):
        tactics = TacticalSettings(
            identity="possession",
            in_possession={
                "passing_directness": "short",
                "tempo": "fast",
                "attacking_width": "wide",
            },
            out_of_possession={
                "pressing_intensity": "high",
                "defensive_line": "high",
                "block": "high",
            },
            transitions={"after_possession_lost": "counter_press"},
        )

        self.assertEqual(tactics.identity, "possession")
        self.assertEqual(tactics.in_possession.passing_directness, "short")
        self.assertEqual(tactics.out_of_possession.pressing_intensity, "high")
        self.assertEqual(tactics.transitions.after_possession_lost, "counter_press")

    def test_explosive_counter_is_a_valid_identity_and_transition(self):
        tactics = TacticalSettings(
            identity="explosive_counter",
            transitions={"after_possession_won": "explosive_counter"},
        )

        self.assertEqual(tactics.identity, "explosive_counter")
        self.assertEqual(
            tactics.transitions.after_possession_won, "explosive_counter"
        )

    def test_counter_attack_identity_is_supported(self):
        tactics = TacticalSettings(identity="counter_attack")
        self.assertEqual(tactics.identity, "counter_attack")

    def test_invalid_tactical_values_are_rejected(self):
        with self.assertRaises(ValidationError):
            TacticalSettings(identity="gegenpressing")

        with self.assertRaises(ValidationError):
            TacticalSettings(
                out_of_possession={"pressing_intensity": "extreme"}
            )

    def test_defensive_shape_instructions_are_validated_and_defaulted(self):
        defaults = TacticalSettings().out_of_possession
        self.assertEqual(defaults.marking, "zonal")
        self.assertEqual(defaults.defensive_compactness, "standard")
        self.assertFalse(defaults.offside_trap)

        tactics = TacticalSettings(
            out_of_possession={
                "marking": "man_to_man",
                "defensive_compactness": "narrow",
                "offside_trap": True,
            }
        )
        self.assertEqual(tactics.out_of_possession.marking, "man_to_man")
        self.assertEqual(tactics.out_of_possession.defensive_compactness, "narrow")
        self.assertTrue(tactics.out_of_possession.offside_trap)

        with self.assertRaises(ValidationError):
            TacticalSettings(
                out_of_possession={"defensive_compactness": "very_narrow"}
            )

    def test_specialist_player_roles_are_validated(self):
        tactics = TacticalSettings(
            player_instructions={
                "101": {"role": "ball_playing_defender"},
                "102": {"role": "deep_lying_playmaker"},
                "103": {"role": "inside_forward"},
            }
        )
        self.assertEqual(
            tactics.player_instructions["101"].role, "ball_playing_defender"
        )
        self.assertEqual(
            tactics.player_instructions["102"].role, "deep_lying_playmaker"
        )
        self.assertEqual(
            tactics.player_instructions["103"].role, "inside_forward"
        )
        with self.assertRaises(ValidationError):
            TacticalSettings(
                player_instructions={"104": {"role": "false_nine"}}
            )

    def test_manager_maps_specialist_roles_to_phase_positions(self):
        fullback = SimpleNamespace(match_position="LB")
        inverted = PlayerTacticalInstructions(role="inverted_fullback")
        ManagerDecisionEngine._set_phase_positions(inverted, fullback)
        self.assertEqual(inverted.in_possession_position, "LCDM")
        self.assertIsNone(inverted.out_of_possession_position)

        attacking = PlayerTacticalInstructions(role="attacking_fullback")
        ManagerDecisionEngine._set_phase_positions(attacking, fullback)
        self.assertEqual(attacking.in_possession_position, "LM")

        winger = SimpleNamespace(match_position="RW")
        inside_forward = PlayerTacticalInstructions(role="inside_forward")
        ManagerDecisionEngine._set_phase_positions(inside_forward, winger)
        self.assertEqual(inside_forward.in_possession_position, "RAM")

    def test_player_instructions_accept_phase_specific_positions(self):
        tactics = TacticalSettings(
            player_instructions={
                "fullback-1": {
                    "role": "inverted_fullback",
                    "in_possession_position": "LCDM",
                    "out_of_possession_position": "LB",
                }
            }
        )
        instruction = tactics.player_instructions["fullback-1"]
        self.assertEqual(instruction.in_possession_position, "LCDM")
        self.assertEqual(instruction.out_of_possession_position, "LB")

        with self.assertRaises(ValidationError):
            TacticalSettings(
                player_instructions={"fullback-1": {"in_possession_position": "false_nine"}}
            )

    def test_player_instructions_are_keyed_by_player_identifier(self):
        tactics = TacticalSettings(
            player_instructions={
                "player-42": {
                    "pressing": "press_more",
                    "attacking_movement": "cut_inside",
                    "defensive_duty": "stay_back",
                }
            }
        )

        instruction = tactics.player_instructions["player-42"]
        self.assertEqual(instruction.pressing, "press_more")
        self.assertEqual(instruction.attacking_movement, "cut_inside")
        self.assertEqual(instruction.defensive_duty, "stay_back")


if __name__ == "__main__":
    unittest.main()
