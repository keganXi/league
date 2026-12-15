import unittest

from game.match_engine.spatial import (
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


if __name__ == "__main__":
    unittest.main()
