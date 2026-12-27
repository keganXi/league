import unittest

from game.match_engine.spatial_ball import start_ball_flight
from game.match_engine.spatial_simulation import SpatialSimulation


class SpatialBallFlightTests(unittest.TestCase):
    def test_flight_advances_gradually_instead_of_teleporting(self):
        state = {
            "teams": [],
            "ball": {"x": 10.0, "y": 40.0},
            "ball_state": {"mode": "controlled", "carrier_id": "p1"},
            "possession_club": "Home",
        }
        start_ball_flight(state, (30.0, 40.0), speed=20.0, passer_id="p1")
        simulation = SpatialSimulation(tick_seconds=0.1)
        updated, _ = simulation.tick(state, decide=lambda snapshot: {})
        self.assertEqual(updated["ball_state"]["mode"], "in_flight")
        self.assertAlmostEqual(updated["ball"]["x"], 12.0)
        self.assertAlmostEqual(updated["ball"]["y"], 40.0)

    def test_aerial_flight_tracks_height_and_lands_at_target(self):
        state = {
            "teams": [],
            "ball": {"x": 20.0, "y": 30.0},
            "ball_state": {"mode": "controlled", "carrier_id": "p1"},
        }
        start_ball_flight(
            state, (40.0, 30.0), speed=20.0,
            flight_type="aerial", peak_height=6.0,
        )
        simulation = SpatialSimulation(tick_seconds=0.5)
        mid, _ = simulation.tick(state, decide=lambda snapshot: {})
        self.assertGreater(mid["ball"]["z"], 0.0)
        landed, _ = simulation.tick(mid, decide=lambda snapshot: {})
        self.assertEqual(landed["ball_state"]["mode"], "loose")
        self.assertAlmostEqual(landed["ball"]["x"], 40.0)
        self.assertEqual(landed["ball"]["z"], 0.0)

    def test_arriving_pass_can_be_collected_at_its_destination(self):
        state = {
            "teams": [
                {"club": "Home", "players": [
                    {"id": "passer", "x": 10.0, "y": 40.0, "control": 5.0}
                ]},
                {"club": "Away", "players": []},
            ],
            "ball": {"x": 10.0, "y": 40.0},
            "ball_state": {"mode": "controlled", "carrier_id": "passer"},
            "possession_club": "Home",
        }
        simulation = SpatialSimulation(tick_seconds=0.1)
        updated, _ = simulation.tick(
            state,
            decide=lambda snapshot: {
                "ball": {
                    "target": (12.0, 40.0), "speed": 20.0,
                    "receiver_id": "receiver", "action": "pass",
                },
                "state_updates": {
                    "teams": [
                        {"club": "Home", "players": [
                            {"id": "passer", "x": 10.0, "y": 40.0, "control": 5.0},
                            {"id": "receiver", "x": 12.0, "y": 40.0,
                             "control": 8.0, "first_touch": 8.0},
                        ]},
                        {"club": "Away", "players": []},
                    ]
                },
            },
        )
        self.assertEqual(updated["ball_state"]["carrier_id"], "receiver")
        self.assertEqual(updated["ball_state"]["mode"], "controlled")

    def test_shot_on_target_can_be_saved_by_positioned_goalkeeper(self):
        state = {
            "teams": [
                {"club": "Home", "players": [
                    {"id": "shooter", "x": 98.0, "y": 50.0}
                ]},
                {"club": "Away", "players": [
                    {"id": "keeper", "position": "GK", "group": "goalkeeper",
                     "x": 99.0, "y": 50.0, "reflexes": 10.0,
                     "handling": 10.0, "positioning": 10.0}
                ]},
            ],
            "ball": {"x": 98.0, "y": 50.0},
            "ball_state": {"mode": "controlled", "carrier_id": "shooter"},
            "possession_club": "Home",
        }
        start_ball_flight(
            state, (100.0, 50.0), speed=20.0, action="shot",
            passer_id="shooter",
        )
        updated, events = SpatialSimulation(tick_seconds=0.1).tick(
            state, decide=lambda snapshot: {}
        )
        self.assertTrue(any(event["type"] == "shot_saved" for event in events))
        self.assertEqual(updated["ball_state"]["mode"], "controlled")
        self.assertEqual(updated["ball_state"]["carrier_id"], "keeper")

    def test_goalkeeper_at_normal_goal_line_depth_can_save_shot(self):
        state = {
            "teams": [
                {"club": "Home", "attacks_right": True, "players": [
                    {"id": "shooter", "x": 98.0, "y": 50.0}
                ]},
                {"club": "Away", "attacks_right": False, "players": [
                    {"id": "keeper", "position": "GK", "group": "goalkeeper",
                     "x": 95.0, "y": 50.0, "reflexes": 8.0,
                     "handling": 8.0, "positioning": 8.0}
                ]},
            ],
            "ball": {"x": 98.0, "y": 50.0},
            "ball_state": {"mode": "controlled", "carrier_id": "shooter"},
            "possession_club": "Home",
        }
        start_ball_flight(
            state, (100.0, 43.0), speed=20.0, action="shot",
            passer_id="shooter",
        )
        _, events = SpatialSimulation(tick_seconds=0.5).tick(
            state, decide=lambda snapshot: {}
        )
        self.assertTrue(any(event["type"] == "shot_saved" for event in events))

    def test_weak_handling_keeper_parry_awards_corner(self):
        state = {
            "teams": [
                {"club": "Home", "attacks_right": True, "players": [
                    {"id": "shooter", "x": 98.0, "y": 50.0}
                ]},
                {"club": "Away", "attacks_right": False, "players": [
                    {"id": "keeper", "position": "GK", "group": "goalkeeper",
                     "x": 95.0, "y": 50.0, "reflexes": 10.0,
                     "handling": 4.0, "positioning": 10.0}
                ]},
            ],
            "ball": {"x": 98.0, "y": 50.0},
            "ball_state": {"mode": "controlled", "carrier_id": "shooter"},
            "possession_club": "Home",
        }
        start_ball_flight(
            state, (100.0, 43.0), speed=20.0, action="shot",
            passer_id="shooter",
        )
        _, events = SpatialSimulation(tick_seconds=0.5).tick(
            state, decide=lambda snapshot: {}
        )
        self.assertTrue(any(event["type"] == "corner_awarded" for event in events))

    def test_cross_parried_by_keeper_awards_corner(self):
        state = {
            "teams": [
                {"club": "Home", "attacks_right": True, "players": [
                    {"id": "winger", "x": 95.0, "y": 43.0}
                ]},
                {"club": "Away", "attacks_right": False, "players": [
                    {"id": "keeper", "position": "GK", "group": "goalkeeper",
                     "x": 95.0, "y": 50.0, "handling": 4.0,
                     "positioning": 10.0}
                ]},
            ],
            "ball": {"x": 95.0, "y": 43.0},
            "ball_state": {"mode": "controlled", "carrier_id": "winger"},
            "possession_club": "Home",
        }
        start_ball_flight(
            state, (100.0, 43.0), speed=20.0, action="cross",
            passer_id="winger", intended_receiver_id="attacker",
            flight_type="aerial", peak_height=8.0,
        )
        _, events = SpatialSimulation(tick_seconds=0.5).tick(
            state, decide=lambda snapshot: {}
        )
        self.assertTrue(any(event["type"] == "cross_parried" for event in events))
        self.assertTrue(any(event["type"] == "corner_awarded" for event in events))

    def test_defender_glancing_aerial_cross_behind_awards_corner(self):
        state = {
            "teams": [
                {"club": "Home", "attacks_right": True, "players": [
                    {"id": "winger", "x": 80.0, "y": 40.0}
                ]},
                {"club": "Away", "attacks_right": False, "players": [
                    {"id": "defender", "position": "CB", "group": "defence",
                     "x": 84.5, "y": 40.7, "jumping": 10.0,
                     "heading": 4.0, "control": 4.0}
                ]},
            ],
            "ball": {"x": 80.0, "y": 40.0},
            "ball_state": {"mode": "controlled", "carrier_id": "winger"},
            "possession_club": "Home",
        }
        start_ball_flight(
            state, (100.0, 43.0), speed=20.0, action="cross",
            passer_id="winger", intended_receiver_id="striker",
            flight_type="aerial", peak_height=8.0,
        )
        _, events = SpatialSimulation(tick_seconds=0.25).tick(
            state, decide=lambda snapshot: {}
        )
        self.assertTrue(any(event["type"] == "cross_deflected" for event in events))
        self.assertTrue(any(event["type"] == "corner_awarded" for event in events))

    def test_shot_past_goalkeeper_is_recorded_as_goal(self):
        state = {
            "teams": [
                {"club": "Home", "players": [
                    {"id": "shooter", "x": 98.0, "y": 50.0}
                ]},
                {"club": "Away", "players": []},
            ],
            "ball": {"x": 98.0, "y": 50.0},
            "ball_state": {"mode": "controlled", "carrier_id": "shooter"},
            "possession_club": "Home",
        }
        start_ball_flight(
            state, (100.0, 50.0), speed=20.0, action="shot",
            passer_id="shooter",
        )
        _, events = SpatialSimulation(tick_seconds=0.1).tick(
            state, decide=lambda snapshot: {}
        )
        self.assertTrue(any(event["type"] == "goal" for event in events))


if __name__ == "__main__":
    unittest.main()
