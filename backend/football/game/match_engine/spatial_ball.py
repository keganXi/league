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
    state["possession_club"] = state.get("possession_club")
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


def _resolve_shot_crossing(state, ball, ball_state, old_point, new_point):
    """Resolve a shot crossing a goal line, including a spatial keeper save."""
    if ball_state.get("action") != "shot":
        return []
    crossed_right = old_point[0] < 100.0 <= new_point[0]
    crossed_left = old_point[0] > 0.0 >= new_point[0]
    if not (crossed_right or crossed_left):
        return []
    goal_x = 100.0 if crossed_right else 0.0
    y = float(new_point[1])
    if abs(y - 50.0) > 7.32:
        ball_state.update({"mode": "dead", "carrier_id": None})
        ball.update({"mode": "dead", "z": 0.0})
        return [{"type": "shot_wide", "x": goal_x, "y": y}]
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
        reach = 1.8 + (_rating(keeper, "positioning") * 0.12)
        keeper_quality = (
            _rating(keeper, "reflexes") * 0.45
            + _rating(keeper, "handling") * 0.20
            + _rating(keeper, "positioning") * 0.35
        )
        difficulty = (shot_speed * 0.12) + (keeper_distance * 0.7)
        if keeper_distance <= reach and keeper_quality >= difficulty:
            ball.update({
                "x": keeper_point[0], "y": keeper_point[1], "z": 0.0,
                "mode": "loose", "travel_start": keeper_point,
            })
            ball_state.update({
                "mode": "loose", "carrier_id": None, "vx": 0.0, "vy": 0.0,
            })
            return [{
                "type": "shot_saved", "player_id": str(keeper.get("id")),
                "club": defending_team.get("club"), "x": keeper_point[0],
                "y": keeper_point[1],
            }]
    ball_state.update({"mode": "dead", "carrier_id": None})
    ball.update({"mode": "dead", "z": 0.0})
    return [{"type": "goal", "club": attacking_club, "x": goal_x, "y": y}]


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
    events = _resolve_shot_crossing(
        state, ball, ball_state, old_point, new_point
    )
    if ball_state.get("mode") == "dead" or ball_state.get("mode") == "loose":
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
