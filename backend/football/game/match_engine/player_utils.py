from dataclasses import dataclass
from functools import lru_cache

from game.schema.match_schema import PlayerMatchStats


@lru_cache(maxsize=1024)
def _fatigue_penalty_for_stamina(stamina):
    fatigue = max(0.0, min(1.0, (6.0 - stamina) / 6.0))
    return round((fatigue ** 2) * 2.5, 3)


def fatigue_penalty(stamina):
    """Return a cached, temporary attribute penalty for the current stamina."""
    try:
        stamina = max(0.0, min(10.0, float(stamina)))
    except (TypeError, ValueError):
        stamina = 10.0
    return _fatigue_penalty_for_stamina(stamina)


# Roles that are positionally equivalent in the match engine. This keeps a
# centre-back in an LCB/RCB slot, for example, from being treated as out of
# position merely because the formation uses a sided role code.
_ROLE_POSITION_COMPATIBILITY = {
    "RCB": {"RCB", "CB"}, "LCB": {"LCB", "CB"},
    "CB": {"CB", "LCB", "RCB"},
    "LB": {"LB", "LWB"}, "RB": {"RB", "RWB"},
    "LWB": {"LWB", "LB"}, "RWB": {"RWB", "RB"},
    "LCM": {"LCM", "CM", "CAM"}, "RCM": {"RCM", "CM", "CDM"},
    "CM": {"CM", "LCM", "RCM", "CAM", "CDM"},
    "CAM": {"CAM", "LAM", "RAM", "CM"},
    "LCDM": {"LCDM", "CDM", "CM", "CB"},
    "RCDM": {"RCDM", "CDM", "CM", "CB"},
    "LAM": {"LAM", "CAM", "LW", "LM"}, "RAM": {"RAM", "CAM", "RW", "RM"},
    "LM": {"LM", "LW", "CM"}, "RM": {"RM", "RW", "CM"},
    "LW": {"LW", "LM", "CAM"}, "RW": {"RW", "RM", "CAM"},
    "ST": {"ST", "LS", "RS", "LW", "RW", "CAM"},
    "LS": {"LS", "ST", "LW", "CAM"}, "RS": {"RS", "ST", "RW", "CAM"},
    "GK": {"GK"},
}


def position_penalty(player, position=None):
    """Return the temporary out-of-position deduction for the assigned role."""
    assigned = position or getattr(player, "match_position", "")
    assigned = str(getattr(assigned, "value", assigned) or "").upper()
    if not assigned:
        return 0.0
    natural = str(getattr(getattr(player, "position", ""), "value", getattr(player, "position", "")) or "").upper()
    alternates = getattr(player, "alt_position", []) or []
    eligible = {natural}
    eligible.update(
        str(getattr(item, "value", item) or "").upper()
        for item in alternates
    )
    compatible = _ROLE_POSITION_COMPATIBILITY.get(assigned, {assigned})
    return 0.3 if not eligible.intersection(compatible) else 0.0


MATCH_SKILL_ATTRIBUTES = (
    "gk", "control", "passing", "vision", "positioning", "dribbling",
    "shooting", "finishing", "heading", "interceptions", "tackling",
    "speed", "crossing", "physicality",
)


def apply_match_position(player, assigned_position):
    """Apply the one-match positional deduction to this match-only player copy."""
    data = player.__dict__
    baseline = data.setdefault(
        "match_base_attributes",
        {
            name: float(getattr(player, name, 0.0) or 0.0)
            for name in MATCH_SKILL_ATTRIBUTES
        },
    )
    assigned = str(getattr(assigned_position, "value", assigned_position) or "")
    data["match_position"] = assigned
    deduction = position_penalty(player, assigned)
    for name in MATCH_SKILL_ATTRIBUTES:
        data[name] = max(0.0, min(10.0, float(baseline.get(name, 0.0)) - deduction))
    data["_match_position_penalty_applied"] = True
    return deduction


def effective_attribute(player, attribute, position=None):
    """Read an attribute with temporary fatigue and positional penalties; never mutate base values."""
    try:
        value = float(getattr(player, attribute, 0.0) or 0.0)
    except (TypeError, ValueError):
        return 0.0
    if attribute in {"stamina", "fitness"}:
        return value
    deduction = fatigue_penalty(getattr(player, "stamina", 10.0))
    # On-pitch match copies already have the positional adjustment applied to
    # every skill attribute, so don't deduct it a second time. Bench players
    # are evaluated against the role being considered until they enter.
    if not getattr(player, "_match_position_penalty_applied", False):
        deduction += position_penalty(player, position)
    return max(0.0, min(10.0, value - deduction))


_ACTION_INTENSITY = {
    "SHOOT": 0.9,
    "PASS": 0.65,
    "THROUGH": 0.85,
    "DRIBBLE": 1.4,
    "CROSSING": 1.0,
}


def action_intensity(decision):
    """Relative physical cost of the player's match action."""
    return _ACTION_INTENSITY.get(
        str(getattr(decision, "value", decision)).upper(), 0.75
    )


@dataclass
class PlayerAttributes:
    player: PlayerMatchStats

    def match_stamina(self, minute=None, activity=1.0):
        """
        Apply stamina loss for elapsed simulated match time plus a small action cost.
        Fitness reduces the baseline drain; pressing adds a controlled extra cost.
        """
        player = self.player
        current_minute = max(0.0, float(minute or 0.0))
        last_minute = float(getattr(player, "fatigue_last_minute", 0.0) or 0.0)
        elapsed = max(0.0, current_minute - last_minute)
        fitness = max(0.0, min(10.0, float(getattr(player, "fitness", 5.0) or 0.0)))
        fitness_factor = 1.2 - (fitness * 0.025)
        pressing = max(0.0, min(1.0, float(getattr(player, "manager_pressing_bonus", 0.0) or 0.0)))
        pressing_factor = 1.0 + (pressing * 0.3)
        activity = max(0.0, min(2.0, float(activity or 0.0)))

        time_cost = elapsed * 0.025 * fitness_factor * pressing_factor
        action_cost = 0.012 * activity * (1.0 + pressing * 0.25)
        stamina = max(0.0, float(getattr(player, "stamina", 10.0)) - time_cost - action_cost)
        player.__dict__.update({
            "stamina": round(stamina, 2),
            "fatigue_last_minute": current_minute,
        })
