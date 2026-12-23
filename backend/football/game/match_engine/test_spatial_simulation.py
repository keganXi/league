import unittest

from game.match_engine.spatial_simulation import SpatialSimulation


class SpatialSimulationTickTests(unittest.TestCase):
    def setUp(self):
        self.engine = SpatialSimulation(tick_seconds=0.1)

    def test_all_player_decisions_see_the_same_pre_tick_state(self):
        state = {
            "teams": [{"players": [
                {"id": "1", "x": 10.0, "y": 10.0},
                {"id": "2", "x": 20.0, "y": 20.0},
            ]}],
            "ball": {"x": 10.0, "y": 10.0},
            "ball_state": {"mode": "controlled", "carrier_id": "1"},
        }
        observed = []

        def decide(snapshot):
            observed.append([(p["x"], p["y"]) for p in snapshot["teams"][0]["players"]])
            return {"players": {
                "1": {"target": (20.0, 10.0)},
                "2": {"target": (30.0, 20.0)},
            }}

        updated, _ = self.engine.tick(state, decide)
        self.assertEqual(observed, [[(10.0, 10.0), (20.0, 20.0)]])
        self.assertEqual(updated["teams"][0]["players"][0]["x"], 10.6)
        self.assertEqual(updated["teams"][0]["players"][1]["x"], 20.6)
        self.assertEqual(state["teams"][0]["players"][0]["x"], 10.0)

    def test_loose_ball_moves_independently_between_players(self):
        state = {
            "teams": [{"players": [{"id": "1", "x": 10.0, "y": 10.0}]}],
            "ball": {"x": 40.0, "y": 50.0},
            "ball_state": {"mode": "loose", "carrier_id": None, "vx": 0.0, "vy": 0.0},
        }
        updated, _ = self.engine.tick(
            state, lambda snapshot: {"ball": {"velocity": (20.0, -5.0)}}
        )
        self.assertEqual(updated["ball"], {"x": 42.0, "y": 49.5})
        self.assertEqual(updated["teams"][0]["players"][0]["x"], 10.0)
        self.assertEqual(updated["ball_state"]["mode"], "loose")

    def test_controlled_ball_follows_carrier_after_movement(self):
        state = {
            "teams": [{"players": [{"id": "7", "x": 10.0, "y": 10.0}]}],
            "ball": {"x": 10.0, "y": 10.0},
            "ball_state": {"mode": "controlled", "carrier_id": "7"},
        }
        updated, _ = self.engine.tick(
            state,
            lambda snapshot: {"players": {"7": {"target": (20.0, 10.0)}}},
        )
        self.assertEqual(updated["ball"], {"x": 10.6, "y": 10.0})

    def test_interactions_and_recording_follow_movement(self):
        state = {
            "teams": [{"players": [{"id": "9", "x": 0.0, "y": 0.0}]}],
            "ball": {"x": 0.0, "y": 0.0},
            "ball_state": {"mode": "loose"},
        }
        observed = []

        def resolve(live_state, intents):
            observed.append(live_state["teams"][0]["players"][0]["x"])
            return [{"type": "test_interaction"}]

        def record(live_state, events):
            observed.append((live_state["tick"], events[0]["type"]))

        updated, events = self.engine.tick(
            state,
            lambda snapshot: {"players": {"9": {"target": (10.0, 0.0)}}},
            resolve=resolve,
            record=record,
        )
        self.assertEqual(observed, [0.6, (1, "test_interaction")])
        self.assertEqual(events, [{"type": "test_interaction"}])
        self.assertEqual(updated["simulation_time"], 0.1)

    def test_tick_duration_must_be_positive(self):
        with self.assertRaises(ValueError):
            SpatialSimulation(tick_seconds=0)


if __name__ == "__main__":
    unittest.main()
