"""Four-gameweek player and manager awards for supported career leagues."""
from collections import Counter

from django.db import transaction
from django.db.models import Avg, Count, Sum

from clubs.models import LeagueChoices, SeasonFixture
from managers.models import ManagerMonthlyAward, ManagerMatchResult
from news.models import News
from players.models import Player, PlayerAwards, PlayerMatchPerformance, PremierLeagueAwardChoices

POTM_MONTHS = {4: "August", 8: "September", 12: "October", 16: "November", 20: "December", 24: "January", 28: "February", 32: "March", 36: "April"}

# Manager awards run independently for each domestic career league. The
# Championship has 46 gameweeks; the other supported leagues have 38.
MANAGER_AWARD_MONTHS = {
    LeagueChoices.PREMIER_LEAGUE: {**POTM_MONTHS, 38: "May"},
    LeagueChoices.LA_LIGA: {**POTM_MONTHS, 38: "May"},
    LeagueChoices.CHAMPIONSHIP: {**POTM_MONTHS, 40: "May", 44: "June", 46: "June"},
}


def _rows(team):
    squad = team.squad
    groups = (squad.attack, squad.midfield, squad.defence, squad.goalkeeper, squad.subs)
    return [player for group in groups for player in group]


def record_monthly_fixture(fixture, match, home_manager=None, away_manager=None):
    """Persist manager results for supported leagues and PL player snapshots."""
    if fixture.league not in MANAGER_AWARD_MONTHS:
        return

    for side, club, manager in (
        (match.stats.home, fixture.home, home_manager),
        (match.stats.away, fixture.away, away_manager),
    ):
        ManagerMatchResult.objects.update_or_create(
            fixture=fixture, club=club,
            defaults={
                "manager": manager, "league": fixture.league,
                "start": fixture.start, "end": fixture.end, "gw": fixture.gw,
                "goals_for": fixture.home_score if club == fixture.home else fixture.away_score,
                "goals_against": fixture.away_score if club == fixture.home else fixture.home_score,
            },
        )

        # Player of the Month remains Premier League-only.
        if fixture.league == LeagueChoices.PREMIER_LEAGUE:
            players = _rows(side)
            scorer_counts = Counter(side.scorers)
            assist_counts = Counter(side.assists)
            by_name = {p.full_name: p for p in club.player_club.all()}
            for performance in players:
                player = by_name.get(performance.full_name)
                if player is None:
                    continue
                PlayerMatchPerformance.objects.update_or_create(
                    fixture=fixture, player=player,
                    defaults={
                        "club": club, "gw": fixture.gw,
                        "start": fixture.start, "end": fixture.end,
                        "match_rating": float(getattr(performance, "form_stat", 0) or 0),
                        "goals": scorer_counts.get(player.full_name, 0),
                        "assists": assist_counts.get(player.full_name, 0),
                        "appeared": True,
                    },
                )

    maybe_award_monthly_honours(fixture.league, fixture.start, fixture.end, fixture.gw)


@transaction.atomic
def maybe_award_monthly_honours(league, start, end, completed_gw):
    """Award completed four-gameweek periods independently within each league."""
    periods = MANAGER_AWARD_MONTHS.get(league)
    if not periods:
        return

    for period_end, month in periods.items():
        if period_end > completed_gw:
            continue
        # Final periods can be shorter than four gameweeks (GW37–38 and GW45–46).
        period_start = period_end - 3
        if period_end % 4:
            period_start = (period_end // 4) * 4 + 1
        gameweeks = list(range(period_start, period_end + 1))
        period_fixtures = SeasonFixture.objects.filter(
            league=league, start=start, end=end, gw__in=gameweeks
        )
        if period_fixtures.filter(played=False).exists():
            continue

        # Require a complete manager snapshot for every side of every fixture.
        fixture_count = period_fixtures.count()
        if not fixture_count:
            continue
        if ManagerMatchResult.objects.filter(
            fixture__in=period_fixtures
        ).count() != fixture_count * 2:
            continue

        if not ManagerMonthlyAward.objects.filter(
            league=league, start=start, end=end, gameweek=period_end
        ).exists():
            _award_manager_of_month(league, start, end, period_end, gameweeks, month)

        # Player awards are still Premier League-only and require player data.
        if league == LeagueChoices.PREMIER_LEAGUE and period_end in POTM_MONTHS:
            if period_fixtures.filter(player_performances__isnull=True).exists():
                continue
            if not PlayerAwards.objects.filter(
                title=PremierLeagueAwardChoices.PTOM,
                start=start, end=end, gameweek=period_end,
            ).exists():
                _award_player_of_month(league, start, end, period_end, gameweeks, month)

def _award_player_of_month(league, start, end, gw, gameweeks, month):
    rows = list(PlayerMatchPerformance.objects.filter(
        fixture__league=league, start=start, end=end, gw__in=gameweeks, appeared=True,
    ).values("player_id", "player__full_name", "club__name").annotate(
        appearances=Count("id"),
        average_rating=Avg("match_rating"),
    ))
    eligible = [r for r in rows if r["appearances"] >= 3]
    if not eligible:
        return
    totals = {}
    for row in eligible:
        stats = PlayerMatchPerformance.objects.filter(
            player_id=row["player_id"], start=start, end=end, gw__in=gameweeks,
        ).aggregate(
            goals=Sum("goals"),
            assists=Sum("assists"),
        )
        totals[row["player_id"]] = {"goals": stats["goals"] or 0, "assists": stats["assists"] or 0}
    max_goals = max((v["goals"] for v in totals.values()), default=0) or 1
    max_assists = max((v["assists"] for v in totals.values()), default=0) or 1
    for row in eligible:
        stats = totals[row["player_id"]]
        rating = max(0.0, min(10.0, float(row["average_rating"] or 0)))
        score = (rating * .45) + (stats["goals"] / max_goals * 10 * .25) + (stats["assists"] / max_assists * 10 * .20) + (row["appearances"] / 4 * 10 * .10)
        row.update(stats, score=round(score, 3), average_rating=round(rating, 2))
    eligible.sort(key=lambda r: (r["score"], r["average_rating"], r["goals"], r["assists"], r["appearances"]), reverse=True)
    winner = eligible[0]
    player = Player.objects.get(pk=winner["player_id"])
    award = PlayerAwards.objects.create(
        title=PremierLeagueAwardChoices.PTOM, start=start, end=end,
        month=month, gameweek=gw, assessment_gameweeks=gameweeks,
        contenders=[{"player_id": r["player_id"], "name": r["player__full_name"], "club": r["club__name"], "rating": r["average_rating"], "goals": r["goals"], "assists": r["assists"], "appearances": r["appearances"], "score": r["score"]} for r in eligible[:5]],
    )
    player.awards.add(award)
    runners_up = ", ".join(f"{r['player__full_name']} ({r['club__name']})" for r in eligible[1:5])
    News.objects.create(
        title=f"Premier League Player of the Month: {month} {start}/{end}",
        content=f"{player.full_name} of {winner['club__name']} wins Player of the Month with a {winner['average_rating']} average rating, {winner['goals']} goals and {winner['assists']} assists across GW{gameweeks[0]}–{gw}. Leading contenders: {runners_up or 'none'}.",
        news_type="AWARDS", season=f"{start}/{end}",
    )


def _award_manager_of_month(league, start, end, gw, gameweeks, month):
    results = ManagerMatchResult.objects.filter(league=league, start=start, end=end, gw__in=gameweeks, manager__isnull=False).select_related("manager", "club")
    totals = {}
    for result in results:
        key = result.manager_id
        row = totals.setdefault(key, {"manager": result.manager, "club": result.club, "wins": 0, "draws": 0, "losses": 0, "points": 0, "goals_for": 0, "goals_against": 0})
        row["club"] = result.club
        row["goals_for"] += result.goals_for
        row["goals_against"] += result.goals_against
        if result.goals_for > result.goals_against:
            row["wins"] += 1; row["points"] += 3
        elif result.goals_for == result.goals_against:
            row["draws"] += 1; row["points"] += 1
        else:
            row["losses"] += 1
    candidates = list(totals.values())
    if not candidates:
        return
    candidates.sort(key=lambda r: (r["points"], r["wins"], r["goals_for"] - r["goals_against"], r["goals_for"]), reverse=True)
    winner = candidates[0]
    ManagerMonthlyAward.objects.create(
        manager=winner["manager"], club=winner["club"], league=league,
        start=start, end=end, month=month, gameweek=gw,
        assessment_gameweeks=gameweeks, wins=winner["wins"], draws=winner["draws"],
        losses=winner["losses"], points=winner["points"],
        goals_for=winner["goals_for"], goals_against=winner["goals_against"],
        contenders=[{"manager": r["manager"].full_name, "club": r["club"].name, "wins": r["wins"], "draws": r["draws"], "losses": r["losses"], "points": r["points"], "goal_difference": r["goals_for"] - r["goals_against"]} for r in candidates[:5]],
    )
    runners_up = ", ".join(f"{r['manager'].full_name} ({r['club'].name}, {r['points']} pts)" for r in candidates[1:5])
    News.objects.create(
        title=f"{league} Manager of the Month: {month} {start}/{end}",
        content=f"{winner['manager'].full_name} of {winner['club'].name} wins the {league} Manager of the Month award with {winner['points']} points ({winner['wins']} wins, {winner['draws']} draws and {winner['losses']} losses) across GW{gameweeks[0]}–{gw}. Leading contenders: {runners_up or 'none'}.",
        news_type="AWARDS", season=f"{start}/{end}",
    )
