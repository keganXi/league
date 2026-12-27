"""Time-based ball trajectories for the fixed-tick spatial match engine.

Ball coordinates use the same normalized 0..100 pitch as player coordinates.
A flight is represented by its origin, destination, duration and progress; the
ball is advanced once per simulation tick rather than teleported to a target.
"""
from math import hypot

from game.match_engine.spatial import clamp_point, distance


def _rating(player, name, default=5.0):
    try:
        value = float(player.get(name, default) or 0.0)
    except (TypeError, ValueError):
        value = float(default)
    if value > 10.0:
        value /= 10.0
    return max(0.0, min(10.0, value))


def start_ball_flight(
    state, target, speed=24.0, flight_type="ground", action="pass",
    passer_id=None, intended_receiver_id=None, peak_height=5.0,
):
    """Release a controlled ball and initialize a continuous trajectory."""
    ball = state.setdefault("ball", {})
    ball_state = state.setdefault("ball_state", {})
    origin = (float(ball.get("x", 50.0)), float(ball.get("y", 50.0)))
    destination = clamp_point((float(target[0]), float(target[1])))
    length = distance(origin, destination)
    speed = max(1.0, float(speed))
    duration = max(0.05, length / speed)
    ball.update({
        "x": origin[0], "y": origin[1], "z": 0.0,
        "travel_start": origin, "flight_origin": origin,
        "flight_target": destination, "flight_elapsed": 0.0,
        "flight_duration": duration, "flight_type": flight_type,
        "action": action, "peak_height": max(0.0, float(peak_height)),
    })
    ball_state.update({
        "mode": "in_flight", "carrier_id": None,
        "vx": (destination[0] - origin[0]) / duration,
        "vy": (destination[1] - origin[1]) / duration,
        "flight_type": flight_type, "action": action,
        "passer_id": str(passer_id) if passer_id is not None else None,
        "intended_receiver_id": (
            str(intended_receiver_id)
            if intended_receiver_id is not None else None
        ),
        "flight_elapsed": 0.0, "flight_duration": duration,
    })
    state["last_touch_club"] = state.get("possession_club") or state.get("last_touch_club")
    return ball_state


def _goalkeeper_for_goal(state, defending_club, goal_x):
    candidates = []
    for team in state.get("teams", []):
        if team.get("club") != defending_club:
            continue
        for player in team.get("players", []):
            position = str(player.get("position", "")).upper()
            group = str(player.get("group", "")).lower()
            if position == "GK" or group == "goalkeeper":
                candidates.append(player)
    if not candidates:
        return None
    return min(candidates, key=lambda p: abs(float(p.get("x", goal_x)) - goal_x))


def _goal_line_restart(state, ball, ball_state, goal_x, y):
    """Award a corner or goal kick using the team defending the crossed goal."""
    defending_attacks_right = goal_x == 0.0
    defending_team = next(
        (team for team in state.get("teams", [])
         if bool(team.get("attacks_right", True)) == defending_attacks_right),
        None,
    )
    if defending_team is None:
        return None
    attacking_team = next(
        (team for team in state.get("teams", [])
         if team is not defending_team),
        None,
    )
    last_touch_club = state.get("last_touch_club") or state.get("possession_club")
    defending_club = defending_team.get("club")
    is_corner = last_touch_club == defending_club
    awarded_team = attacking_team if is_corner else defending_team
    if awarded_team is None:
        return None
    attacking_attacks_right = bool(
        attacking_team.get("attacks_right", not defending_team.get("attacks_right", True))
    )
    side = (
        "left"
        if (float(y) < 50.0) == attacking_attacks_right
        else "right"
    )
    restart_x = goal_x if is_corner else (
        6.0 if defending_team.get("attacks_right", True) else 94.0
    )
    if is_corner:
        restart_y = (
            0.0 if side == "left" else 100.0
        ) if attacking_attacks_right else (
            100.0 if side == "left" else 0.0
        )
    else:
        restart_y = 50.0
    restart = {
        "type": "corner" if is_corner else "goal_kick",
        "club": awarded_team.get("club"),
        "side": side if is_corner else None,
        "x": restart_x,
        "y": restart_y,
        "last_touch_club": last_touch_club,
    }
    state["pending_restart"] = restart
    state["possession_club"] = awarded_team.get("club")
    ball_state.update({"mode": "dead", "carrier_id": None, "restart": restart})
    ball.update({
        "x": restart_x, "y": restart_y, "z": 0.0,
        "mode": "dead", "restart": restart,
    })
    return {
        "type": "corner_awarded" if is_corner else "goal_kick_awarded",
        "club": awarded_team.get("club"),
        "side": side if is_corner else None,
        "last_touch_club": last_touch_club,
        "x": restart_x,
        "y": restart_y,
    }


def _resolve_touchline_crossing(state, ball, ball_state, old_point, new_point):
    """Award a throw-in when the ball crosses either touchline."""
    crossed_top = old_point[1] > 0.0 >= new_point[1]
    crossed_bottom = old_point[1] < 100.0 <= new_point[1]
    if not (crossed_top or crossed_bottom):
        return []
    last_touch_club = state.get("last_touch_club") or state.get("possession_club")
    awarded_team = next(
        (team for team in state.get("teams", [])
         if team.get("club") != last_touch_club),
        None,
    )
    if awarded_team is None:
        return []
    touchline_y = 0.0 if crossed_top else 100.0
    restart = {
        "type": "throw_in",
        "club": awarded_team.get("club"),
        "x": float(new_point[0]),
        "y": touchline_y,
        "last_touch_club": last_touch_club,
    }
    state["pending_restart"] = restart
    state["possession_club"] = awarded_team.get("club")
    ball_state.update({"mode": "dead", "carrier_id": None, "restart": restart})
    ball.update({
        "x": restart["x"], "y": restart["y"], "z": 0.0,
        "mode": "dead", "restart": restart,
    })
    return [{
        "type": "throw_in_awarded",
        "club": awarded_team.get("club"),
        "x": restart["x"], "y": restart["y"],
        "last_touch_club": last_touch_club,
    }]


def _resolve_goal_line_crossing(state, ball, ball_state, old_point, new_point):
    """Resolve shots and other flights crossing either goal line."""
    crossed_right = old_point[0] < 100.0 <= new_point[0]
    crossed_left = old_point[0] > 0.0 >= new_point[0]
    if not (crossed_right or crossed_left):
        return []
    goal_x = 100.0 if crossed_right else 0.0
    y = float(new_point[1])
    action = ball_state.get("action")
    if action == "cross":
        defending_team = next(
            (team for team in state.get("teams", [])
             if bool(team.get("attacks_right", True)) == (goal_x == 0.0)),
            None,
        )
        keeper = _goalkeeper_for_goal(
            state, defending_team.get("club") if defending_team else None, goal_x
        )
        if keeper is not None and defending_team is not None:
            keeper_point = (
                float(keeper.get("x", goal_x)),
                float(keeper.get("y", 50.0)),
            )
            keeper_distance = distance(keeper_point, (goal_x, y))
            keeper_reach = 8.0 + (_rating(keeper, "positioning") * 0.15)
            if keeper_distance <= keeper_reach:
                handling = _rating(keeper, "handling")
                state["last_touch_club"] = defending_team.get("club")
                state["possession_club"] = defending_team.get("club")
                if handling <= 5.5:
                    ball.update({
                        "x": goal_x, "y": y, "z": 0.0, "mode": "dead",
                    })
                    restart_event = _goal_line_restart(
                        state, ball, ball_state, goal_x, y
                    )
                    return [{
                        "type": "cross_parried",
                        "player_id": str(keeper.get("id")),
                        "club": defending_team.get("club"),
                        "x": goal_x, "y": y,
                    }] + ([restart_event] if restart_event else [])
                ball_state.update({
                    "mode": "controlled", "carrier_id": str(keeper.get("id")),
                    "vx": 0.0, "vy": 0.0, "action": None,
                })
                ball.update({
                    "x": keeper_point[0], "y": keeper_point[1], "z": 0.0,
                    "mode": "controlled", "carrier_id": str(keeper.get("id")),
                })
                return [{
                    "type": "cross_claimed",
                    "player_id": str(keeper.get("id")),
                    "club": defending_team.get("club"),
                    "x": keeper_point[0], "y": keeper_point[1],
                }]
        restart_event = _goal_line_restart(state, ball, ball_state, goal_x, y)
        return [restart_event] if restart_event else []
    if action != "shot":
        restart_event = _goal_line_restart(state, ball, ball_state, goal_x, y)
        return [restart_event] if restart_event else []

    if abs(y - 50.0) > 7.32:
        ball_state.update({"mode": "dead", "carrier_id": None})
        ball.update({"mode": "dead", "z": 0.0})
        event = {
            "type": "shot_wide", "shooter_id": ball_state.get("passer_id"),
            "shot_origin": ball.get("flight_origin"), "x": goal_x, "y": y,
        }
        restart_event = _goal_line_restart(state, ball, ball_state, goal_x, y)
        return [event] + ([restart_event] if restart_event else [])

    attacking_club = state.get("possession_club")
    defending_team = next(
        (team for team in state.get("teams", [])
         if team.get("club") != attacking_club),
        None,
    )
    keeper = _goalkeeper_for_goal(
        state, defending_team.get("club") if defending_team else None, goal_x
    )
    shot_speed = hypot(
        float(ball_state.get("vx", 0.0)), float(ball_state.get("vy", 0.0))
    )
    if keeper is not None:
        keeper_point = (float(keeper.get("x", goal_x)), float(keeper.get("y", 50.0)))
        keeper_distance = distance(keeper_point, (goal_x, y))
        # Keepers are positioned several normalized units in front of the
        # goal line; the former 1.8-unit reach could not cover that gap.
        reach = 8.0 + (_rating(keeper, "positioning") * 0.15)
        keeper_quality = (
            _rating(keeper, "reflexes") * 0.45
            + _rating(keeper, "handling") * 0.20
            + _rating(keeper, "positioning") * 0.35
        )
        difficulty = (shot_speed * 0.06) + (keeper_distance * 0.30)
        if keeper_distance <= reach and keeper_quality >= difficulty:
            saved_event = {
                "type": "shot_saved", "shooter_id": ball_state.get("passer_id"),
                "shot_origin": ball.get("flight_origin"), "player_id": str(keeper.get("id")),
                "club": defending_team.get("club"), "x": keeper_point[0],
                "y": keeper_point[1],
            }
            # A difficult save with weak handling can be parried behind rather
            # than held. That deflection awards a corner to the defending side.
            parry_score = (
                shot_speed * 0.06
                + max(0.0, 6.5 - _rating(keeper, "handling")) * 0.45
            )
            if parry_score >= 2.2:
                state["last_touch_club"] = defending_team.get("club")
                state["possession_club"] = defending_team.get("club")
                parry_y = 0.0 if float(ball_state.get("vy", 0.0)) < 0.0 else 100.0
                ball.update({"x": goal_x, "y": parry_y, "z": 0.0, "mode": "dead"})
                restart_event = _goal_line_restart(
                    state, ball, ball_state, goal_x, parry_y
                )
                return [saved_event] + ([restart_event] if restart_event else [])
            state["last_touch_club"] = defending_team.get("club")
            state["possession_club"] = defending_team.get("club")
            # A clean save is controlled by the goalkeeper; only weak
            # handling or a powerful shot produces the parry path above.
            ball.update({
                "x": keeper_point[0], "y": keeper_point[1], "z": 0.0,
                "mode": "controlled", "carrier_id": str(keeper.get("id")),
            })
            ball_state.update({
                "mode": "controlled", "carrier_id": str(keeper.get("id")),
                "vx": 0.0, "vy": 0.0, "action": None,
            })
            return [saved_event]

    ball_state.update({"mode": "dead", "carrier_id": None})
    ball.update({"mode": "dead", "z": 0.0})
    return [{
        "type": "goal", "shooter_id": ball_state.get("passer_id"),
        "shot_origin": ball.get("flight_origin"), "club": attacking_club,
        "x": goal_x, "y": y,
    }]


def advance_ball_flight(state, tick_seconds):
    """Advance an in-flight ball and return any arrival/shot events."""
    ball = state.setdefault("ball", {})
    ball_state = state.setdefault("ball_state", {})
    if ball_state.get("mode") != "in_flight":
        return []
    dt = max(0.0, float(tick_seconds))
    origin = tuple(ball.get("flight_origin", (ball.get("x", 50.0), ball.get("y", 50.0))))
    target = tuple(ball.get("flight_target", (ball.get("x", 50.0), ball.get("y", 50.0))))
    duration = max(0.05, float(ball.get("flight_duration", 0.05)))
    elapsed = min(duration, float(ball.get("flight_elapsed", 0.0)) + dt)
    progress = min(1.0, elapsed / duration)
    old_point = (float(ball.get("x", origin[0])), float(ball.get("y", origin[1])))
    new_point = clamp_point((
        origin[0] + (target[0] - origin[0]) * progress,
        origin[1] + (target[1] - origin[1]) * progress,
    ))
    ball["travel_start"] = old_point
    ball["x"], ball["y"] = new_point
    flight_type = ball_state.get("flight_type", ball.get("flight_type", "ground"))
    peak = float(ball.get("peak_height", 0.0))
    ball["z"] = (4.0 * peak * progress * (1.0 - progress)
                 if flight_type == "aerial" else 0.0)
    ball_state["flight_elapsed"] = elapsed
    events = _resolve_goal_line_crossing(
        state, ball, ball_state, old_point, new_point
    )
    if ball_state.get("mode") == "in_flight":
        events.extend(_resolve_touchline_crossing(
            state, ball, ball_state, old_point, new_point
        ))
    # A goalkeeper may claim a cross or hold a shot. Do not overwrite that
    # controlled possession with the generic loose-ball arrival below.
    if ball_state.get("mode") != "in_flight":
        return events
    if progress >= 1.0:
        ball["x"], ball["y"], ball["z"] = target[0], target[1], 0.0
        ball["mode"] = "loose"
        ball_state.update({
            "mode": "loose", "carrier_id": None, "vx": 0.0, "vy": 0.0,
        })
        events.append({
            "type": "ball_arrived", "x": target[0], "y": target[1],
            "intended_receiver_id": ball_state.get("intended_receiver_id"),
            "passer_id": ball_state.get("passer_id"),
            "action": ball_state.get("action"),
        })
    return events


def resolve_spatial_pass_flight(match, passer_id, receiver_id, pass_type="pass"):
    """Resolve a compatibility-engine pass through the fixed-tick ball model.

    Player coordinates come from the authoritative spatial state. The helper
    returns the intercepted player in the legacy engine's expected shape, or
    None when the intended teammate receives the ball / no spatial state exists.
    """
    from copy import deepcopy
    from game.match_engine.spatial_simulation import SpatialSimulation

    state = (
        getattr(match, "spatial_state", None)
        or (getattr(match, "spatial_snapshots", []) or [None])[-1]
    )
    if not isinstance(state, dict) or not state.get("teams"):
        return None
    state = deepcopy(state)
    passer = receiver = None
    player_objects = {}
    for stats in (match.stats.home, match.stats.away):
        squad = stats.squad
        for group in ("goalkeeper", "defence", "midfield", "attack"):
            for player in getattr(squad, group, []) or []:
                player_objects[str(getattr(player, "id", ""))] = player
    for team in state.get("teams", []):
        for player in team.get("players", []):
            identity = str(player.get("id"))
            source = player_objects.get(identity)
            if source is not None:
                for attribute in (
                    "passing", "vision", "speed", "control", "first_touch",
                    "interceptions", "jumping", "heading", "positioning",
                    "tackling", "aggression", "dribbling", "strength",
                ):
                    value = getattr(source, attribute, None)
                    if value is not None:
                        player[attribute] = float(value)
            if identity == str(passer_id):
                passer = (team, player)
            if identity == str(receiver_id):
                receiver = (team, player)
    if not passer or not receiver or passer[0].get("club") != receiver[0].get("club"):
        return None

    origin = (float(passer[1].get("x", 50.0)), float(passer[1].get("y", 50.0)))
    receiver_origin = (
        float(receiver[1].get("x", 50.0)),
        float(receiver[1].get("y", 50.0)),
    )
    target = receiver_origin
    if pass_type == "through":
        direction = 1.0 if receiver[0].get("attacks_right", True) else -1.0
        receiver_speed = _rating(receiver[1], "speed")
        travel_time = max(0.1, distance(origin, receiver_origin) / 30.0)
        reachable_run = (4.0 + receiver_speed * 0.6) * travel_time * 0.8
        run_distance = min(7.0, max(1.0, reachable_run))
        target = (
            max(0.0, min(100.0, receiver_origin[0] + direction * run_distance)),
            receiver_origin[1],
        )
    if distance(origin, target) < 1.0:
        return None
    state["ball"] = {"x": origin[0], "y": origin[1], "z": 0.0}
    state["ball_state"] = {
        "mode": "controlled", "carrier_id": str(passer_id), "vx": 0.0, "vy": 0.0,
    }
    state["possession_club"] = passer[0].get("club")
    aerial = pass_type == "cross"
    speed = 25.0 if aerial else (30.0 if pass_type == "through" else 27.0)
    start_ball_flight(
        state, target, speed=speed,
        flight_type="aerial" if aerial else "ground",
        action=pass_type, passer_id=passer_id,
        intended_receiver_id=receiver_id,
        peak_height=5.5 if aerial else 0.0,
    )
    simulation = SpatialSimulation(tick_seconds=0.1)
    events = []
    max_ticks = min(160, max(1, int(state["ball_state"]["flight_duration"] / 0.1) + 4))
    def decide(snapshot):
        ball_point = (
            float(snapshot.get("ball", {}).get("x", origin[0])),
            float(snapshot.get("ball", {}).get("y", origin[1])),
        )
        movement = {}
        for team in snapshot.get("teams", []):
            for player in team.get("players", []):
                identity = str(player.get("id"))
                player_speed = _rating(player, "speed")
                max_speed = max(2.0, 4.0 + player_speed * 0.6)
                if identity == str(receiver_id):
                    movement[identity] = {
                        "target": target, "max_speed": max_speed,
                        "movement": "run_onto_pass",
                    }
                elif team.get("club") != passer[0].get("club"):
                    # Defenders close the projected passing corridor rather
                    # than reacting only after the ball reaches its endpoint.
                    dx, dy = target[0] - origin[0], target[1] - origin[1]
                    length_sq = max(0.0001, dx * dx + dy * dy)
                    projection = (
                        (ball_point[0] - origin[0]) * dx
                        + (ball_point[1] - origin[1]) * dy
                    ) / length_sq
                    projection = max(0.08, min(0.92, projection))
                    lane_point = (
                        origin[0] + projection * dx,
                        origin[1] + projection * dy,
                    )
                    player_point = (
                        float(player.get("x", 50.0)),
                        float(player.get("y", 50.0)),
                    )
                    if distance(player_point, lane_point) <= 12.0:
                        movement[identity] = {
                            "target": lane_point, "max_speed": max_speed,
                            "movement": "close_pass_lane",
                        }
        return {"players": movement}

    for _ in range(max_ticks):
        state, tick_events = simulation.tick(state, decide=decide)
        events.extend(tick_events)
        if state.get("ball_state", {}).get("mode") != "in_flight":
            break

    try:
        match.spatial_state = state
    except (AttributeError, TypeError):
        match.__dict__["spatial_state"] = state
    interception = next(
        (event for event in events if event.get("type") == "ball_interception"),
        None,
    )
    if not interception:
        return None
    intercepted_player = next(
        (
            player for team in state.get("teams", [])
            if team.get("club") == interception.get("club")
            for player in team.get("players", [])
            if str(player.get("id")) == str(interception.get("player_id"))
        ),
        None,
    )
    if not intercepted_player:
        return None
    return {
        "id": str(intercepted_player.get("id")),
        "position": intercepted_player.get("position", "CB"),
        "club": interception.get("club"),
        "x": interception.get("x"),
        "y": interception.get("y"),
        "events": events,
    }
