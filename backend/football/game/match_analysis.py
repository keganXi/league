import math


def _clamp(value, lower, upper):
    return max(lower, min(upper, float(value)))


def _attribute(player, name, default=5.0):
    value = getattr(player, name, default)
    return _clamp(default if value is None else value, 0.0, 10.0)


def _player_strength(player, group):
    """Deterministic positional ability estimate for pre-match comparisons."""
    position = str(getattr(player, "match_position", "") or getattr(player, "position", "")).upper()
    if group == "goalkeeper" or position == "GK":
        weights = {"gk": 0.65, "positioning": 0.20, "passing": 0.15}
    elif group == "defence" or position in {"CB", "LCB", "RCB", "LB", "RB", "LWB", "RWB"}:
        weights = {
            "tackling": 0.22, "interceptions": 0.22, "positioning": 0.20,
            "physicality": 0.16, "speed": 0.10, "passing": 0.10,
        }
    elif group == "midfield" or position in {"CDM", "LCDM", "RCDM", "CM", "LCM", "RCM", "CAM", "LM", "RM"}:
        weights = {
            "passing": 0.24, "vision": 0.22, "positioning": 0.20,
            "dribbling": 0.12, "stamina": 0.12, "physicality": 0.10,
        }
    else:
        weights = {
            "shooting": 0.25, "finishing": 0.25, "positioning": 0.20,
            "speed": 0.12, "dribbling": 0.10, "passing": 0.08,
        }

    ability = sum(_attribute(player, name) * weight for name, weight in weights.items())
    form = _attribute(player, "form_stat", 6.5)
    stamina = _attribute(player, "stamina", 6.0)
    return _clamp(ability + (form - 6.5) * 0.08 + (stamina - 6.0) * 0.03, 0.0, 10.0)


def _team_strength(stats):
    players = []
    seen = set()
    for group in ("goalkeeper", "defence", "midfield", "attack"):
        for player in getattr(stats.squad, group, []):
            identity = getattr(player, "id", None) or getattr(player, "full_name", id(player))
            if identity in seen:
                continue
            seen.add(identity)
            players.append(_player_strength(player, group))
    return sum(players) / len(players) if players else 5.0


def _manager_impact(manager):
    """Estimated percentage change in team output versus an average (5/10) manager."""
    if not isinstance(manager, dict) or not manager:
        return {"rating": 5.0, "output_change_pct": 0.0}

    attributes = (
        ("tactical_awareness", 0.40),
        ("game_management", 0.30),
        ("man_management", 0.20),
        ("influence", 0.10),
    )
    rating = sum(
        _clamp(manager.get(name) if manager.get(name) is not None else 5.0, 0.0, 10.0) * weight
        for name, weight in attributes
    )
    # A 5/10 manager is the neutral baseline; the range is deliberately capped
    # so the manager matters without overwhelming the players on the pitch.
    output_change = _clamp((rating - 5.0) * 2.0, -10.0, 10.0)
    importance = _clamp(manager.get("fixture_importance", 0.5), 0.0, 1.0)
    output_change *= 0.85 + (importance * 0.15)
    return {
        "rating": round(rating, 1),
        "output_change_pct": round(output_change, 1),
    }


def _percentage_split(home_strength, away_strength):
    # A modest home advantage is included in the strength comparison.
    difference = (home_strength + 0.25) - away_strength
    draw_probability = _clamp(0.27 - abs(difference) * 0.025, 0.17, 0.27)
    home_share = 1.0 / (1.0 + math.exp(-_clamp(difference * 0.42, -20.0, 20.0)))
    raw = [
        (1.0 - draw_probability) * home_share * 100.0,
        draw_probability * 100.0,
        (1.0 - draw_probability) * (1.0 - home_share) * 100.0,
    ]
    rounded = [int(value) for value in raw]
    remainder = 100 - sum(rounded)
    order = sorted(range(3), key=lambda index: raw[index] - rounded[index], reverse=True)
    for index in order[:remainder]:
        rounded[index] += 1
    return {"home_win": rounded[0], "draw": rounded[1], "away_win": rounded[2]}


def build_match_analysis(home_stats, away_stats):
    """Build pre-kickoff win probabilities and estimated manager output impact."""
    home_manager = getattr(home_stats.squad, "manager", {}) or {}
    away_manager = getattr(away_stats.squad, "manager", {}) or {}
    home_impact = _manager_impact(home_manager)
    away_impact = _manager_impact(away_manager)

    home_base = _team_strength(home_stats)
    away_base = _team_strength(away_stats)
    home_adjusted = home_base * (1.0 + home_impact["output_change_pct"] / 100.0)
    away_adjusted = away_base * (1.0 + away_impact["output_change_pct"] / 100.0)

    return {
        "manager_impact": {
            "home": {
                **home_impact,
                "manager_name": home_manager.get("full_name", "Manager"),
            },
            "away": {
                **away_impact,
                "manager_name": away_manager.get("full_name", "Manager"),
            },
        },
        "win_probability": _percentage_split(home_adjusted, away_adjusted),
    }
