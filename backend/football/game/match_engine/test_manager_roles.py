import unittest
from types import SimpleNamespace

from game.match_engine.manager_decisions import ManagerDecisionEngine
from game.schema.tactical_schema import TacticalSettings


def make_player(player_id, position, **attributes):
    defaults = {
        "id": player_id,
        "full_name": f"Player {player_id}",
        "position": position,
        "match_position": position,
        "passing": 5.0,
        "vision": 5.0,
        "control": 5.0,
        "positioning": 5.0,
        "dribbling": 5.0,
        "shooting": 5.0,
        "finishing": 5.0,
        "heading": 5.0,
        "interceptions": 5.0,
        "tackling": 5.0,
        "speed": 5.0,
        "crossing": 5.0,
        "stamina": 5.0,
        "physicality": 5.0,
        "gk": 5.0,
        "traits": [],
    }
    defaults.update(attributes)
    return SimpleNamespace(**defaults)


def make_squad(manager, **groups):
    return SimpleNamespace(
        manager=manager,
        tactics=TacticalSettings(),
        goalkeeper=groups.get("goalkeeper", []),
        defence=groups.get("defence", []),
        midfield=groups.get("midfield", []),
        attack=groups.get("attack", []),
        subs=groups.get("subs", []),
    )


class ManagerRoleSelectionTests(unittest.TestCase):
    def test_experienced_manager_parks_the_bus_late_with_two_goal_lead(self):
        manager = {
            "club": "Home FC",
            "full_name": "Tactical Manager",
            "tactical_awareness": 8.0,
            "game_management": 9.0,
        }
        squad = make_squad(manager)
        match = SimpleNamespace(tactical_snapshots=[], timeline=[])

        ManagerDecisionEngine._apply_defensive_setup(
            squad, match, manager, score_difference=2, minute=80.0,
            performance=None, strength=1.0,
        )

        self.assertEqual(
            squad.__dict__["_manager_defensive_profile"]["identity"],
            "park_the_bus",
        )
        self.assertEqual(
            squad.__dict__["_manager_defensive_profile"]["label"],
            "Parking the bus",
        )
        self.assertTrue(match.timeline)
        self.assertEqual(match.timeline[-1].manager_event["title"], "Parking the bus")

    def test_manager_assigns_roles_from_player_attributes(self):
        defender = make_player(
            1, "CB", passing=9.0, vision=9.0, control=8.5,
            positioning=8.0, tackling=5.0, interceptions=5.0,
        )
        midfielder = make_player(
            2, "CM", passing=9.0, vision=9.5, control=9.0,
            positioning=8.0, stamina=5.0, tackling=5.0,
        )
        winger = make_player(
            3, "LW", dribbling=9.0, finishing=8.5, speed=9.0,
            shooting=8.0, control=8.5,
        )
        striker = make_player(
            4, "ST", physicality=9.0, heading=9.0, finishing=8.0,
            positioning=8.5, control=8.0,
        )
        squad = make_squad(
            {
                "tactical_awareness": 9.0,
                "player_development": 9.0,
                "game_management": 8.0,
            },
            defence=[defender], midfield=[midfielder],
            attack=[winger, striker],
        )

        ManagerDecisionEngine.prepare(squad)
        roles = squad.tactics.player_instructions

        self.assertEqual(roles["1"].role, "ball_playing_defender")
        self.assertEqual(roles["2"].role, "deep_lying_playmaker")
        self.assertEqual(roles["3"].role, "inside_forward")
        self.assertEqual(roles["4"].role, "target_forward")

    def test_manager_expertise_changes_specialist_role_threshold(self):
        player = make_player(
            10, "CM", passing=6.5, vision=6.5, control=6.5,
            positioning=6.5, stamina=6.5, tackling=6.5,
        )
        strong = make_squad(
            {"tactical_awareness": 10, "player_development": 10, "game_management": 10},
            midfield=[player],
        )
        weaker_player = make_player(
            11, "CM", passing=6.5, vision=6.5, control=6.5,
            positioning=6.5, stamina=6.5, tackling=6.5,
        )
        weaker = make_squad(
            {"tactical_awareness": 2, "player_development": 2, "game_management": 2},
            midfield=[weaker_player],
        )

        ManagerDecisionEngine.prepare(strong)
        ManagerDecisionEngine.prepare(weaker)

        self.assertTrue(strong.tactics.player_instructions)
        self.assertFalse(weaker.tactics.player_instructions)

    def test_role_selection_is_idempotent(self):
        player = make_player(
            20, "LW", dribbling=9.0, finishing=9.0, speed=9.0,
            shooting=8.0, control=9.0,
        )
        squad = make_squad(
            {"tactical_awareness": 9, "player_development": 9, "game_management": 9},
            attack=[player],
        )
        ManagerDecisionEngine.prepare(squad)
        first = dict(squad.tactics.player_instructions)
        ManagerDecisionEngine.prepare(squad)
        self.assertEqual(squad.tactics.player_instructions, first)


    def test_manager_reassigns_roles_when_chasing_the_game(self):
        striker = make_player(
            30, "ST", physicality=8.0, heading=8.0, finishing=8.0,
            positioning=8.0, control=8.0,
        )
        squad = make_squad(
            {"full_name": "Tactical Manager", "club": "Home FC"},
            attack=[striker],
        )
        match = SimpleNamespace(tactical_snapshots=[], timeline=[])

        ManagerDecisionEngine._adapt_roles_to_match_state(
            squad, match, squad.manager, score_difference=-1,
            minute=70.0, awareness=8.0,
        )

        self.assertEqual(
            squad.tactics.player_instructions["30"].role,
            "target_forward",
        )
        self.assertEqual(len(match.timeline), 1)
        self.assertIn("chasing the game", match.timeline[0].commentary)


    def test_substitutes_receive_role_assignments_before_kickoff(self):
        substitute = make_player(
            40, "ST", physicality=9.0, heading=9.0, finishing=8.5,
            positioning=8.0, control=8.0,
        )
        squad = make_squad(
            {"tactical_awareness": 9, "player_development": 9, "game_management": 9},
            subs=[substitute],
        )

        ManagerDecisionEngine.prepare(squad)

        self.assertEqual(
            squad.tactics.player_instructions["40"].role,
            "target_forward",
        )


    def test_manager_selects_complementary_fullback_roles_from_attributes(self):
        overlapping = make_player(
            50, "RB", stamina=9.0, speed=9.0, crossing=9.5,
            positioning=8.0, dribbling=8.5,
        )
        balancing = make_player(
            51, "LB", passing=9.0, vision=8.5, control=9.0,
            positioning=8.5, interceptions=8.0, tackling=7.0,
        )
        squad = make_squad(
            {"tactical_awareness": 9.0, "player_development": 9.0, "game_management": 9.0},
            defence=[overlapping, balancing],
        )

        ManagerDecisionEngine.prepare(squad)
        roles = squad.tactics.player_instructions

        self.assertEqual(roles["50"].role, "attacking_fullback")
        self.assertEqual(roles["50"].defensive_duty, "join_attack")
        self.assertEqual(roles["51"].role, "inverted_fullback")
        self.assertEqual(roles["51"].defensive_duty, "stay_back")

    def test_manager_pushes_fullback_forward_when_chasing(self):
        fullback = make_player(
            60, "RB", stamina=9.0, speed=9.0, crossing=9.0,
            positioning=8.0, dribbling=8.0,
        )
        squad = make_squad(
            {"full_name": "Tactical Manager", "club": "Home FC"},
            defence=[fullback],
        )
        match = SimpleNamespace(tactical_snapshots=[], timeline=[])

        ManagerDecisionEngine._adapt_roles_to_match_state(
            squad, match, squad.manager, score_difference=-1,
            minute=70.0, awareness=8.0,
        )

        self.assertEqual(
            squad.tactics.player_instructions["60"].role,
            "attacking_fullback",
        )
        self.assertEqual(len(match.timeline), 1)
        self.assertIn("attacking fullback", match.timeline[0].commentary)


    def test_manager_can_select_underlapping_fullback(self):
        fullback = make_player(
            70, "RB", stamina=9.0, speed=8.0, crossing=5.0,
            positioning=8.0, dribbling=9.0, passing=9.0,
        )
        squad = make_squad(
            {"tactical_awareness": 9.0, "player_development": 9.0, "game_management": 9.0},
            defence=[fullback],
        )

        ManagerDecisionEngine.prepare(squad)

        self.assertEqual(
            squad.tactics.player_instructions["70"].role,
            "underlapping_fullback",
        )


    def test_capable_manager_can_choose_daring_plan_against_stronger_opponent(self):
        manager = {
            "tactical_awareness": 8.0,
            "influence": 8.0,
            "game_management": 7.0,
        }
        assessment = {
            "strength_gap": -0.8,
            "counter_outlet_strength": 7.0,
        }
        risk = ManagerDecisionEngine._risk_appetite(manager, assessment)
        instruction, title, _ = ManagerDecisionEngine._choose_instruction(
            score_difference=0, minute=45.0, game_management=7.0,
            awareness=8.0, performance=None, risk_appetite=risk,
            pre_match_assessment=assessment,
        )

        self.assertGreaterEqual(risk, 0.70)
        self.assertEqual(instruction, "attacking")
        self.assertEqual(title, "Taking the game to the opposition")

    def test_daring_manager_uses_higher_press_when_not_protecting_a_lead(self):
        manager = {
            "club": "Home FC",
            "full_name": "Adventurous Manager",
            "tactical_awareness": 8.0,
            "game_management": 7.0,
        }
        squad = make_squad(manager)
        match = SimpleNamespace(tactical_snapshots=[], timeline=[])

        ManagerDecisionEngine._apply_defensive_setup(
            squad, match, manager, score_difference=0, minute=50.0,
            performance=None, strength=1.0, risk_appetite=0.8,
        )

        profile = squad.__dict__["_manager_defensive_profile"]
        self.assertEqual(profile["label"], "Daring high press")
        self.assertGreater(profile["line_risk"], 0.0)


if __name__ == "__main__":
    unittest.main()
