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


def effective_attribute(player, attribute):
    """Read an attribute with temporary fatigue applied; never mutate its base value."""
    try:
        value = float(getattr(player, attribute, 0.0) or 0.0)
    except (TypeError, ValueError):
        return 0.0
    if attribute in {"stamina", "fitness"}:
        return value
    return max(0.0, min(10.0, value - fatigue_penalty(getattr(player, "stamina", 10.0))))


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
