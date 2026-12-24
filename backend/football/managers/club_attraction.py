"""Dynamic club stature used by AI recruitment and transfer attraction.

The score deliberately uses only live game data: club influence, board objectives,
squad strength, finances, competition level and recent league results.
"""
import math
from collections import defaultdict

from django.db.models import Q, prefetch_related_objects

from clubs.models import Club, LeagueChoices, SeasonExpectancy, SeasonFixture
from managers.market_performance import load_market_snapshot


LEAGUE_REPUTATION = {
    LeagueChoices.PREMIER_LEAGUE: 100,
    LeagueChoices.LA_LIGA: 98,
    LeagueChoices.BUNDESLIGA: 96,
    LeagueChoices.SERIE_A: 96,
    LeagueChoices.LIGUE_1: 92,
    LeagueChoices.LIGA_PORTUGAL: 88,
    LeagueChoices.EREDIVISIE: 87,
    LeagueChoices.RUSSIAN_PREMIER_LEAGUE: 82,
    LeagueChoices.PRO_LEAGUE: 78,
    LeagueChoices.SUPER_LIG: 78,
    LeagueChoices.SCOTTISH_PREMIERSHIP: 78,
    LeagueChoices.UKRAINIAN_PREMIER_LEAGUE: 76,
    LeagueChoices.AUSTRIAN_FOOTBALL_BUNDESLIGA: 75,
    LeagueChoices.SUPERLIGA: 74,
    LeagueChoices.CZECH_FIRST_LEAGUE: 73,
    LeagueChoices.CHAMPIONSHIP: 82,
}
SECOND_TIER_LEAGUES = {LeagueChoices.CHAMPIONSHIP}


def _clamp(value, low=0.0, high=100.0):
    return max(low, min(high, float(value)))


def _influence_score(influence):
    # Existing influence is a 1–5 scale in the club dataset.
    return _clamp((float(influence or 1.0) - 1.0) * 25.0)


def _objective_score(club, season_start):
    objectives = [
        item for item in club.objective.all()
        if item.start == season_start
    ]
    objective = max(objectives, key=lambda item: item.real_date, default=None)
    if objective is None:
        return 50.0
    league_size = 24 if club.league == LeagueChoices.CHAMPIONSHIP else 20
    target_position = max(1, min(league_size, int(objective.expectancy)))
    return _clamp(100.0 * (league_size - target_position) / (league_size - 1))


def _financial_score(transfer_budget):
    budget = max(1, int(transfer_budget or 0))
    # Logarithmic scale prevents the richest clubs from overwhelming every
    # other factor while still recognising substantial financial differences.
    return _clamp((math.log10(budget) - 6.0) / 2.7 * 100.0)


def _recent_performance_scores(clubs, season_start):
    club_ids = {club.pk for club in clubs}
    scores = defaultdict(lambda: [0, 0])
    if not club_ids:
        return scores
    fixtures = (
        SeasonFixture.objects.filter(
            start=season_start,
            played=True,
            cup__isnull=True,
        )
        .filter(Q(home_id__in=club_ids) | Q(away_id__in=club_ids))
        .values_list("home_id", "away_id", "home_score", "away_score")
    )
    for home_id, away_id, home_goals, away_goals in fixtures:
        if home_id in club_ids:
            scores[home_id][1] += 1
            scores[home_id][0] += 3 if home_goals > away_goals else 1 if home_goals == away_goals else 0
        if away_id in club_ids:
            scores[away_id][1] += 1
            scores[away_id][0] += 3 if away_goals > home_goals else 1 if away_goals == home_goals else 0
    return scores


def build_club_stature_profiles(clubs, season_start, players_by_club=None, ratings=None):
    """Return one cached-in-memory stature profile per club id."""
    clubs = list(clubs)
    if not clubs:
        return {}
    if players_by_club is None or ratings is None:
        players_by_club, ratings = load_market_snapshot(clubs)
    prefetch_related_objects(clubs, "objective")
    performance = _recent_performance_scores(clubs, season_start)
    profiles = {}
    for club in clubs:
        squad_ratings = [
            float(ratings.get(player.pk, 0.0))
            for player in players_by_club.get(club.pk, [])
        ]
        squad_score = (
            _clamp(sum(squad_ratings) / len(squad_ratings) * 10.0)
            if squad_ratings else 0.0
        )
        points, played = performance[club.pk]
        performance_score = (points / (played * 3.0) * 100.0) if played else 50.0
        league_score = float(LEAGUE_REPUTATION.get(club.league, 70))
        components = {
            "influence": _influence_score(club.influence),
            "objective": _objective_score(club, season_start),
            "squad": squad_score,
            "finance": _financial_score(club.transfer_budget),
            "league": league_score,
            "performance": _clamp(performance_score),
        }
        stature = (
            components["influence"] * 0.30
            + components["objective"] * 0.20
            + components["squad"] * 0.20
            + components["finance"] * 0.15
            + components["league"] * 0.10
            + components["performance"] * 0.05
        )
        # A second-tier club can be wealthy and ambitious, but cannot be
        # classified as a top-flight major/elite club while outside the top tier.
        if club.league in SECOND_TIER_LEAGUES:
            stature = min(stature, 69.0)
        if stature >= 85:
            category = "global_powerhouse"
        elif stature >= 70:
            category = "elite"
        elif stature >= 55:
            category = "major"
        elif stature >= 40:
            category = "established"
        else:
            category = "developing"
        profiles[club.pk] = {
            "score": round(stature, 1),
            "category": category,
            "components": components,
            "ambition": components["objective"],
            "league_level": components["league"],
        }
    return profiles


def transfer_attraction_score(club_profile, player_rating, playing_time_score=50.0):
    """A lightweight club-side attraction estimate for a potential signing."""
    profile = club_profile or {}
    stature = float(profile.get("score", 50.0))
    ambition = float(profile.get("ambition", 50.0))
    return (
        stature * 0.55
        + ambition * 0.15
        + _clamp(playing_time_score) * 0.20
        + _clamp(float(player_rating or 0.0) * 10.0) * 0.10
    )
