import unittest
from types import SimpleNamespace

from game.match_engine.spatial import (
    build_spatial_snapshot,
    clamp_point,
    distance,
    interpolate_point,
    mirror_point,
    move_towards,
    role_coordinates,
)


class SpatialGeometryTests(unittest.TestCase):
    def test_role_coordinates_use_known_role_anchor(self):
        self.assertEqual(role_coordinates("CAM", "midfield"), (63.0, 50.0))

    def test_role_coordinates_fall_back_to_group_anchor(self):
        self.assertEqual(role_coordinates("UNKNOWN", "defence"), (22.0, 50.0))

    def test_role_coordinates_are_case_insensitive(self):
        self.assertEqual(role_coordinates("st", "attack"), (82.0, 50.0))

    def test_mirror_point_reverses_attacking_direction(self):
        self.assertEqual(mirror_point((20.0, 35.0)), (80.0, 35.0))

    def test_clamp_point_keeps_coordinates_inside_pitch(self):
        self.assertEqual(clamp_point((-5, 120)), (0.0, 100.0))

    def test_distance_uses_normalized_pitch_units(self):
        self.assertEqual(distance((0, 0), (3, 4)), 5.0)

    def test_move_towards_stops_at_requested_distance(self):
        self.assertEqual(move_towards((0, 0), (10, 0), 3), (3.0, 0.0))

    def test_move_towards_does_not_overshoot_target(self):
        self.assertEqual(move_towards((0, 0), (10, 0), 20), (10.0, 0.0))

    def test_interpolation_clamps_progress(self):
        self.assertEqual(interpolate_point((0, 0), (10, 20), 2), (10.0, 20.0))

    def test_spatial_snapshot_contains_both_teams_and_ball(self):
        def player(player_id, name, role, club):
            return SimpleNamespace(
                id=player_id, full_name=name, match_position=role, club=club
            )

        home_player = player(1, "Home Striker", "ST", "Home FC")
        away_player = player(2, "Away Striker", "ST", "Away FC")
        home = SimpleNamespace(
            manager={"club": "Home FC"},
            goalkeeper=[], defence=[], midfield=[], attack=[home_player],
        )
        away = SimpleNamespace(
            manager={"club": "Away FC"},
            goalkeeper=[], defence=[], midfield=[], attack=[away_player],
        )
        match = SimpleNamespace(
            stats=SimpleNamespace(
                home=SimpleNamespace(name="Home FC"),
                away=SimpleNamespace(name="Away FC"),
            )
        )

        snapshot = build_spatial_snapshot(
            match, home, away, "ST", 10.0
        )

        self.assertEqual(snapshot["possession_club"], "Home FC")
        self.assertEqual(snapshot["ball"], {"x": 82.0, "y": 50.0})
        self.assertFalse(snapshot["through_ball"])
        self.assertEqual(len(snapshot["teams"]), 2)
        self.assertEqual(snapshot["teams"][0]["players"][0]["x"], 82.0)
        self.assertEqual(snapshot["teams"][1]["players"][0]["x"], 18.0)
        self.assertEqual(snapshot["teams"][0]["players"][0]["movement"], "starting_position")

    def test_spatial_snapshot_switches_attacking_directions_after_halftime(self):
        player = SimpleNamespace(
            id=1, full_name="Home Striker", match_position="ST", club="Home FC"
        )
        home = SimpleNamespace(
            manager={"club": "Home FC"},
            goalkeeper=[], defence=[], midfield=[], attack=[player],
        )
        away = SimpleNamespace(
            manager={"club": "Away FC"},
            goalkeeper=[], defence=[], midfield=[], attack=[],
        )
        match = SimpleNamespace(
            stats=SimpleNamespace(
                home=SimpleNamespace(name="Home FC"),
                away=SimpleNamespace(name="Away FC"),
            )
        )

        first_half = build_spatial_snapshot(match, home, away, "ST", 30.0)
        second_half = build_spatial_snapshot(match, home, away, "ST", 60.0)

        self.assertEqual(first_half["teams"][0]["players"][0]["x"], 82.0)
        self.assertEqual(second_half["teams"][0]["players"][0]["x"], 18.0)

    def test_carrier_and_support_players_move_over_successive_snapshots(self):
        def player(player_id, name, role, club):
            return SimpleNamespace(
                id=player_id, full_name=name, match_position=role, club=club
            )

        carrier = player(1, "Striker", "ST", "Home FC")
        midfielder = player(2, "Midfielder", "CM", "Home FC")
        defender = player(3, "Defender", "CB", "Away FC")
        home = SimpleNamespace(
            manager={"club": "Home FC"},
            goalkeeper=[], defence=[], midfield=[midfielder], attack=[carrier],
            tactical_instruction="attacking",
        )
        away = SimpleNamespace(
            manager={"club": "Away FC"},
            goalkeeper=[], defence=[defender], midfield=[], attack=[],
        )
        match = SimpleNamespace(
            stats=SimpleNamespace(
                home=SimpleNamespace(name="Home FC"),
                away=SimpleNamespace(name="Away FC"),
            )
        )

        kickoff = build_spatial_snapshot(match, home, away, "ST", 10.0)
        advanced = build_spatial_snapshot(
            match, home, away, "ST", 10.2, previous_snapshot=kickoff
        )

        kickoff_home = kickoff["teams"][0]["players"]
        advanced_home = advanced["teams"][0]["players"]
        kickoff_striker = next(item for item in kickoff_home if item["id"] == "1")
        advanced_striker = next(item for item in advanced_home if item["id"] == "1")
        advanced_midfielder = next(item for item in advanced_home if item["id"] == "2")

        self.assertGreater(advanced_striker["x"], kickoff_striker["x"])
        self.assertEqual(advanced_striker["movement"], "carry")
        self.assertEqual(advanced_midfielder["movement"], "support_run")
        self.assertGreater(advanced_midfielder["x"], 50.0)

    def test_nearest_opposition_players_press_towards_the_ball(self):
        def player(player_id, name, role, club):
            return SimpleNamespace(
                id=player_id, full_name=name, match_position=role, club=club
            )

        home_striker = player(1, "Striker", "ST", "Home FC")
        away_midfielder = player(2, "Midfielder", "CM", "Away FC")
        away_defender = player(3, "Defender", "CB", "Away FC")
        home = SimpleNamespace(
            manager={"club": "Home FC"},
            goalkeeper=[], defence=[], midfield=[], attack=[home_striker],
        )
        away = SimpleNamespace(
            manager={"club": "Away FC"},
            goalkeeper=[], defence=[away_defender], midfield=[away_midfielder], attack=[],
            _manager_defensive_profile={"pressing": 0.75, "line_risk": 0.15},
        )
        match = SimpleNamespace(
            stats=SimpleNamespace(
                home=SimpleNamespace(name="Home FC"),
                away=SimpleNamespace(name="Away FC"),
            )
        )

        kickoff = build_spatial_snapshot(match, home, away, "ST", 10.0)
        advanced = build_spatial_snapshot(
            match, home, away, "ST", 10.2, previous_snapshot=kickoff
        )
        away_players = advanced["teams"][1]["players"]

        self.assertEqual(away_players[0]["movement"], "press")
        self.assertEqual(away_players[1]["movement"], "press")


if __name__ == "__main__":
    unittest.main()
