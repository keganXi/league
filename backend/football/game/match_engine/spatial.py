"""Shared geometry primitives for the normalized football pitch.

Coordinates use a 0..100 scale on both axes. The canonical attacking direction
is left-to-right: x=0 is the left goal line and x=100 is the right goal line.
The y axis runs from the top touchline (0) to the bottom touchline (100).

This module deliberately contains geometry only. It does not decide which
football action succeeds; that remains the responsibility of the match engine.
"""

from math import hypot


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
    "LM": (52.0, 15.0),
    "LW": (72.0, 15.0),
    "LCM": (50.0, 38.0),
    "CM": (50.0, 50.0),
    "CAM": (63.0, 50.0),
    "RCM": (50.0, 62.0),
    "RM": (52.0, 85.0),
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
