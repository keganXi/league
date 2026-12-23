"""Iterative and fixed-tick control-flow primitives for match simulation.

The legacy action driver remains available while match rules are migrated.
SpatialSimulation provides the next architectural boundary: one shared pitch
state is read by every player's decision phase, all movement is applied
together, the ball advances independently when loose, and interactions/events
are processed before the next tick.
"""

from copy import deepcopy

from game.match_engine.spatial import clamp_point, move_towards


class _EngineTransition:
    """A request to execute the next legacy match-engine step with new arguments."""

    __slots__ = ("args", "kwargs")

    def __init__(self, *args, **kwargs):
        self.args = args
        self.kwargs = kwargs


def _run_engine_steps(step, *args, **kwargs):
    """Execute legacy action transitions iteratively until a result is returned."""
    while True:
        result = step(*args, **kwargs)
        if not isinstance(result, _EngineTransition):
            return result
        args = result.args
        kwargs = result.kwargs


class SpatialSimulation:
    """Advance a serializable pitch state in fixed, ordered simulation ticks.

    Decision callbacks receive the same pre-tick snapshot, preventing player
    iteration order from changing what teammates can observe. They return:
      {"players": {player_id: {"target": (x, y), "max_speed": units_per_second}},
       "ball": {"velocity": (vx, vy)}}

    Interaction callbacks run after all player and ball movement. They may
    mutate the live state and return event dictionaries. The recorder receives
    those events once per tick. This class is deliberately independent of the
    legacy action resolvers so the two systems can coexist during migration.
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
        """Run one complete fixed tick and return the updated state and events."""
        live_state = deepcopy(state)
        decision_view = deepcopy(live_state)
        intents = decide(decision_view) or {}
        player_intents = intents.get("players", {}) or {}

        # Decide from one shared snapshot, then apply every player's movement.
        for player in self._players(live_state):
            intent = player_intents.get(str(player.get("id")), {})
            target = intent.get("target")
            if target is None:
                continue
            start = (player.get("x", 50.0), player.get("y", 50.0))
            speed = max(0.0, float(intent.get("max_speed", player.get(
                "max_speed", self.default_player_speed
            ))))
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
                "mode": "loose",
                "vx": vx,
                "vy": vy,
                "carrier_id": None,
            })

        events = []
        if resolve is not None:
            events = resolve(live_state, intents) or []
        live_state["simulation_time"] = round(
            float(live_state.get("simulation_time", 0.0)) + self.tick_seconds, 6
        )
        live_state["tick"] = int(live_state.get("tick", 0)) + 1
        if record is not None:
            record(live_state, events)
        return live_state, events
