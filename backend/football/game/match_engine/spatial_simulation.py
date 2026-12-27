"""Fixed-tick spatial simulation primitives used during engine migration.

This module does not replace the legacy match action resolvers. It provides a
phase boundary that can be connected incrementally while preserving the
existing public match_engine interface.
"""

from copy import deepcopy

from game.match_engine.spatial import clamp_point, distance, move_towards


def _attribute(player, name, default=5.0):
    value = float(player.get(name, default) or 0.0)
    if value > 10.0:
        value /= 10.0
    return max(0.0, min(10.0, value))


def resolve_spatial_interactions(state, intents=None):
    """Resolve loose-ball claims and close-range tackles from live geometry.

    This runs after simultaneous player movement and ball travel. Outcomes are
    deterministic for a given state so fixed-tick simulations are reproducible.
    """
    teams = state.get("teams", [])
    if len(teams) < 2:
        return []
    players = [
        (team, player) for team in teams
        for player in team.get("players", [])
    ]
    ball = state.setdefault("ball", {})
    ball_state = state.setdefault("ball_state", {})
    mode = ball_state.get("mode", ball.get("mode", "controlled"))
    carrier_id = ball_state.get("carrier_id", ball.get("carrier_id"))
    ball_point = (float(ball.get("x", 50.0)), float(ball.get("y", 50.0)))
    travel_start = ball.get("travel_start", ball_point)
    travel_start = (float(travel_start[0]), float(travel_start[1]))
    travel_end = ball_point
    segment_length_sq = max(
        0.0001,
        (travel_end[0] - travel_start[0]) ** 2
        + (travel_end[1] - travel_start[1]) ** 2,
    )
    tick_seconds = float(state.get("tick_seconds", 0.1) or 0.1)
    events = []

    if mode in ("dead", "out_of_play"):
        return events

    if mode != "controlled" or carrier_id is None:
        eligible = []
        for team, player in players:
            player_point = (
                float(player.get("x", 50.0)), float(player.get("y", 50.0))
            )
            endpoint_distance = distance(player_point, ball_point)
            progress = (
                (player_point[0] - travel_start[0]) * (travel_end[0] - travel_start[0])
                + (player_point[1] - travel_start[1]) * (travel_end[1] - travel_start[1])
            ) / segment_length_sq
            progress = max(0.0, min(1.0, progress))
            closest_point = (
                travel_start[0] + (travel_end[0] - travel_start[0]) * progress,
                travel_start[1] + (travel_end[1] - travel_start[1]) * progress,
            )
            path_distance = distance(player_point, closest_point)
            is_path_interception = (
                distance(travel_start, travel_end) > 0.05
                and 0.04 <= progress <= 0.96
                and path_distance <= 1.15
            )
            separation = min(endpoint_distance, path_distance) if is_path_interception else endpoint_distance
            ball_height = float(ball.get("z", 0.0) or 0.0)
            aerial_reach = (
                _attribute(player, "jumping") * 0.45
                + _attribute(player, "heading") * 0.35
                + _attribute(player, "positioning") * 0.20
            )
            in_aerial_reach = ball_height <= 1.0 or (
                aerial_reach >= ball_height and separation <= 2.0
            )
            if (endpoint_distance <= 1.25 or is_path_interception) and in_aerial_reach:
                control = _attribute(player, "control")
                technique = _attribute(player, "first_touch", control)
                aerial_bonus = aerial_reach * 0.12 if ball_height > 1.0 else 0.0
                score = (control * 0.55) + (technique * 0.25) + aerial_bonus - separation
                eligible.append((score, -separation, team, player, is_path_interception))
        if eligible:
            eligible.sort(key=lambda item: (item[0], item[1]), reverse=True)
            _, _, team, player, path_contact = eligible[0]
            flight_action = ball_state.get("action")
            flight_passer_id = ball_state.get("passer_id")
            flight_receiver_id = ball_state.get("intended_receiver_id")
            intercepted = (
                state.get("possession_club") is not None
                and team.get("club") != state.get("possession_club")
                and (
                    path_contact
                    or flight_action in ("pass", "through", "cross")
                )
            )
            # A defender can glance an aerial cross behind while attempting
            # to clear it. Resolve this at the contact point so the corner is
            # awarded from a real defensive touch, not inferred possession.
            if (
                flight_action == "cross"
                and intercepted
                and path_contact
                and ball_height >= 3.5
            ):
                attacking_team = next(
                    (candidate for candidate in teams
                     if candidate.get("club") == state.get("possession_club")),
                    None,
                )
                attacks_right = bool(
                    (attacking_team or {}).get("attacks_right", True)
                )
                goal_x = 100.0 if attacks_right else 0.0
                goal_distance = (
                    goal_x - float(player.get("x", goal_x))
                    if attacks_right
                    else float(player.get("x", goal_x)) - goal_x
                )
                deflection_score = (
                    ball_height * 0.18
                    + max(0.0, 5.5 - _attribute(player, "heading")) * 0.30
                    + max(0.0, 5.5 - _attribute(player, "control")) * 0.20
                )
                if goal_distance <= 18.0 and deflection_score >= 1.6:
                    from game.match_engine.spatial_ball import _goal_line_restart
                    state["last_touch_club"] = team.get("club")
                    state["possession_club"] = team.get("club")
                    deflected_y = 0.0 if ball_point[1] <= 50.0 else 100.0
                    restart_event = _goal_line_restart(
                        state, ball, ball_state, goal_x, deflected_y
                    )
                    if restart_event:
                        return [{
                            "type": "cross_deflected",
                            "player_id": str(player.get("id")),
                            "club": team.get("club"),
                            "x": goal_x, "y": deflected_y,
                        }, restart_event]
            carrier_id = str(player.get("id"))
            ball_state.update({
                "mode": "controlled", "carrier_id": carrier_id,
                "vx": 0.0, "vy": 0.0, "action": None,
                "passer_id": None, "intended_receiver_id": None,
            })
            ball.update({"mode": "controlled", "carrier_id": carrier_id, "x": player["x"], "y": player["y"]})
            state["possession_club"] = team.get("club")
            state["last_touch_club"] = team.get("club")
            events.append({
                "type": "ball_interception" if intercepted else "ball_recovery",
                "player_id": carrier_id, "club": team.get("club"),
                "passer_id": flight_passer_id,
                "intended_receiver_id": flight_receiver_id,
                "action": flight_action,
                "x": player["x"], "y": player["y"],
            })
        return events

    carrier_pair = next(((team, player) for team, player in players if str(player.get("id")) == str(carrier_id)), None)
    if carrier_pair is None:
        ball_state.update({"mode": "loose", "carrier_id": None})
        ball.update({"mode": "loose", "carrier_id": None})
        return events
    attacking_team, carrier = carrier_pair
    carrier_point = (float(carrier.get("x", 50.0)), float(carrier.get("y", 50.0)))
    ball.update({"x": carrier_point[0], "y": carrier_point[1]})
    ball_state.update({"mode": "controlled", "carrier_id": str(carrier_id)})

    defenders = []
    for team, defender in players:
        if team is attacking_team:
            continue
        point = (float(defender.get("x", 50.0)), float(defender.get("y", 50.0)))
        separation = distance(point, carrier_point)
        if separation > 1.65:
            defender["tackle_cooldown"] = max(0.0, float(defender.get("tackle_cooldown", 0.0)) - tick_seconds)
            continue
        cooldown = max(0.0, float(defender.get("tackle_cooldown", 0.0)))
        if cooldown > 0.0:
            defender["tackle_cooldown"] = max(0.0, cooldown - tick_seconds)
            continue
        vx, vy = float(defender.get("vx", 0.0)), float(defender.get("vy", 0.0))
        dx, dy = carrier_point[0] - point[0], carrier_point[1] - point[1]
        approach = max(-1.0, min(1.0, (vx * dx + vy * dy) / max(0.001, separation * 8.0)))
        tackling = _attribute(defender, "tackling")
        positioning = _attribute(defender, "positioning")
        aggression = _attribute(defender, "aggression")
        defending_score = tackling * 0.48 + positioning * 0.22 + aggression * 0.12 + approach * 1.8 - separation * 1.1
        carrier_score = _attribute(carrier, "control") * 0.36 + _attribute(carrier, "dribbling") * 0.34 + _attribute(carrier, "strength") * 0.12
        margin = defending_score - carrier_score
        # A challenge is only attempted at close range. A defender needs a
        # meaningful technical/positional edge; merely standing nearby is not
        # enough to create constant turnovers.
        if margin >= 0.8:
            defenders.append((margin, -separation, team, defender))

    if defenders:
        defenders.sort(key=lambda item: (item[0], item[1]), reverse=True)
        margin, _, winning_team, tackler = defenders[0]
        old_carrier_id = str(carrier_id)
        new_carrier_id = str(tackler.get("id"))
        tackler["tackle_cooldown"] = 0.8
        ball_state.update({"mode": "controlled", "carrier_id": new_carrier_id, "vx": 0.0, "vy": 0.0})
        ball.update({"mode": "controlled", "carrier_id": new_carrier_id, "x": tackler["x"], "y": tackler["y"]})
        state["possession_club"] = winning_team.get("club")
        state["last_touch_club"] = winning_team.get("club")
        events.append({"type": "tackle_won", "player_id": new_carrier_id, "club": winning_team.get("club"), "dispossessed_player_id": old_carrier_id, "x": tackler["x"], "y": tackler["y"], "margin": round(margin, 3)})
    return events



class SpatialSimulation:
    """Advance a serializable shared pitch state in fixed simulation ticks."""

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
        live_state.update(deepcopy(intents.get("state_updates", {}) or {}))
        player_intents = intents.get("players", {}) or {}

        # Materialize the players once for this tick. The same ordered list
        # drives movement, and the lookup avoids rescanning both teams to find
        # the carrier later in the ball phase.
        players = list(self._players(live_state))

        # Decisions are collected from one pre-movement snapshot; all targets
        # are then applied in the same movement phase.
        for player in players:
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
            player["movement_intent"] = intent.get(
                "movement", player.get("movement_intent", "tick_movement")
            )

        ball = live_state.setdefault("ball", {})
        ball_state = live_state.setdefault("ball_state", {})
        mode = ball_state.get("mode", ball.get("mode", "controlled"))
        carrier_id = ball_state.get("carrier_id", ball.get("carrier_id"))

        ball_intent = intents.get("ball", {}) or {}
        players_by_id = {}
        for player in players:
            players_by_id.setdefault(str(player.get("id")), player)

        if ball_state.get("mode") == "in_flight":
            pass
        elif mode == "controlled" and carrier_id is not None and ball_intent.get("target") is not None:
            carrier = players_by_id.get(str(carrier_id))
            if carrier is not None:
                # Release from the carrier's post-movement coordinates for
                # this tick, not from the previous tick's ball position.
                ball["x"], ball["y"] = carrier["x"], carrier["y"]
                from game.match_engine.spatial_ball import start_ball_flight
                start_ball_flight(
                    live_state,
                    target=ball_intent["target"],
                    speed=ball_intent.get("speed", 24.0),
                    flight_type=ball_intent.get("flight_type", "ground"),
                    action=ball_intent.get("action", "pass"),
                    passer_id=carrier_id,
                    intended_receiver_id=ball_intent.get("receiver_id"),
                    peak_height=ball_intent.get("peak_height", 5.0),
                )
                mode = "in_flight"
                carrier_id = None
            else:
                ball_state.update({"mode": "loose", "carrier_id": None})
        elif mode == "controlled" and carrier_id is not None:
            carrier = players_by_id.get(str(carrier_id))
            if carrier is not None:
                ball["x"], ball["y"] = carrier["x"], carrier["y"]
        flight_events = []
        if ball_state.get("mode") == "in_flight":
            from game.match_engine.spatial_ball import advance_ball_flight
            flight_events = advance_ball_flight(live_state, self.tick_seconds)
        elif ball_state.get("mode") not in ("controlled", "dead", "out_of_play"):
            velocity = ball_intent.get(
                "velocity", (ball_state.get("vx", 0.0), ball_state.get("vy", 0.0))
            )
            vx, vy = float(velocity[0]), float(velocity[1])
            previous_ball_point = (
                float(ball.get("x", 50.0)), float(ball.get("y", 50.0))
            )
            ball["travel_start"] = previous_ball_point
            ball["x"], ball["y"] = clamp_point((
                previous_ball_point[0] + vx * self.tick_seconds,
                previous_ball_point[1] + vy * self.tick_seconds,
            ))
            ball_state.update({
                "mode": "loose", "vx": vx, "vy": vy, "carrier_id": None,
            })

        live_state["tick_seconds"] = self.tick_seconds
        events = list(flight_events)
        events.extend(resolve_spatial_interactions(live_state, intents))
        if resolve is not None:
            events.extend(resolve(live_state, intents) or [])
        live_state["simulation_time"] = round(
            float(live_state.get("simulation_time", 0.0)) + self.tick_seconds, 6
        )
        live_state["tick"] = int(live_state.get("tick", 0)) + 1
        if record is not None:
            record(live_state, events)
        return live_state, events


def resolve_spatial_carrier_duel(match):
    """Run one spatial contact phase for the current controlled carrier."""
    from copy import deepcopy

    state = (
        getattr(match, "spatial_state", None)
        or (getattr(match, "spatial_snapshots", []) or [None])[-1]
    )
    if not isinstance(state, dict) or not state.get("teams"):
        return []
    state = deepcopy(state)
    if state.get("ball_state", {}).get("mode") != "controlled":
        return []
    player_objects = {}
    for stats in (match.stats.home, match.stats.away):
        for group in ("goalkeeper", "defence", "midfield", "attack"):
            for player in getattr(stats.squad, group, []) or []:
                player_objects[str(getattr(player, "id", ""))] = player
    for team in state.get("teams", []):
        for player_state in team.get("players", []):
            source = player_objects.get(str(player_state.get("id")))
            if source is None:
                continue
            for attribute in (
                "speed", "tackling", "positioning", "aggression",
                "control", "dribbling", "strength", "first_touch",
                "jumping", "heading", "reflexes", "handling",
            ):
                value = getattr(source, attribute, None)
                if value is not None:
                    player_state[attribute] = float(value)
    updated, events = SpatialSimulation(tick_seconds=0.1).tick(
        state, decide=lambda snapshot: {}
    )
    try:
        match.spatial_state = updated
    except (AttributeError, TypeError):
        match.__dict__["spatial_state"] = updated
    return [
        event for event in events
        if event.get("type") in ("tackle_won", "ball_recovery", "ball_interception")
    ]
