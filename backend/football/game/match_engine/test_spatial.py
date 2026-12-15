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


if __name__ == "__main__":
    unittest.main()
