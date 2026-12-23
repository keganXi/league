"""Central fixed-tick match progression loop.

The loop can run generic spatial states or adapt the existing football
positioning/tactical movement builder into fixed-tick player intents. Legacy
action resolution remains a separate compatibility path during migration.
"""

from copy import deepcopy

from game.match_engine.spatial import build_spatial_snapshot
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
        while max_ticks is None or ticks_run < int(max_ticks):
            if stop_when is not None and stop_when(current):
                break
            current, events = self.simulation.tick(
                current, decide, resolve=resolve, record=record
            )
            all_events.extend(events)
            ticks_run += 1
        return current, all_events

    def tick_match(
        self, match, team_a, team_b, ball_to, minute, through_ball=False,
        ball_carrier_id=None, pass_from_player_id=None, target_player_id=None,
        pass_type=None, interception=None, resolve=None, record=None,
        snapshot_builder=None,
    ):
        """Advance one match tick using the established tactical positioning.

        The spatial snapshot builder still determines role anchors, compactness,
        pressing, marking, support runs, and transition movement. The tick
        applies those proposed positions with a player-speed time limit.
        """
        builder = snapshot_builder or build_spatial_snapshot
        current = getattr(match, "spatial_state", None) or {}
        if not current:
            history = getattr(match, "spatial_snapshots", []) or []
            current = history[-1] if history else {}

        if not current:
            current = builder(
                match, team_a, team_b, ball_to, minute,
                through_ball=through_ball,
                previous_snapshot={},
                ball_carrier_id=ball_carrier_id,
                pass_from_player_id=pass_from_player_id,
                target_player_id=target_player_id,
                pass_type=pass_type,
                interception=interception,
            )

        player_objects = {}
        for squad in (team_a, team_b):
            for group in ("goalkeeper", "defence", "midfield", "attack"):
                for player in getattr(squad, group, []) or []:
                    identity = getattr(player, "id", None)
                    if identity is not None:
                        player_objects[str(identity)] = player

        def decide(previous_state):
            proposed = builder(
                match, team_a, team_b, ball_to, minute,
                through_ball=through_ball,
                previous_snapshot=previous_state,
                pass_from_player_id=pass_from_player_id,
                target_player_id=target_player_id,
                ball_carrier_id=ball_carrier_id,
                pass_type=pass_type,
                interception=interception,
            )
            old_players = {
                str(player.get("id")): player
                for team in previous_state.get("teams", [])
                for player in team.get("players", [])
            }
            proposed_positions = {
                str(player.get("id")): (player.get("x", 50.0), player.get("y", 50.0))
                for team in proposed.get("teams", [])
                for player in team.get("players", [])
            }
            refreshed_teams = deepcopy(proposed.get("teams", []))
            player_intents = {}
            for team in refreshed_teams:
                for player in team.get("players", []):
                    identity = str(player.get("id"))
                    previous = old_players.get(identity)
                    if previous:
                        player["x"], player["y"] = previous["x"], previous["y"]
                        if "tackle_cooldown" in previous:
                            player["tackle_cooldown"] = previous["tackle_cooldown"]
                    source = player_objects.get(identity)
                    player_speed = (
                        float(getattr(source, "speed", 5.0) or 0.0)
                        if source else 5.0
                    )
                    if source is not None:
                        for attribute in (
                            "passing", "vision", "shooting", "tackling", "positioning", "aggression", "control",
                            "dribbling", "strength", "first_touch", "interceptions",
                        ):
                            value = getattr(source, attribute, None)
                            if value is not None:
                                player[attribute] = float(value)
                    player["speed"] = player_speed
                    player_intents[identity] = {
                        "target": proposed_positions.get(
                            identity, (player["x"], player["y"])
                        ),
                        "max_speed": max(2.0, 4.0 + (player_speed * 0.6)),
                        "movement": player.get(
                            "movement_intent", player.get("movement", "tick_movement")
                        ),
                    }

            metadata = {
                key: deepcopy(value)
                for key, value in proposed.items()
                if key not in ("teams", "ball", "ball_state", "simulation_time", "tick")
            }
            metadata["teams"] = refreshed_teams
            metadata["ball_state"] = deepcopy(proposed.get("ball_state", {}))
            # Preserve the old ball point for loose-ball travel. Controlled
            # possession is attached to the carrier after player movement.
            metadata["ball"] = deepcopy(
                previous_state.get("ball", proposed.get("ball", {}))
            )
            return {"players": player_intents, "state_updates": metadata}

        updated, events = self.simulation.tick(
            current, decide, resolve=resolve, record=record
        )
        try:
            match.spatial_state = updated
        except (AttributeError, TypeError):
            if hasattr(match, "__dict__"):
                match.__dict__["spatial_state"] = updated
        return updated, events
