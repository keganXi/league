"""Calendar-month player and manager awards for the three supported career leagues."""
from collections import Counter
from datetime import date, timedelta

from django.db import transaction
from django.db.models import Avg, Count, Sum

from clubs.models import LeagueChoices, SeasonFixture
from managers.models import ManagerMonthlyAward, ManagerMatchResult
from news.models import News
from players.models import (
    Player, PlayerAwards, PlayerMatchPerformance, PremierLeagueAwardChoices,
)

SUPPORTED_AWARD_LEAGUES = (
    LeagueChoices.PREMIER_LEAGUE,
    LeagueChoices.CHAMPIONSHIP,
    LeagueChoices.LA_LIGA,
)
PLAYER_AWARD_TITLES = {
    LeagueChoices.PREMIER_LEAGUE: PremierLeagueAwardChoices.PTOM,
    LeagueChoices.CHAMPIONSHIP: "Championship Player of the Month",
    LeagueChoices.LA_LIGA: "La Liga Player of the Month",
}


def _rows(team):
    squad = team.squad
    groups = (squad.attack, squad.midfield, squad.defence, squad.goalkeeper, squad.subs)
    return [player for group in groups for player in group]


def record_monthly_fixture(fixture, match, home_manager=None, away_manager=None):
    """Persist manager and player snapshots for supported domestic leagues."""
    if fixture.league not in SUPPORTED_AWARD_LEAGUES:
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


def maybe_award_monthly_honours(league, start, end, completed_gw):
    """Compatibility wrapper: award only when the simulated calendar reaches month-end."""
    # Awards are now resolved by process_monthly_honours_for_date when the
    # world calendar rolls into a new month, not on an arbitrary gameweek.
    return 0


def process_monthly_honours_for_date(current_date):
    """Resolve the previous calendar month's POTM/MOTM once all its fixtures are complete."""
    if current_date.day != 1:
        return {"players": 0, "managers": 0}

    month_end = current_date - timedelta(days=1)
    month_start = month_end.replace(day=1)
    season_start = month_start.year if month_start.month >= 7 else month_start.year - 1
    season_end = season_start + 1
    month = month_start.strftime("%B")
    awarded_players = 0
    awarded_managers = 0

    for league in SUPPORTED_AWARD_LEAGUES:
        fixtures = SeasonFixture.objects.filter(
            league=league,
            start=season_start,
            end=season_end,
            scheduled_date__gte=month_start,
            scheduled_date__lte=month_end,
            cup__isnull=True,
        )
        fixture_ids = list(fixtures.values_list("id", flat=True))
        if not fixture_ids or fixtures.filter(played=False).exists():
            continue

        gameweeks = sorted(set(fixtures.values_list("gw", flat=True)))
        if not gameweeks:
            continue
        award_gw = max(gameweeks)
        if ManagerMatchResult.objects.filter(fixture_id__in=fixture_ids).count() == len(fixture_ids) * 2:
            if not ManagerMonthlyAward.objects.filter(
                league=league, start=season_start, end=season_end, month=month
            ).exists():
                _award_manager_of_month(
                    league, season_start, season_end, award_gw, gameweeks, month
                )
                awarded_managers += 1

        title = PLAYER_AWARD_TITLES[league]
        has_all_player_snapshots = (
            PlayerMatchPerformance.objects.filter(
                fixture_id__in=fixture_ids
            ).values("fixture_id").distinct().count() == len(fixture_ids)
        )
        if has_all_player_snapshots and not PlayerAwards.objects.filter(
            title=title, start=season_start, end=season_end, month=month
        ).exists():
            if _award_player_of_month(
                league, season_start, season_end, award_gw, gameweeks, month, title
            ):
                awarded_players += 1

    return {"players": awarded_players, "managers": awarded_managers}


def _award_player_of_month(league, start, end, gw, gameweeks, month, title):
    rows = list(PlayerMatchPerformance.objects.filter(
        fixture__league=league, start=start, end=end, gw__in=gameweeks, appeared=True,
    ).values("player_id", "player__full_name", "club__name").annotate(
        appearances=Count("id"),
        average_rating=Avg("match_rating"),
    ))
    eligible = [row for row in rows if row["appearances"] >= 2]
    if not eligible:
        return False

    totals = {}
    for row in eligible:
        stats = PlayerMatchPerformance.objects.filter(
            player_id=row["player_id"], start=start, end=end, gw__in=gameweeks,
            fixture__scheduled_date__year=date(start, 1, 1).year if False else None,
        ).aggregate(goals=Sum("goals"), assists=Sum("assists"))
        # Aggregate by the actual calendar month via the fixture date range.
        month_start = date(start, 1, 1)
        month_number = date.fromisoformat(f"{start}-01-01").month
        # Resolve the month from the award label without relying on gameweek numbering.
        from calendar import month_name
        month_number = next((i for i in range(1, 13) if month_name[i] == month), 1)
        month_start = date(start if month_number >= 7 else end, month_number, 1)
        if month_number == 12:
            month_next = date(month_start.year + 1, 1, 1)
        else:
            month_next = date(month_start.year, month_number + 1, 1)
        stats = PlayerMatchPerformance.objects.filter(
            player_id=row["player_id"], fixture__scheduled_date__gte=month_start,
            fixture__scheduled_date__lt=month_next,
        ).aggregate(goals=Sum("goals"), assists=Sum("assists"))
        totals[row["player_id"]] = {
            "goals": stats["goals"] or 0, "assists": stats["assists"] or 0,
        }

    max_goals = max((value["goals"] for value in totals.values()), default=0) or 1
    max_assists = max((value["assists"] for value in totals.values()), default=0) or 1
    for row in eligible:
        stats = totals[row["player_id"]]
        rating = max(0.0, min(10.0, float(row["average_rating"] or 0)))
        score = (
            rating * .45
            + stats["goals"] / max_goals * 10 * .25
            + stats["assists"] / max_assists * 10 * .20
            + min(row["appearances"] / 4, 1) * 10 * .10
        )
        row.update(stats, score=round(score, 3), average_rating=round(rating, 2))

    eligible.sort(
        key=lambda row: (
            row["score"], row["average_rating"], row["goals"],
            row["assists"], row["appearances"],
        ),
        reverse=True,
    )
    winner = eligible[0]
    player = Player.objects.get(pk=winner["player_id"])
    award = PlayerAwards.objects.create(
        title=title, start=start, end=end, month=month, gameweek=gw,
        assessment_gameweeks=gameweeks,
        contenders=[{
            "player_id": row["player_id"], "name": row["player__full_name"],
            "club": row["club__name"], "rating": row["average_rating"],
            "goals": row["goals"], "assists": row["assists"],
            "appearances": row["appearances"], "score": row["score"],
        } for row in eligible[:5]],
    )
    player.awards.add(award)
    runners_up = ", ".join(
        f"{row['player__full_name']} ({row['club__name']})"
        for row in eligible[1:5]
    )
    News.objects.create(
        title=f"{league} Player of the Month: {month} {start}/{end}",
        content=(
            f"{player.full_name} of {winner['club__name']} wins {league} Player of the Month "
            f"with a {winner['average_rating']} average rating, {winner['goals']} goals and "
            f"{winner['assists']} assists. Leading contenders: {runners_up or 'none'}."
        ),
        news_type="AWARDS", season=f"{start}/{end}",
    )
    return True


def _award_manager_of_month(league, start, end, gw, gameweeks, month):
    results = ManagerMatchResult.objects.filter(
        league=league, start=start, end=end, gw__in=gameweeks,
        manager__isnull=False,
    ).select_related("manager", "club")
    totals = {}
    for result in results:
        key = result.manager_id
        row = totals.setdefault(key, {
            "manager": result.manager, "club": result.club, "wins": 0,
            "draws": 0, "losses": 0, "points": 0,
            "goals_for": 0, "goals_against": 0,
        })
        row["club"] = result.club
        row["goals_for"] += result.goals_for
        row["goals_against"] += result.goals_against
        if result.goals_for > result.goals_against:
            row["wins"] += 1
            row["points"] += 3
        elif result.goals_for == result.goals_against:
            row["draws"] += 1
            row["points"] += 1
        else:
            row["losses"] += 1

    candidates = list(totals.values())
    if not candidates:
        return
    candidates.sort(
        key=lambda row: (
            row["points"], row["wins"],
            row["goals_for"] - row["goals_against"], row["goals_for"],
        ),
        reverse=True,
    )
    winner = candidates[0]
    ManagerMonthlyAward.objects.create(
        manager=winner["manager"], club=winner["club"], league=league,
        start=start, end=end, month=month, gameweek=gw,
        assessment_gameweeks=gameweeks, wins=winner["wins"],
        draws=winner["draws"], losses=winner["losses"],
        points=winner["points"], goals_for=winner["goals_for"],
        goals_against=winner["goals_against"],
        contenders=[{
            "manager": row["manager"].full_name, "club": row["club"].name,
            "wins": row["wins"], "draws": row["draws"],
            "losses": row["losses"], "points": row["points"],
            "goal_difference": row["goals_for"] - row["goals_against"],
        } for row in candidates[:5]],
    )
    runners_up = ", ".join(
        f"{row['manager'].full_name} ({row['club'].name}, {row['points']} pts)"
        for row in candidates[1:5]
    )
    News.objects.create(
        title=f"{league} Manager of the Month: {month} {start}/{end}",
        content=(
            f"{winner['manager'].full_name} of {winner['club'].name} wins {league} "
            f"Manager of the Month with {winner['points']} points "
            f"({winner['wins']} wins, {winner['draws']} draws and {winner['losses']} losses). "
            f"Leading contenders: {runners_up or 'none'}."
        ),
        news_type="AWARDS", season=f"{start}/{end}",
    )
