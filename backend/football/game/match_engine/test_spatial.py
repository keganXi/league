import unittest
from types import SimpleNamespace

from game.schema.tactical_schema import TacticalSettings

from game.match_engine.spatial import (
    build_spatial_snapshot,
    clamp_point,
    distance,
    interpolate_point,
    mirror_point,
    move_towards,
    role_coordinates,
    spatial_receiver_role,
    consume_spatial_receiver_id,
    _off_ball_support_target,
    _compact_defensive_anchor,
    _roaming_cam_target,
)


class SpatialGeometryTests(unittest.TestCase):
    def test_role_coordinates_use_known_role_anchor(self):
        self.assertEqual(role_coordinates("CAM", "midfield"), (63.0, 50.0))
        self.assertEqual(role_coordinates("LM", "midfield"), (58.0, 18.0))
        self.assertEqual(role_coordinates("RM", "midfield"), (58.0, 82.0))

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

    def test_high_defensive_line_pushes_defence_and_midfield_towards_attack(self):
        defender = SimpleNamespace(
            id=101, full_name="Centre Back", match_position="CB", club="Home FC"
        )
        midfielder = SimpleNamespace(
            id=102, full_name="Central Midfielder", match_position="CM", club="Home FC"
        )
        striker = SimpleNamespace(
            id=103, full_name="Striker", match_position="ST", club="Home FC"
        )
        opponent = SimpleNamespace(
            id=104, full_name="Opposition Striker", match_position="ST", club="Away FC"
        )
        match = SimpleNamespace(stats=SimpleNamespace(
            home=SimpleNamespace(name="Home FC"),
            away=SimpleNamespace(name="Away FC"),
        ))

        def home_squad(line, block):
            return SimpleNamespace(
                manager={"club": "Home FC"},
                goalkeeper=[], defence=[defender], midfield=[midfielder],
                attack=[striker],
                tactics=SimpleNamespace(
                    out_of_possession=SimpleNamespace(
                        pressing_intensity="standard",
                        pressing_trigger="standard",
                        defensive_line=line,
                        block=block,
                        defensive_compactness="standard",
                        marking="zonal",
                        offside_trap=False,
                    ),
                    transitions=SimpleNamespace(after_possession_lost="regroup"),
                    player_instructions={},
                ),
            )

        away = SimpleNamespace(
            manager={"club": "Away FC"},
            goalkeeper=[], defence=[], midfield=[], attack=[opponent],
        )

        def positions(line, block):
            snapshot = build_spatial_snapshot(
                match, home_squad(line, block), away, "ST", 10.0
            )
            players = snapshot["teams"][0]["players"]
            return {player["position"]: player["x"] for player in players}

        balanced = positions("standard", "mid")
        high = positions("high", "high")

        self.assertGreater(high["CB"], balanced["CB"])
        self.assertGreater(high["CM"], balanced["CM"])
        self.assertEqual(high["ST"], balanced["ST"])
        self.assertGreater(high["CB"] - balanced["CB"], high["CM"] - balanced["CM"])

    def test_deep_line_and_low_block_retain_a_deeper_team_shape(self):
        defender = SimpleNamespace(
            id=111, full_name="Centre Back", match_position="CB", club="Home FC"
        )
        midfielder = SimpleNamespace(
            id=112, full_name="Central Midfielder", match_position="CM", club="Home FC"
        )
        striker = SimpleNamespace(
            id=113, full_name="Striker", match_position="ST", club="Home FC"
        )
        opponent = SimpleNamespace(
            id=114, full_name="Opposition Striker", match_position="ST", club="Away FC"
        )
        match = SimpleNamespace(stats=SimpleNamespace(
            home=SimpleNamespace(name="Home FC"),
            away=SimpleNamespace(name="Away FC"),
        ))

        def home_squad(line, block):
            return SimpleNamespace(
                manager={"club": "Home FC"},
                goalkeeper=[], defence=[defender], midfield=[midfielder],
                attack=[striker],
                tactics=SimpleNamespace(
                    out_of_possession=SimpleNamespace(
                        pressing_intensity="standard",
                        pressing_trigger="standard",
                        defensive_line=line,
                        block=block,
                        defensive_compactness="standard",
                        marking="zonal",
                        offside_trap=False,
                    ),
                    transitions=SimpleNamespace(after_possession_lost="regroup"),
                    player_instructions={},
                ),
            )

        away = SimpleNamespace(
            manager={"club": "Away FC"},
            goalkeeper=[], defence=[], midfield=[], attack=[opponent],
        )
        snapshot = build_spatial_snapshot(
            match, home_squad("deep", "low"), away, "ST", 10.0
        )
        positions = {
            player["position"]: player["x"]
            for player in snapshot["teams"][0]["players"]
        }

        self.assertLess(positions["CB"], 20.0)
        self.assertLess(positions["CM"], 50.0)

    def test_attacking_width_changes_winger_starting_positions(self):
        winger = SimpleNamespace(
            id=10, full_name="Left Winger", match_position="LW", club="Home FC"
        )
        opponent = SimpleNamespace(
            id=20, full_name="Right Winger", match_position="RW", club="Away FC"
        )
        match = SimpleNamespace(stats=SimpleNamespace(
            home=SimpleNamespace(name="Home FC"),
            away=SimpleNamespace(name="Away FC"),
        ))

        def winger_y(width):
            home = SimpleNamespace(
                manager={"club": "Home FC"},
                goalkeeper=[], defence=[], midfield=[], attack=[winger],
                tactics=SimpleNamespace(
                    in_possession=SimpleNamespace(
                        attacking_width=width, tempo="standard",
                        build_up="mixed", wide_support="balanced",
                    ),
                    player_instructions={},
                ),
            )
            away = SimpleNamespace(
                manager={"club": "Away FC"},
                goalkeeper=[], defence=[], midfield=[], attack=[opponent],
            )
            snapshot = build_spatial_snapshot(match, home, away, "LW", 10.0)
            return snapshot["teams"][0]["players"][0]["y"]

        self.assertLess(winger_y("wide"), 15.0)
        self.assertGreater(winger_y("narrow"), 15.0)

    def test_overlap_instruction_pushes_fullback_forward_in_possession(self):
        fullback = SimpleNamespace(
            id=11, full_name="Left Back", match_position="LB", club="Home FC"
        )
        opponent = SimpleNamespace(
            id=21, full_name="Right Winger", match_position="RW", club="Away FC"
        )
        home = SimpleNamespace(
            manager={"club": "Home FC"},
            goalkeeper=[], defence=[fullback], midfield=[], attack=[],
            tactics=SimpleNamespace(
                in_possession=SimpleNamespace(
                    attacking_width="balanced", tempo="standard",
                    build_up="mixed", wide_support="overlap",
                ),
                player_instructions={},
            ),
        )
        away = SimpleNamespace(
            manager={"club": "Away FC"},
            goalkeeper=[], defence=[], midfield=[], attack=[opponent],
        )
        match = SimpleNamespace(stats=SimpleNamespace(
            home=SimpleNamespace(name="Home FC"),
            away=SimpleNamespace(name="Away FC"),
        ))

        snapshot = build_spatial_snapshot(match, home, away, "LB", 10.0)
        self.assertEqual(snapshot["teams"][0]["players"][0]["x"], 25.0)


    def test_specialist_midfield_roles_change_spatial_lanes(self):
        midfielder = SimpleNamespace(
            id=91, full_name="Central Midfielder", match_position="CM",
            club="Home FC",
        )
        opponent = SimpleNamespace(
            id=92, full_name="Opposition Striker", match_position="ST",
            club="Away FC",
        )
        match = SimpleNamespace(stats=SimpleNamespace(
            home=SimpleNamespace(name="Home FC"),
            away=SimpleNamespace(name="Away FC"),
        ))

        def midfielder_x(role):
            home = SimpleNamespace(
                manager={"club": "Home FC"}, goalkeeper=[], defence=[],
                midfield=[midfielder], attack=[],
                tactics=SimpleNamespace(
                    in_possession=SimpleNamespace(
                        attacking_width="balanced", tempo="standard",
                        build_up="mixed", wide_support="balanced",
                    ),
                    player_instructions={"91": {"role": role}},
                ),
            )
            away = SimpleNamespace(
                manager={"club": "Away FC"}, goalkeeper=[], defence=[],
                midfield=[], attack=[opponent],
            )
            snapshot = build_spatial_snapshot(match, home, away, "CM", 10.0)
            return snapshot["teams"][0]["players"][0]["x"]

        self.assertLess(
            midfielder_x("deep_lying_playmaker"),
            midfielder_x("none"),
        )
        self.assertGreater(
            midfielder_x("box_to_box_midfielder"),
            midfielder_x("none"),
        )

    def test_inside_forward_role_moves_wide_attacker_towards_centre(self):
        winger = SimpleNamespace(
            id=93, full_name="Inside Forward", match_position="LW",
            club="Home FC",
        )
        opponent = SimpleNamespace(
            id=94, full_name="Opposition Fullback", match_position="RB",
            club="Away FC",
        )
        home = SimpleNamespace(
            manager={"club": "Home FC"}, goalkeeper=[], defence=[],
            midfield=[], attack=[winger],
            tactics=SimpleNamespace(
                in_possession=SimpleNamespace(
                    attacking_width="balanced", tempo="standard",
                    build_up="mixed", wide_support="balanced",
                ),
                player_instructions={"93": {"role": "inside_forward"}},
            ),
        )
        away = SimpleNamespace(
            manager={"club": "Away FC"}, goalkeeper=[], defence=[opponent],
            midfield=[], attack=[],
        )
        match = SimpleNamespace(stats=SimpleNamespace(
            home=SimpleNamespace(name="Home FC"),
            away=SimpleNamespace(name="Away FC"),
        ))
        snapshot = build_spatial_snapshot(match, home, away, "LW", 10.0)
        player = snapshot["teams"][0]["players"][0]

        self.assertGreater(player["y"], 15.0)
        self.assertLess(player["y"], 50.0)
        self.assertEqual(player["role"], "inside_forward")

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
        # The attacking direction changes at half-time, but the player does
        # not teleport to the opposite role anchor.
        self.assertEqual(second_half["teams"][0]["players"][0]["x"], 79.5)
        self.assertLess(second_half["teams"][0]["players"][0]["vx"], 0.0)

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


    def test_individual_pressing_instructions_control_press_selection(self):
        def player(player_id, name, role, club):
            return SimpleNamespace(
                id=player_id, full_name=name, match_position=role, club=club
            )

        home_striker = player(11, "Home Striker", "ST", "Home FC")
        hold_midfielder = player(12, "Hold Midfielder", "CM", "Away FC")
        press_more_defender = player(13, "Pressing Defender", "CB", "Away FC")
        standard_midfielder = player(14, "Standard Midfielder", "CM", "Away FC")
        home = SimpleNamespace(
            manager={"club": "Home FC"},
            goalkeeper=[], defence=[], midfield=[], attack=[home_striker],
        )
        away = SimpleNamespace(
            manager={"club": "Away FC"},
            goalkeeper=[], defence=[press_more_defender],
            midfield=[hold_midfielder, standard_midfielder], attack=[],
            tactics=SimpleNamespace(
                out_of_possession=SimpleNamespace(
                    pressing_intensity="low",
                    pressing_trigger="standard",
                    defensive_line="standard",
                    block="mid",
                    defensive_width="balanced",
                    marking="zonal",
                    defensive_compactness="standard",
                    offside_trap=False,
                ),
                transitions=SimpleNamespace(after_possession_lost="regroup"),
                player_instructions={
                    "12": {"pressing": "hold_position"},
                    "13": {"pressing": "press_more"},
                },
            ),
        )
        match = SimpleNamespace(stats=SimpleNamespace(
            home=SimpleNamespace(name="Home FC"),
            away=SimpleNamespace(name="Away FC"),
        ))

        kickoff = build_spatial_snapshot(match, home, away, "ST", 10.0)
        advanced = build_spatial_snapshot(
            match, home, away, "ST", 10.2, previous_snapshot=kickoff
        )
        away_players = {
            player["id"]: player for player in advanced["teams"][1]["players"]
        }

        self.assertEqual(away_players["13"]["movement"], "press")
        self.assertNotEqual(away_players["12"]["movement"], "press")

    def test_narrow_defensive_compactness_compresses_player_positions(self):
        defender = SimpleNamespace(
            id=61, full_name="Home Fullback", match_position="LB", club="Home FC"
        )
        opponent = SimpleNamespace(
            id=62, full_name="Away Winger", match_position="RW", club="Away FC"
        )
        match = SimpleNamespace(stats=SimpleNamespace(
            home=SimpleNamespace(name="Home FC"),
            away=SimpleNamespace(name="Away FC"),
        ))
        previous = {
            "possession_club": "Away FC",
            "ball": {"x": 75.0, "y": 80.0},
            "teams": [
                {"club": "Home FC", "players": [
                    {"id": "61", "x": 20.0, "y": 18.0, "group": "defence"}
                ]},
                {"club": "Away FC", "players": [
                    {"id": "62", "x": 72.0, "y": 85.0, "group": "attack"}
                ]},
            ],
        }

        def fullback_y(compactness):
            home = SimpleNamespace(
                manager={"club": "Home FC"}, goalkeeper=[], defence=[defender],
                midfield=[], attack=[],
                tactics=SimpleNamespace(
                    out_of_possession=SimpleNamespace(
                        pressing_intensity="low", pressing_trigger="goalkeeper",
                        defensive_line="standard", defensive_width="balanced",
                        defensive_compactness=compactness, marking="zonal",
                        offside_trap=False, block="mid",
                    )
                ),
            )
            away = SimpleNamespace(
                manager={"club": "Away FC"}, goalkeeper=[], defence=[],
                midfield=[], attack=[opponent],
            )
            snapshot = build_spatial_snapshot(
                match, away, home, "RW", 10.2, previous_snapshot=previous
            )
            return snapshot["teams"][1]["players"][0]["y"]

        self.assertGreater(abs(fullback_y("standard") - 50.0),
                           abs(fullback_y("narrow") - 50.0))

    def test_man_to_man_marking_tracks_nearest_forward_opponent(self):
        defender = SimpleNamespace(
            id=71, full_name="Home Centre Back", match_position="CB", club="Home FC"
        )
        opponent = SimpleNamespace(
            id=72, full_name="Away Striker", match_position="ST", club="Away FC"
        )
        match = SimpleNamespace(stats=SimpleNamespace(
            home=SimpleNamespace(name="Home FC"),
            away=SimpleNamespace(name="Away FC"),
        ))
        previous = {
            "possession_club": "Away FC",
            "ball": {"x": 80.0, "y": 50.0},
            "teams": [
                {"club": "Home FC", "players": [
                    {"id": "71", "x": 20.0, "y": 50.0, "group": "defence"}
                ]},
                {"club": "Away FC", "players": [
                    {"id": "72", "x": 82.0, "y": 50.0, "group": "attack"}
                ]},
            ],
        }
        home = SimpleNamespace(
            manager={"club": "Home FC"}, goalkeeper=[], defence=[defender],
            midfield=[], attack=[],
            tactics=SimpleNamespace(
                out_of_possession=SimpleNamespace(
                    pressing_intensity="low", pressing_trigger="goalkeeper",
                    defensive_line="standard", defensive_width="balanced",
                    defensive_compactness="standard", marking="man_to_man",
                    offside_trap=False, block="mid",
                )
            ),
        )
        away = SimpleNamespace(
            manager={"club": "Away FC"}, goalkeeper=[], defence=[],
            midfield=[], attack=[opponent],
        )
        snapshot = build_spatial_snapshot(
            match, away, home, "ST", 10.2, previous_snapshot=previous
        )
        self.assertEqual(snapshot["teams"][1]["players"][0]["movement"], "man_mark")

    def test_offside_trap_steps_defensive_line_towards_midfield(self):
        defender = SimpleNamespace(
            id=81, full_name="Home Centre Back", match_position="CB", club="Home FC"
        )
        opponent = SimpleNamespace(
            id=82, full_name="Away Striker", match_position="ST", club="Away FC"
        )
        match = SimpleNamespace(stats=SimpleNamespace(
            home=SimpleNamespace(name="Home FC"),
            away=SimpleNamespace(name="Away FC"),
        ))
        previous = {
            "possession_club": "Away FC",
            "ball": {"x": 75.0, "y": 50.0},
            "teams": [
                {"club": "Home FC", "players": [
                    {"id": "81", "x": 20.0, "y": 50.0, "group": "defence"}
                ]},
                {"club": "Away FC", "players": [
                    {"id": "82", "x": 82.0, "y": 50.0, "group": "attack"}
                ]},
            ],
        }

        def defender_x(enabled):
            home = SimpleNamespace(
                manager={"club": "Home FC"}, goalkeeper=[], defence=[defender],
                midfield=[], attack=[],
                tactics=SimpleNamespace(
                    out_of_possession=SimpleNamespace(
                        pressing_intensity="low", pressing_trigger="goalkeeper",
                        defensive_line="standard", defensive_width="balanced",
                        defensive_compactness="standard", marking="zonal",
                        offside_trap=enabled, block="mid",
                    )
                ),
            )
            away = SimpleNamespace(
                manager={"club": "Away FC"}, goalkeeper=[], defence=[],
                midfield=[], attack=[opponent],
            )
            snapshot = build_spatial_snapshot(
                match, away, home, "ST", 10.2, previous_snapshot=previous
            )
            return snapshot["teams"][1]["players"][0]["x"]

        self.assertGreater(defender_x(True), defender_x(False))

    def test_midfield_cover_shadow_positions_between_ball_and_forward_outlet(self):
        midfielder = SimpleNamespace(
            id=91, full_name="Home Midfielder", match_position="CM", club="Home FC"
        )
        opponent = SimpleNamespace(
            id=92, full_name="Away Striker", match_position="ST", club="Away FC"
        )
        match = SimpleNamespace(stats=SimpleNamespace(
            home=SimpleNamespace(name="Home FC"),
            away=SimpleNamespace(name="Away FC"),
        ))
        previous = {
            "possession_club": "Away FC",
            "ball": {"x": 70.0, "y": 50.0},
            "teams": [
                {"club": "Home FC", "players": [
                    {"id": "91", "x": 45.0, "y": 50.0, "group": "midfield"}
                ]},
                {"club": "Away FC", "players": [
                    {"id": "92", "x": 82.0, "y": 50.0, "group": "attack"}
                ]},
            ],
        }
        home = SimpleNamespace(
            manager={"club": "Home FC"}, goalkeeper=[], defence=[],
            midfield=[midfielder], attack=[],
            tactics=SimpleNamespace(
                out_of_possession=SimpleNamespace(
                    pressing_intensity="low", pressing_trigger="goalkeeper",
                    defensive_line="standard", defensive_width="balanced",
                    defensive_compactness="standard", marking="zonal",
                    offside_trap=False, block="mid",
                )
            ),
        )
        away = SimpleNamespace(
            manager={"club": "Away FC"}, goalkeeper=[], defence=[],
            midfield=[], attack=[opponent],
        )
        snapshot = build_spatial_snapshot(
            match, away, home, "ST", 10.2, previous_snapshot=previous
        )
        self.assertEqual(snapshot["teams"][1]["players"][0]["movement"], "cover_shadow")

    def test_counter_transition_pushes_support_players_forward(self):
        midfielder = SimpleNamespace(
            id=31, full_name="Away Midfielder", match_position="CM", club="Away FC"
        )
        home_player = SimpleNamespace(
            id=32, full_name="Home Striker", match_position="ST", club="Home FC"
        )
        away_striker = SimpleNamespace(
            id=33, full_name="Away Striker", match_position="ST", club="Away FC"
        )
        match = SimpleNamespace(stats=SimpleNamespace(
            home=SimpleNamespace(name="Home FC"),
            away=SimpleNamespace(name="Away FC"),
        ))
        previous = {
            "possession_club": "Home FC",
            "ball": {"x": 50.0, "y": 50.0},
            "teams": [
                {"club": "Home FC", "players": [
                    {"id": "32", "x": 82.0, "y": 50.0, "group": "attack"}
                ]},
                {"club": "Away FC", "players": [
                    {"id": "31", "x": 50.0, "y": 50.0, "group": "midfield"},
                    {"id": "33", "x": 18.0, "y": 50.0, "group": "attack"}
                ]},
            ],
        }

        def away_midfielder_x(transition):
            away = SimpleNamespace(
                manager={"club": "Away FC"},
                goalkeeper=[], defence=[], midfield=[midfielder], attack=[away_striker],
                tactics=SimpleNamespace(
                    transitions=SimpleNamespace(
                        after_possession_won=transition,
                        after_possession_lost="regroup",
                        goalkeeper_distribution="mixed",
                    )
                ),
            )
            home = SimpleNamespace(
                manager={"club": "Home FC"},
                goalkeeper=[], defence=[], midfield=[], attack=[home_player],
            )
            snapshot = build_spatial_snapshot(
                match, away, home, "CM", 10.2, previous_snapshot=previous
            )
            support = next(
                player for player in snapshot["teams"][0]["players"]
                if player["id"] == "33"
            )
            return support["x"], snapshot["teams"][0]["transition"]

        counter_x, counter_label = away_midfielder_x("counter")
        hold_x, hold_label = away_midfielder_x("hold_shape")
        self.assertLess(counter_x, hold_x)
        self.assertEqual(counter_label, "counter_attack")
        self.assertEqual(hold_label, "hold_shape")

    def test_regroup_recovers_shape_instead_of_pressing_immediately(self):
        home_defender = SimpleNamespace(
            id=41, full_name="Home Defender", match_position="CB", club="Home FC"
        )
        away_striker = SimpleNamespace(
            id=42, full_name="Away Striker", match_position="ST", club="Away FC"
        )
        match = SimpleNamespace(stats=SimpleNamespace(
            home=SimpleNamespace(name="Home FC"),
            away=SimpleNamespace(name="Away FC"),
        ))
        previous = {
            "possession_club": "Home FC",
            "ball": {"x": 82.0, "y": 50.0},
            "teams": [
                {"club": "Home FC", "players": [
                    {"id": "41", "x": 20.0, "y": 50.0, "group": "defence"}
                ]},
                {"club": "Away FC", "players": [
                    {"id": "42", "x": 18.0, "y": 50.0, "group": "attack"}
                ]},
            ],
        }
        home = SimpleNamespace(
            manager={"club": "Home FC"},
            goalkeeper=[], defence=[home_defender], midfield=[], attack=[],
            tactics=SimpleNamespace(
                out_of_possession=SimpleNamespace(
                    pressing_intensity="high", pressing_trigger="standard",
                    block="mid", defensive_line="standard",
                ),
                transitions=SimpleNamespace(
                    after_possession_lost="regroup",
                    after_possession_won="hold_shape",
                    goalkeeper_distribution="mixed",
                ),
            ),
        )
        away = SimpleNamespace(
            manager={"club": "Away FC"},
            goalkeeper=[], defence=[], midfield=[], attack=[away_striker],
        )
        snapshot = build_spatial_snapshot(
            match, away, home, "ST", 10.2, previous_snapshot=previous
        )
        home_snapshot = snapshot["teams"][1]
        self.assertEqual(home_snapshot["transition"], "regroup")
        self.assertEqual(home_snapshot["players"][0]["movement"], "regroup")

    def test_counter_press_sends_players_towards_the_ball_after_losing_it(self):
        home_defender = SimpleNamespace(
            id=51, full_name="Home Defender", match_position="CB", club="Home FC"
        )
        away_striker = SimpleNamespace(
            id=52, full_name="Away Striker", match_position="ST", club="Away FC"
        )
        match = SimpleNamespace(stats=SimpleNamespace(
            home=SimpleNamespace(name="Home FC"),
            away=SimpleNamespace(name="Away FC"),
        ))
        previous = {
            "possession_club": "Home FC",
            "ball": {"x": 82.0, "y": 50.0},
            "teams": [
                {"club": "Home FC", "players": [
                    {"id": "51", "x": 20.0, "y": 50.0, "group": "defence"}
                ]},
                {"club": "Away FC", "players": [
                    {"id": "52", "x": 18.0, "y": 50.0, "group": "attack"}
                ]},
            ],
        }
        home = SimpleNamespace(
            manager={"club": "Home FC"},
            goalkeeper=[], defence=[home_defender], midfield=[], attack=[],
            tactics=SimpleNamespace(
                out_of_possession=SimpleNamespace(
                    pressing_intensity="high", pressing_trigger="standard",
                    block="mid", defensive_line="standard",
                ),
                transitions=SimpleNamespace(
                    after_possession_lost="counter_press",
                    after_possession_won="hold_shape",
                    goalkeeper_distribution="mixed",
                ),
            ),
        )
        away = SimpleNamespace(
            manager={"club": "Away FC"},
            goalkeeper=[], defence=[], midfield=[], attack=[away_striker],
        )
        snapshot = build_spatial_snapshot(
            match, away, home, "ST", 10.2, previous_snapshot=previous
        )
        home_snapshot = snapshot["teams"][1]
        self.assertEqual(home_snapshot["transition"], "counter_press")
        self.assertEqual(home_snapshot["players"][0]["movement"], "press")

    def test_spatial_dribble_modifier_rewards_space_and_penalizes_close_pressure(self):
        from game.match_engine.spatial import spatial_action_modifier

        attacker = SimpleNamespace(id=1, full_name="Attacker", club="Home FC")
        defender = SimpleNamespace(id=2, full_name="Defender", club="Away FC")
        timeline = SimpleNamespace(spatial_snapshots=[{
            "teams": [
                {"club": "Home FC", "attacks_right": True, "players": [
                    {"id": "1", "name": "Attacker", "x": 50.0, "y": 50.0}
                ]},
                {"club": "Away FC", "players": [
                    {"id": "2", "name": "Defender", "x": 60.0, "y": 50.0}
                ]},
            ]
        }])

        open_space = spatial_action_modifier(timeline, attacker, defender, "dribble")
        timeline.spatial_snapshots[0]["teams"][1]["players"][0]["x"] = 52.0
        close_pressure = spatial_action_modifier(timeline, attacker, defender, "dribble")

        self.assertGreater(open_space, close_pressure)
        self.assertLess(close_pressure, 0.0)

    def test_spatial_pass_modifier_detects_defenders_in_forward_lane(self):
        from game.match_engine.spatial import spatial_action_modifier

        passer = SimpleNamespace(id=1, full_name="Passer", club="Home FC")
        marker = SimpleNamespace(id=2, full_name="Marker", club="Away FC")
        timeline = SimpleNamespace(spatial_snapshots=[{
            "teams": [
                {"club": "Home FC", "attacks_right": True, "players": [
                    {"id": "1", "name": "Passer", "x": 40.0, "y": 50.0}
                ]},
                {"club": "Away FC", "players": [
                    {"id": "2", "name": "Marker", "x": 50.0, "y": 52.0}
                ]},
            ]
        }])

        blocked_lane = spatial_action_modifier(timeline, passer, marker, "pass")
        timeline.spatial_snapshots[0]["teams"][1]["players"][0]["y"] = 80.0
        open_lane = spatial_action_modifier(timeline, passer, marker, "pass")

        self.assertLess(blocked_lane, open_lane)

    def test_spatial_modifier_is_neutral_without_snapshot_or_player_positions(self):
        from game.match_engine.spatial import spatial_action_modifier

        attacker = SimpleNamespace(id=1, full_name="Attacker", club="Home FC")
        defender = SimpleNamespace(id=2, full_name="Defender", club="Away FC")
        self.assertEqual(
            spatial_action_modifier(SimpleNamespace(spatial_snapshots=[]), attacker, defender, "pass"),
            0.0,
        )



    def test_spatial_receiver_prefers_an_open_teammate_over_preferred_role(self):
        from game.match_engine.spatial import spatial_receiver_role

        passer = SimpleNamespace(id=1, full_name="Passer", club="Home FC")
        striker = SimpleNamespace(id=2, full_name="Striker", club="Home FC", match_position="ST")
        winger = SimpleNamespace(id=3, full_name="Winger", club="Home FC", match_position="RW")
        marker = SimpleNamespace(id=4, full_name="Marker", club="Away FC")
        squad = SimpleNamespace(
            attack=[striker, winger], midfield=[], defence=[]
        )
        timeline = SimpleNamespace(spatial_snapshots=[{
            "teams": [
                {"club": "Home FC", "attacks_right": True, "players": [
                    {"id": "1", "name": "Passer", "x": 45.0, "y": 50.0},
                    {"id": "2", "name": "Striker", "x": 72.0, "y": 50.0},
                    {"id": "3", "name": "Winger", "x": 65.0, "y": 82.0},
                ]},
                {"club": "Away FC", "players": [
                    {"id": "4", "name": "Marker", "x": 73.0, "y": 50.0}
                ]},
            ]
        }])

        selected = spatial_receiver_role(
            squad, passer, "ST", timeline
        )

        self.assertEqual(selected, "RW")

    def test_spatial_interception_bonus_rewards_defender_in_passing_lane(self):
        from game.match_engine.spatial import spatial_interception_modifier

        passer = SimpleNamespace(id=1, full_name="Passer", club="Home FC")
        defender = SimpleNamespace(id=2, full_name="Defender", club="Away FC")
        timeline = SimpleNamespace(spatial_snapshots=[{
            "teams": [
                {"club": "Home FC", "attacks_right": True, "players": [
                    {"id": "1", "name": "Passer", "x": 40.0, "y": 50.0}
                ]},
                {"club": "Away FC", "players": [
                    {"id": "2", "name": "Defender", "x": 52.0, "y": 52.0}
                ]},
            ]
        }])

        in_lane = spatial_interception_modifier(timeline, passer, defender)
        timeline.spatial_snapshots[0]["teams"][1]["players"][0]["y"] = 75.0
        out_of_lane = spatial_interception_modifier(timeline, passer, defender)

        self.assertGreater(in_lane, out_of_lane)
        self.assertGreater(in_lane, 0.0)


    def test_defenders_mark_nearby_attackers_when_not_the_pressing_players(self):
        home_striker = SimpleNamespace(
            id=1, full_name="Striker", match_position="ST", club="Home FC"
        )
        away_defenders = [
            SimpleNamespace(
                id=player_id, full_name="Defender {}".format(player_id),
                match_position="CB", club="Away FC"
            )
            for player_id in (2, 3, 4)
        ]
        home = SimpleNamespace(
            manager={"club": "Home FC"},
            goalkeeper=[], defence=[], midfield=[], attack=[home_striker],
        )
        away = SimpleNamespace(
            manager={"club": "Away FC"},
            goalkeeper=[], defence=away_defenders, midfield=[], attack=[],
        )
        match = SimpleNamespace(
            stats=SimpleNamespace(
                home=SimpleNamespace(name="Home FC"),
                away=SimpleNamespace(name="Away FC"),
            )
        )
        previous = {
            "ball": {"x": 82.0, "y": 50.0},
            "teams": [
                {"club": "Home FC", "players": [
                    {"id": "1", "name": "Striker", "group": "attack", "x": 82.0, "y": 50.0}
                ]},
                {"club": "Away FC", "players": [
                    {"id": "2", "name": "Defender 2", "group": "defence", "x": 80.0, "y": 50.0},
                    {"id": "3", "name": "Defender 3", "group": "defence", "x": 80.0, "y": 55.0},
                    {"id": "4", "name": "Defender 4", "group": "defence", "x": 80.0, "y": 45.0},
                ]},
            ],
        }

        snapshot = build_spatial_snapshot(
            match, home, away, "ST", 10.2, previous_snapshot=previous
        )
        away_players = snapshot["teams"][1]["players"]
        marker = next(player for player in away_players if player["id"] == "4")

        self.assertEqual(marker["movement"], "mark")
        self.assertGreater(marker["y"], 45.0)


    def test_spatial_receiver_role_records_the_exact_selected_player(self):
        from game.match_engine.spatial import spatial_receiver_role, consume_spatial_receiver_id

        passer = SimpleNamespace(id=1, full_name="Passer", club="Home FC")
        striker = SimpleNamespace(id=2, full_name="Striker", club="Home FC", match_position="ST")
        winger = SimpleNamespace(id=3, full_name="Winger", club="Home FC", match_position="RW")
        squad = SimpleNamespace(attack=[striker, winger], midfield=[], defence=[])
        timeline = SimpleNamespace(spatial_snapshots=[{
            "teams": [
                {"club": "Home FC", "attacks_right": True, "players": [
                    {"id": "1", "name": "Passer", "x": 45.0, "y": 50.0},
                    {"id": "2", "name": "Striker", "x": 72.0, "y": 50.0},
                    {"id": "3", "name": "Winger", "x": 65.0, "y": 82.0},
                ]},
                {"club": "Away FC", "players": []},
            ]
        }])

        role = spatial_receiver_role(squad, passer, "ST", timeline)
        receiver_id = consume_spatial_receiver_id(timeline)

        self.assertEqual(role, "RW")
        self.assertEqual(receiver_id, "3")
        self.assertIsNone(consume_spatial_receiver_id(timeline))

    def test_spatial_interception_uses_the_actual_receiver_path(self):
        from unittest.mock import patch
        from game.match_engine.spatial import resolve_spatial_interception

        timeline = SimpleNamespace(spatial_snapshots=[{
            "teams": [
                {"club": "Home FC", "players": [
                    {"id": "1", "name": "Passer", "x": 20.0, "y": 20.0},
                    {"id": "2", "name": "Receiver", "x": 80.0, "y": 80.0},
                ]},
                {"club": "Away FC", "players": [
                    {"id": "3", "name": "Interceptor", "position": "CB",
                     "x": 50.0, "y": 50.0, "interceptions": 95.0},
                    {"id": "4", "name": "Irrelevant", "position": "CB",
                     "x": 50.0, "y": 20.0, "interceptions": 95.0},
                ]},
            ]
        }])

        with patch("random.random", return_value=0.0):
            interception = resolve_spatial_interception(timeline, "1", "2")

        self.assertIsNotNone(interception)
        self.assertEqual(interception["id"], "3")
        self.assertEqual(interception["position"], "CB")


    def test_build_snapshot_records_the_actual_pass_segment(self):
        passer = SimpleNamespace(
            id=1, full_name="Passer", match_position="CM", club="Home FC",
            interceptions=2.0,
        )
        receiver = SimpleNamespace(
            id=2, full_name="Receiver", match_position="ST", club="Home FC",
            interceptions=1.0,
        )
        defender = SimpleNamespace(
            id=3, full_name="Defender", match_position="CB", club="Away FC",
            interceptions=8.0,
        )
        home = SimpleNamespace(
            manager={"club": "Home FC"},
            goalkeeper=[], defence=[], midfield=[passer], attack=[receiver],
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
        previous = {
            "ball": {"x": 40.0, "y": 50.0},
            "teams": [
                {"club": "Home FC", "attacks_right": True, "players": [
                    {"id": "1", "name": "Passer", "x": 40.0, "y": 50.0},
                    {"id": "2", "name": "Receiver", "x": 70.0, "y": 40.0},
                ]},
                {"club": "Away FC", "players": [
                    {"id": "3", "name": "Defender", "x": 55.0, "y": 70.0}
                ]},
            ],
        }

        snapshot = build_spatial_snapshot(
            match, home, away, "ST", 20.0,
            previous_snapshot=previous,
            pass_from_player_id="1",
            target_player_id="2",
            pass_type="through",
        )

        self.assertEqual(snapshot["ball_position_type"], "pass_path")
        self.assertEqual(snapshot["ball_path"]["passer_id"], "1")
        self.assertEqual(snapshot["ball_path"]["receiver_id"], "2")
        self.assertEqual(snapshot["ball_path"]["pass_type"], "through")
        self.assertEqual(snapshot["ball_path"]["start"], {"x": 40.0, "y": 50.0})
        self.assertEqual(snapshot["ball_path"]["end"], {"x": 70.0, "y": 40.0})



    def test_tactical_pressing_intensity_controls_number_of_pressers(self):
        def player(player_id, role, club):
            return SimpleNamespace(
                id=player_id, full_name=f"Player {player_id}",
                match_position=role, club=club,
            )

        home = SimpleNamespace(
            manager={"club": "Home FC"},
            goalkeeper=[], defence=[], midfield=[],
            attack=[player(1, "ST", "Home FC")],
        )
        defenders = [
            player(2, "CB", "Away FC"),
            player(3, "CM", "Away FC"),
            player(4, "LW", "Away FC"),
            player(5, "RW", "Away FC"),
        ]
        match = SimpleNamespace(stats=SimpleNamespace(
            home=SimpleNamespace(name="Home FC"),
            away=SimpleNamespace(name="Away FC"),
        ))

        def press_count(intensity):
            away = SimpleNamespace(
                manager={"club": "Away FC"},
                goalkeeper=[], defence=[defenders[0]], midfield=[defenders[1]],
                attack=defenders[2:],
                tactics=SimpleNamespace(
                    out_of_possession=SimpleNamespace(
                        pressing_intensity=intensity,
                        pressing_trigger="standard",
                        block="mid",
                        defensive_line="standard",
                    ),
                    transitions=SimpleNamespace(after_possession_lost="regroup"),
                ),
            )
            kickoff = build_spatial_snapshot(match, home, away, "ST", 10.0)
            next_snapshot = build_spatial_snapshot(
                match, home, away, "ST", 10.2, previous_snapshot=kickoff
            )
            return sum(
                player["movement"] == "press"
                for player in next_snapshot["teams"][1]["players"]
            )

        self.assertEqual(press_count("low"), 1)
        self.assertEqual(press_count("high"), 3)

    def test_counterpress_adds_a_nearby_recovery_press_after_turnover(self):
        def player(player_id, role, club):
            return SimpleNamespace(
                id=player_id, full_name=f"Player {player_id}",
                match_position=role, club=club,
            )

        home = SimpleNamespace(
            manager={"club": "Home FC"},
            goalkeeper=[], defence=[], midfield=[],
            attack=[player(1, "ST", "Home FC")],
        )
        away = SimpleNamespace(
            manager={"club": "Away FC"},
            goalkeeper=[], defence=[player(2, "CB", "Away FC")],
            midfield=[player(3, "CM", "Away FC")],
            attack=[player(4, "LW", "Away FC"), player(5, "RW", "Away FC")],
            tactics=SimpleNamespace(
                out_of_possession=SimpleNamespace(
                    pressing_intensity="standard", pressing_trigger="standard",
                    block="mid", defensive_line="standard",
                ),
                transitions=SimpleNamespace(after_possession_lost="counter_press"),
            ),
        )
        match = SimpleNamespace(stats=SimpleNamespace(
            home=SimpleNamespace(name="Home FC"),
            away=SimpleNamespace(name="Away FC"),
        ))
        previous = {
            "possession_club": "Away FC",
            "ball": {"x": 82.0, "y": 50.0},
            "teams": [
                {"club": "Home FC", "players": [
                    {"id": "1", "name": "Player 1", "group": "attack", "x": 82.0, "y": 50.0}
                ]},
                {"club": "Away FC", "players": [
                    {"id": "2", "name": "Player 2", "group": "defence", "x": 20.0, "y": 50.0},
                    {"id": "3", "name": "Player 3", "group": "midfield", "x": 50.0, "y": 50.0},
                    {"id": "4", "name": "Player 4", "group": "attack", "x": 72.0, "y": 15.0},
                    {"id": "5", "name": "Player 5", "group": "attack", "x": 72.0, "y": 85.0},
                ]},
            ],
        }
        snapshot = build_spatial_snapshot(
            match, home, away, "ST", 10.2, previous_snapshot=previous
        )
        movements = [item["movement"] for item in snapshot["teams"][1]["players"]]
        self.assertGreaterEqual(movements.count("press"), 3)


    def test_pressing_stamina_cost_is_rate_limited_by_match_minute(self):
        home_player = SimpleNamespace(
            id=1, full_name="Home Striker", match_position="ST", club="Home FC",
            stamina=8.0, fitness=4.0,
        )
        away_player = SimpleNamespace(
            id=2, full_name="Away Midfielder", match_position="CM", club="Away FC",
            stamina=8.0, fitness=4.0,
        )
        home = SimpleNamespace(
            manager={"club": "Home FC"},
            goalkeeper=[], defence=[], midfield=[], attack=[home_player],
        )
        away = SimpleNamespace(
            manager={"club": "Away FC"},
            goalkeeper=[], defence=[], midfield=[away_player], attack=[],
        )
        match = SimpleNamespace(stats=SimpleNamespace(
            home=SimpleNamespace(name="Home FC"),
            away=SimpleNamespace(name="Away FC"),
        ))

        kickoff = build_spatial_snapshot(match, home, away, "ST", 10.0)
        first_press = build_spatial_snapshot(
            match, home, away, "ST", 10.2, previous_snapshot=kickoff
        )
        stamina_after_first_press = away_player.stamina
        repeated_press = build_spatial_snapshot(
            match, home, away, "ST", 10.6, previous_snapshot=first_press
        )

        self.assertLess(stamina_after_first_press, 8.0)
        self.assertEqual(away_player.stamina, stamina_after_first_press)

        build_spatial_snapshot(
            match, home, away, "ST", 11.3, previous_snapshot=repeated_press
        )
        self.assertLess(away_player.stamina, stamina_after_first_press)


    def test_park_the_bus_keeps_all_outfield_lines_in_own_half(self):
        home = SimpleNamespace(
            manager={"club": "Home FC"},
            goalkeeper=[],
            defence=[SimpleNamespace(id=1, full_name="Home CB", match_position="CB", club="Home FC")],
            midfield=[SimpleNamespace(id=2, full_name="Home CM", match_position="CM", club="Home FC")],
            attack=[SimpleNamespace(id=3, full_name="Home ST", match_position="ST", club="Home FC")],
        )
        away = SimpleNamespace(
            manager={"club": "Away FC"},
            goalkeeper=[],
            defence=[SimpleNamespace(id=4, full_name="Away CB", match_position="CB", club="Away FC")],
            midfield=[SimpleNamespace(id=5, full_name="Away CM", match_position="CM", club="Away FC")],
            attack=[SimpleNamespace(id=6, full_name="Away ST", match_position="ST", club="Away FC")],
            tactics=SimpleNamespace(
                identity="park_the_bus",
                out_of_possession=SimpleNamespace(
                    pressing_intensity="low", defensive_line="deep", block="low",
                    pressing_trigger="standard", defensive_compactness="narrow",
                    marking="zonal", offside_trap=False,
                ),
                transitions=SimpleNamespace(
                    after_possession_lost="regroup",
                    after_possession_won="counter",
                    goalkeeper_distribution="long",
                ),
                player_instructions={},
            ),
        )
        match = SimpleNamespace(stats=SimpleNamespace(
            home=SimpleNamespace(name="Home FC"),
            away=SimpleNamespace(name="Away FC"),
        ))

        snapshot = build_spatial_snapshot(match, home, away, "CAM", 10.0)
        away_players = snapshot["teams"][1]["players"]

        self.assertTrue(away_players)
        self.assertTrue(all(player["x"] >= 50.0 for player in away_players))
        by_group = {player["group"]: player["x"] for player in away_players}
        self.assertGreater(by_group["attack"], by_group["midfield"])
        self.assertGreater(by_group["midfield"], by_group["defence"])

    def test_explosive_counter_releases_attack_midfield_and_fullbacks(self):
        striker = SimpleNamespace(id=11, full_name="Striker", match_position="ST", club="Home FC",
                                  speed=9.0, stamina=9.0, dribbling=8.0)
        midfielder = SimpleNamespace(id=12, full_name="Midfielder", match_position="CM", club="Home FC",
                                     speed=8.0, stamina=9.0, passing=8.0)
        fullback = SimpleNamespace(id=13, full_name="Fullback", match_position="RB", club="Home FC",
                                   speed=9.0, stamina=9.0, crossing=8.0)
        home = SimpleNamespace(
            manager={"club": "Home FC", "tactical_awareness": 9.0},
            goalkeeper=[], defence=[fullback], midfield=[midfielder], attack=[striker],
            tactics=SimpleNamespace(
                identity="explosive_counter",
                in_possession=SimpleNamespace(tempo="fast", attacking_width="balanced",
                    build_up="mixed", passing_directness="direct", chance_creation="mixed",
                    wide_support="balanced"),
                out_of_possession=SimpleNamespace(
                    pressing_intensity="standard", defensive_line="standard", block="mid",
                    pressing_trigger="standard", defensive_compactness="standard",
                    marking="zonal", offside_trap=False,
                ),
                transitions=SimpleNamespace(
                    after_possession_lost="regroup",
                    after_possession_won="hold_shape",
                    goalkeeper_distribution="mixed",
                ),
                player_instructions={
                    "13": {"role": "attacking_fullback", "defensive_duty": "join_attack"}
                },
            ),
        )
        away = SimpleNamespace(
            manager={"club": "Away FC"},
            goalkeeper=[], defence=[], midfield=[], attack=[],
        )
        match = SimpleNamespace(stats=SimpleNamespace(
            home=SimpleNamespace(name="Home FC"),
            away=SimpleNamespace(name="Away FC"),
        ))
        previous = {
            "possession_club": "Away FC",
            "ball": {"x": 50.0, "y": 50.0},
            "teams": [
                {"club": "Home FC", "players": [
                    {"id": "11", "x": 78.0, "y": 50.0, "group": "attack"},
                    {"id": "12", "x": 50.0, "y": 50.0, "group": "midfield"},
                    {"id": "13", "x": 20.0, "y": 82.0, "group": "defence"},
                ]},
                {"club": "Away FC", "players": []},
            ],
        }

        snapshot = build_spatial_snapshot(
            match, home, away, "CAM", 20.0, previous_snapshot=previous
        )
        players = {player["id"]: player for player in snapshot["teams"][0]["players"]}

        self.assertEqual(snapshot["teams"][0]["transition"], "explosive_counter")
        self.assertEqual(players["11"]["movement"], "support_run")
        self.assertEqual(players["12"]["movement"], "support_run")
        self.assertEqual(players["13"]["movement"], "build_up_support")
        self.assertGreater(players["13"]["x"], 20.0)

    def test_wide_forward_drops_to_offer_a_deeper_build_up_option(self):
        centre_back = SimpleNamespace(
            id=201, full_name="Centre Back", match_position="CB", club="Home FC",
            passing=7.0, vision=7.0, control=7.0, positioning=7.0,
        )
        winger = SimpleNamespace(
            id=202, full_name="Wide Forward", match_position="LW", club="Home FC",
            passing=9.0, vision=9.0, control=8.0, positioning=9.0,
        )
        cam = SimpleNamespace(
            id=203, full_name="Advanced Midfielder", match_position="CAM", club="Home FC",
            passing=6.0, vision=6.0, control=6.0, positioning=6.0,
        )
        opposition = SimpleNamespace(id=204, full_name="Opposition Striker", match_position="ST", club="Away FC")
        home = SimpleNamespace(
            manager={"club": "Home FC", "tactical_awareness": 8.0},
            goalkeeper=[], defence=[centre_back], midfield=[cam], attack=[winger],
            tactics=TacticalSettings(
                identity="possession",
                in_possession={"passing_directness": "short", "build_up": "play_out"},
            ),
        )
        away = SimpleNamespace(manager={"club": "Away FC"}, goalkeeper=[], defence=[], midfield=[], attack=[opposition])
        match = SimpleNamespace(stats=SimpleNamespace(
            home=SimpleNamespace(name="Home FC"), away=SimpleNamespace(name="Away FC"),
        ))
        previous = {
            "ball": {"x": 22.0, "y": 50.0},
            "teams": [
                {"club": "Home FC", "players": [
                    {"id": "201", "name": "Centre Back", "group": "defence", "x": 22.0, "y": 50.0},
                    {"id": "202", "name": "Wide Forward", "group": "attack", "x": 72.0, "y": 15.0},
                    {"id": "203", "name": "Advanced Midfielder", "group": "midfield", "x": 63.0, "y": 50.0},
                ]},
                {"club": "Away FC", "players": [
                    {"id": "204", "name": "Opposition Striker", "group": "attack", "x": 80.0, "y": 50.0},
                ]},
            ],
        }
        snapshot = build_spatial_snapshot(
            match, home, away, "CB", 10.2, previous_snapshot=previous, ball_carrier_id="201",
        )
        players = {player["id"]: player for player in snapshot["teams"][0]["players"]}
        self.assertEqual(players["202"]["movement"], "drop_deeper_support")
        self.assertLess(players["202"]["x"], 72.0)
        self.assertEqual(players["203"]["movement"], "support_run")

    def test_direct_counter_attacking_setup_keeps_wide_forward_advanced(self):
        winger = SimpleNamespace(
            id=211, full_name="Wide Forward", match_position="RW", club="Home FC",
            passing=9.0, vision=9.0, control=9.0, positioning=9.0,
        )
        centre_back = SimpleNamespace(id=212, full_name="Centre Back", match_position="CB", club="Home FC")
        opponent = SimpleNamespace(id=213, full_name="Opposition Striker", match_position="ST", club="Away FC")
        home = SimpleNamespace(
            manager={"club": "Home FC"}, goalkeeper=[], defence=[centre_back], midfield=[], attack=[winger],
            tactics=TacticalSettings(
                identity="counter_attack",
                in_possession={"passing_directness": "direct", "build_up": "long_kick"},
            ),
        )
        away = SimpleNamespace(manager={"club": "Away FC"}, goalkeeper=[], defence=[], midfield=[], attack=[opponent])
        match = SimpleNamespace(stats=SimpleNamespace(
            home=SimpleNamespace(name="Home FC"), away=SimpleNamespace(name="Away FC"),
        ))
        previous = {
            "possession_club": "Home FC", "ball": {"x": 22.0, "y": 50.0},
            "teams": [
                {"club": "Home FC", "players": [
                    {"id": "212", "x": 22.0, "y": 50.0, "group": "defence"},
                    {"id": "211", "x": 72.0, "y": 82.0, "group": "attack"},
                ]},
                {"club": "Away FC", "players": [
                    {"id": "213", "x": 80.0, "y": 50.0, "group": "attack"},
                ]},
            ],
        }
        snapshot = build_spatial_snapshot(
            match, home, away, "CB", 10.2, previous_snapshot=previous, ball_carrier_id="212",
        )
        winger_state = next(player for player in snapshot["teams"][0]["players"] if player["id"] == "211")
        self.assertNotEqual(winger_state["movement"], "drop_deeper_support")

    def test_advanced_midfielder_can_drop_when_no_wide_forward_is_available(self):
        centre_back = SimpleNamespace(id=221, full_name="Centre Back", match_position="CB", club="Home FC")
        cam = SimpleNamespace(
            id=222, full_name="Advanced Midfielder", match_position="CAM", club="Home FC",
            passing=8.0, vision=9.0, control=8.0, positioning=9.0,
        )
        opponent = SimpleNamespace(id=223, full_name="Opposition Striker", match_position="ST", club="Away FC")
        home = SimpleNamespace(
            manager={"club": "Home FC"}, goalkeeper=[], defence=[centre_back], midfield=[cam], attack=[],
            tactics=TacticalSettings(
                identity="positional_play",
                in_possession={"passing_directness": "short", "build_up": "play_out"},
            ),
        )
        away = SimpleNamespace(manager={"club": "Away FC"}, goalkeeper=[], defence=[], midfield=[], attack=[opponent])
        match = SimpleNamespace(stats=SimpleNamespace(
            home=SimpleNamespace(name="Home FC"), away=SimpleNamespace(name="Away FC"),
        ))
        previous = {
            "ball": {"x": 22.0, "y": 50.0},
            "teams": [
                {"club": "Home FC", "players": [
                    {"id": "221", "x": 22.0, "y": 50.0, "group": "defence"},
                    {"id": "222", "x": 63.0, "y": 50.0, "group": "midfield"},
                ]},
                {"club": "Away FC", "players": [
                    {"id": "223", "x": 80.0, "y": 50.0, "group": "attack"},
                ]},
            ],
        }
        snapshot = build_spatial_snapshot(
            match, home, away, "CB", 10.2, previous_snapshot=previous, ball_carrier_id="221",
        )
        cam_state = next(player for player in snapshot["teams"][0]["players"] if player["id"] == "222")
        self.assertEqual(cam_state["movement"], "drop_deeper_support")
        self.assertLess(cam_state["x"], 63.0)

    def test_wide_forward_offers_support_when_ball_is_in_own_half(self):
        centre_back = SimpleNamespace(
            id=231, full_name="Centre Back", match_position="CB", club="Home FC",
            passing=7.0, vision=7.0, control=7.0, positioning=7.0,
        )
        winger = SimpleNamespace(
            id=232, full_name="Wide Forward", match_position="LW", club="Home FC",
            passing=7.0, vision=7.0, control=7.0, positioning=7.0,
        )
        opponent = SimpleNamespace(
            id=233, full_name="Opposition Striker", match_position="ST", club="Away FC",
        )
        home = SimpleNamespace(
            manager={"club": "Home FC"}, goalkeeper=[], defence=[centre_back],
            midfield=[], attack=[winger],
            tactics=TacticalSettings(
                identity="possession",
                in_possession={"passing_directness": "short", "build_up": "play_out"},
            ),
        )
        away = SimpleNamespace(
            manager={"club": "Away FC"}, goalkeeper=[], defence=[], midfield=[],
            attack=[opponent],
        )
        match = SimpleNamespace(stats=SimpleNamespace(
            home=SimpleNamespace(name="Home FC"), away=SimpleNamespace(name="Away FC"),
        ))
        previous = {
            "possession_club": "Home FC",
            "ball": {"x": 28.0, "y": 50.0},
            "teams": [
                {"club": "Home FC", "players": [
                    {"id": "231", "name": "Centre Back", "group": "defence", "x": 43.0, "y": 50.0},
                    {"id": "232", "name": "Wide Forward", "group": "attack", "x": 56.0, "y": 15.0},
                ]},
                {"club": "Away FC", "players": [
                    {"id": "233", "name": "Opposition Striker", "group": "attack", "x": 80.0, "y": 50.0},
                ]},
            ],
        }

        snapshot = build_spatial_snapshot(
            match, home, away, "CDM", 20.2,
            previous_snapshot=previous, ball_carrier_id="231",
        )
        winger_state = next(
            player for player in snapshot["teams"][0]["players"]
            if player["id"] == "232"
        )

        self.assertEqual(winger_state["movement"], "drop_deeper_support")
        self.assertLess(winger_state["x"], 56.0)
        self.assertLess(snapshot["ball"]["x"], 50.0)


    def test_wide_midfielder_moves_into_attacking_channel_when_ball_advances(self):
        midfielder = SimpleNamespace(
            id=301, full_name="Left Midfielder", match_position="LM",
            club="Home FC", positioning=8.5, speed=8.0, stamina=8.0,
            shooting=8.0, finishing=8.0,
        )
        striker = SimpleNamespace(
            id=302, full_name="Striker", match_position="ST", club="Home FC",
            positioning=8.0, speed=8.0,
        )
        defenders = [
            SimpleNamespace(id=303, full_name="Centre Back", match_position="CB", club="Away FC"),
            SimpleNamespace(id=304, full_name="Right Back", match_position="RB", club="Away FC"),
        ]
        home = SimpleNamespace(
            manager={"club": "Home FC"},
            goalkeeper=[], defence=[], midfield=[midfielder], attack=[striker],
            tactics=TacticalSettings(
                in_possession={"attacking_width": "balanced", "tempo": "standard"}
            ),
        )
        home.__dict__["_manager_attacking_risk"] = 0.8
        away = SimpleNamespace(
            manager={"club": "Away FC"},
            goalkeeper=[], defence=defenders, midfield=[], attack=[],
        )
        match = SimpleNamespace(stats=SimpleNamespace(
            home=SimpleNamespace(name="Home FC"),
            away=SimpleNamespace(name="Away FC"),
        ))
        previous = {
            "possession_club": "Home FC",
            "ball": {"x": 75.0, "y": 50.0},
            "teams": [
                {"club": "Home FC", "players": [
                    {"id": "301", "x": 58.0, "y": 18.0, "group": "midfield"},
                    {"id": "302", "x": 82.0, "y": 50.0, "group": "attack"},
                ]},
                {"club": "Away FC", "players": [
                    {"id": "303", "x": 78.0, "y": 42.0, "group": "defence"},
                    {"id": "304", "x": 76.0, "y": 82.0, "group": "defence"},
                ]},
            ],
        }

        snapshot = build_spatial_snapshot(
            match, home, away, "ST", 30.2,
            previous_snapshot=previous, ball_carrier_id="302",
        )
        state = next(
            player for player in snapshot["teams"][0]["players"]
            if player["id"] == "301"
        )
        self.assertEqual(state["movement"], "run_in_behind")
        self.assertGreater(state["x"], 58.0)
        self.assertGreater(state["y"], 18.0)
        self.assertLess(state["y"], 50.0)



    def test_spatial_snapshot_persists_authoritative_state_and_player_context(self):
        player = SimpleNamespace(
            id=301, full_name="Home Striker", match_position="ST",
            club="Home FC", stamina=7.5, speed=8.0,
        )
        opponent = SimpleNamespace(
            id=302, full_name="Away Striker", match_position="ST",
            club="Away FC", stamina=6.0,
        )
        home = SimpleNamespace(
            manager={"club": "Home FC"},
            goalkeeper=[], defence=[], midfield=[], attack=[player],
        )
        away = SimpleNamespace(
            manager={"club": "Away FC"},
            goalkeeper=[], defence=[], midfield=[], attack=[opponent],
        )
        match = SimpleNamespace(
            stats=SimpleNamespace(
                home=SimpleNamespace(name="Home FC"),
                away=SimpleNamespace(name="Away FC"),
            ),
            spatial_state={},
        )

        snapshot = build_spatial_snapshot(match, home, away, "ST", 10.0)
        home_entry = snapshot["teams"][0]["players"][0]

        self.assertIs(match.spatial_state, snapshot)
        self.assertEqual(snapshot["state_version"], 1)
        self.assertEqual(snapshot["active_player_count"], 2)
        self.assertEqual(snapshot["pitch"]["goal_center_y"], 50.0)
        self.assertEqual(snapshot["ball_state"]["mode"], "controlled")
        self.assertEqual(snapshot["ball_state"]["carrier_id"], "301")
        self.assertEqual(home_entry["stamina"], 7.5)
        self.assertEqual(home_entry["fatigue"], 2.5)
        self.assertEqual(home_entry["movement_intent"], "starting_position")
        self.assertEqual(home_entry["vx"], 0.0)
        self.assertEqual(home_entry["vy"], 0.0)

    def test_spatial_state_is_used_when_no_explicit_previous_snapshot_is_passed(self):
        carrier = SimpleNamespace(
            id=311, full_name="Home Striker", match_position="ST",
            club="Home FC", stamina=8.0,
        )
        opponent = SimpleNamespace(
            id=312, full_name="Away Striker", match_position="ST",
            club="Away FC", stamina=8.0,
        )
        home = SimpleNamespace(
            manager={"club": "Home FC"},
            goalkeeper=[], defence=[], midfield=[], attack=[carrier],
        )
        away = SimpleNamespace(
            manager={"club": "Away FC"},
            goalkeeper=[], defence=[], midfield=[], attack=[opponent],
        )
        match = SimpleNamespace(
            stats=SimpleNamespace(
                home=SimpleNamespace(name="Home FC"),
                away=SimpleNamespace(name="Away FC"),
            ),
            spatial_state={},
        )

        kickoff = build_spatial_snapshot(match, home, away, "ST", 10.0)
        next_state = build_spatial_snapshot(match, home, away, "ST", 10.2)
        kickoff_player = kickoff["teams"][0]["players"][0]
        next_player = next_state["teams"][0]["players"][0]

        self.assertGreater(next_player["x"], kickoff_player["x"])
        self.assertGreater(next_player["vx"], 0.0)
        self.assertEqual(next_player["movement"], "carry")
        self.assertIs(match.spatial_state, next_state)


    def test_substitute_enters_from_outgoing_players_last_pitch_position(self):
        outgoing = SimpleNamespace(
            id=401, full_name="Outgoing Striker", match_position="ST",
            club="Home FC", stamina=4.0,
        )
        opponent = SimpleNamespace(
            id=402, full_name="Away Striker", match_position="ST",
            club="Away FC", stamina=8.0,
        )
        home = SimpleNamespace(
            manager={"club": "Home FC"},
            goalkeeper=[], defence=[], midfield=[], attack=[outgoing],
            sub_changes=[],
        )
        away = SimpleNamespace(
            manager={"club": "Away FC"},
            goalkeeper=[], defence=[], midfield=[], attack=[opponent],
        )
        match = SimpleNamespace(
            stats=SimpleNamespace(
                home=SimpleNamespace(name="Home FC"),
                away=SimpleNamespace(name="Away FC"),
            ),
            spatial_state={},
        )

        kickoff = build_spatial_snapshot(match, home, away, "ST", 10.0)
        advanced = build_spatial_snapshot(
            match, home, away, "ST", 10.2, ball_carrier_id="401"
        )
        outgoing_state = advanced["teams"][0]["players"][0]

        incoming = SimpleNamespace(
            id=403, full_name="Incoming Striker", match_position="ST",
            club="Home FC", stamina=9.0,
        )
        home.attack[:] = [incoming]
        home.sub_changes = [
            SimpleNamespace(on="Incoming Striker", off="Outgoing Striker")
        ]
        next_state = build_spatial_snapshot(
            match, home, away, "ST", 10.4, ball_carrier_id="403"
        )
        incoming_state = next_state["teams"][0]["players"][0]

        self.assertEqual(incoming_state["movement"], "substitution_entry")
        self.assertLessEqual(
            distance(
                (outgoing_state["x"], outgoing_state["y"]),
                (incoming_state["x"], incoming_state["y"]),
            ),
            3.0,
        )
        self.assertEqual(incoming_state["id"], "403")
        self.assertEqual(next_state["active_player_count"], 2)
        self.assertEqual(next_state["ball_state"]["carrier_id"], "403")
        self.assertNotIn(
            "401",
            [player["id"] for player in next_state["teams"][0]["players"]],
        )

    def test_formation_role_change_moves_player_towards_new_role_anchor(self):
        midfielder = SimpleNamespace(
            id=411, full_name="Central Midfielder", match_position="CM",
            club="Home FC", stamina=8.0,
        )
        opponent = SimpleNamespace(
            id=412, full_name="Away Striker", match_position="ST",
            club="Away FC", stamina=8.0,
        )
        home = SimpleNamespace(
            manager={"club": "Home FC"},
            goalkeeper=[], defence=[], midfield=[midfielder], attack=[],
        )
        away = SimpleNamespace(
            manager={"club": "Away FC"},
            goalkeeper=[], defence=[], midfield=[], attack=[opponent],
        )
        match = SimpleNamespace(
            stats=SimpleNamespace(
                home=SimpleNamespace(name="Home FC"),
                away=SimpleNamespace(name="Away FC"),
            ),
            spatial_state={},
        )

        first = build_spatial_snapshot(match, home, away, "ST", 20.0)
        old_player = first["teams"][0]["players"][0]
        midfielder.match_position = "CAM"
        shifted = build_spatial_snapshot(match, home, away, "ST", 20.2)
        new_player = shifted["teams"][0]["players"][0]

        self.assertEqual(new_player["movement"], "formation_shift")
        self.assertLess(
            distance(
                (old_player["x"], old_player["y"]),
                (new_player["x"], new_player["y"]),
            ),
            distance(
                (old_player["x"], old_player["y"]),
                role_coordinates("CAM", "midfield"),
            ),
        )


    def test_receiver_scan_selects_open_forward_coordinates_not_preferred_role(self):
        passer = SimpleNamespace(id=1, full_name="Passer", match_position="CM", club="Home FC", vision=8.0)
        forward = SimpleNamespace(id=2, full_name="Forward", match_position="ST", club="Home FC")
        wide = SimpleNamespace(id=3, full_name="Wide Player", match_position="RW", club="Home FC")
        defender = SimpleNamespace(id=4, full_name="Defender", match_position="CB", club="Away FC")
        squad = SimpleNamespace(
            goalkeeper=[], defence=[], midfield=[], attack=[passer, forward, wide],
            manager={"tactical_awareness": 8.0},
            tactics=SimpleNamespace(in_possession=SimpleNamespace(passing_directness="mixed", tempo="standard")),
        )
        timeline = SimpleNamespace(spatial_snapshots=[{
            "teams": [
                {"club": "Home FC", "attacks_right": True, "players": [
                    {"id": "1", "x": 40.0, "y": 50.0},
                    {"id": "2", "x": 68.0, "y": 50.0, "movement": "run_in_behind"},
                    {"id": "3", "x": 48.0, "y": 82.0},
                ]},
                {"club": "Away FC", "players": [
                    {"id": "4", "x": 54.0, "y": 50.0},
                ]},
            ]
        }])

        selected_role = spatial_receiver_role(squad, passer, "RW", timeline)
        self.assertEqual(selected_role, "RW")
        self.assertEqual(consume_spatial_receiver_id(timeline), "3")
        self.assertEqual(timeline.__dict__["_spatial_selected_pass_target"]["receiver_id"], "3")

    def test_receiver_scan_can_recycle_backwards_when_forward_lane_is_blocked(self):
        passer = SimpleNamespace(id=11, full_name="Passer", match_position="CM", club="Home FC", vision=7.0)
        forward = SimpleNamespace(id=12, full_name="Forward", match_position="ST", club="Home FC")
        support = SimpleNamespace(id=13, full_name="Support", match_position="CB", club="Home FC")
        blockers = [
            SimpleNamespace(id=14, full_name="Blocker A", match_position="CB", club="Away FC"),
            SimpleNamespace(id=15, full_name="Blocker B", match_position="CB", club="Away FC"),
        ]
        squad = SimpleNamespace(
            goalkeeper=[], defence=[support], midfield=[], attack=[passer, forward],
            manager={"tactical_awareness": 7.0},
            tactics=SimpleNamespace(in_possession=SimpleNamespace(passing_directness="short", tempo="slow")),
        )
        timeline = SimpleNamespace(spatial_snapshots=[{
            "teams": [
                {"club": "Home FC", "attacks_right": True, "players": [
                    {"id": "11", "x": 55.0, "y": 50.0},
                    {"id": "12", "x": 78.0, "y": 50.0},
                    {"id": "13", "x": 43.0, "y": 72.0},
                ]},
                {"club": "Away FC", "players": [
                    {"id": "14", "x": 65.0, "y": 49.0},
                    {"id": "15", "x": 68.0, "y": 51.0},
                ]},
            ]
        }])

        spatial_receiver_role(squad, passer, "ST", timeline)
        self.assertEqual(consume_spatial_receiver_id(timeline), "13")

    def test_carry_destination_selects_open_diagonal_lane(self):
        from game.match_engine.spatial import _best_carry_destination
        snapshot = {
            "teams": [
                {"club": "Home FC", "players": [
                    {"id": "1", "x": 40.0, "y": 50.0},
                    {"id": "2", "x": 42.0, "y": 75.0},
                ]},
                {"club": "Away FC", "players": [
                    {"id": "3", "x": 47.0, "y": 50.0},
                    {"id": "4", "x": 50.0, "y": 53.0},
                ]},
            ]
        }
        target = _best_carry_destination(snapshot, (40.0, 50.0), "Home FC", 1.0)
        self.assertGreater(target[0], 40.0)
        self.assertNotAlmostEqual(target[1], 50.0)
        self.assertGreaterEqual(target[1], 0.0)
        self.assertLessEqual(target[1], 100.0)

    def test_carry_destination_respects_opposite_attacking_direction(self):
        from game.match_engine.spatial import _best_carry_destination
        snapshot = {
            "teams": [
                {"club": "Away FC", "players": []},
                {"club": "Home FC", "players": []},
            ]
        }
        target = _best_carry_destination(snapshot, (60.0, 40.0), "Home FC", -1.0)
        self.assertLess(target[0], 60.0)


    def test_off_ball_player_moves_towards_open_receiving_coordinate(self):
        entry = {
            "id": "1",
            "anchor": (50.0, 50.0),
            "previous": (50.0, 50.0),
        }
        teammates = [
            {"id": "1", "previous": (50.0, 50.0)},
            {"id": "2", "previous": (58.0, 50.0)},
        ]
        opponents = [
            {"x": 57.0, "y": 50.0},
            {"x": 59.0, "y": 53.0},
        ]
        target = _off_ball_support_target(
            entry, (54.0, 50.0), 1.0, teammates, opponents,
            {"attacking_width": "balanced"},
        )
        self.assertNotEqual(target, entry["anchor"])
        self.assertGreaterEqual(target[0], 47.0)
        self.assertLessEqual(target[0], 63.0)


    def test_off_ball_support_avoids_already_reserved_teammate_lane(self):
        entry = {
            "id": "1",
            "anchor": (55.0, 50.0),
            "previous": (55.0, 50.0),
        }
        teammates = [
            {"id": "1", "previous": (55.0, 50.0)},
            {"id": "2", "previous": (60.0, 40.0)},
        ]
        opponents = [{"x": 70.0, "y": 50.0}]
        reserved = [(55.0, 37.0)]
        target = _off_ball_support_target(
            entry, (55.0, 50.0), 1.0, teammates, opponents,
            {"attacking_width": "balanced"}, reserved_targets=reserved,
        )
        self.assertGreater(distance(target, reserved[0]), 5.0)

    def test_defensive_compactness_pulls_lines_towards_ball_and_centralises_width(self):
        anchor = (30.0, 20.0)
        target = _compact_defensive_anchor(
            anchor, (70.0, 80.0), "midfield", "narrow"
        )
        self.assertGreater(target[0], anchor[0])
        self.assertGreater(target[1], anchor[1])
        self.assertLess(abs(target[1] - 50.0), abs(anchor[1] - 50.0))


    def test_cam_roam_target_can_find_a_wide_receiving_lane(self):
        cam = SimpleNamespace(
            vision=9.0, positioning=9.0, passing=9.0,
            dribbling=8.0, shooting=7.0, speed=8.0,
        )
        entry = {
            "id": "cam", "player": cam, "position": "CAM",
            "anchor": (63.0, 50.0), "previous": (63.0, 50.0),
        }
        teammates = [{"id": "cam", "previous": (63.0, 50.0)}]
        opponents = [
            {"x": 72.0, "y": 38.0},
            {"x": 74.0, "y": 62.0},
            {"x": 68.0, "y": 50.0},
        ]
        target = _roaming_cam_target(
            entry, (58.0, 50.0), 1.0, teammates, opponents,
            {"passing_directness": "mixed"},
        )
        self.assertNotEqual(target, entry["anchor"])
        self.assertTrue(target[1] <= 36.0 or target[1] >= 64.0)

    def test_cam_defaults_to_roam_and_off_ball_movement_costs_stamina(self):
        carrier = SimpleNamespace(
            id=501, full_name="Central Midfielder", match_position="CM",
            club="Home FC", stamina=10.0, fitness=6.0,
        )
        cam = SimpleNamespace(
            id=502, full_name="Attacking Midfielder", match_position="CAM",
            club="Home FC", stamina=10.0, fitness=6.0, vision=9.0,
            positioning=9.0, passing=9.0, dribbling=8.0, shooting=7.0,
            speed=8.0,
        )
        defenders = [
            SimpleNamespace(id=503, full_name="Centre Back", match_position="CB", club="Away FC"),
            SimpleNamespace(id=504, full_name="Right Back", match_position="RB", club="Away FC"),
        ]
        home = SimpleNamespace(
            manager={"club": "Home FC"}, goalkeeper=[], defence=[],
            midfield=[carrier, cam], attack=[],
        )
        away = SimpleNamespace(
            manager={"club": "Away FC"}, goalkeeper=[], defence=defenders,
            midfield=[], attack=[],
        )
        match = SimpleNamespace(stats=SimpleNamespace(
            home=SimpleNamespace(name="Home FC"),
            away=SimpleNamespace(name="Away FC"),
        ))
        previous = {
            "minute": 10.0,
            "possession_club": "Home FC",
            "ball": {"x": 55.0, "y": 50.0},
            "teams": [
                {"club": "Home FC", "players": [
                    {"id": "501", "name": "Central Midfielder", "x": 55.0, "y": 50.0, "group": "midfield", "position": "CM"},
                    {"id": "502", "name": "Attacking Midfielder", "x": 63.0, "y": 50.0, "group": "midfield", "position": "CAM"},
                ]},
                {"club": "Away FC", "players": [
                    {"id": "503", "name": "Centre Back", "x": 78.0, "y": 38.0, "group": "defence"},
                    {"id": "504", "name": "Right Back", "x": 78.0, "y": 62.0, "group": "defence"},
                ]},
            ],
        }
        snapshot = build_spatial_snapshot(
            match, home, away, "CM", 10.2,
            previous_snapshot=previous, ball_carrier_id="501",
        )
        cam_state = next(
            player for player in snapshot["teams"][0]["players"]
            if player["id"] == "502"
        )
        self.assertEqual(cam_state["movement"], "roaming_support")
        self.assertLess(cam.stamina, 10.0)


if __name__ == "__main__":
    unittest.main()

