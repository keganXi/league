from types import SimpleNamespace
import unittest

from game.match_engine.spatial_ball import resolve_spatial_pass_flight
from game.match_engine.spatial_simulation import resolve_spatial_carrier_duel


def _player(identity, speed=6.0, position="CM"):
    return SimpleNamespace(
        id=identity, speed=speed, passing=7.0, vision=7.0,
        control=7.0, first_touch=7.0, interceptions=7.0,
        jumping=6.0, heading=6.0, positioning=6.0,
        tackling=6.0, aggression=5.0, dribbling=6.0,
        strength=6.0, position=position,
    )


def _match(defender_point=(50.0, 80.0)):
    passer = _player("passer")
    receiver = _player("receiver", speed=8.0)
    defender = _player("defender", position="CB")
    home_squad = SimpleNamespace(
        goalkeeper=[], defence=[], midfield=[passer, receiver], attack=[]
    )
    away_squad = SimpleNamespace(
        goalkeeper=[], defence=[defender], midfield=[], attack=[]
    )
    home = SimpleNamespace(name="Home", squad=home_squad)
    away = SimpleNamespace(name="Away", squad=away_squad)
    state = {
        "possession_club": "Home",
        "ball": {"x": 20.0, "y": 50.0},
        "ball_state": {"mode": "controlled", "carrier_id": "passer"},
        "teams": [
            {"club": "Home", "attacks_right": True, "players": [
                {"id": "passer", "x": 20.0, "y": 50.0, "position": "CM",
                 "speed": 6.0, "control": 7.0},
                {"id": "receiver", "x": 80.0, "y": 50.0, "position": "ST",
                 "speed": 8.0, "control": 8.0, "first_touch": 8.0},
            ]},
            {"club": "Away", "attacks_right": False, "players": [
                {"id": "defender", "x": defender_point[0], "y": defender_point[1],
                 "position": "CB", "speed": 6.0, "control": 6.0,
                 "first_touch": 6.0, "interceptions": 8.0,
                 "tackling": 7.0, "positioning": 7.0},
            ]},
        ],
    }
    return SimpleNamespace(
        stats=SimpleNamespace(home=home, away=away),
        spatial_state=state,
        spatial_snapshots=[],
    )


class SpatialPassActionIntegrationTests(unittest.TestCase):
    def test_clear_pass_reaches_selected_receiver(self):
        match = _match()
        result = resolve_spatial_pass_flight(
            match, "passer", "receiver", pass_type="pass"
        )
        self.assertIsNone(result)
        self.assertEqual(match.spatial_state["ball_state"]["mode"], "controlled")
        self.assertEqual(
            match.spatial_state["ball_state"]["carrier_id"], "receiver"
        )

    def test_defender_intercepts_actual_pass_path(self):
        match = _match(defender_point=(50.0, 50.8))
        result = resolve_spatial_pass_flight(
            match, "passer", "receiver", pass_type="pass"
        )
        self.assertIsNotNone(result)
        self.assertEqual(result["id"], "defender")
        self.assertEqual(match.spatial_state["ball_state"]["carrier_id"], "defender")


    def test_production_carrier_duel_emits_spatial_tackle(self):
        match = _match(defender_point=(21.0, 50.0))
        state = match.spatial_state
        state["ball"] = {"x": 20.0, "y": 50.0}
        state["ball_state"] = {
            "mode": "controlled", "carrier_id": "passer",
        }
        state["teams"][0]["players"][0].update({
            "control": 1.0, "dribbling": 1.0, "strength": 1.0,
        })
        state["teams"][1]["players"][0].update({
            "tackling": 10.0, "positioning": 10.0,
            "aggression": 10.0,
        })
        match.stats.home.squad.midfield[0].control = 1.0
        match.stats.home.squad.midfield[0].dribbling = 1.0
        match.stats.home.squad.midfield[0].strength = 1.0
        match.stats.away.squad.defence[0].tackling = 10.0
        match.stats.away.squad.defence[0].positioning = 10.0
        match.stats.away.squad.defence[0].aggression = 10.0
        events = resolve_spatial_carrier_duel(match)
        tackle = next(
            (event for event in events if event["type"] == "tackle_won"),
            None,
        )
        self.assertIsNotNone(tackle)
        self.assertEqual(tackle["player_id"], "defender")
        self.assertEqual(
            match.spatial_state["ball_state"]["carrier_id"], "defender"
        )

    def test_through_ball_moves_receiver_into_space(self):
        match = _match()
        result = resolve_spatial_pass_flight(
            match, "passer", "receiver", pass_type="through"
        )
        self.assertIsNone(result)
        receiver = next(
            player
            for team in match.spatial_state["teams"]
            for player in team["players"]
            if player["id"] == "receiver"
        )
        self.assertGreater(receiver["x"], 80.0)
        self.assertEqual(
            match.spatial_state["ball_state"]["carrier_id"], "receiver"
        )


if __name__ == "__main__":
    unittest.main()
