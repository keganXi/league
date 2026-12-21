from collections import defaultdict

from django.db import transaction
from django.db.models import Max

from clubs.models import Club, LeagueChoices, LeagueTrophy, SeasonFixture


LEAGUE_SEASON_GAMEWEEKS = {
    LeagueChoices.PREMIER_LEAGUE: 38,
    LeagueChoices.LA_LIGA: 38,
    LeagueChoices.CHAMPIONSHIP: 46,
}

TROPHY_NAMES = {
    LeagueChoices.PREMIER_LEAGUE: "Premier League",
    LeagueChoices.LA_LIGA: "La Liga",
    LeagueChoices.CHAMPIONSHIP: "Championship",
}


@transaction.atomic
def award_league_title_if_complete(league, season_start, season_end):
    """Award the league title once every scheduled match in that season is played."""
    if league not in LEAGUE_SEASON_GAMEWEEKS:
        return None

    fixtures = SeasonFixture.objects.filter(
        league=league,
        start=season_start,
        end=season_end,
    ).select_related("home", "away")

    clubs = list(Club.objects.filter(league=league))
    club_count = len(clubs)
    if club_count < 2:
        return None

    expected_fixture_count = club_count * (club_count - 1)
    expected_gameweeks = LEAGUE_SEASON_GAMEWEEKS[league]
    if (
        fixtures.count() != expected_fixture_count
        or fixtures.filter(played=False).exists()
        or fixtures.values("gw").distinct().count() != expected_gameweeks
        or fixtures.aggregate(last_gameweek=Max("gw"))["last_gameweek"] != expected_gameweeks
    ):
        return None

    # Make sure every club completed the expected number of matches. This
    # prevents an incomplete or malformed schedule from awarding a title.
    expected_matches_per_club = (club_count - 1) * 2
    standings = defaultdict(lambda: {"points": 0, "gf": 0, "ga": 0, "played": 0})

    for fixture in fixtures:
        home = standings[fixture.home_id]
        away = standings[fixture.away_id]
        home["played"] += 1
        away["played"] += 1
        home["gf"] += fixture.home_score
        home["ga"] += fixture.away_score
        away["gf"] += fixture.away_score
        away["ga"] += fixture.home_score

        if fixture.home_score > fixture.away_score:
            home["points"] += 3
        elif fixture.away_score > fixture.home_score:
            away["points"] += 3
        else:
            home["points"] += 1
            away["points"] += 1

    if any(
        standings[club.id]["played"] != expected_matches_per_club
        for club in clubs
    ):
        return None

    ranked_clubs = sorted(
        clubs,
        key=lambda club: (
            standings[club.id]["points"],
            standings[club.id]["gf"] - standings[club.id]["ga"],
            standings[club.id]["gf"],
        ),
        reverse=True,
    )
    champion = ranked_clubs[0]
    manager = champion.manager_club.order_by("id").first()

    trophy, created = LeagueTrophy.objects.get_or_create(
        league=league,
        season_start=season_start,
        defaults={
            "club": champion,
            "manager": manager,
            "season_end": season_end,
        },
    )
    return trophy if created else trophy
