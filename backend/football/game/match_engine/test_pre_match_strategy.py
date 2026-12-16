import unittest
from types import SimpleNamespace

from game.match_engine.pre_match_strategy import configure_pre_match_tactics
from game.schema.tactical_schema import TacticalSettings
from game.squad.squad import _development_selection_score


def player(position, **values):
    defaults = {
        "position": position,
        "alt_position": [],
        "age": 26,
        "player_age": 2000,
        "shooting": 5.0,
        "finishing": 5.0,
        "positioning": 5.0,
        "dribbling": 5.0,
        "vision": 5.0,
        "crossing": 5.0,
        "speed": 5.0,
        "physicality": 5.0,
        "passing": 5.0,
        "interceptions": 5.0,
        "tackling": 5.0,
        "gk": 5.0,
        "form_stat": 6.5,
        "stamina": 7.0,
    }
    defaults.update(values)
    return SimpleNamespace(**defaults)


def squad(manager, defence, midfield, attack, goalkeeper=None):
    return SimpleNamespace(
        manager=manager,
        tactics=TacticalSettings(),
        defence=defence,
        midfield=midfield,
        attack=attack,
        goalkeeper=goalkeeper or [],
    )


class OpponentAwarePreMatchTests(unittest.TestCase):
    def test_stronger_opponent_prompts_low_block_counter_when_outlet_exists(self):
        own = squad(
            {"tactical_awareness": 8.0},
            [player("CB", tackling=4.0, interceptions=4.0, positioning=4.0, physicality=4.0)],
            [player("CM", passing=8.0, vision=8.0, interceptions=6.0, tackling=6.0)],
            [player("ST", speed=9.0, dribbling=8.0, finishing=8.0)],
        )
        opponent = squad(
            {},
            [player("CB", tackling=9.0, interceptions=9.0, positioning=9.0, physicality=9.0)],
            [player("CM", passing=9.0, vision=9.0, interceptions=9.0, tackling=9.0)],
            [player("ST", speed=9.0, dribbling=9.0, finishing=9.0)],
        )

        assessment = configure_pre_match_tactics(own, opponent)

        self.assertEqual(assessment["plan"], "low_block_counter")
        self.assertEqual(own.tactics.transitions.after_possession_won, "counter")
        self.assertEqual(own.tactics.out_of_possession.block, "low")
        self.assertEqual(own.tactics.out_of_possession.defensive_line, "deep")

    def test_stronger_opponent_does_not_force_counter_without_a_counter_outlet(self):
        own = squad(
            {"tactical_awareness": 8.0},
            [player("CB", tackling=4.0, interceptions=4.0, positioning=4.0, physicality=4.0)],
            [player("CM", passing=4.0, vision=4.0, interceptions=4.0, tackling=4.0)],
            [player("ST", speed=3.0, dribbling=3.0, finishing=4.0)],
        )
        opponent = squad(
            {},
            [player("CB", tackling=9.0, interceptions=9.0, positioning=9.0, physicality=9.0)],
            [player("CM", passing=9.0, vision=9.0, interceptions=9.0, tackling=9.0)],
            [player("ST", speed=9.0, dribbling=9.0, finishing=9.0)],
        )

        assessment = configure_pre_match_tactics(own, opponent)

        self.assertEqual(assessment["plan"], "compact_low_block")
        self.assertEqual(own.tactics.transitions.after_possession_won, "hold_shape")

    def test_stronger_team_takes_initiative_against_weaker_opponent(self):
        own = squad(
            {"tactical_awareness": 8.0},
            [player("CB", tackling=9.0, interceptions=9.0, positioning=9.0, physicality=9.0)],
            [player("CM", passing=9.0, vision=9.0, interceptions=9.0, tackling=9.0)],
            [player("ST", speed=9.0, dribbling=9.0, finishing=9.0)],
        )
        opponent = squad(
            {},
            [player("CB", tackling=4.0, interceptions=4.0, positioning=4.0, physicality=4.0)],
            [player("CM", passing=4.0, vision=4.0, interceptions=4.0, tackling=4.0)],
            [player("ST", speed=4.0, dribbling=4.0, finishing=4.0)],
        )

        assessment = configure_pre_match_tactics(own, opponent)

        self.assertEqual(assessment["plan"], "front_foot_press")
        self.assertEqual(own.tactics.transitions.after_possession_lost, "counter_press")
        self.assertEqual(own.tactics.out_of_possession.block, "high")


class YouthSelectionTests(unittest.TestCase):
    def test_current_age_drives_development_bonus_not_birth_year(self):
        manager = {"player_development": 10.0}
        prospect = player("ST", age=17, player_age=2009)
        senior = player("ST", age=25, player_age=2001)

        prospect_score = _development_selection_score(
            prospect, manager, 0.8, 5.0, 5.0
        )
        senior_score = _development_selection_score(
            senior, manager, 0.8, 5.0, 5.0
        )

        self.assertGreater(prospect_score, senior_score)


if __name__ == "__main__":
    unittest.main()
