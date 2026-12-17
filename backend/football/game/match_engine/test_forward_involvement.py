import unittest
from types import SimpleNamespace

from game.match_engine.core_utils import _shot_opportunity_score
from game.match_engine.spatial import _run_in_behind_target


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


if __name__ == "__main__":
    unittest.main()
