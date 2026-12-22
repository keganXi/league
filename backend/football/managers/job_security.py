"""Deterministic board pressure, manager dismissal and replacement logic."""
from django.db import transaction
from clubs.models import Club, SeasonFixture
from managers.models import Manager, ManagerJobSecurity
from news.models import News
from players.models import AttributeRating


def _table(league, season_start):
    rows = {c.id: {"club": c, "points": 0, "played": 0, "gd": 0}
            for c in Club.objects.filter(league=league)}
    for f in SeasonFixture.objects.filter(league=league, start=season_start, played=True).select_related("home", "away"):
        h, a = rows.get(f.home_id), rows.get(f.away_id)
        if not h or not a: continue
        h["played"] += 1; a["played"] += 1
        h["gd"] += f.home_score - f.away_score; a["gd"] += f.away_score - f.home_score
        if f.home_score > f.away_score: h["points"] += 3
        elif f.away_score > f.home_score: a["points"] += 3
        else: h["points"] += 1; a["points"] += 1
    result = sorted(rows.values(), key=lambda x: (x["points"], x["gd"]), reverse=True)
    for pos, item in enumerate(result, 1): item["position"] = pos
    return result


def _publish(club, start, title, body, kind="SACKING"):
    season = f"{start}/{start + 1}"
    if not News.objects.filter(title=title, season=season).exists():
        News.objects.create(title=title[:255], content=body, news_type=kind, season=season)


def _replacement(club, outgoing, target):
    old_rating = outgoing.manager_overall() if outgoing else 5.0
    target_rating = 8.4 if target <= 2 else 7.7 if target <= 6 else 7.0 if target <= 10 else 6.2 if target <= 16 else 5.5
    # Club influence is 1–5; manager influence remains an attribute rating.
    influence_expectation = 3.0 + max(0.0, min(4.0, float(club.influence or 1) - 1.0)) * 1.25
    ranked = []
    for candidate in Manager.objects.filter(club__isnull=True).exclude(pk=getattr(outgoing, "pk", None)):
        rating = candidate.manager_overall()
        influence = candidate.influence.overall() if candidate.influence else 5.0
        gap = abs(rating - old_rating)
        quality = max(0.0, 35.0 - gap * 24.0) + (20.0 if gap <= 0.2 else 0.0)
        objective_fit = max(0.0, 25.0 - abs(rating - target_rating) * 9.0)
        attraction = max(0.0, 20.0 - max(0.0, influence_expectation - influence) * 7.0)
        score = quality + objective_fit + attraction
        if rating < target_rating - 1.8: score -= 25.0
        ranked.append((score, candidate))
    ranked.sort(key=lambda x: (-x[0], x[1].pk))
    return ranked[0][1] if ranked and ranked[0][0] >= 28.0 else None


def _evaluate(club, fixture, table):
    start = fixture.start
    objective = club.objective.filter(start=start).order_by("-real_date").first()
    if not objective or not table: return
    target = max(1, min(len(table), int(objective.expectancy)))
    row = next((x for x in table if x["club"].pk == club.pk), None)
    if not row: return
    target_row = table[target - 1]

    state, _ = ManagerJobSecurity.objects.get_or_create(
        club=club, season_start=start,
        defaults={"manager": club.manager_club.first()},
    )
    manager = club.manager_club.first()
    if state.manager_id != getattr(manager, "pk", None):
        # A managerial change starts a new evaluation period. Never carry
        # forward the previous incumbent's form or gameweek pressure.
        state.manager = manager
        state.losing_streak = 0
        state.last_processed_gw = 0
        state.manager_since_gw = fixture.gw if state.manager_id is None else fixture.gw + 1
        state.board_pressure = 0.0
        state.status = "secure"
    if fixture.gw <= state.last_processed_gw:
        return

    tenure_results = list(
        SeasonFixture.objects.filter(
            start=start, league=club.league, played=True,
            gw__gte=state.manager_since_gw,
        ).filter(home=club)
        | SeasonFixture.objects.filter(
            start=start, league=club.league, played=True,
            gw__gte=state.manager_since_gw, away=club,
        )
    )
    tenure_results.sort(key=lambda x: (x.gw, x.pk), reverse=True)
    streak = 0
    tenure_points = 0
    for result in tenure_results:
        is_home = result.home_id == club.pk
        goals_for = result.home_score if is_home else result.away_score
        goals_against = result.away_score if is_home else result.home_score
        if goals_for > goals_against:
            tenure_points += 3
        elif goals_for == goals_against:
            tenure_points += 1
    for result in tenure_results:
        is_home = result.home_id == club.pk
        goals_for = result.home_score if is_home else result.away_score
        goals_against = result.away_score if is_home else result.home_score
        if goals_for < goals_against:
            streak += 1
        else:
            break

    tenure_matches = len(tenure_results)
    target_ppg = (
        target_row["points"] / target_row["played"]
        if target_row["played"] else 1.5
    )
    expected_tenure_points = target_ppg * tenure_matches
    objective_points_gap = max(0.0, expected_tenure_points - tenure_points)

    state.last_processed_gw = fixture.gw
    state.losing_streak = streak
    # Pressure is calculated only from matches managed by the incumbent.
    pressure = max(0.0, objective_points_gap - 2.0) * 3.0
    if streak >= 3:
        pressure += 12 + (streak - 3) * 12
    if tenure_matches >= 5 and objective_points_gap >= 6:
        pressure += 12
    state.board_pressure = round(min(100.0, pressure), 1)
    previous = state.status
    state.status = (
        "critical" if pressure >= 75 or streak >= 5
        else "rumours" if pressure >= 48 or streak >= 4
        else "pressure" if pressure >= 24 or streak >= 3
        else "secure"
    )

    max_gw = 46 if club.league == "English Championship League" else 38
    mid_gw = max_gw // 2
    mid_window = max(1, mid_gw - 4) <= fixture.gw <= mid_gw
    end_window = max(mid_gw + 1, max_gw - 4) <= fixture.gw <= max_gw
    review_window = mid_window or end_window
    if review_window and state.status in ("pressure", "rumours", "critical"):
        checkpoint = "mid-season" if mid_window else "end-of-season"
        _publish(
            club, start, f"Manager under pressure at {club.name} ahead of {checkpoint} review",
            f"The board is monitoring the manager's results since appointment. "
            f"Across {tenure_matches} matches in charge, the club has earned {tenure_points} "
            f"points against an objective pace of {expected_tenure_points:.1f}. "
            "Simulated career-world reporting.", "GENERAL",
        )
    # Rumours are tied to the 3–4 match evaluation window. A six-game
    # losing run can still create an exceptional emergency story.
    if (
        state.status in ("rumours", "critical")
        and previous not in ("rumours", "critical")
        and (review_window or streak >= 6)
    ):
        _publish(
            club, start, f"Growing uncertainty over {club.name} manager",
            f"Results under the current manager have intensified scrutiny at {club.name}. "
            "The board is considering its options. Simulated career-world report.",
        )

    mid_due = fixture.gw >= mid_gw and not state.midseason_reviewed
    end_due = fixture.gw >= max_gw and not state.endseason_reviewed
    if mid_due:
        state.midseason_reviewed = True
    if end_due:
        state.endseason_reviewed = True

    # Do not make a newly appointed manager answer for inherited league
    # position. Objective-based dismissal requires at least five matches
    # under the incumbent; emergency dismissal requires six defeats in
    # that manager's own tenure.
    objective_failure = tenure_matches >= 5 and objective_points_gap >= (
        12.0 if mid_due else 6.0 if end_due else float("inf")
    )
    sack = (
        (streak >= 6 and tenure_matches >= 6)
        or (mid_due and objective_failure)
        or (end_due and objective_failure)
    )
    if sack and manager:
        old_name = manager.full_name
        successor = _replacement(club, manager, target)
        manager.club = None; manager.save(update_fields=("club",))
        if successor:
            successor.club = club; successor.save(update_fields=("club", "slug"))
            state.manager = successor; state.manager_since_gw = fixture.gw + 1; state.status = "replaced"
            _publish(club, start, f"{club.name} appoint {successor.full_name} as manager",
                     f"{club.name} have parted company with {old_name} and appointed {successor.full_name}. The appointment reflects manager quality, objective suitability, influence and willingness. Simulated announcement.")
        else:
            # Do not leave a club without a manager: the match engine expects
            # every playable club to have an incumbent. Generate a short-term
            # caretaker profile from the departing manager's attributes.
            def caretaker_attribute(attribute):
                source = getattr(manager, attribute, None)
                if source is None:
                    return AttributeRating.objects.create(rating=4.5, improved=0.0)
                return AttributeRating.objects.create(
                    rating=max(1.0, float(source.rating) - 0.3),
                    improved=float(source.improved or 0.0),
                )
            caretaker = Manager.objects.create(
                full_name=f"Interim Manager - {club.name}",
                age=45,
                club=club,
                man_management=caretaker_attribute("man_management"),
                game_management=caretaker_attribute("game_management"),
                player_development=caretaker_attribute("player_development"),
                tactical_awareness=caretaker_attribute("tactical_awareness"),
                recruitment=caretaker_attribute("recruitment"),
                influence=caretaker_attribute("influence"),
                formation=manager.formation,
            )
            state.manager = caretaker
            state.manager_since_gw = fixture.gw + 1
            state.status = "replaced"
            _publish(club, start, f"{club.name} appoint interim manager",
                     f"Following the dismissal of {old_name}, {club.name} have appointed an interim manager while the board assesses permanent candidates. Simulated announcement.")
        state.losing_streak = 0
    elif state.status == "critical" and previous != "critical":
        _publish(club, start, f"Board intervention expected at {club.name}",
                 f"The manager faces serious dismissal pressure after poor results and/or falling short of the season objective. Simulated report.")
    state.save()


@transaction.atomic
def process_completed_fixture(fixture):
    if not fixture.played or fixture.league == "Friendly": return
    table = _table(fixture.league, fixture.start)
    for club in (fixture.home, fixture.away): _evaluate(club, fixture, table)
