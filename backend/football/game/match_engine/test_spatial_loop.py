import unittest

from game.match_engine.spatial_loop import SpatialMatchLoop


class SpatialMatchLoopTests(unittest.TestCase):
    def test_loop_advances_multiple_ticks_and_preserves_event_order(self):
        loop = SpatialMatchLoop(tick_seconds=0.1)
        initial = {
            "teams": [{"players": [{"id": "1", "x": 0.0, "y": 50.0}]}],
            "ball": {"x": 0.0, "y": 50.0},
            "ball_state": {"mode": "loose", "vx": 0.0, "vy": 0.0},
        }
        recorded = []

        def resolve(state, intents):
            return [{"tick": state["tick"]}]

        def record(state, events):
            recorded.append(state["tick"])

        final, events = loop.run(
            initial,
            decide=lambda snapshot: {"players": {"1": {"target": (10.0, 50.0)}}},
            resolve=resolve,
            record=record,
            max_ticks=3,
        )
        self.assertEqual(final["tick"], 3)
        self.assertEqual(final["simulation_time"], 0.3)
        self.assertEqual(recorded, [1, 2, 3])
        self.assertEqual(events, [{"tick": 1}, {"tick": 2}, {"tick": 3}])

    def test_loop_can_stop_on_state_predicate(self):
        loop = SpatialMatchLoop()
        initial = {"teams": [], "ball": {"x": 50.0, "y": 50.0},
                   "ball_state": {"mode": "loose"}}
        final, _ = loop.run(
            initial,
            decide=lambda snapshot: {},
            stop_when=lambda state: state.get("tick", 0) >= 2,
        )
        self.assertEqual(final["tick"], 2)

    def test_loop_requires_a_stopping_condition(self):
        loop = SpatialMatchLoop()
        with self.assertRaises(ValueError):
            loop.run({"teams": [], "ball": {}}, decide=lambda snapshot: {})


if __name__ == "__main__":
    unittest.main()
