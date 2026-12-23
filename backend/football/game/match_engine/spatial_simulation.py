"""Fixed-tick spatial simulation primitives used during engine migration.

This module does not replace the legacy match action resolvers. It provides a
phase boundary that can be connected incrementally while preserving the
existing public match_engine interface.
"""

from copy import deepcopy

from game.match_engine.spatial import clamp_point, move_towards


class SpatialSimulation:
    """Advance a serializable shared pitch state in fixed simulation ticks.

    The decision callback receives a copy of the pre-tick state and returns
    player targets and optional ball velocity. All player movement is applied
    together. A controlled ball follows its carrier; a loose ball advances
    independently. Interactions run after movement and return event records.
    Coordinates use the normalized 0..100 pitch scale; velocities are pitch
    units per second.
    """

    def __init__(self, tick_seconds=0.1, default_player_speed=6.0):
        if float(tick_seconds) <= 0:
            raise ValueError("tick_seconds must be greater than zero")
        self.tick_seconds = float(tick_seconds)
        self.default_player_speed = float(default_player_speed)

    @staticmethod
    def _players(state):
        for team in state.get("teams", []):
            for player in team.get("players", []):
                yield player

    def tick(self, state, decide, resolve=None, record=None):
        """Run decision, movement, ball, interaction, and event phases once."""
        live_state = deepcopy(state)
        intents = decide(deepcopy(live_state)) or {}
        player_intents = intents.get("players", {}) or {}

        # Every decision uses the pre-movement state, so iteration order cannot
        # make a later player react to a teammate's already-updated position.
        for player in self._players(live_state):
            intent = player_intents.get(str(player.get("id")), {})
            target = intent.get("target")
            if target is None:
                continue
            start = (player.get("x", 50.0), player.get("y", 50.0))
            speed = max(0.0, float(intent.get(
                "max_speed", player.get("max_speed", self.default_player_speed)
            )))
            player["x"], player["y"] = move_towards(
                start, target, speed * self.tick_seconds
            )
            player["movement_intent"] = intent.get("movement", "tick_movement")

        ball = live_state.setdefault("ball", {})
        ball_state = live_state.setdefault("ball_state", {})
        mode = ball_state.get("mode", ball.get("mode", "controlled"))
        carrier_id = ball_state.get("carrier_id", ball.get("carrier_id"))

        if mode == "controlled" and carrier_id is not None:
            carrier = next(
                (player for player in self._players(live_state)
                 if str(player.get("id")) == str(carrier_id)),
                None,
            )
            if carrier is not None:
                ball["x"], ball["y"] = carrier["x"], carrier["y"]
        else:
            ball_intent = intents.get("ball", {}) or {}
            velocity = ball_intent.get(
                "velocity", (ball_state.get("vx", 0.0), ball_state.get("vy", 0.0))
            )
            vx, vy = float(velocity[0]), float(velocity[1])
            ball["x"], ball["y"] = clamp_point((
                float(ball.get("x", 50.0)) + vx * self.tick_seconds,
                float(ball.get("y", 50.0)) + vy * self.tick_seconds,
            ))
            ball_state.update({
                "mode": "loose", "vx": vx, "vy": vy, "carrier_id": None,
            })

        events = (resolve(live_state, intents) or []) if resolve else []
        live_state["simulation_time"] = round(
            float(live_state.get("simulation_time", 0.0)) + self.tick_seconds, 6
        )
        live_state["tick"] = int(live_state.get("tick", 0)) + 1
        if record is not None:
            record(live_state, events)
        return live_state, events
