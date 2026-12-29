# schema
from game.schema.match_schema import Match, PlayerMatchStats
from game.match_engine.manager_decisions import ManagerDecisionEngine
from game.match_analysis import build_match_analysis
from game.match_engine.player_utils import apply_match_position
from game.match_engine.pre_match_strategy import configure_pre_match_tactics
from game.schema.tactical_schema import PlayerTacticalInstructions


def player_match_stats(players: list[str, any], sub: bool=False):
    stats = []
    for item in players:
        if sub:
            stats.append({
                **item.dict(),
                "sub": sub
            })  
        else:
            for player in item["players"]:
                stats.append({
                    **player.dict(),
                    "match_position": item["match_position"],
                    "sub": sub
                })  

    return stats



def apply_career_tactics(squad):
    """Apply the saved manager-career instructions after the AI matchup assessment."""
    manager = getattr(squad, "manager", {}) or {}
    saved = manager.get("career_tactics") if isinstance(manager, dict) else None
    if not saved:
        return

    settings = saved.get("tactics", {}) or {}
    tactics = squad.tactics

    # New career drafts persist the same nested schema consumed by the match
    # engine. Legacy four-field drafts are translated for backwards compatibility.
    if any(key in settings for key in ("in_possession", "out_of_possession", "transitions")):
        current = tactics.model_dump()
        current["identity"] = settings.get("identity", current["identity"])
        for section in ("in_possession", "out_of_possession", "transitions"):
            if isinstance(settings.get(section), dict):
                current[section].update(settings[section])
        tactics = type(tactics).model_validate(current)
        squad.tactics = tactics
    else:
        mentality = settings.get("mentality", "Balanced")
        tactics.identity = {
            "Very Defensive": "park_the_bus",
            "Defensive": "park_the_bus",
            "Balanced": "balanced",
            "Positive": "possession",
            "Attacking": "gegenpress",
        }.get(mentality, "balanced")
        tactics.in_possession.tempo = {
            "Very Defensive": "slow", "Defensive": "standard",
            "Balanced": "standard", "Positive": "standard", "Attacking": "fast",
        }.get(mentality, "standard")
        tactics.out_of_possession.block = {
            "Very Defensive": "low", "Defensive": "mid",
            "Balanced": "mid", "Positive": "high", "Attacking": "high",
        }.get(mentality, "mid")
        tactics.transitions.after_possession_lost = (
            "counter_press" if mentality in {"Positive", "Attacking"} else "regroup"
        )
        tactics.transitions.after_possession_won = (
            "counter" if mentality == "Attacking" else "hold_shape"
        )
        build_up = settings.get("build_up", "Mixed")
        tactics.in_possession.passing_directness = {
            "Direct": "direct", "Mixed": "mixed", "Short Passing": "short"
        }.get(build_up, "mixed")
        tactics.in_possession.build_up = {
            "Direct": "long_kick", "Mixed": "mixed", "Short Passing": "play_out"
        }.get(build_up, "mixed")
        tactics.transitions.goalkeeper_distribution = {
            "Direct": "long", "Mixed": "mixed", "Short Passing": "short"
        }.get(build_up, "mixed")
        tactics.out_of_possession.defensive_line = {
            "Deep": "deep", "Standard": "standard", "High": "high"
        }.get(settings.get("defensive_line", "Standard"), "standard")
        tactics.out_of_possession.pressing_intensity = {
            "Low": "low", "Medium": "standard", "High": "high"
        }.get(settings.get("pressing", "Medium"), "standard")

    squad.__dict__["tactical_instruction"] = {
        "balanced": "balanced",
        "gegenpress": "attacking",
        "possession": "creative",
        "counter_attack": "wide_play",
        "explosive_counter": "attacking",
        "park_the_bus": "protect_lead",
        "positional_play": "central_play",
        "direct_play": "wide_play",
    }.get(tactics.identity, "balanced")
    defensive_profile = dict(squad.__dict__.get("_manager_defensive_profile", {}) or {})
    defensive_profile["identity"] = tactics.identity
    defensive_profile["label"] = (
        f"{tactics.out_of_possession.block.title()} block · "
        f"{tactics.out_of_possession.defensive_line.title()} line"
    )
    squad.__dict__["_manager_defensive_profile"] = defensive_profile

    role_map = {
        "Standard role": "none",
        "Ball-playing defender": "ball_playing_defender",
        "No-nonsense defender": "no_nonsense_centre_back",
        "Deep-lying playmaker": "deep_lying_playmaker",
        "Box-to-box midfielder": "box_to_box_midfielder",
        "Inside forward": "inside_forward",
        "Target forward": "target_forward",
        "Sweeper keeper": "sweeper_keeper",
        "Attacking fullback": "attacking_fullback",
        "Underlapping fullback": "underlapping_fullback",
        "Inverted fullback": "inverted_fullback",
        "Defensive fullback": "defensive_fullback",
        # Backwards compatibility for drafts created before role options were unified.
        "Balanced": "none",
        "Defend": "no_nonsense_centre_back",
        "Stay Back": "defensive_fullback",
        "Wing Back": "attacking_fullback",
        "Ball Playing": "ball_playing_defender",
        "Holding": "inverted_fullback",
        "Deep Lying Playmaker": "deep_lying_playmaker",
        "Box to Box": "box_to_box_midfielder",
        "Inside Forward": "inside_forward",
        "Target Forward": "target_forward",
        "Sweeper Keeper": "sweeper_keeper",
    }
    for slot in saved.get("starting_xi", []):
        player_id = slot.get("player_id")
        if player_id is None:
            continue
        role_label = slot.get("role", "none")
        role = role_map.get(role_label, role_label if role_label in {
            "none", "ball_playing_defender", "no_nonsense_centre_back",
            "deep_lying_playmaker", "box_to_box_midfielder", "inside_forward",
            "target_forward", "sweeper_keeper", "attacking_fullback",
            "underlapping_fullback", "inverted_fullback", "defensive_fullback",
        } else "none")
        legacy_instruction = {
            "role": role,
            "pressing": "press_more" if role_label == "Pressing Forward" else "standard",
            "attacking_movement": {
                "Winger": "stay_wide", "Wide Playmaker": "roam",
                "Advanced Playmaker": "roam", "Poacher": "get_forward",
            }.get(role_label, "balanced"),
            "defensive_duty": (
                "stay_back" if role_label in {"Stay Back", "Holding", "Defend"}
                else "join_attack" if role_label == "Wing Back" else "balanced"
            ),
        }
        saved_instruction = slot.get("instructions", {})
        if isinstance(saved_instruction, dict):
            legacy_instruction.update(saved_instruction)
        tactics.player_instructions[str(player_id)] = PlayerTacticalInstructions.model_validate(
            legacy_instruction
        )


PreMatchDataType = dict[str, dict[str, list[dict[str, any]]]]

def pre_match(home: PreMatchDataType, away: PreMatchDataType):
    # get names of home & away teams
    
    home_name = home["team"]["mid_xi"][0]["players"][0].club.value
    away_name = away["team"]["mid_xi"][0]["players"][0].club.value

    # The squad selector may choose a different shape after evaluating the matchup.
    home_manager = dict(home.get("manager", {}) or {})
    away_manager = dict(away.get("manager", {}) or {})
    home_manager["formation"] = home["team"].get("formation", home_manager.get("formation", ""))
    away_manager["formation"] = away["team"].get("formation", away_manager.get("formation", ""))

    ############################ TEAM LINEUP & SUBS ###########################
    home_att = home["team"]["att_xi"]
    
    home_mid = home["team"]["mid_xi"]
    home_def = home["team"]["def_xi"]
    home_gk = home["team"]["gk_xi"]
    home_subs = home["team"]["subs"]

    away_att = away["team"]["att_xi"]
    away_mid = away["team"]["mid_xi"]
    away_def = away["team"]["def_xi"]
    away_gk = away["team"]["gk_xi"]
    away_subs = away["team"]["subs"]
    ####################################################################

    data = {
        "timeline": [],

        "scoreboard": {
            "home_score": 0,   
            "away_score": 0,
        },

        "stats": {
            "home": {
                "name": home_name,
                "squad": {
                    "attack": player_match_stats(home_att),
                    "midfield": player_match_stats(home_mid),
                    "defence": player_match_stats(home_def),
                    "goalkeeper": player_match_stats([home_gk]),
                    "subs": player_match_stats(home_subs, sub=True),
                    "sub_changes": [],
                    "manager": home_manager,
                },
                "passes": {
                    "total": 0,
                    "completion": 0,
                },
                "crosses": {
                    "total": 0,
                    "completion": 0,
                },
                "chance_creation": {
                    "total": 0,
                    "completion": 0
                },
                "shots": 0,
                "assists": [],
                "scorers": [],
            },
            "away": {
                "name": away_name,
                "squad": {
                    "attack": player_match_stats(away_att),
                    "midfield": player_match_stats(away_mid),
                    "defence": player_match_stats(away_def),
                    "goalkeeper": player_match_stats([away_gk]),
                    "subs": player_match_stats(away_subs, sub=True),
                    "sub_changes": [],
                    "manager": away_manager,
                },
                "passes": {
                    "total": 0,
                    "completion": 0,
                },
                "crosses": {
                    "total": 0,
                    "completion": 0,
                },
                "chance_creation": {
                    "total": 0,
                    "completion": 0
                },
                "shots": 0,
                "assists": [],
                "scorers": []
            },
        }
    }

    match = Match(**data)
    # Apply positional deductions to the match-only copies before any manager
    # assessment or tactical decision reads their attributes. Bench players
    # receive the same treatment when they are assigned a role on substitution.
    for stats in (match.stats.home, match.stats.away):
        for group in ("goalkeeper", "defence", "midfield", "attack"):
            for player in getattr(stats.squad, group, []):
                if player.match_position:
                    apply_match_position(player, player.match_position)

    # Managers assess the opponent before selecting their tactical approach.
    home_assessment = configure_pre_match_tactics(match.stats.home.squad, match.stats.away.squad)
    away_assessment = configure_pre_match_tactics(match.stats.away.squad, match.stats.home.squad)
    match.stats.home.squad.pre_match_assessment = home_assessment
    match.stats.away.squad.pre_match_assessment = away_assessment
    match.stats.home.squad.__dict__["_manager_pre_match_assessment"] = home_assessment
    match.stats.away.squad.__dict__["_manager_pre_match_assessment"] = away_assessment

    # Specialist player roles are selected after the team-level plan is set.
    for stats in (match.stats.home, match.stats.away):
        ManagerDecisionEngine.prepare(stats.squad)

    # A human manager's saved instructions take precedence over the AI role selection.
    apply_career_tactics(match.stats.home.squad)
    apply_career_tactics(match.stats.away.squad)

    # Preserve manager setup state through the pre-match JSON response. The
    # engine restores this once before simulation so role preparation is not
    # repeated after the match object crosses the API boundary.
    for stats in (match.stats.home, match.stats.away):
        stats.squad.runtime_context = {
            key: value
            for key, value in stats.squad.__dict__.items()
            if key.startswith("_manager_")
            or key in ("tactical_instruction", "tactical_strength")
        }

    analysis = build_match_analysis(match.stats.home, match.stats.away)
    match.manager_impact = analysis["manager_impact"]
    match.win_probability = analysis["win_probability"]
    return match
        