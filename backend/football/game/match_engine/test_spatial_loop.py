import unittest
from types import SimpleNamespace

from game.match_engine.spatial_loop import SpatialMatchLoop


class FakePlayer:
    def __init__(self, identity, club, position, speed=5.0):
        self.id = identity
        self.club = club
        self.full_name = identity
        self.match_position = position
        self.speed = speed


class FakeSquad:
    def __init__(self, club, prefix):
        self.manager = {"club": club}
        self.tactical_instruction = "balanced"
        self.sub_changes = []
        self.goalkeeper = [FakePlayer(prefix + "0", club, "GK")]
        self.defence = [
            FakePlayer(prefix + str(i), club, "CB") for i in range(1, 5)
        ]
        self.midfield = [
            FakePlayer(prefix + str(i), club, "CM") for i in range(5, 8)
        ]
        self.attack = [
            FakePlayer(prefix + str(i), club, "ST") for i in range(8, 11)
        ]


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

    def test_match_tick_uses_tactical_snapshot_for_all_22_players(self):
        home = FakeSquad("Home", "H")
        away = FakeSquad("Away", "A")
        match = SimpleNamespace(
            stats=SimpleNamespace(
                home=SimpleNamespace(name="Home"),
                away=SimpleNamespace(name="Away"),
            ),
            spatial_state={},
            spatial_snapshots=[],
        )
        carrier_id = "H0"

        def fake_snapshot_builder(
            match, team_a, team_b, ball_to, minute,
            previous_snapshot=None, ball_carrier_id=None, **kwargs
        ):
            previous_snapshot = previous_snapshot or {}
            old_by_id = {
                str(player["id"]): player
                for team in previous_snapshot.get("teams", [])
                for player in team.get("players", [])
            }
            teams = []
            for squad, base_x in ((team_a, 10.0), (team_b, 70.0)):
                players = []
                squad_players = (
                    squad.goalkeeper + squad.defence
                    + squad.midfield + squad.attack
                )
                for index, source in enumerate(squad_players):
                    old = old_by_id.get(str(source.id))
                    x = old["x"] + 5.0 if old else base_x + index
                    y = old["y"] if old else 20.0 + index * 5.0
                    players.append({
                        "id": str(source.id), "name": source.full_name,
                        "position": source.match_position, "group": "midfield",
                        "x": x, "y": y, "movement": "support_run",
                        "movement_intent": "support_run", "stamina": 8.0,
                    })
                teams.append({"club": squad.manager["club"], "players": players})
            carrier = next(
                p for team in teams for p in team["players"]
                if p["id"] == str(ball_carrier_id)
            )
            return {
                "state_version": 1, "minute": minute,
                "possession_club": team_a.manager["club"],
                "teams": teams,
                "ball": {"x": carrier["x"], "y": carrier["y"]},
                "ball_state": {
                    "mode": "controlled", "carrier_id": str(ball_carrier_id),
                    "vx": 0.0, "vy": 0.0,
                },
            }

        resolved = []
        loop = SpatialMatchLoop(tick_seconds=0.1)
        updated, events = loop.tick_match(
            match, home, away, "ST", 12.0,
            ball_carrier_id=carrier_id,
            snapshot_builder=fake_snapshot_builder,
            resolve=lambda state, intents: resolved.append(
                state["active_player_count"] if "active_player_count" in state else
                sum(len(team["players"]) for team in state["teams"])
            ) or [],
        )

        self.assertEqual(sum(len(team["players"]) for team in updated["teams"]), 22)
        self.assertEqual(resolved, [22])
        self.assertEqual(updated["tick"], 1)
        self.assertEqual(updated["simulation_time"], 0.1)
        carrier = next(
            p for team in updated["teams"] for p in team["players"]
            if p["id"] == carrier_id
        )
        self.assertAlmostEqual(updated["ball"]["x"], carrier["x"])
        self.assertAlmostEqual(carrier["x"], 10.7)
        self.assertEqual(match.spatial_state, updated)
        self.assertEqual(events, [])



    def test_spatial_defender_selection_uses_live_distance_not_role_bucket(self):
        from game.match_engine.spatial import select_spatial_defender

        near = FakePlayer("near", "Away", "RW")
        far = FakePlayer("far", "Away", "CDM")
        squad = SimpleNamespace(
            goalkeeper=[], defence=[far], midfield=[near], attack=[]
        )
        attacker = FakePlayer("carrier", "Home", "ST")
        timeline = SimpleNamespace(spatial_snapshots=[{
            "teams": [
                {"club": "Home", "attacks_right": True, "players": [
                    {"id": "carrier", "x": 50.0, "y": 50.0}
                ]},
                {"club": "Away", "players": [
                    {"id": "near", "x": 52.0, "y": 50.0},
                    {"id": "far", "x": 68.0, "y": 50.0}
                ]}
            ]
        }])
        selected = select_spatial_defender(
            squad, attacker, timeline, fallback_options=[far],
            preferred_position="CDM"
        )
        self.assertEqual(selected.id, "near")

    def test_spatial_defender_prefers_goal_side_position_when_distances_are_close(self):
        from game.match_engine.spatial import select_spatial_defender

        goal_side = FakePlayer("goal-side", "Away", "CB")
        behind = FakePlayer("behind", "Away", "CM")
        squad = SimpleNamespace(
            goalkeeper=[], defence=[goal_side], midfield=[behind], attack=[]
        )
        attacker = FakePlayer("carrier", "Home", "ST")
        timeline = SimpleNamespace(spatial_snapshots=[{
            "teams": [
                {"club": "Home", "attacks_right": True, "players": [
                    {"id": "carrier", "x": 50.0, "y": 50.0}
                ]},
                {"club": "Away", "players": [
                    {"id": "goal-side", "x": 54.0, "y": 50.0},
                    {"id": "behind", "x": 46.0, "y": 50.0}
                ]}
            ]
        }])
        selected = select_spatial_defender(squad, attacker, timeline)
        self.assertEqual(selected.id, "goal-side")


    def test_fixed_tick_resolves_close_spatial_tackle(self):
        from game.match_engine.spatial_simulation import SpatialSimulation

        state = {
            "teams": [
                {"club": "Home", "players": [{
                    "id": "carrier", "x": 50.0, "y": 30.0,
                    "control": 2.0, "dribbling": 2.0, "strength": 2.0,
                }]},
                {"club": "Away", "players": [{
                    "id": "tackler", "x": 50.8, "y": 30.0,
                    "tackling": 10.0, "positioning": 10.0,
                    "aggression": 10.0, "vx": -8.0, "vy": 0.0,
                }]}
            ],
            "ball": {"x": 50.0, "y": 30.0},
            "ball_state": {"mode": "controlled", "carrier_id": "carrier"},
            "possession_club": "Home",
        }
        updated, events = SpatialSimulation(tick_seconds=0.1).tick(
            state, decide=lambda snapshot: {}
        )
        self.assertEqual(updated["ball_state"]["carrier_id"], "tackler")
        self.assertEqual(updated["possession_club"], "Away")
        self.assertEqual(events[0]["type"], "tackle_won")
        self.assertEqual(events[0]["dispossessed_player_id"], "carrier")

    def test_fixed_tick_recovers_loose_ball_by_spatial_control(self):
        from game.match_engine.spatial_simulation import SpatialSimulation

        state = {
            "teams": [
                {"club": "Home", "players": [{
                    "id": "home-player", "x": 50.6, "y": 30.0,
                    "control": 9.0, "first_touch": 9.0,
                }]},
                {"club": "Away", "players": [{
                    "id": "away-player", "x": 51.0, "y": 30.0,
                    "control": 3.0, "first_touch": 3.0,
                }]}
            ],
            "ball": {"x": 50.0, "y": 30.0},
            "ball_state": {"mode": "loose", "carrier_id": None},
        }
        updated, events = SpatialSimulation(tick_seconds=0.1).tick(
            state, decide=lambda snapshot: {}
        )
        self.assertEqual(updated["ball_state"]["carrier_id"], "home-player")
        self.assertEqual(events[0]["type"], "ball_recovery")


    def test_fixed_tick_intercepts_ball_between_start_and_end_points(self):
        from game.match_engine.spatial_simulation import SpatialSimulation

        state = {
            "teams": [
                {"club": "Home", "players": [{
                    "id": "passer", "x": 48.0, "y": 30.0,
                    "control": 5.0, "first_touch": 5.0,
                }]},
                {"club": "Away", "players": [{
                    "id": "interceptor", "x": 50.0, "y": 30.0,
                    "control": 9.0, "first_touch": 9.0,
                }]}
            ],
            "ball": {"x": 48.0, "y": 30.0},
            "ball_state": {"mode": "loose", "carrier_id": None, "vx": 20.0, "vy": 0.0},
            "possession_club": "Home",
        }
        updated, events = SpatialSimulation(tick_seconds=0.1).tick(
            state, decide=lambda snapshot: {}
        )
        self.assertAlmostEqual(updated["ball"]["x"], 50.0)
        self.assertEqual(updated["ball_state"]["carrier_id"], "interceptor")
        self.assertEqual(events[0]["type"], "ball_interception")

if __name__ == "__main__":
    unittest.main()
