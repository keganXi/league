"""Shared geometry primitives for the normalized football pitch.

Coordinates use a 0..100 scale on both axes. The canonical attacking direction
is left-to-right: x=0 is the left goal line and x=100 is the right goal line.
The y axis runs from the top touchline (0) to the bottom touchline (100).

This module provides shared pitch geometry and serializable spatial snapshots.
It does not decide which football action succeeds; that remains the
responsibility of the match engine.
"""

from math import cos, hypot, pi, sin


PITCH_MIN = 0.0
PITCH_MAX = 100.0

ROLE_COORDINATES = {
    "GK": (5.0, 50.0),
    "LB": (20.0, 18.0),
    "LWB": (28.0, 18.0),
    "LCB": (20.0, 38.0),
    "CB": (20.0, 50.0),
    "RCB": (20.0, 62.0),
    "RWB": (28.0, 82.0),
    "RB": (20.0, 82.0),
    "LCDM": (43.0, 38.0),
    "CDM": (43.0, 50.0),
    "RCDM": (43.0, 62.0),
    "LM": (58.0, 18.0),
    "LW": (72.0, 15.0),
    "LCM": (50.0, 38.0),
    "CM": (50.0, 50.0),
    "CAM": (63.0, 50.0),
    "RCM": (50.0, 62.0),
    "RM": (58.0, 82.0),
    "RW": (72.0, 85.0),
    "LS": (78.0, 38.0),
    "ST": (82.0, 50.0),
    "RS": (78.0, 62.0),
}

GROUP_ANCHORS = {
    "goalkeeper": (5.0, 50.0),
    "defence": (22.0, 50.0),
    "midfield": (50.0, 50.0),
    "attack": (78.0, 50.0),
}


def clamp(value, minimum=PITCH_MIN, maximum=PITCH_MAX):
    """Keep a coordinate within the pitch boundaries."""
    return max(minimum, min(maximum, float(value)))


def clamp_point(point):
    """Return a pitch point with both coordinates inside the pitch."""
    return clamp(point[0]), clamp(point[1])


def role_coordinates(position, group):
    """Return the canonical anchor point for a player's current role."""
    role = str(position or "").upper()
    return ROLE_COORDINATES.get(role, GROUP_ANCHORS.get(group, (50.0, 50.0)))


def mirror_point(point):
    """Mirror a point horizontally for a team attacking in the opposite direction."""
    return PITCH_MAX - clamp(point[0]), clamp(point[1])


def distance(point_a, point_b):
    """Euclidean distance between two normalized pitch points."""
    return hypot(float(point_b[0]) - float(point_a[0]), float(point_b[1]) - float(point_a[1]))


def move_towards(start, target, max_distance):
    """Move from start toward target by at most max_distance, staying on-pitch."""
    start = clamp_point(start)
    target = clamp_point(target)
    remaining = max(0.0, float(max_distance))
    separation = distance(start, target)
    if separation == 0.0 or remaining >= separation:
        return target

    ratio = remaining / separation
    return clamp_point((
        start[0] + ((target[0] - start[0]) * ratio),
        start[1] + ((target[1] - start[1]) * ratio),
    ))


def interpolate_point(start, target, progress):
    """Return a point between start and target for progress in the 0..1 range."""
    progress = max(0.0, min(1.0, float(progress)))
    start = clamp_point(start)
    target = clamp_point(target)
    return clamp_point((
        start[0] + ((target[0] - start[0]) * progress),
        start[1] + ((target[1] - start[1]) * progress),
    ))



def _squad_club(squad):
    """Resolve a squad's club name from its manager or on-pitch players."""
    manager = getattr(squad, "manager", {}) or {}
    club = manager.get("club") if isinstance(manager, dict) else None
    if club:
        return str(club)
    for group in ("goalkeeper", "defence", "midfield", "attack"):
        players = getattr(squad, group, [])
        if players:
            return str(getattr(players[0], "club", ""))
    return ""


def _attacks_right(club, home_club, away_club, minute, fallback_home):
    """Determine direction, switching ends at half-time."""
    first_half = float(minute) < 45.0
    if club == home_club:
        return first_half
    if club == away_club:
        return not first_half
    return first_half if fallback_home else not first_half


def _squad_instruction(squad):
    return str(getattr(squad, "tactical_instruction", "balanced") or "balanced")


def _manager_risk_appetite(squad, manager):
    """Resolve manager risk appetite before the first in-match review as well."""
    cached = squad.__dict__.get("_manager_attacking_risk")
    if cached is not None:
        return max(0.0, min(1.0, float(cached)))
    awareness = max(0.0, min(10.0, float(manager.get("tactical_awareness", 5.0))))
    influence = max(0.0, min(10.0, float(manager.get("influence", 5.0))))
    game_management = max(0.0, min(10.0, float(manager.get("game_management", 5.0))))
    risk = (awareness * 0.45 + influence * 0.35 + game_management * 0.20) / 10.0
    assessment = squad.__dict__.get("_manager_pre_match_assessment", {}) or {}
    if (
        float(assessment.get("strength_gap", 0.0)) <= -0.55
        and float(assessment.get("counter_outlet_strength", 0.0)) >= 5.8
    ):
        risk += 0.08
    return max(0.0, min(1.0, risk))


def _apply_pressing_fatigue(player, minute, intensity):
    """Apply a small, rate-limited stamina cost while a player presses."""
    last_minute = getattr(player, "last_press_fatigue_minute", None)
    if last_minute is not None and float(minute) - float(last_minute) < 1.0:
        return
    costs = {"low": 0.01, "standard": 0.015, "high": 0.025, "maximum": 0.035}
    fitness = max(1.0, float(getattr(player, "fitness", 5.0) or 5.0))
    stamina = max(
        0.0,
        float(getattr(player, "stamina", 5.0) or 0.0)
        - (costs.get(intensity, costs["standard"]) * (6.0 / fitness)),
    )
    player.__dict__["stamina"] = round(stamina, 2)
    player.__dict__["last_press_fatigue_minute"] = float(minute)


def _in_possession_profile(squad):
    tactics = getattr(squad, "tactics", None)
    instructions = getattr(tactics, "in_possession", None)
    if instructions is None:
        return {}
    return {
        "passing_directness": getattr(instructions, "passing_directness", "mixed"),
        "tempo": getattr(instructions, "tempo", "standard"),
        "attacking_width": getattr(instructions, "attacking_width", "balanced"),
        "build_up": getattr(instructions, "build_up", "mixed"),
        "chance_creation": getattr(instructions, "chance_creation", "mixed"),
        "wide_support": getattr(instructions, "wide_support", "balanced"),
        "player_instructions": getattr(tactics, "player_instructions", {}) or {},
        "identity": getattr(tactics, "identity", "balanced"),
    }


def _transition_profile(squad):
    """Read the team's immediate reaction to either possession change."""
    tactics = getattr(squad, "tactics", None)
    transitions = getattr(tactics, "transitions", None)
    manager_profile = getattr(squad, "_manager_defensive_profile", {}) or {}
    identity = manager_profile.get("identity") or getattr(getattr(squad, "tactics", None), "identity", "balanced")
    if transitions is None:
        after_lost, after_won, distribution = "regroup", "hold_shape", "mixed"
    else:
        after_lost = getattr(transitions, "after_possession_lost", "regroup")
        after_won = getattr(transitions, "after_possession_won", "hold_shape")
        distribution = getattr(transitions, "goalkeeper_distribution", "mixed")
    if identity in ("counter_attack", "park_the_bus") and after_won == "hold_shape":
        after_won = "counter"
    elif identity == "explosive_counter" and after_won == "hold_shape":
        after_won = "explosive_counter"
    return {
        "after_possession_lost": after_lost,
        "after_possession_won": after_won,
        "goalkeeper_distribution": distribution,
        "identity": identity,
    }


def _defensive_profile(squad):
    profile = getattr(squad, "_manager_defensive_profile", {}) or {}
    profile = profile if isinstance(profile, dict) else {}
    tactics = getattr(squad, "tactics", None)
    instructions = getattr(tactics, "out_of_possession", None)
    transitions = getattr(tactics, "transitions", None)
    identity = profile.get("identity") or getattr(tactics, "identity", "balanced")
    if instructions is None:
        return {
            **profile,
            "identity": identity,
            "block": "low" if identity == "park_the_bus" else "mid",
            "defensive_line": "deep" if identity == "park_the_bus" else "standard",
            "defensive_compactness": "narrow" if identity == "park_the_bus" else "standard",
            "pressing_intensity": "low",
        }

    intensity = getattr(instructions, "pressing_intensity", "standard")
    intensity_values = {"low": 0.45, "standard": 0.8, "high": 1.15, "maximum": 1.4}
    block = getattr(instructions, "block", "mid")
    line = getattr(instructions, "defensive_line", "standard")
    if identity == "park_the_bus":
        intensity, block, line = "low", "low", "deep"
    block_depth = {"low": -4.0, "mid": 0.0, "high": 3.0}
    line_depth = {"deep": -2.0, "standard": 0.0, "high": 2.0}
    base_pressing = intensity_values.get(intensity, 0.8)
    manager_pressing = float(profile.get("pressing", 0.15))
    base_line_risk = (block_depth.get(block, 0.0) + line_depth.get(line, 0.0)) / 6.0
    manager_line_risk = float(profile.get("line_risk", 0.0))
    return {
        **profile,
        "pressing": max(0.0, min(1.8, base_pressing + manager_pressing - 0.15)),
        "pressing_intensity": intensity,
        "pressing_trigger": getattr(instructions, "pressing_trigger", "standard"),
        "marking": getattr(instructions, "marking", "zonal"),
        "defensive_compactness": "narrow" if identity == "park_the_bus" else getattr(instructions, "defensive_compactness", "standard"),
        "defensive_width": getattr(instructions, "defensive_width", "balanced"),
        "offside_trap": bool(getattr(instructions, "offside_trap", False)),
        "block": "low" if identity == "park_the_bus" else block,
        "defensive_line": "deep" if identity == "park_the_bus" else line,
        "identity": identity,
        "defensive_line_setting": line,
        "line_risk": max(-1.2, min(1.2, base_line_risk + manager_line_risk)),
        "after_possession_lost": "regroup" if identity == "park_the_bus" else getattr(transitions, "after_possession_lost", "regroup"),
    }



def _wide_forward_run_instinct(player, position):
    """Identify wide forwards with the pace and technique to attack space themselves."""
    if position not in ("LW", "RW"):
        return False
    speed = max(0.0, min(10.0, float(getattr(player, "speed", 5.0) or 0.0)))
    dribbling = max(0.0, min(10.0, float(getattr(player, "dribbling", 5.0) or 0.0)))
    combined = (speed + dribbling) / 2.0
    return (speed > 8.2 and dribbling > 8.4) or combined > 8.3


def _run_in_behind_target(entry, carrier, opponent_snapshot, direction, second_last_x=None):
    """Find a short, onside run target for an advanced attacker."""
    if not carrier or entry.get("group") not in ("attack", "midfield"):
        return None
    position, role = entry.get("position"), entry.get("role", "none")
    movement_instruction = entry.get("movement_instruction", "balanced")
    if position in ("LM", "RM") and movement_instruction in ("stay_wide", "drop_deeper"):
        return None
    advanced_positions = (
        "ST", "LS", "RS", "LW", "RW", "LM", "RM", "CAM", "LAM", "RAM"
    )
    run_intent = (
        position in advanced_positions
        or role in ("target_forward", "inside_forward", "box_to_box_midfielder")
        or (
            movement_instruction == "get_forward"
            and entry.get("group") in ("attack", "midfield")
        )
    )
    if not run_intent:
        return None
    opponents = opponent_snapshot.get("players", [])
    if len(opponents) < 2:
        return None
    carrier_point = carrier.get("previous")
    if not carrier_point:
        return None
    progress = carrier_point[0] if direction > 0 else 100.0 - carrier_point[0]
    if progress < 36.0:
        return None
    if second_last_x is None:
        ordered = sorted(opponents, key=lambda p: float(p.get("x", 50.0)), reverse=direction > 0)
        second_last_x = float(ordered[1].get("x", carrier_point[0]))
    offside_reference = max(carrier_point[0], second_last_x) if direction > 0 else min(carrier_point[0], second_last_x)
    speed = max(0.0, min(10.0, float(getattr(entry["player"], "speed", 5.0) or 0.0)))
    positioning = max(0.0, min(10.0, float(getattr(entry["player"], "positioning", 5.0) or 0.0)))
    run_distance = 5.5 + (speed * 0.4) + (positioning * 0.15)
    if _wide_forward_run_instinct(entry["player"], position):
        run_distance += 1.5
    if role in ("target_forward", "inside_forward") or movement_instruction == "get_forward":
        run_distance += 1.5
    elif position in ("LW", "RW", "LM", "RM", "CAM", "LAM", "RAM"):
        run_distance += 0.75
    target_x = entry["anchor"][0] + direction * run_distance
    target_x = min(target_x, offside_reference - 1.5) if direction > 0 else max(target_x, offside_reference + 1.5)
    if (target_x - entry["previous"][0]) * direction < 1.0:
        return None

    # Wide attackers make diagonal channel runs; central attacking midfielders
    # attack the space between the lines rather than remaining static behind play.
    target_y = entry["anchor"][1]
    if position in ("LW", "RW", "LM", "RM"):
        # Keep wide attackers in the central width of the penalty area on
        # forward runs, without collapsing them onto the striker's lane.
        target_y = 50.0 + ((target_y - 50.0) * 0.62)
    elif position in ("CAM", "LAM", "RAM"):
        target_y = 50.0 + ((target_y - 50.0) * 0.72)
    return clamp_point((target_x, target_y))



def _wide_midfielder_attacking_target(
    entry, carrier, ball_point, direction, teammates, opponents,
    tactical_profile, manager_risk,
):
    """Give natural wide midfielders a progressive, goal-side option in possession."""
    if (
        not carrier or entry.get("group") != "midfield"
        or entry.get("position") not in ("LM", "RM")
        or entry["id"] == carrier["id"]
    ):
        return None
    movement = entry.get("movement_instruction", "balanced")
    if movement in ("stay_wide", "drop_deeper"):
        return None

    progress = ball_point[0] if direction > 0 else 100.0 - ball_point[0]
    if progress < 43.0:
        return None

    player = entry["player"]
    positioning = max(0.0, min(10.0, float(getattr(player, "positioning", 5.0) or 0.0)))
    speed = max(0.0, min(10.0, float(getattr(player, "speed", 5.0) or 0.0)))
    stamina = max(0.0, min(10.0, float(getattr(player, "stamina", 5.0) or 0.0)))
    shooting = max(0.0, min(10.0, float(getattr(player, "shooting", 5.0) or 0.0)))
    finishing = max(0.0, min(10.0, float(getattr(player, "finishing", 5.0) or 0.0)))
    attacking_instinct = (
        positioning * 0.32 + speed * 0.18 + stamina * 0.12
        + shooting * 0.20 + finishing * 0.18
    )
    risk = max(0.0, min(1.0, float(manager_risk or 0.0)))
    movement_bias = 1.5 if movement == "get_forward" else (
        1.0 if movement == "cut_inside" else 0.0
    )
    role_bias = 1.5 if entry.get("role") == "inside_forward" else 0.0
    availability = attacking_instinct + (risk * 2.0) + movement_bias + role_bias
    if availability < 5.6:
        return None

    # Arrive in the outer/inside channels around the box, rather than standing
    # on the touchline or occupying the striker's central lane.
    desired_progress = min(82.0, max(69.0, progress + 7.0 + (risk * 3.0)))
    target_x = desired_progress if direction > 0 else 100.0 - desired_progress
    lane = 32.0 if entry["position"] == "LM" else 68.0
    width = tactical_profile.get("attacking_width", "balanced")
    if width == "wide":
        lane = 27.0 if entry["position"] == "LM" else 73.0
    elif width == "narrow":
        lane = 38.0 if entry["position"] == "LM" else 62.0
    if movement == "cut_inside" or entry.get("role") == "inside_forward":
        lane = 41.0 if entry["position"] == "LM" else 59.0
    target_y = lane

    target = clamp_point((target_x, target_y))
    nearest_opponent = min(
        (distance(target, (opponent["x"], opponent["y"])) for opponent in opponents),
        default=18.0,
    )
    nearest_teammate = min(
        (distance(target, teammate["previous"]) for teammate in teammates
         if teammate["id"] not in (entry["id"], carrier["id"])),
        default=20.0,
    )
    if nearest_teammate < 7.5:
        return None
    # Better attacking instincts and a manager willing to take risks make
    # the midfielder more likely to offer this advanced option.
    score = (availability * 0.62) + (min(nearest_opponent, 16.0) * 0.12)
    score += min(max(progress - 43.0, 0.0), 25.0) * 0.035
    return (target, score) if score >= 5.2 else None


def _dynamic_drop_deeper_target(entry, carrier, ball_point, direction, teammates, opponents, tactical_profile):
    """Score an advanced player's opportunity to become a deeper outlet."""
    if not carrier or entry["id"] == carrier["id"]:
        return None
    position = entry["position"]
    if position not in ("LW", "RW", "LM", "RM", "CAM", "LAM", "RAM"):
        return None
    player = entry["player"]
    movement_instruction = entry.get("movement_instruction", "balanced")
    ball_progress = ball_point[0] if direction > 0 else 100.0 - ball_point[0]
    player_progress = entry["previous"][0] if direction > 0 else 100.0 - entry["previous"][0]
    depth_gap = player_progress - ball_progress
    # In their own half, advanced wide players and attacking midfielders
    # should offer a closer outlet instead of remaining detached upfield.
    own_half = ball_progress < 50.0
    minimum_depth_gap = 8.0 if own_half else 16.0
    if depth_gap < minimum_depth_gap or ball_progress > 68.0:
        return None
    directness = tactical_profile.get("passing_directness", "mixed")
    build_up = tactical_profile.get("build_up", "mixed")
    identity = tactical_profile.get("identity", "balanced")
    tactical_bias = 2.0 if own_half else 0.0
    if build_up == "long_kick" or directness == "direct":
        tactical_bias -= 4.5
    if build_up == "play_out":
        tactical_bias += 2.5
    if directness == "short":
        tactical_bias += 1.5
    if identity in ("possession", "positional_play"):
        tactical_bias += 2.5
    elif identity in ("counter_attack", "explosive_counter", "park_the_bus"):
        tactical_bias -= 4.0
    if movement_instruction == "drop_deeper":
        tactical_bias += 5.0
    elif movement_instruction == "get_forward":
        tactical_bias -= 3.0
    elif movement_instruction == "roam":
        tactical_bias += 0.75
    target_x = clamp(ball_point[0] + (direction * (10.0 if own_half else 8.0)))
    target_y = clamp((entry["previous"][1] * 0.55) + (ball_point[1] * 0.45), 12.0, 88.0)
    if position in ("CAM", "LAM", "RAM"):
        target_y = clamp(50.0 + ((target_y - 50.0) * 0.65), 28.0, 72.0)
    target = (target_x, target_y)
    nearest_opponent = min((distance(target, (opponent["x"], opponent["y"])) for opponent in opponents), default=18.0)
    nearest_teammate = min((distance(target, teammate["previous"]) for teammate in teammates if teammate["id"] not in (entry["id"], carrier["id"])), default=20.0)
    if nearest_teammate < 7.0:
        return None
    vision = max(0.0, min(10.0, float(getattr(player, "vision", 5.0) or 0.0)))
    positioning = max(0.0, min(10.0, float(getattr(player, "positioning", 5.0) or 0.0)))
    passing = max(0.0, min(10.0, float(getattr(player, "passing", 5.0) or 0.0)))
    control = max(0.0, min(10.0, float(getattr(player, "control", 5.0) or 0.0)))
    intelligence = (vision * 0.35) + (positioning * 0.30) + (passing * 0.20) + (control * 0.15)
    score = (depth_gap * 0.12) + (intelligence * 0.22) + (min(nearest_opponent, 16.0) * 0.18) + tactical_bias
    return (target, score) if score >= 5.0 else None






def _roaming_cam_target(entry, ball_point, direction, teammates, opponents, tactical_profile):
    """Choose a CAM receiving pocket across channels, between the lines or beyond."""
    player = entry["player"]
    vision = max(0.0, min(10.0, float(getattr(player, "vision", 5.0) or 0.0)))
    positioning = max(0.0, min(10.0, float(getattr(player, "positioning", 5.0) or 0.0)))
    passing = max(0.0, min(10.0, float(getattr(player, "passing", 5.0) or 0.0)))
    dribbling = max(0.0, min(10.0, float(getattr(player, "dribbling", 5.0) or 0.0)))
    shooting = max(0.0, min(10.0, float(getattr(player, "shooting", 5.0) or 0.0)))
    speed = max(0.0, min(10.0, float(getattr(player, "speed", 5.0) or 0.0)))
    intelligence = (vision * 0.30) + (positioning * 0.30) + (passing * 0.20) + (dribbling * 0.10) + (shooting * 0.10)
    ball_progress = ball_point[0] if direction > 0 else 100.0 - ball_point[0]
    previous_y = entry["previous"][1]
    opponent_points = [(float(p["x"]), float(p["y"])) for p in opponents]
    teammate_points = [
        teammate["previous"] for teammate in teammates
        if teammate["id"] != entry["id"]
    ]
    best_target, best_score = entry["anchor"], float("-inf")
    for forward_offset in (-5.0, 4.0, 12.0, 20.0):
        for lane in (22.0, 36.0, 50.0, 64.0, 78.0):
            target = clamp_point((ball_point[0] + (direction * forward_offset), lane))
            opponent_gap = min((distance(target, point) for point in opponent_points), default=18.0)
            teammate_gap = min((distance(target, point) for point in teammate_points), default=20.0)
            ball_gap = distance(target, ball_point)
            if teammate_gap < 5.5:
                continue
            # Prefer a usable pocket rather than simply the furthest open point.
            space_score = min(opponent_gap, 18.0) * 0.34
            separation_score = min(teammate_gap, 18.0) * 0.16
            distance_score = max(0.0, 13.0 - abs(ball_gap - 13.0)) * 0.20
            forward_score = forward_offset * (0.035 + shooting * 0.0025 + positioning * 0.0015)
            lateral_score = min(abs(lane - 50.0), 28.0) * (0.035 + dribbling * 0.003)
            if ball_progress < 42.0:
                # During build-up, vision and passing favour a deeper, accessible outlet.
                forward_score -= max(0.0, forward_offset - 8.0) * 0.10
                lateral_score *= 0.85
            elif ball_progress > 72.0:
                # Near the box, strong attacking instincts favour arriving beyond midfield.
                forward_score += max(0.0, forward_offset) * (0.035 + shooting * 0.004)
            # Do not keep choosing the opposite side if the current lane is already useful.
            side_change = abs(lane - previous_y)
            continuity = max(0.0, 12.0 - side_change) * 0.035
            score = space_score + separation_score + distance_score + forward_score + lateral_score + continuity
            score += intelligence * 0.035 + speed * max(0.0, forward_offset) * 0.0015
            if score > best_score:
                best_target, best_score = target, score
    return best_target


def _off_ball_support_target(entry, ball_point, direction, teammates, opponents, attacking_profile, reserved_targets=None):
    """Find a useful nearby coordinate for an off-ball player to support possession."""
    anchor = entry["anchor"]
    previous = entry["previous"]
    width = attacking_profile.get("attacking_width", "balanced")
    width_bias = 1.15 if width == "wide" else (0.78 if width == "narrow" else 1.0)
    # These reference points stay constant throughout the 20 candidate checks.
    # Extract them once instead of rebuilding coordinate tuples and temporary
    # distance lists for every candidate.
    opponent_points = tuple((p["x"], p["y"]) for p in opponents)
    teammate_points = tuple(
        teammate["previous"] for teammate in teammates
        if teammate["id"] != entry["id"]
    )
    planned_points = tuple(reserved_targets or ())
    best_target, best_score = anchor, float("-inf")
    for forward_offset in (-7.0, -2.0, 4.0, 9.0):
        for lateral_offset in (-13.0, -6.0, 0.0, 6.0, 13.0):
            target = clamp_point((
                ball_point[0] + direction * forward_offset,
                ball_point[1] + lateral_offset * width_bias,
            ))
            anchor_gap = distance(target, anchor)
            if anchor_gap > 23.0:
                continue
            opponent_gap = min(
                (distance(target, point) for point in opponent_points),
                default=18.0,
            )
            nearest_teammate = min(
                (distance(target, point) for point in teammate_points),
                default=16.0,
            )
            nearest_planned = min(
                (distance(target, point) for point in planned_points),
                default=16.0,
            )
            # Avoid assigning several teammates the same passing lane or pocket.
            score = min(opponent_gap, 18.0) * 0.34
            score += min(nearest_teammate, 14.0) * 0.18
            score += min(nearest_planned, 18.0) * 0.42
            score += max(0.0, 12.0 - abs(forward_offset)) * 0.12
            score -= anchor_gap * 0.16
            score -= distance(previous, target) * 0.08
            if score > best_score:
                best_target, best_score = target, score
    return best_target


def _compact_defensive_anchor(anchor, ball_point, group, compactness):
    """Pull defensive lines towards the ball and compress their horizontal spread."""
    line_pull = {"defence": 0.16, "midfield": 0.24, "attack": 0.30}.get(group, 0.0)
    width_scale = {"narrow": 0.62, "standard": 0.82, "wide": 1.0}.get(compactness, 0.82)
    return (
        clamp(anchor[0] + ((ball_point[0] - anchor[0]) * line_pull)),
        clamp(50.0 + ((anchor[1] - 50.0) * width_scale)
              + ((ball_point[1] - 50.0) * 0.14)),
    )


def build_spatial_snapshot(
    match, team_a, team_b, ball_to, minute, through_ball=False,
    previous_snapshot=None, pass_from_player_id=None, target_player_id=None,
    ball_carrier_id=None, pass_type=None, interception=None,
):
    """Advance the spatial state used by match decisions and pitch rendering.

    Role anchors shape player movement; the carrier advances, teammates create
    support options and runs in behind, and defenders press or hold their line.
    This state informs receiver and carry selection, while action success is
    still resolved by the match engine.
    """
    # The current spatial state is authoritative. The snapshot history remains
    # available for replays and analytics, while older saved matches fall back
    # to their most recent historical snapshot.
    stored_state = getattr(match, "spatial_state", None)
    if previous_snapshot is not None:
        # Explicit history is useful for replay/tests and takes precedence.
        previous_snapshot = previous_snapshot or {}
    elif isinstance(stored_state, dict) and stored_state:
        previous_snapshot = stored_state
    else:
        previous_snapshot = {}
    home_club = str(match.stats.home.name)
    away_club = str(match.stats.away.name)
    previous_teams = {
        team.get("club"): team
        for team in previous_snapshot.get("teams", [])
    }
    possession_club = _squad_club(team_a)
    role = str(getattr(ball_to, "value", ball_to) or "").upper()

    possession_direction = _attacks_right(
        possession_club, home_club, away_club, minute, fallback_home=True
    )
    if role in ROLE_COORDINATES:
        ball_target = role_coordinates(role, "midfield")
        if not possession_direction:
            ball_target = mirror_point(ball_target)
        if through_ball:
            ball_target = (
                clamp(ball_target[0] + (5.0 if possession_direction else -5.0)),
                ball_target[1],
            )
    else:
        ball_target = (50.0, 50.0)

    previous_ball = previous_snapshot.get("ball")
    if previous_ball:
        ball_point = move_towards(
            (previous_ball["x"], previous_ball["y"]), ball_target, 15.0
        )
    else:
        ball_point = ball_target

    teams = []
    for index, squad in enumerate((team_a, team_b)):
        club = _squad_club(squad)
        attacks_right = _attacks_right(
            club, home_club, away_club, minute, fallback_home=(index == 0)
        )
        direction = 1.0 if attacks_right else -1.0
        in_possession = club == possession_club
        instruction = _squad_instruction(squad)
        profile = _defensive_profile(squad)
        transition_profile = _transition_profile(squad)
        attacking_profile = _in_possession_profile(squad) if in_possession else {}
        previous_possession = previous_snapshot.get("possession_club")
        possession_just_won = bool(previous_possession and previous_possession != club and in_possession)
        possession_just_lost = bool(previous_possession == club and not in_possession)
        offside_trap_active = bool(
            not in_possession and profile.get("offside_trap")
            and (ball_point[0] > 50.0 if attacks_right else ball_point[0] < 50.0)
        )
        pressing = float(profile.get("pressing", 0.15))
        line_risk = float(profile.get("line_risk", 0.0))
        previous_team = previous_teams.get(club, {})
        previous_players = {
            str(player.get("id")): player
            for player in previous_team.get("players", [])
        }
        # Resolve the opponent's previous snapshot before attacking movement
        # uses it to calculate the shared offside reference.
        opponent_squad = team_b if index == 0 else team_a
        opponent_club = _squad_club(opponent_squad)
        opponent_snapshot = previous_teams.get(opponent_club, {})

        players = []
        seen = set()
        player_entries = []
        # Substitutes inherit the outgoing player's last pitch location.
        # This keeps a substitution continuous instead of spawning the new
        # player at a distant formation anchor.
        previous_players_by_name = {
            str(item.get("name", "")): item
            for item in previous_team.get("players", [])
        }
        substitution_entries = {}
        for change in (getattr(squad, "sub_changes", []) or []):
            incoming_name = str(getattr(change, "on", "") or "")
            outgoing_name = str(getattr(change, "off", "") or "")
            outgoing_state = previous_players_by_name.get(outgoing_name)
            if incoming_name and outgoing_state:
                substitution_entries[incoming_name] = outgoing_state
        player_instructions = getattr(
            getattr(squad, "tactics", None), "player_instructions", {}
        ) or {}
        manager = getattr(squad, "manager", {}) or {}
        awareness = (
            manager.get("tactical_awareness", 5.0)
            if isinstance(manager, dict)
            else getattr(manager, "tactical_awareness", 5.0)
        )
        awareness = max(0.0, min(10.0, float(awareness or 0.0)))
        for group in ("goalkeeper", "defence", "midfield", "attack"):
            line_height = profile.get("defensive_line", "standard")
            block_height = profile.get("block", "mid")
            line_shift = {
                "deep": {"defence": -5.0, "midfield": -3.5},
                "standard": {"defence": 0.0, "midfield": 0.0},
                "high": {"defence": 8.0, "midfield": 7.0},
            }.get(line_height, {}).get(group, 0.0)
            block_shift = {
                "low": {"defence": -1.5, "midfield": -1.0},
                "mid": {"defence": 0.0, "midfield": 0.0},
                "high": {"defence": 2.0, "midfield": 2.0},
            }.get(block_height, {}).get(group, 0.0)
            for player in getattr(squad, group, []):
                player_id = getattr(player, "id", None)
                identity = str(
                    player_id if player_id is not None
                    else getattr(player, "slug", getattr(player, "full_name", "unknown"))
                )
                if identity in seen:
                    continue
                seen.add(identity)
                player_position = getattr(player, "match_position", "") or getattr(player, "position", "")
                player_position = str(getattr(player_position, "value", player_position)).upper()
                player_instruction = player_instructions.get(identity, {})
                anchor = role_coordinates(player_position, group)
                if not attacks_right:
                    anchor = mirror_point(anchor)

                # A high defensive line is a team-shape instruction, not just
                # an out-of-possession pressing modifier. Keep the defence and
                # midfield connected to the forwards in either phase.
                if group in ("defence", "midfield"):
                    player_speed = max(0.0, min(10.0, float(getattr(player, "speed", 5.0) or 0.0)))
                    player_positioning = max(0.0, min(10.0, float(getattr(player, "positioning", 5.0) or 0.0)))
                    player_stamina = max(0.0, min(10.0, float(getattr(player, "stamina", 5.0) or 0.0)))
                    line_attribute = (
                        (player_speed * 0.55 + player_positioning * 0.45)
                        if group == "defence"
                        else (player_stamina * 0.45 + player_positioning * 0.55)
                    )
                    player_execution = 0.88 + (line_attribute * 0.012)
                    tactical_execution = (0.85 + (awareness * 0.03)) * player_execution
                    anchor = (
                        clamp(anchor[0] + (direction * (line_shift + block_shift) * tactical_execution)),
                        anchor[1],
                    )

                if profile.get("identity") == "park_the_bus" and not in_possession and group != "goalkeeper":
                    own_half_depth = {"defence": 22.0, "midfield": 35.0, "attack": 46.0}.get(group, 35.0)
                    anchor = (
                        5.0 + own_half_depth if attacks_right else 95.0 - own_half_depth,
                        anchor[1],
                    )

                movement_instruction = (
                    player_instruction.get(
                        "attacking_movement",
                        "roam" if player_position in ("CAM", "LAM", "RAM") else "balanced",
                    )
                    if isinstance(player_instruction, dict)
                    else getattr(
                        player_instruction, "attacking_movement",
                        "roam" if player_position in ("CAM", "LAM", "RAM") else "balanced",
                    )
                )
                defensive_duty = (
                    player_instruction.get("defensive_duty", "balanced")
                    if isinstance(player_instruction, dict)
                    else getattr(player_instruction, "defensive_duty", "balanced")
                )
                specialist_role = (
                    player_instruction.get("role", "none")
                    if isinstance(player_instruction, dict)
                    else getattr(player_instruction, "role", "none")
                )

                if in_possession:
                    width = attacking_profile.get("attacking_width", "balanced")
                    if width == "wide":
                        anchor = (anchor[0], clamp(50.0 + ((anchor[1] - 50.0) * 1.18)))
                    elif width == "narrow":
                        anchor = (anchor[0], clamp(50.0 + ((anchor[1] - 50.0) * 0.72)))
                    if defensive_duty == "join_attack" and group in ("defence", "midfield"):
                        anchor = (clamp(anchor[0] + (direction * 4.0)), anchor[1])
                    if movement_instruction == "stay_wide":
                        anchor = (anchor[0], 50.0 + ((anchor[1] - 50.0) * 1.25))
                    elif movement_instruction == "cut_inside":
                        anchor = (clamp(anchor[0] + (direction * 2.0)), 50.0 + ((anchor[1] - 50.0) * 0.35))
                    elif movement_instruction == "get_forward":
                        anchor = (clamp(anchor[0] + (direction * 5.0)), anchor[1])
                    elif movement_instruction == "roam":
                        anchor = (clamp(anchor[0] + (direction * 1.5)), 50.0 + ((anchor[1] - 50.0) * 0.65))

                    # Specialist roles alter the player's actual tactical lane and support position.
                    if specialist_role == "ball_playing_defender" and group == "defence":
                        anchor = (clamp(anchor[0] + (direction * 2.5)), anchor[1])
                    elif specialist_role == "no_nonsense_centre_back" and group == "defence":
                        anchor = (clamp(anchor[0] - (direction * 1.5)), anchor[1])
                    elif specialist_role == "deep_lying_playmaker" and group == "midfield":
                        anchor = (clamp(anchor[0] - (direction * 3.5)), 50.0 + ((anchor[1] - 50.0) * 0.7))
                    elif specialist_role == "box_to_box_midfielder" and group == "midfield":
                        anchor = (clamp(anchor[0] + (direction * 3.5)), anchor[1])
                    elif specialist_role == "inside_forward" and group == "attack":
                        anchor = (clamp(anchor[0] + (direction * 2.5)), 50.0 + ((anchor[1] - 50.0) * 0.42))
                    elif specialist_role == "target_forward" and group == "attack":
                        anchor = (clamp(anchor[0] + (direction * 3.0)), 50.0 + ((anchor[1] - 50.0) * 0.35))

                    if player_position in ("LB", "RB", "LWB", "RWB"):
                        # Manager-selected specialist roles take precedence over
                        # the legacy team-wide wide_support instruction.
                        if specialist_role == "attacking_fullback":
                            anchor = (clamp(anchor[0] + (direction * 28.0)), anchor[1])
                        elif specialist_role == "underlapping_fullback":
                            anchor = (
                                clamp(anchor[0] + (direction * 17.0)),
                                50.0 + ((anchor[1] - 50.0) * 0.58),
                            )
                        elif specialist_role == "inverted_fullback":
                            anchor = (
                                clamp(anchor[0] + (direction * 18.0)),
                                50.0 + ((anchor[1] - 50.0) * 0.42),
                            )
                        elif specialist_role == "defensive_fullback":
                            anchor = (clamp(anchor[0] - (direction * 1.0)), anchor[1])
                        else:
                            support = attacking_profile.get("wide_support", "balanced")
                            if support == "overlap":
                                anchor = (clamp(anchor[0] + (direction * 5.0)), anchor[1])
                            elif support == "underlap":
                                anchor = (
                                    clamp(anchor[0] + (direction * 3.0)),
                                    50.0 + ((anchor[1] - 50.0) * 0.55),
                                )
                    if group == "defence" and attacking_profile.get("build_up") == "play_out":
                        anchor = (anchor[0] + (direction * 2.0), anchor[1])
                    if possession_just_won:
                        transition = transition_profile.get("after_possession_won", "hold_shape")
                        if transition == "counter":
                            counter_push = {"attack": 7.0, "midfield": 4.5, "defence": 1.5}.get(group, 0.0)
                            anchor = (clamp(anchor[0] + (direction * counter_push)), anchor[1])
                        else:
                            anchor = (clamp(anchor[0] - (direction * 1.0)), anchor[1])
                else:
                    compactness = profile.get("defensive_compactness", "standard")
                    compactness_scale = {"narrow": 0.68, "standard": 1.0, "wide": 1.25}.get(compactness, 1.0)
                    width_scale = {"narrow": 0.82, "balanced": 1.0, "wide": 1.18}.get(profile.get("defensive_width", "balanced"), 1.0)
                    anchor = (anchor[0], clamp(50.0 + ((anchor[1] - 50.0) * compactness_scale * width_scale)))
                    anchor = _compact_defensive_anchor(
                        anchor, ball_point, group, compactness
                    )
                    if group == "defence" and offside_trap_active:
                        ball_in_opponent_half = (
                            ball_point[0] > 50.0 if attacks_right else ball_point[0] < 50.0
                        )
                        if ball_in_opponent_half:
                            anchor = (clamp(anchor[0] + (direction * 4.0)), anchor[1])
                    if specialist_role == "ball_playing_defender" and group == "defence":
                        anchor = (clamp(anchor[0] + (direction * 1.5)), anchor[1])
                    elif specialist_role == "no_nonsense_centre_back" and group == "defence":
                        anchor = (clamp(anchor[0] - (direction * 1.5)), anchor[1])
                    elif specialist_role == "deep_lying_playmaker" and group == "midfield":
                        anchor = (clamp(anchor[0] - (direction * 2.0)), 50.0 + ((anchor[1] - 50.0) * 0.7))
                    elif specialist_role == "box_to_box_midfielder" and group == "midfield":
                        anchor = (clamp(anchor[0] + (direction * 1.5)), anchor[1])
                    elif specialist_role == "sweeper_keeper" and group == "goalkeeper":
                        anchor = (clamp(anchor[0] + (direction * 5.0)), anchor[1])
                    if defensive_duty == "stay_back" and group in ("defence", "midfield"):
                        anchor = (clamp(anchor[0] - (direction * 3.0)), anchor[1])
                previous_player = previous_players.get(identity)
                substitute_source = substitution_entries.get(
                    str(getattr(player, "full_name", ""))
                ) if previous_player is None else None
                position_source = previous_player or substitute_source
                previous_point = (
                    (float(position_source["x"]), float(position_source["y"]))
                    if position_source else anchor
                )
                previous_role = (
                    str(position_source.get("position", "")).upper()
                    if position_source else player_position
                )
                previous_group = (
                    str(position_source.get("group", ""))
                    if position_source else group
                )
                player_entries.append({
                    "player": player,
                    "id": identity,
                    "name": getattr(player, "full_name", "Player"),
                    "position": player_position,
                    "role": specialist_role,
                    "movement_instruction": movement_instruction,
                    "group": group,
                    "anchor": anchor,
                    "previous": previous_point,
                    "previous_state": previous_player or substitute_source or {},
                    "had_previous": previous_player is not None,
                    "is_substitute_entry": substitute_source is not None,
                    "role_changed": bool(
                        position_source
                        and (previous_role != player_position or previous_group != group)
                    ),
                })

        # Prefer the exact receiver/carrier selected by the match engine.
        # Role-only matching can animate a different player when several
        # players share a positional bucket.
        carrier = next(
            (
                entry for entry in player_entries
                if in_possession and ball_carrier_id
                and str(entry["id"]) == str(ball_carrier_id)
            ),
            None,
        )
        if carrier is None:
            carrier = next(
                (
                    entry for entry in player_entries
                    if in_possession and entry["position"] == role
                ),
                None,
            )
        # The second-last defender is shared by every potential runner in
        # this snapshot. Sort the opponent line once instead of once per runner.
        opponent_players = opponent_snapshot.get("players", [])
        second_last_opponent_x = None
        if carrier and len(opponent_players) >= 2 and carrier.get("previous"):
            ordered_opponents = sorted(
                opponent_players,
                key=lambda player: float(player.get("x", 50.0)),
                reverse=direction > 0,
            )
            second_last_opponent_x = float(
                ordered_opponents[1].get("x", carrier["previous"][0])
            )

        # Pick one advanced player to offer a deeper build-up outlet.
        drop_support_entry = None
        drop_support_target = None
        if in_possession and carrier and not possession_just_won:
            drop_candidates = []
            for candidate in player_entries:
                decision = _dynamic_drop_deeper_target(
                    candidate, carrier, ball_point, direction, player_entries,
                    opponent_players, attacking_profile,
                )
                if decision:
                    target, score = decision
                    drop_candidates.append((score, candidate, target))
            if drop_candidates:
                drop_candidates.sort(key=lambda item: item[0], reverse=True)
                _, drop_support_entry, drop_support_target = drop_candidates[0]

        def individual_pressing(entry):
            instruction = player_instructions.get(entry["id"], {})
            if isinstance(instruction, dict):
                return instruction.get("pressing", "standard")
            return getattr(instruction, "pressing", "standard")

        press_candidates = [
            entry for entry in player_entries
            if (
                not in_possession
                and entry["group"] != "goalkeeper"
                and individual_pressing(entry) != "hold_position"
            )
        ]
        pressers = set()
        if press_candidates:
            press_candidates.sort(
                key=lambda entry: (
                    0 if individual_pressing(entry) == "press_more" else 1,
                    distance(entry["previous"], ball_point),
                )
            )
            intensity = profile.get("pressing_intensity", "standard")
            press_count = {"low": 1, "standard": 2, "high": 3, "maximum": 4}.get(intensity, 2)
            previous_possession = previous_snapshot.get("possession_club")
            counterpress = (
                profile.get("after_possession_lost") == "counter_press"
                and previous_possession == club
            )
            regrouping = (
                possession_just_lost
                and profile.get("after_possession_lost", "regroup") == "regroup"
            )
            if counterpress:
                press_count = min(len(press_candidates), max(3, press_count + 1))
            elif regrouping:
                press_count = 0
            else:
                trigger = profile.get("pressing_trigger", "standard")
                trigger_met = trigger == "standard"
                if trigger == "wide_area":
                    trigger_met = ball_point[1] <= 20.0 or ball_point[1] >= 80.0
                elif trigger == "goalkeeper":
                    trigger_met = role == "GK"
                elif trigger == "back_pass":
                    path = previous_snapshot.get("ball_path") or {}
                    previous_players_for_trigger = {
                        str(player.get("id")): player
                        for team in previous_snapshot.get("teams", [])
                        for player in team.get("players", [])
                    }
                    passer = previous_players_for_trigger.get(str(path.get("passer_id")))
                    receiver = previous_players_for_trigger.get(str(path.get("receiver_id")))
                    if passer and receiver:
                        attacking_right = next(
                            (team.get("attacks_right", True)
                             for team in previous_snapshot.get("teams", [])
                             if team.get("club") == possession_club),
                            True,
                        )
                        progress = (receiver["x"] - passer["x"]) * (1 if attacking_right else -1)
                        trigger_met = progress < -2.0
                elif trigger == "poor_touch":
                    # A loose/uncertain action is represented by a non-pass
                    # possession action; do not treat completed passes as triggers.
                    trigger_met = not pass_type and role not in ("GK", "")
                if trigger_met:
                    pressers = {entry["id"] for entry in press_candidates[:press_count]}

        # Defenders not stepping out to press track the nearest advanced
        # opponent. This creates individual marking behaviour without
        # abandoning the team's defensive line.
        opponent_squad = team_b if index == 0 else team_a
        opponent_club = _squad_club(opponent_squad)
        opponent_snapshot = previous_teams.get(opponent_club, {})
        marking_targets = [
            player for player in opponent_snapshot.get("players", [])
            if player.get("group") in ("attack", "midfield")
        ]
        # Every defending midfielder screens the same ball-to-threat lane.
        # Resolve that shared nearest threat once for this snapshot.
        nearest_midfield_threat = (
            min(
                marking_targets,
                key=lambda target: distance(
                    ball_point, (target["x"], target["y"])
                ),
            )
            if marking_targets else None
        )

        # Reserve each chosen support pocket as we go so teammates spread
        # across distinct passing lanes instead of converging on one coordinate.
        reserved_support_targets = []
        for entry in player_entries:
            anchor = entry["anchor"]
            previous_point = entry["previous"]
            movement = "hold_shape"

            if entry.get("is_substitute_entry"):
                current_point = move_towards(previous_point, anchor, 3.0)
                movement = "substitution_entry"
            elif not entry["had_previous"]:
                current_point = anchor
                movement = "starting_position"
            elif entry.get("role_changed"):
                current_point = move_towards(previous_point, anchor, 2.4)
                movement = "formation_shift"
            elif in_possession and carrier and entry["id"] == carrier["id"]:
                carry_target = _best_carry_destination(
                    previous_snapshot, previous_point, club, direction
                ) if previous_snapshot else (
                    clamp(previous_point[0] + (direction * 5.0)), previous_point[1]
                )
                current_point = move_towards(previous_point, carry_target, 2.5)
                movement = "carry_to_space"
            elif in_possession and entry["group"] in ("attack", "midfield", "defence"):
                forward_push = 4.0 if instruction == "attacking" else (
                    3.0 if instruction in ("creative", "central_play") else 1.5
                )
                tempo = attacking_profile.get("tempo", "standard")
                tempo_scale = {"slow": 0.75, "standard": 1.0, "fast": 1.25}.get(tempo, 1.0)
                transition = transition_profile.get("after_possession_won", "hold_shape")
                if possession_just_won and transition == "counter":
                    tempo_scale = max(tempo_scale, 1.45)
                    forward_push += 2.0
                elif possession_just_won and transition == "explosive_counter":
                    tempo_scale = max(tempo_scale, 1.85)
                    base_push = {"attack": 10.0, "midfield": 8.0, "defence": 0.0}.get(entry["group"], 0.0)
                    if entry["group"] == "defence" and entry["position"] in ("LB", "RB", "LWB", "RWB"):
                        base_push += 12.0
                    runner = entry["player"]
                    speed = max(0.0, min(10.0, float(getattr(runner, "speed", 5.0) or 0.0)))
                    stamina = max(0.0, min(10.0, float(getattr(runner, "stamina", 5.0) or 0.0)))
                    if entry["group"] == "attack":
                        technical = max(0.0, min(10.0, float(getattr(runner, "dribbling", 5.0) or 0.0)))
                    elif entry["group"] == "defence":
                        technical = max(0.0, min(10.0, float(getattr(runner, "crossing", 5.0) or 0.0)))
                    else:
                        technical = max(0.0, min(10.0, float(getattr(runner, "passing", 5.0) or 0.0)))
                    runner_quality = 0.82 + ((speed * 0.4 + stamina * 0.3 + technical * 0.3) * 0.036)
                    manager = getattr(squad, "manager", {}) or {}
                    awareness = manager.get("tactical_awareness", 5.0) if isinstance(manager, dict) else getattr(manager, "tactical_awareness", 5.0)
                    counter_execution = 0.85 + (max(0.0, min(10.0, float(awareness or 0.0))) * 0.03)
                    forward_push += base_push * runner_quality * counter_execution
                elif possession_just_won and transition == "hold_shape":
                    tempo_scale = min(tempo_scale, 0.75)
                    forward_push *= 0.5
                target = _off_ball_support_target(
                    entry, ball_point, direction, player_entries,
                    opponent_players, attacking_profile,
                    reserved_targets=reserved_support_targets,
                )
                dropping_deeper = bool(drop_support_entry and entry["id"] == drop_support_entry["id"])
                if dropping_deeper:
                    target = drop_support_target
                run_target = _run_in_behind_target(
                    entry, carrier, opponent_snapshot, direction,
                    second_last_x=second_last_opponent_x,
                )
                wide_midfielder_run = _wide_midfielder_attacking_target(
                    entry, carrier, ball_point, direction, player_entries,
                    opponent_players, attacking_profile,
                    _manager_risk_appetite(squad, manager),
                )
                roaming_cam = (
                    entry["position"] in ("CAM", "LAM", "RAM")
                    and entry.get("movement_instruction") == "roam"
                )
                if roaming_cam and not possession_just_won and not dropping_deeper:
                    target = _roaming_cam_target(
                        entry, ball_point, direction, player_entries,
                        opponent_players, attacking_profile,
                    )
                    run_target = None
                elif (
                    wide_midfielder_run and not possession_just_won
                    and not dropping_deeper
                    and entry.get("movement_instruction") != "drop_deeper"
                ):
                    target = wide_midfielder_run[0]
                    run_target = target
                elif run_target and not possession_just_won and not dropping_deeper:
                    target = run_target
                movement_step = 2.35 * tempo_scale
                if possession_just_won and transition == "explosive_counter":
                    movement_step = min(5.0, movement_step + 1.2) * runner_quality
                elif run_target and not possession_just_won and not dropping_deeper:
                    speed = max(0.0, min(10.0, float(getattr(entry["player"], "speed", 5.0) or 0.0)))
                    movement_step = min(3.2, 1.6 + (speed * 0.16))
                elif dropping_deeper:
                    movement_step = 2.2 * tempo_scale
                current_point = move_towards(previous_point, target, movement_step)
                if not dropping_deeper and not run_target and not possession_just_won:
                    reserved_support_targets.append(target)
                movement = (
                    "drop_deeper_support" if dropping_deeper
                    else "roaming_support" if roaming_cam and not possession_just_won
                    else "run_in_behind" if run_target and not possession_just_won
                    else "support_run" if entry["group"] != "defence"
                    else "build_up_support"
                )
            elif not in_possession and possession_just_lost and profile.get("after_possession_lost", "regroup") == "regroup":
                current_point = move_towards(previous_point, anchor, 2.2)
                movement = "regroup"
            elif not in_possession and entry["id"] in pressers:
                press_step = max(0.8, min(3.6, 0.8 + (pressing * 2.0)))
                if individual_pressing(entry) == "press_more":
                    press_step = min(4.2, press_step * 1.25)
                # Counter-pressers react more sharply immediately after the
                # team loses possession; ordinary pressing remains measured.
                if profile.get("after_possession_lost") == "counter_press" and previous_snapshot.get("possession_club") == club:
                    press_step = min(4.0, press_step + 0.8)
                current_point = move_towards(previous_point, ball_point, press_step)
                movement = "press"
                _apply_pressing_fatigue(
                    entry["player"], minute, profile.get("pressing_intensity", "standard")
                )
            elif not in_possession and entry["group"] == "defence" and marking_targets:
                nearest_threat = min(
                    marking_targets,
                    key=lambda target: distance(
                        previous_point, (target["x"], target["y"])
                    ),
                )
                threat_point = (nearest_threat["x"], nearest_threat["y"])
                marking_mode = profile.get("marking", "zonal")
                player_instruction = getattr(getattr(squad, "tactics", None), "player_instructions", {}) or {}
                individual = player_instruction.get(entry["id"], {})
                defensive_duty = (
                    individual.get("defensive_duty", "balanced")
                    if isinstance(individual, dict)
                    else getattr(individual, "defensive_duty", "balanced")
                )
                marking_distance = 30.0 if defensive_duty == "mark_tighter" else 22.0
                if marking_mode == "man_to_man" or distance(previous_point, threat_point) <= marking_distance:
                    mark_step = 1.8 if marking_mode == "man_to_man" or defensive_duty == "mark_tighter" else 1.2
                    current_point = move_towards(previous_point, threat_point, mark_step)
                    movement = "man_mark" if marking_mode == "man_to_man" else "mark"
                else:
                    target = (
                        clamp(anchor[0] + direction * line_risk * 4.0),
                        anchor[1],
                    )
                    line_step = 2.5 if offside_trap_active else 1.0
                    current_point = move_towards(previous_point, target, line_step)
                    movement = "offside_trap" if offside_trap_active else "defensive_line"
            elif not in_possession and entry["group"] == "midfield" and nearest_midfield_threat:
                threat_point = (
                    nearest_midfield_threat["x"],
                    nearest_midfield_threat["y"],
                )
                screen_point = (
                    (ball_point[0] * 0.58) + (threat_point[0] * 0.42),
                    (ball_point[1] * 0.58) + (threat_point[1] * 0.42),
                )
                current_point = move_towards(previous_point, screen_point, 0.9)
                movement = "cover_shadow"
            elif not in_possession and entry["group"] == "defence":
                target = (
                    clamp(anchor[0] + direction * line_risk * 4.0),
                    anchor[1],
                )
                line_step = 2.5 if offside_trap_active else 1.0
                current_point = move_towards(previous_point, target, line_step)
                movement = "offside_trap" if offside_trap_active else "defensive_line"
            else:
                current_point = move_towards(previous_point, anchor, 0.7)

            if profile.get("identity") == "park_the_bus" and not in_possession and entry["group"] != "goalkeeper":
                current_point = (
                    min(50.0, current_point[0]) if attacks_right
                    else max(50.0, current_point[0]),
                    current_point[1],
                )

            elapsed_minutes = max(
                0.1,
                float(minute) - float(previous_snapshot.get("minute", minute)),
            ) if entry["had_previous"] else 0.1
            velocity_x = (
                (current_point[0] - previous_point[0]) / elapsed_minutes
                if entry["had_previous"] else 0.0
            )
            velocity_y = (
                (current_point[1] - previous_point[1]) / elapsed_minutes
                if entry["had_previous"] else 0.0
            )
            stamina = max(
                0.0,
                min(10.0, float(getattr(entry["player"], "stamina", 10.0) or 0.0)),
            )
            movement_distance = distance(previous_point, current_point) if entry["had_previous"] else 0.0
            if movement_distance >= 0.25 and entry["had_previous"]:
                fitness = max(1.0, float(getattr(entry["player"], "fitness", 5.0) or 5.0))
                movement_intensity = 1.55 if movement in (
                    "roaming_support", "run_in_behind", "press", "carry_to_space",
                    "drop_deeper_support",
                ) else 1.0
                movement_cost = movement_distance * 0.0012 * movement_intensity * (6.0 / fitness)
                stamina = max(0.0, stamina - movement_cost)
                # Keep precision between spatial ticks; rounding every small
                # movement cost would erase it before it accumulates.
                entry["player"].__dict__["stamina"] = stamina
            players.append({
                "id": entry["id"],
                "name": entry["name"],
                "position": entry["position"],
                "group": entry["group"],
                "role": entry.get("role", "none"),
                "x": current_point[0],
                "y": current_point[1],
                "vx": round(velocity_x, 3),
                "vy": round(velocity_y, 3),
                "movement": movement,
                "movement_intent": movement,
                "stamina": round(stamina, 2),
                "fatigue": round(10.0 - stamina, 2),
                "interceptions": float(getattr(entry["player"], "interceptions", 0.0) or 0.0),
                "tackle_cooldown": max(
                    0.0,
                    float(entry.get("previous_state", {}).get("tackle_cooldown", 0.0) or 0.0),
                ),
                **{
                    attribute: float(getattr(entry["player"], attribute, 5.0) or 0.0)
                    for attribute in (
                        "speed", "passing", "vision", "shooting", "tackling", "positioning", "aggression",
                        "control", "dribbling", "strength", "first_touch",
                        "jumping", "heading", "reflexes", "handling",
                    )
                },
            })

        teams.append({
            "club": club,
            "attacks_right": attacks_right,
            "tactical_instruction": instruction,
            "transition": (
                "explosive_counter" if possession_just_won and transition_profile.get("after_possession_won") == "explosive_counter"
                else "counter_attack" if possession_just_won and transition_profile.get("after_possession_won") == "counter"
                else "hold_shape" if possession_just_won
                else "counter_press" if possession_just_lost and profile.get("after_possession_lost") == "counter_press"
                else "regroup" if possession_just_lost
                else None
            ),
            "goalkeeper_distribution": transition_profile.get("goalkeeper_distribution", "mixed"),
            "defensive_shape": {
                "marking": profile.get("marking", "zonal"),
                "compactness": profile.get("defensive_compactness", "standard"),
                "offside_trap": bool(profile.get("offside_trap", False)),
            },
            "players": players,
        })

    # Keep the ball physically attached to the player currently carrying it.
    # The old role-anchor approximation let the ball drift independently of
    # the player markers, especially between passes and during carries.
    carrier_entry = next(
        (
            player
            for team in teams
            for player in team.get("players", [])
            if ball_carrier_id and str(player.get("id")) == str(ball_carrier_id)
        ),
        None,
    )
    if carrier_entry is None and role:
        # Legacy match actions identify possession by role. Resolve that role
        # to one actual player so the ball is still attached to a real marker.
        possession_team = next(
            (team for team in teams if team.get("club") == possession_club),
            None,
        )
        if possession_team:
            carrier_entry = next(
                (
                    player for player in possession_team.get("players", [])
                    if player.get("position") == role
                ),
                None,
            )
    if carrier_entry:
        ball_point = (carrier_entry["x"], carrier_entry["y"])
        if not ball_carrier_id:
            ball_carrier_id = str(carrier_entry.get("id"))
        if hasattr(match, "__dict__"):
            match.__dict__["_spatial_ball_carrier_id"] = str(carrier_entry.get("id"))

    ball_path = None
    if pass_from_player_id and target_player_id and previous_snapshot:
        previous_players = [
            (team, player)
            for team in previous_snapshot.get("teams", [])
            for player in team.get("players", [])
        ]
        passer_entry = next((player for team, player in previous_players if str(player.get("id")) == str(pass_from_player_id)), None)
        receiver_entry = next(
            (
                player
                for team in teams
                for player in team.get("players", [])
                if str(player.get("id")) == str(target_player_id)
            ),
            None,
        )
        if passer_entry and receiver_entry:
            end_point = (
                (interception["x"], interception["y"])
                if interception else (receiver_entry["x"], receiver_entry["y"])
            )
            start_point = (passer_entry["x"], passer_entry["y"])
            ball_point = end_point
            ball_path = {
                "start": {"x": start_point[0], "y": start_point[1]},
                "end": {"x": end_point[0], "y": end_point[1]},
                "receiver_id": str(target_player_id),
                "passer_id": str(pass_from_player_id),
                "pass_type": pass_type or "pass",
                "intercepted": bool(interception),
                "interceptor_id": interception.get("id") if interception else None,
                "interceptor_name": interception.get("name") if interception else None,
            }

    last_action = getattr(match, "__dict__", {}).get("_spatial_last_action")
    if isinstance(last_action, dict):
        last_action = dict(last_action)
        if target_player_id:
            actual_receiver = next(
                (
                    player for team in teams
                    for player in team.get("players", [])
                    if str(player.get("id")) == str(target_player_id)
                ),
                None,
            )
            if actual_receiver:
                last_action["target_player_id"] = str(target_player_id)
                last_action["target_player_name"] = actual_receiver.get("name")

    previous_ball_point = (
        (float(previous_ball.get("x", ball_point[0])), float(previous_ball.get("y", ball_point[1])))
        if previous_ball else ball_point
    )
    elapsed_minutes = max(
        0.1,
        float(minute) - float(previous_snapshot.get("minute", minute)),
    ) if previous_ball else 0.1
    ball_state = {
        "x": ball_point[0],
        "y": ball_point[1],
        "vx": round((ball_point[0] - previous_ball_point[0]) / elapsed_minutes, 3),
        "vy": round((ball_point[1] - previous_ball_point[1]) / elapsed_minutes, 3),
        "mode": "controlled" if carrier_entry else "loose",
        "carrier_id": str(carrier_entry.get("id")) if carrier_entry else None,
    }
    snapshot = {
        "state_version": 1,
        "minute": round(float(minute), 1),
        "pitch": {
            "min_x": PITCH_MIN,
            "max_x": PITCH_MAX,
            "min_y": PITCH_MIN,
            "max_y": PITCH_MAX,
            "left_goal_x": PITCH_MIN,
            "right_goal_x": PITCH_MAX,
            "goal_center_y": 50.0,
        },
        "possession_club": possession_club,
        "transition": (
            "possession_won" if previous_snapshot.get("possession_club") and previous_snapshot.get("possession_club") != possession_club
            else None
        ),
        "ball_to": role or None,
        "ball": {"x": ball_point[0], "y": ball_point[1]},
        "ball_state": ball_state,
        "ball_position_type": "pass_path" if ball_path else "role_anchor",
        "ball_path": ball_path,
        "through_ball": bool(through_ball),
        "last_action": last_action,
        "active_player_count": sum(len(team.get("players", [])) for team in teams),
        "teams": teams,
    }
    # Persist one authoritative live state while retaining spatial_snapshots
    # as the historical event trail used by replays and existing consumers.
    try:
        match.spatial_state = snapshot
    except (AttributeError, TypeError):
        if hasattr(match, "__dict__"):
            match.__dict__["spatial_state"] = snapshot
    return snapshot


def _snapshot_player(snapshot, player):
    """Find a player's last recorded spatial position."""
    if not snapshot:
        return None
    player_id = getattr(player, "id", None)
    player_name = getattr(player, "full_name", None)
    player_club = str(getattr(player, "club", ""))
    for team in snapshot.get("teams", []):
        if team.get("club") != player_club:
            continue
        for entry in team.get("players", []):
            if (
                (player_id is not None and str(entry.get("id")) == str(player_id))
                or (player_name and entry.get("name") == player_name)
            ):
                return entry, team
    return None


def _point_to_segment_distance(point, start, end):
    """Measure how close a defender is to the actual pass corridor."""
    dx, dy = end[0] - start[0], end[1] - start[1]
    length_squared = (dx * dx) + (dy * dy)
    if length_squared <= 0.0001:
        return distance(point, start)
    projection = (((point[0] - start[0]) * dx) + ((point[1] - start[1]) * dy)) / length_squared
    # Receiver and passer pressure is scored separately; only score the
    # corridor between the two endpoints for interception risk.
    if projection <= 0.12 or projection >= 0.88:
        return 20.0
    closest = (start[0] + (projection * dx), start[1] + (projection * dy))
    return distance(point, closest)


def spatial_receiver_role(squad, passer, preferred_role, timeline, through_ball=False):
    """Scan every teammate's coordinates and select the best passing option.

    Position labels are retained only as a compatibility value for the recursive
    match-engine interface. They do not determine receiver eligibility or ranking.
    """
    timeline.__dict__.pop("_spatial_pending_receiver_id", None)
    snapshots = getattr(timeline, "spatial_snapshots", []) or []
    if not snapshots:
        return preferred_role

    snapshot = snapshots[-1]
    passer_match = _snapshot_player(snapshot, passer)
    if not passer_match:
        return preferred_role

    passer_position, passing_team = passer_match
    passer_point = (float(passer_position["x"]), float(passer_position["y"]))
    direction = 1.0 if passing_team.get("attacks_right", True) else -1.0
    opposition = [
        (float(player["x"]), float(player["y"]))
        for team in snapshot.get("teams", [])
        if team.get("club") != passing_team.get("club")
        for player in team.get("players", [])
    ]
    tactics = getattr(squad, "tactics", None)
    instructions = getattr(tactics, "in_possession", None)
    directness = getattr(instructions, "passing_directness", "mixed")
    tempo = getattr(instructions, "tempo", "standard")
    manager = getattr(squad, "manager", {}) or {}
    awareness = manager.get("tactical_awareness", 5.0) if isinstance(manager, dict) else getattr(manager, "tactical_awareness", 5.0)
    awareness = max(0.0, min(10.0, float(awareness or 0.0)))
    vision = max(0.0, min(10.0, float(getattr(passer, "vision", 5.0) or 0.0)))
    preferred = str(getattr(preferred_role, "value", preferred_role)).upper()

    # The pass corridor is evaluated for each candidate individually. A
    # defender near the segment is more dangerous than one merely near the
    # receiver or passer.
    candidates = []
    for group in ("goalkeeper", "defence", "midfield", "attack"):
        for teammate in getattr(squad, group, []):
            if str(getattr(teammate, "id", "")) == str(getattr(passer, "id", "")):
                continue
            teammate_match = _snapshot_player(snapshot, teammate)
            if not teammate_match:
                continue
            entry, _ = teammate_match
            target = (float(entry["x"]), float(entry["y"]))
            separation = distance(passer_point, target)
            if separation < 2.0:
                continue

            forward_progress = (target[0] - passer_point[0]) * direction
            nearest_opponent = min((distance(target, opponent) for opponent in opposition), default=25.0)
            corridor_clearance = min(
                (_point_to_segment_distance(opponent, passer_point, target) for opponent in opposition),
                default=20.0,
            )
            # Ignore defenders clustered right beside the passer/receiver when
            # measuring the middle of the lane; receiver pressure is scored
            # separately above.
            lane_penalty = max(0.0, 5.5 - corridor_clearance) * 1.15
            pressure_penalty = max(0.0, 5.0 - nearest_opponent) * 0.85

            if directness == "short":
                progress_weight, distance_weight = 0.10, 0.20
            elif directness == "direct":
                progress_weight, distance_weight = 0.42, 0.045
            else:
                progress_weight, distance_weight = 0.23, 0.09
            if through_ball:
                progress_weight, distance_weight = max(progress_weight, 0.58), 0.11
            elif tempo == "slow":
                distance_weight += 0.035

            # Forward options are preferred, but a safe recycle pass remains
            # viable when every progressive lane is crowded or covered.
            progress_score = max(-18.0, min(24.0, forward_progress)) * progress_weight
            if forward_progress < -1.0:
                progress_score -= min(5.0, abs(forward_progress) * 0.12)
            openness_score = min(nearest_opponent, 20.0) * (0.24 + awareness * 0.012 + vision * 0.008)
            run_bonus = 2.5 if entry.get("movement") in ("run_in_behind", "support_run") else 0.0
            teammate_position = str(getattr(getattr(teammate, "match_position", ""), "value", getattr(teammate, "match_position", ""))).upper()
            roaming_bonus = 0.0
            if teammate_position in ("CAM", "LAM", "RAM"):
                roaming_bonus = 1.0 + (
                    max(0.0, min(10.0, float(getattr(teammate, "vision", 5.0) or 0.0))) * 0.08
                    + max(0.0, min(10.0, float(getattr(teammate, "positioning", 5.0) or 0.0))) * 0.06
                )
                if entry.get("movement") in ("roaming_support", "drop_deeper_support", "run_in_behind"):
                    roaming_bonus += 0.8
            preferred_bonus = 0.35 if teammate_position == preferred else 0.0
            score = (
                progress_score + openness_score + run_bonus + roaming_bonus + preferred_bonus
                + min(corridor_clearance, 12.0) * 0.22
                - (separation * distance_weight)
                - lane_penalty - pressure_penalty
            )
            if through_ball and forward_progress <= 1.0:
                score -= 8.0
            role = getattr(teammate, "match_position", "") or getattr(teammate, "position", "")
            role_value = str(getattr(role, "value", role)).upper()
            bucket = ROLE_BUCKETS.get(role_value)
            if bucket is None:
                # Unknown role labels still remain eligible; the legacy
                # interface receives a neutral midfield bucket.
                bucket = "CM"
            candidates.append((score, str(getattr(teammate, "id", "")), bucket, target))

    if not candidates:
        return preferred_role
    candidates.sort(key=lambda candidate: candidate[0], reverse=True)
    best_score, receiver_id, bucket, target = candidates[0]
    timeline.__dict__["_spatial_pending_receiver_id"] = receiver_id
    timeline.__dict__["_spatial_selected_pass_target"] = {
        "receiver_id": receiver_id,
        "x": target[0],
        "y": target[1],
        "score": round(best_score, 3),
    }
    return bucket

def consume_spatial_receiver_id(timeline):
    """Consume the unique receiver selected by the immediately preceding role choice."""
    return timeline.__dict__.pop("_spatial_pending_receiver_id", None)



def _best_carry_destination(snapshot, start, club, direction):
    """Choose a forward destination by comparing actual pitch-space options."""
    opponents = [
        (float(player["x"]), float(player["y"]))
        for team in snapshot.get("teams", []) if team.get("club") != club
        for player in team.get("players", [])
    ]
    teammates = [
        (float(player["x"]), float(player["y"]))
        for team in snapshot.get("teams", []) if team.get("club") == club
        for player in team.get("players", [])
        if distance(start, (player["x"], player["y"])) > 2.0
    ]
    if not opponents:
        return (clamp(start[0] + (direction * 8.0)), start[1])

    candidates = []
    # Sample several distances and lateral angles. A carrier can attack
    # diagonally into a channel instead of being forced straight forward.
    for travel in (4.0, 7.0, 10.0):
        for angle in (-38, -24, -12, 0, 12, 24, 38):
            radians = angle * pi / 180.0
            target = clamp_point((
                start[0] + (direction * travel * cos(radians)),
                start[1] + (travel * sin(radians)),
            ))
            progress = (target[0] - start[0]) * direction
            if progress < 1.5:
                continue
            nearest = min(distance(target, opponent) for opponent in opponents)
            lane_clearance = min(
                _point_to_segment_distance(opponent, start, target)
                for opponent in opponents
            )
            teammate_clearance = min(
                (distance(target, teammate) for teammate in teammates),
                default=18.0,
            )
            sideline_penalty = max(0.0, 5.0 - min(target[1], 100.0 - target[1])) * 0.35
            pressure_penalty = max(0.0, 4.0 - nearest) * 1.8
            lane_penalty = max(0.0, 3.0 - lane_clearance) * 1.25
            crowding_penalty = max(0.0, 5.0 - teammate_clearance) * 0.25
            score = (
                (progress * 0.42)
                + (min(nearest, 16.0) * 0.38)
                + (min(lane_clearance, 10.0) * 0.42)
                + (min(teammate_clearance, 12.0) * 0.08)
                - sideline_penalty - pressure_penalty
                - lane_penalty - crowding_penalty
            )
            candidates.append((score, target))
    if not candidates:
        return (clamp(start[0] + (direction * 3.0)), start[1])
    candidates.sort(key=lambda item: item[0], reverse=True)
    return candidates[0][1]


def spatial_carry_opportunity(timeline, carrier):
    """Score open forward space so the carrier can advance before recycling."""
    snapshots = getattr(timeline, "spatial_snapshots", []) or []
    if not snapshots:
        return 0.0
    match = _snapshot_player(snapshots[-1], carrier)
    if not match or str(getattr(carrier, "match_position", "")).upper() == "GK":
        return 0.0
    carrier_entry, team = match
    point = (float(carrier_entry["x"]), float(carrier_entry["y"]))
    direction = 1.0 if team.get("attacks_right", True) else -1.0
    target = _best_carry_destination(snapshots[-1], point, team.get("club"), direction)
    progress = (target[0] - point[0]) * direction
    nearest = min((
        distance(target, (player["x"], player["y"]))
        for other in snapshots[-1].get("teams", [])
        if other.get("club") != team.get("club")
        for player in other.get("players", [])
    ), default=18.0)
    space_score = max(0.0, min(1.0, (nearest - 2.5) / 10.0))
    progress_score = max(0.0, min(1.0, progress / 10.0))
    progress_position = point[0] if direction > 0 else 100.0 - point[0]
    final_third_scale = 0.45 if progress_position >= 78.0 else 1.0
    dribbling = max(0.0, min(10.0, float(getattr(carrier, "dribbling", 5.0) or 0.0)))
    speed = max(0.0, min(10.0, float(getattr(carrier, "speed", 5.0) or 0.0)))
    player_execution = 0.7 + (dribbling * 0.03) + (speed * 0.02)
    carry_score = space_score * progress_score * final_third_scale * player_execution
    # A pace-and-dribbling wide forward is more inclined to attack open grass
    # personally, but the boost only applies when the lane is genuinely available.
    carrier_position = getattr(carrier, "match_position", "")
    carrier_position = str(getattr(carrier_position, "value", carrier_position)).upper()
    if _wide_forward_run_instinct(carrier, carrier_position):
        carry_score *= 1.4
    return round(max(0.0, min(1.0, carry_score)), 3)


def spatial_interception_modifier(timeline, attacker, defender):
    """Reward a defender positioned close to the likely forward passing lane."""
    snapshots = getattr(timeline, "spatial_snapshots", []) or []
    if not snapshots:
        return 0.0
    attacker_match = _snapshot_player(snapshots[-1], attacker)
    defender_match = _snapshot_player(snapshots[-1], defender)
    if not attacker_match or not defender_match:
        return 0.0

    attacker_position, attacking_team = attacker_match
    defender_position, _ = defender_match
    start = (attacker_position["x"], attacker_position["y"])
    direction = 1.0 if attacking_team.get("attacks_right", True) else -1.0
    end = (clamp(start[0] + (24.0 * direction)), start[1])
    point = (defender_position["x"], defender_position["y"])
    segment_length = max(1.0, distance(start, end))
    progress = (
        (point[0] - start[0]) * (end[0] - start[0])
        + (point[1] - start[1]) * (end[1] - start[1])
    ) / (segment_length ** 2)
    progress = max(0.0, min(1.0, progress))
    closest = (
        start[0] + ((end[0] - start[0]) * progress),
        start[1] + ((end[1] - start[1]) * progress),
    )
    lane_distance = distance(point, closest)
    return max(0.0, min(0.8, (5.0 - lane_distance) * 0.16))


def spatial_action_modifier(timeline, attacker, defender, action):
    """Return a small attribute-scale adjustment from the latest pitch state.

    Positive values favour the attacker; negative values favour the defender.
    The modifier is intentionally bounded so player attributes remain primary.
    """
    snapshots = getattr(timeline, "spatial_snapshots", []) or []
    if not snapshots:
        return 0.0

    attacker_match = _snapshot_player(snapshots[-1], attacker)
    defender_match = _snapshot_player(snapshots[-1], defender)
    if not attacker_match or not defender_match:
        return 0.0

    attacker_position, attacking_team = attacker_match
    defender_position, defending_team = defender_match
    attacker_point = (attacker_position["x"], attacker_position["y"])
    defender_point = (defender_position["x"], defender_position["y"])
    separation = distance(attacker_point, defender_point)
    direction = 1.0 if attacking_team.get("attacks_right", True) else -1.0

    if action == "dribble":
        # A close defender can engage the ball; a defender left several metres
        # away gives the carrier a little more room to beat them.
        return max(-0.8, min(0.4, (separation - 5.0) * 0.12))

    if action in ("pass", "cross", "through"):
        # Approximate the forward passing corridor and count defenders close
        # to its centre line. This makes compact defensive shapes matter.
        lane_blockers = 0
        for team in snapshots[-1].get("teams", []):
            if team.get("club") == attacking_team.get("club"):
                continue
            for opponent in team.get("players", []):
                point = (opponent["x"], opponent["y"])
                progress = (
                    (point[0] - attacker_point[0]) * direction
                ) / 20.0
                if 0.08 <= progress <= 1.0 and abs(point[1] - attacker_point[1]) <= 7.0:
                    lane_blockers += 1
        lane_penalty = min(1.0, lane_blockers * 0.25)
        pressure_penalty = 0.35 if separation < 5.0 else 0.0

        if action == "through":
            # Reward a through ball when the defensive line leaves space behind
            # it; a high line compresses that space.
            defenders = [
                player for player in snapshots[-1].get("teams", [])
                if player.get("club") == defending_team.get("club")
                for player in player.get("players", [])
                if player.get("group") == "defence"
            ]
            line_x = (
                max((p["x"] for p in defenders), default=attacker_point[0])
                if direction > 0
                else min((p["x"] for p in defenders), default=attacker_point[0])
            )
            space_behind = max(0.0, (100.0 - line_x) if direction > 0 else line_x)
            return max(-1.0, min(0.8, (space_behind - 12.0) * 0.025 - lane_penalty - pressure_penalty))

        return max(-1.0, min(0.5, -lane_penalty - pressure_penalty))

    return 0.0


ROLE_BUCKETS = {
    "GK": "GK",
    "LS": "ST", "RS": "ST", "ST": "ST",
    "LM": "LW", "LW": "LW",
    "RM": "RW", "RW": "RW",
    "LAM": "CAM", "RAM": "CAM", "CAM": "CAM",
    "LCM": "CM", "RCM": "CM", "CM": "CM",
    "LCDM": "CDM", "RCDM": "CDM", "CDM": "CDM",
    "RWB": "RB", "RB": "RB",
    "LWB": "LB", "LB": "LB",
    "LCB": "CB", "RCB": "CB", "CB": "CB",
}


def resolve_spatial_interception(timeline, passer_id, receiver_id):
    """Return a defender who wins the ball on the actual passer-to-receiver segment."""
    snapshots = getattr(timeline, "spatial_snapshots", []) or []
    if not snapshots or not passer_id or not receiver_id:
        return None
    snapshot = snapshots[-1]
    passer = receiver = None
    defending = []
    for team in snapshot.get("teams", []):
        for player in team.get("players", []):
            if str(player.get("id")) == str(passer_id):
                passer = (player, team)
            elif str(player.get("id")) == str(receiver_id):
                receiver = (player, team)
    if not passer or not receiver or passer[1].get("club") != receiver[1].get("club"):
        return None

    start = (passer[0]["x"], passer[0]["y"])
    end = (receiver[0]["x"], receiver[0]["y"])
    segment_length_sq = max(1.0, distance(start, end) ** 2)
    for team in snapshot.get("teams", []):
        if team.get("club") == passer[1].get("club"):
            continue
        for player in team.get("players", []):
            point = (player["x"], player["y"])
            progress = (
                (point[0] - start[0]) * (end[0] - start[0])
                + (point[1] - start[1]) * (end[1] - start[1])
            ) / segment_length_sq
            progress = max(0.0, min(1.0, progress))
            closest = (
                start[0] + (end[0] - start[0]) * progress,
                start[1] + (end[1] - start[1]) * progress,
            )
            lane_distance = distance(point, closest)
            if lane_distance <= 2.4 and 0.08 <= progress <= 0.92:
                defending.append((
                    lane_distance,
                    float(player.get("interceptions", 0.0)),
                    player,
                    team,
                ))
    if not defending:
        return None
    defending.sort(key=lambda item: (item[0], -item[1]))
    lane_distance, skill, player, team = defending[0]
    # Player attributes are usually on a 0..10 scale, but tolerate 0..100 data.
    skill_rating = skill / 10.0 if skill <= 10.0 else skill / 100.0
    # A close defender must still win the technical contest; interception skill
    # increases the chance, while the path distance remains the main factor.
    import random
    chance = max(0.08, min(0.72, 0.18 + (skill_rating * 0.48) + (2.4 - lane_distance) * 0.08))
    if random.random() > chance:
        return None
    return {
        "id": str(player.get("id")),
        "name": player.get("name", "Defender"),
        "position": ROLE_BUCKETS.get(str(player.get("position", "")).upper(), "CB"),
        "club": team.get("club"),
        "x": player["x"],
        "y": player["y"],
        "lane_distance": lane_distance,
    }



def select_spatial_defender(squad, attacker, timeline, fallback_options=None,
                            preferred_position=None, include_goalkeeper=False):
    """Choose the best-placed opponent from the live pitch, not a role bucket.

    Distance and goal-side positioning dominate. Defensive skill, movement,
    and the old preferred role are small tie-breakers. If the attacker or
    candidates have no spatial coordinates, return None for compatibility
    fallback in the caller.
    """
    snapshots = getattr(timeline, "spatial_snapshots", []) or []
    if not snapshots:
        state = getattr(timeline, "spatial_state", None) or {}
        snapshots = [state] if state.get("teams") else []
    if not snapshots:
        return None

    snapshot = snapshots[-1]
    attacker_match = _snapshot_player(snapshot, attacker)
    if not attacker_match:
        return None
    attacker_entry, attacking_team = attacker_match
    attacker_point = (float(attacker_entry["x"]), float(attacker_entry["y"]))
    attacks_right = bool(attacking_team.get("attacks_right", True))
    direction = 1.0 if attacks_right else -1.0
    defending_club = None
    for team in snapshot.get("teams", []):
        if team.get("club") != attacking_team.get("club"):
            defending_club = team.get("club")
            break
    if defending_club is None:
        return None

    candidates = []
    groups = ("defence", "midfield", "attack")
    if include_goalkeeper:
        groups = ("goalkeeper",) + groups
    for group in groups:
        for player in getattr(squad, group, []) or []:
            identity = str(getattr(player, "id", ""))
            if not identity:
                continue
            match = _snapshot_player(snapshot, player)
            if not match:
                continue
            entry, team = match
            if team.get("club") != defending_club:
                continue
            point = (float(entry["x"]), float(entry["y"]))
            separation = distance(attacker_point, point)
            # A defender goal-side of the ball carrier is better placed to
            # challenge; a player behind the carrier receives no such bonus.
            goal_side_depth = (point[0] - attacker_point[0]) * direction
            goal_side_bonus = max(-2.0, min(2.5, goal_side_depth * 0.12))
            velocity = entry.get("velocity") or (entry.get("vx", 0.0), entry.get("vy", 0.0))
            try:
                vx, vy = float(velocity[0]), float(velocity[1])
            except (TypeError, ValueError, IndexError):
                vx, vy = 0.0, 0.0
            toward_x, toward_y = attacker_point[0] - point[0], attacker_point[1] - point[1]
            toward_length = max(0.001, distance(point, attacker_point))
            approach = max(-1.0, min(1.0, (vx * toward_x + vy * toward_y) / toward_length / 8.0))
            tackling = float(getattr(player, "tackling", 5.0) or 5.0)
            positioning = float(getattr(player, "positioning", 5.0) or 5.0)
            if tackling > 10.0:
                tackling /= 10.0
            if positioning > 10.0:
                positioning /= 10.0
            skill_bonus = ((tackling + positioning) / 2.0 - 5.0) * 0.10
            role = str(getattr(player, "match_position", "")).upper()
            role_bonus = 0.18 if preferred_position and (
                role == str(preferred_position).upper()
                or ROLE_BUCKETS.get(role) == str(preferred_position).upper()
            ) else 0.0
            score = separation - goal_side_bonus - (approach * 0.45) - skill_bonus - role_bonus
            candidates.append((score, separation, player))

    if not candidates:
        return None
    candidates.sort(key=lambda item: (item[0], item[1]))
    return candidates[0][2]
