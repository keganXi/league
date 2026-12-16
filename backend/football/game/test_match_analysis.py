import unittest
from types import SimpleNamespace

from game.match_analysis import build_match_analysis, _manager_impact, _percentage_split


def make_player(player_id, position, **overrides):
    values = {
        "id": player_id,
        "full_name": f"Player {player_id}",
        "position": position,
        "match_position": position,
        "gk": 5.0,
        "passing": 5.0,
        "vision": 5.0,
        "positioning": 5.0,
        "stamina": 6.0,
        "dribbling": 5.0,
        "shooting": 5.0,
        "finishing": 5.0,
        "interceptions": 5.0,
        "tackling": 5.0,
        "speed": 5.0,
        "physicality": 5.0,
        "crossing": 5.0,
        "form_stat": 6.5,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def make_stats(name, manager, player_rating=5.0):
    squad = SimpleNamespace(
        manager=manager,
        goalkeeper=[make_player(f"{name}-gk", "GK", gk=player_rating)],
        defence=[make_player(f"{name}-cb-{i}", "CB", tackling=player_rating, interceptions=player_rating) for i in range(4)],
        midfield=[make_player(f"{name}-cm-{i}", "CM", passing=player_rating, vision=player_rating) for i in range(3)],
        attack=[make_player(f"{name}-st-{i}", "ST", shooting=player_rating, finishing=player_rating) for i in range(3)],
    )
    return SimpleNamespace(name=name, squad=squad)


class MatchAnalysisTests(unittest.TestCase):
    def test_manager_output_impact_uses_average_manager_as_neutral_baseline(self):
        neutral = _manager_impact({
            "tactical_awareness": 5,
            "game_management": 5,
            "man_management": 5,
            "influence": 5,
        })
        self.assertEqual(neutral["output_change_pct"], 0.0)

    def test_stronger_manager_increases_estimated_output(self):
        weak = _manager_impact({
            "tactical_awareness": 2,
            "game_management": 2,
            "man_management": 2,
            "influence": 2,
        })
        strong = _manager_impact({
            "tactical_awareness": 9,
            "game_management": 9,
            "man_management": 9,
            "influence": 9,
        })
        self.assertLess(weak["output_change_pct"], 0)
        self.assertGreater(strong["output_change_pct"], 0)
        self.assertLessEqual(strong["output_change_pct"], 10)

    def test_win_probabilities_are_whole_percentages_that_sum_to_100(self):
        probabilities = _percentage_split(7.5, 5.0)
        self.assertEqual(sum(probabilities.values()), 100)
        self.assertGreater(probabilities["home_win"], probabilities["away_win"])

    def test_pre_match_probability_accounts_for_squad_and_manager_strength(self):
        strong_manager = {
            "full_name": "Strong Manager",
            "tactical_awareness": 9,
            "game_management": 9,
            "man_management": 9,
            "influence": 9,
        }
        average_manager = {
            "full_name": "Average Manager",
            "tactical_awareness": 5,
            "game_management": 5,
            "man_management": 5,
            "influence": 5,
        }
        home = make_stats("Home FC", strong_manager, player_rating=5.0)
        away = make_stats("Away FC", average_manager, player_rating=5.0)

        analysis = build_match_analysis(home, away)

        self.assertGreater(analysis["manager_impact"]["home"]["output_change_pct"], 0)
        self.assertGreater(
            analysis["win_probability"]["home_win"],
            analysis["win_probability"]["away_win"],
        )
        self.assertEqual(sum(analysis["win_probability"].values()), 100)


if __name__ == "__main__":
    unittest.main()
