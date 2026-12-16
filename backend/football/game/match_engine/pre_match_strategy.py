"""Opponent-aware pre-match tactical planning for AI managers."""

from statistics import mean


def _players(squad):
    return [
        player
        for group in ("goalkeeper", "defence", "midfield", "attack")
        for player in getattr(squad, group, [])
    ]


def _rating(player, attribute):
    try:
        return max(0.0, min(10.0, float(getattr(player, attribute, 0.0) or 0.0)))
    except (TypeError, ValueError):
        return 0.0


def _average(players, attributes, fallback=5.0):
    if not players:
        return fallback
    return mean(
        mean(_rating(player, attribute) for attribute in attributes)
        for player in players
    )


def assess_team(squad):
    defence = getattr(squad, "defence", [])
    midfield = getattr(squad, "midfield", [])
    attack = getattr(squad, "attack", [])
    goalkeeper = getattr(squad, "goalkeeper", [])
    players = _players(squad)
    return {
        "overall": _average(players, ("positioning", "passing", "physicality", "speed")),
        "defence": _average(defence, ("tackling", "interceptions", "positioning", "physicality")),
        "midfield": _average(midfield, ("passing", "vision", "control", "positioning")),
        "attack": _average(attack, ("speed", "dribbling", "finishing", "shooting")),
        "goalkeeping": _average(goalkeeper, ("gk", "positioning")),
        "counter_outlet": (
            0.55 * _average(attack, ("speed", "dribbling", "finishing"))
            + 0.25 * _average(midfield, ("passing", "vision"))
            + 0.20 * _average(midfield, ("interceptions", "tackling"))
        ),
    }


def configure_pre_match_tactics(squad, opponent):
    """Give the manager a tactical plan based on both teams, not just own squad quality."""
    manager = getattr(squad, "manager", {}) or {}
    if not manager:
        return {}

    own = assess_team(squad)
    opposition = assess_team(opponent)
    awareness = max(0.0, min(10.0, float(manager.get("tactical_awareness", 5.0))))
    gap = own["overall"] - opposition["overall"]
    assessment = {
        "own_strength": round(own["overall"], 2),
        "opponent_strength": round(opposition["overall"], 2),
        "strength_gap": round(gap, 2),
        "opponent_defensive_strength": round(opposition["defence"], 2),
        "opponent_midfield_strength": round(opposition["midfield"], 2),
        "counter_outlet_strength": round(own["counter_outlet"], 2),
    }

    # Less tactically capable managers are more likely to stick to their
    # preferred/default approach rather than making a sophisticated matchup call.
    if awareness < 3.5:
        squad.__dict__["_manager_pre_match_assessment"] = assessment
        return assessment

    tactics = squad.tactics
    if gap <= -0.55:
        # A stronger opponent calls for compactness. Counter only when the
        # team actually has the pace, ball-winning and passing to exploit it.
        can_counter = own["counter_outlet"] >= 5.8 and awareness >= 4.5
        tactics.identity = "counter_attack" if can_counter else "balanced"
        tactics.transitions.after_possession_won = "counter" if can_counter else "hold_shape"
        tactics.transitions.after_possession_lost = "regroup"
        tactics.transitions.goalkeeper_distribution = "long" if can_counter else "mixed"
        tactics.in_possession.passing_directness = "direct" if can_counter else "mixed"
        tactics.in_possession.tempo = "fast" if can_counter else "standard"
        tactics.in_possession.build_up = "long_kick" if can_counter else "mixed"
        tactics.out_of_possession.block = "low"
        tactics.out_of_possession.defensive_line = "deep"
        tactics.out_of_possession.pressing_intensity = "low"
        tactics.out_of_possession.defensive_compactness = "narrow"
        assessment["plan"] = "low_block_counter" if can_counter else "compact_low_block"
    elif gap >= 0.55:
        # When the squad is stronger, the manager should take initiative and
        # try to keep the opponent pinned back.
        exploit_defence = own["attack"] >= opposition["defence"] + 0.5
        tactics.identity = "gegenpress" if awareness >= 6.5 else "possession"
        tactics.transitions.after_possession_won = "hold_shape"
        tactics.transitions.after_possession_lost = "counter_press"
        tactics.transitions.goalkeeper_distribution = "short"
        tactics.in_possession.passing_directness = "short"
        tactics.in_possession.tempo = "fast" if exploit_defence else "standard"
        tactics.in_possession.build_up = "play_out"
        tactics.in_possession.attacking_width = "wide" if exploit_defence else "balanced"
        tactics.out_of_possession.block = "high"
        tactics.out_of_possession.defensive_line = "high"
        tactics.out_of_possession.pressing_intensity = "high" if awareness >= 6.0 else "standard"
        tactics.out_of_possession.defensive_compactness = "standard"
        assessment["plan"] = "front_foot_press"
    else:
        # Against a similar opponent, retain the manager's preferred balance,
        # but exploit a clear defensive weakness when one is identified.
        tactics.identity = "balanced"
        tactics.transitions.after_possession_won = "counter" if own["counter_outlet"] >= 6.8 else "hold_shape"
        tactics.transitions.after_possession_lost = "regroup"
        tactics.in_possession.tempo = (
            "fast" if own["attack"] >= opposition["defence"] + 0.7 else "standard"
        )
        tactics.in_possession.attacking_width = (
            "wide" if opposition["defence"] < own["attack"] - 0.7 else "balanced"
        )
        assessment["plan"] = "exploit_defensive_weakness" if tactics.in_possession.tempo == "fast" else "balanced_matchup"

    squad.__dict__["_manager_pre_match_assessment"] = assessment
    return assessment
