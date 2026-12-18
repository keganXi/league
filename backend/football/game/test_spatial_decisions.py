import unittest
from types import SimpleNamespace

from game.match_engine.spatial import (
    _run_in_behind_target,
    _wide_forward_run_instinct,
    spatial_carry_opportunity,
)


def make_player(player_id, club="Home FC", position="CM", speed=7.0, dribbling=7.0):
    return SimpleNamespace(
        id=player_id,
        club=club,
        full_name=f"Player {player_id}",
        match_position=position,
        speed=speed,
        dribbling=dribbling,
    )


class SpatialDecisionTests(unittest.TestCase):
    def test_forward_run_stays_onside_and_moves_into_space(self):
        runner = make_player("runner", position="ST", speed=8.0)
        entry = {
            "player": runner,
            "group": "attack",
            "position": "ST",
            "role": "target_forward",
            "anchor": (82.0, 50.0),
            "previous": (75.0, 50.0),
        }
        carrier = {"previous": (55.0, 50.0)}
        opponents = {
            "players": [
                {"x": 95.0, "y": 50.0},  # goalkeeper
                {"x": 78.0, "y": 40.0},
                {"x": 70.0, "y": 60.0},
            ]
        }

        target = _run_in_behind_target(entry, carrier, opponents, 1.0)

        self.assertIsNotNone(target)
        self.assertGreater(target[0], entry["previous"][0])
        self.assertLessEqual(target[0], 76.5)

    def test_forward_run_is_suppressed_when_attacker_is_already_beyond_line(self):
        entry = {
            "player": make_player("runner", position="ST"),
            "group": "attack",
            "position": "ST",
            "role": "target_forward",
            "anchor": (82.0, 50.0),
            "previous": (75.0, 50.0),
        }
        carrier = {"previous": (55.0, 50.0)}
        opponents = {
            "players": [
                {"x": 95.0, "y": 50.0},
                {"x": 65.0, "y": 40.0},
                {"x": 60.0, "y": 60.0},
            ]
        }

        self.assertIsNone(_run_in_behind_target(entry, carrier, opponents, 1.0))

    def test_open_forward_lane_increases_carry_opportunity(self):
        carrier = make_player("carrier")
        open_snapshot = {
            "teams": [
                {
                    "club": "Home FC",
                    "attacks_right": True,
                    "players": [{"id": "carrier", "name": "Player carrier", "x": 45.0, "y": 50.0}],
                },
                {
                    "club": "Away FC",
                    "players": [
                        {"id": "away-1", "x": 70.0, "y": 80.0},
                        {"id": "away-2", "x": 75.0, "y": 20.0},
                    ],
                },
            ]
        }
        crowded_snapshot = {
            "teams": [
                {
                    "club": "Home FC",
                    "attacks_right": True,
                    "players": [{"id": "carrier", "name": "Player carrier", "x": 45.0, "y": 50.0}],
                },
                {
                    "club": "Away FC",
                    "players": [
                        {"id": "away-1", "x": 50.0, "y": 50.0},
                        {"id": "away-2", "x": 54.0, "y": 52.0},
                    ],
                },
            ]
        }

        open_score = spatial_carry_opportunity(
            SimpleNamespace(spatial_snapshots=[open_snapshot]), carrier
        )
        crowded_score = spatial_carry_opportunity(
            SimpleNamespace(spatial_snapshots=[crowded_snapshot]), carrier
        )

        self.assertGreater(open_score, crowded_score)

    def test_goalkeeper_is_not_encouraged_to_carry(self):
        goalkeeper = make_player("keeper", position="GK")
        snapshot = {
            "teams": [
                {
                    "club": "Home FC",
                    "attacks_right": True,
                    "players": [{"id": "keeper", "name": "Player keeper", "x": 5.0, "y": 50.0}],
                },
                {"club": "Away FC", "players": [{"id": "away-1", "x": 20.0, "y": 50.0}]},
            ]
        }

        self.assertEqual(
            spatial_carry_opportunity(
                SimpleNamespace(spatial_snapshots=[snapshot]), goalkeeper
            ),
            0.0,
        )


    def test_wide_forward_run_instinct_uses_both_attribute_thresholds(self):
        self.assertTrue(_wide_forward_run_instinct(
            make_player("fast-technical", position="LW", speed=8.3, dribbling=8.5), "LW"
        ))
        self.assertTrue(_wide_forward_run_instinct(
            make_player("combined", position="RW", speed=9.0, dribbling=7.7), "RW"
        ))
        self.assertFalse(_wide_forward_run_instinct(
            make_player("average", position="LW", speed=8.2, dribbling=8.4), "LW"
        ))
        self.assertFalse(_wide_forward_run_instinct(
            make_player("central", position="CAM", speed=9.5, dribbling=9.5), "CAM"
        ))

    def test_qualified_wide_forward_is_more_likely_to_carry_into_open_space(self):
        snapshot = {
            "teams": [
                {
                    "club": "Home FC",
                    "attacks_right": True,
                    "players": [{"id": "carrier", "name": "Player carrier", "x": 45.0, "y": 50.0}],
                },
                {
                    "club": "Away FC",
                    "players": [
                        {"id": "away-1", "x": 70.0, "y": 80.0},
                        {"id": "away-2", "x": 75.0, "y": 20.0},
                    ],
                },
            ]
        }
        ordinary_winger = make_player("carrier", position="LW", speed=8.0, dribbling=8.0)
        explosive_winger = make_player("carrier", position="LW", speed=9.0, dribbling=7.7)
        ordinary_score = spatial_carry_opportunity(
            SimpleNamespace(spatial_snapshots=[snapshot]), ordinary_winger
        )
        instinct_score = spatial_carry_opportunity(
            SimpleNamespace(spatial_snapshots=[snapshot]), explosive_winger
        )
        self.assertGreater(instinct_score, ordinary_score)



if __name__ == "__main__":
    unittest.main()
