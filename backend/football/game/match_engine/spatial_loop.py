"""Central fixed-tick match progression loop.

This runner is intentionally a small orchestration layer over
SpatialSimulation. It owns progression between ticks; decision and interaction
rules remain injected so legacy football rules can be migrated independently.
"""

from game.match_engine.spatial_simulation import SpatialSimulation


class SpatialMatchLoop:
    def __init__(self, tick_seconds=0.1, default_player_speed=6.0):
        self.simulation = SpatialSimulation(
            tick_seconds=tick_seconds,
            default_player_speed=default_player_speed,
        )

    def run(self, state, decide, resolve=None, record=None,
            max_ticks=None, stop_when=None):
        """Run ticks until the stop predicate succeeds or max_ticks is reached.

        At least one stopping condition is required to prevent an accidental
        unbounded simulation. Returns the final state and events in tick order.
        """
        if max_ticks is None and stop_when is None:
            raise ValueError("max_ticks or stop_when is required")
        if max_ticks is not None and int(max_ticks) < 0:
            raise ValueError("max_ticks cannot be negative")

        current = state
        all_events = []
        ticks_run = 0
        while (max_ticks is None or ticks_run < int(max_ticks)):
            if stop_when is not None and stop_when(current):
                break
            current, events = self.simulation.tick(
                current, decide, resolve=resolve, record=record
            )
            all_events.extend(events)
            ticks_run += 1
        return current, all_events
