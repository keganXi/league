# schema
from game.schema.match_schema import Match, PlayerMatchStats
from game.match_engine.manager_decisions import ManagerDecisionEngine
from game.match_analysis import build_match_analysis
from game.match_engine.pre_match_strategy import configure_pre_match_tactics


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
    # Managers assess the opponent before selecting their tactical approach.
    home_assessment = configure_pre_match_tactics(match.stats.home.squad, match.stats.away.squad)
    away_assessment = configure_pre_match_tactics(match.stats.away.squad, match.stats.home.squad)
    match.stats.home.squad.pre_match_assessment = home_assessment
    match.stats.away.squad.pre_match_assessment = away_assessment

    # Specialist player roles are selected after the team-level plan is set.
    for stats in (match.stats.home, match.stats.away):
        ManagerDecisionEngine.prepare(stats.squad)
    analysis = build_match_analysis(match.stats.home, match.stats.away)
    match.manager_impact = analysis["manager_impact"]
    match.win_probability = analysis["win_probability"]
    return match
        