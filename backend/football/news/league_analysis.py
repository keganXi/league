from clubs.models import Club, SeasonFixture
from players.models import Player, PlayerAwards, PremierLeagueAwardChoices


PANELISTS = [
    "Jamie Carragher",
    "Tim Sherwood",
    "Michael Owen",
    "John Barnes",
    "Ian Wright",
    "Alan Shearer",
    "Gary Neville",
    "Micah Richards",
]


def _build_table(clubs, fixtures):
    rows = {
        club.id: {
            "club": club,
            "played": 0,
            "points": 0,
            "gf": 0,
            "ga": 0,
            "wins": 0,
            "draws": 0,
            "losses": 0,
            "form": [],
        }
        for club in clubs
    }

    for fixture in fixtures:
        home = rows.get(fixture.home_id)
        away = rows.get(fixture.away_id)
        if home is None or away is None:
            continue
        home_score = fixture.home_score
        away_score = fixture.away_score
        home["played"] += 1
        away["played"] += 1
        home["gf"] += home_score
        home["ga"] += away_score
        away["gf"] += away_score
        away["ga"] += home_score
        if home_score > away_score:
            home["points"] += 3
            home["wins"] += 1
            away["losses"] += 1
            home["form"].append((fixture.gw, "W"))
            away["form"].append((fixture.gw, "L"))
        elif away_score > home_score:
            away["points"] += 3
            away["wins"] += 1
            home["losses"] += 1
            home["form"].append((fixture.gw, "L"))
            away["form"].append((fixture.gw, "W"))
        else:
            home["points"] += 1
            away["points"] += 1
            home["draws"] += 1
            away["draws"] += 1
            home["form"].append((fixture.gw, "D"))
            away["form"].append((fixture.gw, "D"))

    table = sorted(
        rows.values(),
        key=lambda row: (row["points"], row["gf"] - row["ga"], row["gf"]),
        reverse=True,
    )
    for position, row in enumerate(table, start=1):
        row["position"] = position
        row["goal_difference"] = row["gf"] - row["ga"]
        row["form"] = [result for _, result in sorted(row["form"])[-5:]]
    return table


def _player_contributors(club, season_start):
    contributors = []
    players = Player.objects.filter(club=club).prefetch_related("career_stats", "form")
    for player in players:
        stats = player.career_stats.filter(start=season_start).first()
        goals = stats.goals if stats else 0
        assists = stats.assists if stats else 0
        appearances = stats.apps if stats else 0
        recent_forms = list(
            player.form.filter(start=season_start).order_by("-gw").values_list("form", flat=True)[:5]
        )
        form_rating = round(sum(recent_forms) / len(recent_forms), 1) if recent_forms else 0
        if goals or assists or form_rating >= 7.2:
            contributors.append({
                "name": player.full_name,
                "position": player.position,
                "goals": goals,
                "assists": assists,
                "appearances": appearances,
                "form_rating": form_rating,
            })
    return sorted(
        contributors,
        key=lambda item: (item["goals"] + item["assists"], item["form_rating"]),
        reverse=True,
    )[:3]


def _club_snapshot(row, season_start):
    club = row["club"]
    objective = club.objective.filter(start=season_start).first()
    objective_position = objective.expectancy if objective else None
    return {
        "club": club.name,
        "position": row["position"],
        "points": row["points"],
        "played": row["played"],
        "goal_difference": row["goal_difference"],
        "form": row["form"],
        "objective": objective_position,
        "objective_label": (
            f"finish {objective_position}" if objective_position else "no recorded league target"
        ),
        "key_players": _player_contributors(club, season_start),
    }


def _dark_horse_row(table):
    candidates = [row for row in table[3:-3] if row["played"] > 0]
    if not candidates:
        candidates = [row for row in table[2:5] if row["played"] > 0]
    return (
        max(candidates, key=lambda row: (row["points"], row["goal_difference"]))
        if candidates else table[min(2, len(table) - 1)]
    )


def _relevant_fixtures(topic, table, fixtures):
    positions = {row["club"].id: row["position"] for row in table}
    relevant = []
    for fixture in fixtures:
        home_position = positions.get(fixture.home_id, len(table))
        away_position = positions.get(fixture.away_id, len(table))
        if topic == "TITLE_RACE":
            important = home_position <= 4 or away_position <= 4
            direct = home_position <= 3 and away_position <= 3
        elif topic == "RELEGATION":
            cutoff = min(6, len(table))
            important = home_position > len(table) - cutoff or away_position > len(table) - cutoff
            direct = home_position > len(table) - cutoff and away_position > len(table) - cutoff
        else:
            candidate = _dark_horse_row(table)
            candidate_position = candidate["position"]
            important = fixture.home_id == candidate["club"].id or fixture.away_id == candidate["club"].id or home_position <= 3 or away_position <= 3
            direct = (fixture.home_id == candidate["club"].id and away_position <= 6) or (fixture.away_id == candidate["club"].id and home_position <= 6)
        if important:
            relevant.append((0 if direct else 1, fixture.gw, fixture))
    relevant.sort(key=lambda item: (item[0], item[1]))
    selected = [item[2] for item in relevant[:5]]
    return selected or list(fixtures[:5])


def _dialogue(topic, table, fixtures, season_start):
    top = table[0]
    second = table[1] if len(table) > 1 else None
    bottom = table[-3:] if len(table) >= 3 else table[-1:]
    upcoming = list(fixtures[:3])

    if topic == "TITLE_RACE":
        gap = top["points"] - second["points"] if second else 0
        lines = [
            {
                "pundit": PANELISTS[0],
                "text": (
                    f"{top['club'].name} have put themselves in the driving seat. "
                    f"They have {top['points']} points from {top['played']} matches, "
                    f"and the gap to {second['club'].name} is {gap} point(s). "
                    "The question now is whether they can keep delivering when the pressure rises."
                    if second else f"{top['club'].name} are setting the pace on {top['points']} points."
                ),
            },
            {
                "pundit": PANELISTS[1],
                "text": (
                    f"I like the way {top['club'].name} are managing the season, but look at "
                    f"{second['club'].name}. If they keep picking up results, this is not settled. "
                    "One difficult run of fixtures can change the whole conversation."
                    if second else "There is still a long way to go, and consistency will decide it."
                ),
            },
            {
                "pundit": PANELISTS[4],
                "text": (
                    f"Look beyond the points as well. {top['club'].name} have a goal difference "
                    f"of {top['gf'] - top['ga']:+d}; that tells you they have been doing damage "
                    "at both ends of the pitch."
                ),
            },
        ]
    elif topic == "DARK_HORSE":
        candidate = _dark_horse_row(table)
        lines = [
            {
                "pundit": PANELISTS[2],
                "text": (
                    f"Keep an eye on {candidate['club'].name}. They are {candidate['position']}th "
                    f"with {candidate['points']} points, and their goal difference is "
                    f"{candidate['gf'] - candidate['ga']:+d}. They could make life uncomfortable "
                    "for the sides who assumed the top places were already spoken for."
                ),
            },
            {
                "pundit": PANELISTS[3],
                "text": (
                    f"The interesting part is the gap between expectation and performance. "
                    f"Their target is {_club_snapshot(candidate, season_start)['objective_label']}; "
                    "if they keep collecting points, the conversation around that target will change."
                ),
            },
            {
                "pundit": PANELISTS[5],
                "text": "A dark horse needs more than a good week. The next few fixtures will tell us whether this is a genuine run or just a purple patch.",
            },
        ]
    else:
        candidate_rows = bottom
        bottom_names = ", ".join(row["club"].name for row in candidate_rows)
        lines = [
            {
                "pundit": PANELISTS[6],
                "text": (
                    f"The pressure is building at the bottom. {bottom_names} are currently in "
                    "the last three places, and every point matters when the margin for error is this small."
                ),
            },
            {
                "pundit": PANELISTS[1],
                "text": (
                    "You cannot keep looking at the table and hoping somebody else loses. "
                    "These teams need performances, clean sheets and points on the board."
                ),
            },
            {
                "pundit": PANELISTS[7],
                "text": (
                    f"Form is crucial now. A couple of wins can pull a club right back into it, "
                    "but another poor run makes the climb much steeper."
                ),
            },
        ]

    if topic == "TITLE_RACE":
        featured_club = top["club"]
    elif topic == "DARK_HORSE":
        featured_club = candidate["club"]
    else:
        featured_club = table[-1]["club"]
    featured_players = _player_contributors(featured_club, season_start)
    if featured_players:
        player = featured_players[0]
        form_note = (
            f" and a recent form rating of {player['form_rating']}"
            if player["form_rating"] else ""
        )
        lines.append({
            "pundit": PANELISTS[4],
            "text": (
                f"One player worth highlighting for {featured_club.name} is {player['name']}. "
                f"They have {player['goals']} goals and {player['assists']} assists"
                f"{form_note}. Those contributions are becoming important to the team's season."
            ),
        })

    if upcoming:
        fixture = upcoming[0]
        lines.append({
            "pundit": PANELISTS[0],
            "text": (
                f"One fixture to circle: {fixture.home.name} against {fixture.away.name} "
                f"in Gameweek {fixture.gw}. That is the sort of match that can shift the mood "
                "around this part of the table."
            ),
        })
    return lines


def _build_potm_articles(season_start, season_end):
    """Build Sky News panel stories from the saved monthly award snapshots."""
    awards = (
        PlayerAwards.objects.filter(
            title=PremierLeagueAwardChoices.PTOM,
            start=season_start,
            end=season_end,
            month__isnull=False,
        )
        .prefetch_related("player_set__club")
        .order_by("gameweek", "id")
    )
    articles = []
    for award in awards:
        winner = award.player_set.select_related("club").first()
        if winner is None:
            continue

        contenders = award.contenders or []
        winner_snapshot = next(
            (item for item in contenders if item.get("player_id") == winner.id),
            None,
        )
        winner_form = (
            winner_snapshot.get("form_rating", 0)
            if winner_snapshot else 0
        )
        winner_club = winner.club.name if winner.club else "Free Agent"
        runners_up = [
            item for item in contenders
            if item.get("player_id") != winner.id
        ]
        title = f"{winner.full_name} wins the {award.month} Premier League Player of the Month award"
        content = (
            f"{winner.full_name} of {winner_club} has been named the {award.month} "
            f"Premier League Player of the Month after a standout run of form. "
            f"The award was decided using the same four-gameweek form assessment as the in-game award."
        )
        dialogue = [
            {
                "pundit": PANELISTS[4],
                "text": (
                    f"{winner.full_name} deserves the recognition. The {winner.position} "
                    f"averaged {winner_form:.2f} across the award's assessment window, "
                    f"and that consistency is what separates a good month from an award-winning one."
                ),
            },
            {
                "pundit": PANELISTS[0],
                "text": (
                    f"What stands out is the level {winner.full_name} has maintained. "
                    f"{winner_club} have had a player setting the standard when the pressure is on."
                ),
            },
        ]
        if runners_up:
            challenger = runners_up[0]
            dialogue.append({
                "pundit": PANELISTS[2],
                "text": (
                    f"{challenger.get('name', 'The other contenders')} pushed the winner, "
                    f"but the form figures gave {winner.full_name} the edge. "
                    "That is a strong group of performances to be measured against."
                ),
            })
        dialogue.append({
            "pundit": PANELISTS[7],
            "text": (
                f"The next challenge for {winner.full_name} is to carry this level into "
                f"the next run of fixtures. An award is a marker of progress, not a finish line."
            ),
        })

        articles.append({
            "id": f"premier-league-{season_start}-potm-{award.month.lower()}-{award.id}",
            "news_type": "LEAGUE_ANALYSIS",
            "category": "PLAYER_OF_THE_MONTH",
            "league": "Premier League",
            "season": f"{season_start}/{season_end}",
            "gameweek": award.gameweek or 0,
            "award_month": award.month,
            "assessment_gameweeks": award.assessment_gameweeks or [],
            "title": title,
            "content": content,
            "potm_winner": {
                "name": winner.full_name,
                "club": winner_club,
                "position": winner.position,
                "form_rating": winner_form,
            },
            "potm_contenders": [
                {
                    "name": item.get("name", ""),
                    "club": item.get("club", ""),
                    "position": item.get("position", ""),
                    "form_rating": item.get("form_rating", 0),
                }
                for item in runners_up
            ],
            "dialogue": dialogue,
            "table_snapshot": [],
            "upcoming_fixtures": [],
        })
    return articles


def build_league_analysis():
    """Create current, season-aware Sky News panel stories from saved league data."""
    latest_season = SeasonFixture.objects.order_by("-end").values_list("start", "end").first()
    if not latest_season:
        return []

    season_start, season_end = latest_season
    league_names = (
        SeasonFixture.objects.filter(start=season_start, end=season_end)
        .exclude(league="Friendly")
        .values_list("league", flat=True)
        .distinct()
    )
    articles = _build_potm_articles(season_start, season_end)

    for league in league_names:
        clubs = list(Club.objects.filter(league=league).order_by("name"))
        if len(clubs) < 4:
            continue
        played_fixtures = list(
            SeasonFixture.objects.filter(
                league=league, start=season_start, end=season_end, played=True
            ).select_related("home", "away")
        )
        if not played_fixtures:
            continue
        table = _build_table(clubs, played_fixtures)
        next_fixtures = list(
            SeasonFixture.objects.filter(
                league=league, start=season_start, end=season_end, played=False
            ).select_related("home", "away").order_by("gw")[:12]
        )
        current_gameweek = max((fixture.gw for fixture in played_fixtures), default=0)
        season = f"{season_start}/{season_end}"
        top = table[0]
        runner_up = table[1]
        gap = top["points"] - runner_up["points"]
        title = (
            f"{top['club'].name} set the pace as the {league} race takes shape"
            if gap <= 6 else f"{top['club'].name} build an early cushion in the {league}"
        )
        table_snapshot = [_club_snapshot(row, season_start) for row in table]
        topics = [
            ("TITLE_RACE", title, f"{top['club'].name} lead the table on {top['points']} points, "
             f"{gap} ahead of {runner_up['club'].name}. With Gameweek {current_gameweek} completed, "
             "the title picture is beginning to take shape."),
        ]

        dark_horse = _dark_horse_row(table)
        topics.append((
            "DARK_HORSE",
            f"Could {dark_horse['club'].name} become this season's dark horse?",
            f"{dark_horse['club'].name} sit {dark_horse['position']}th on {dark_horse['points']} points. "
            "Their results and the next run of fixtures will show whether they can challenge above their expected station.",
        ))
        bottom = table[-1]
        topics.append((
            "RELEGATION",
            f"Relegation pressure grows for {bottom['club'].name} and the bottom sides",
            f"{bottom['club'].name} are currently bottom with {bottom['points']} points. "
            "The clubs around the drop zone cannot afford to let the gap grow.",
        ))

        for topic, headline, summary in topics:
            relevant_fixtures = _relevant_fixtures(topic, table, next_fixtures)
            articles.append({
                "id": f"{league}-{season_start}-{topic}",
                "news_type": "LEAGUE_ANALYSIS",
                "category": topic,
                "league": league,
                "season": season,
                "gameweek": current_gameweek,
                "title": headline,
                "content": summary,
                "dialogue": _dialogue(topic, table, relevant_fixtures, season_start),
                "table_snapshot": table_snapshot,
                "upcoming_fixtures": [
                    {
                        "gameweek": fixture.gw,
                        "home": fixture.home.name,
                        "away": fixture.away.name,
                    }
                    for fixture in relevant_fixtures[:5]
                ],
            })
    return articles
