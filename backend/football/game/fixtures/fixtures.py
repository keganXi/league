import random
from dataclasses import dataclass

from clubs.management.commands.objective import rank_clubs, save_rankings

# models
from clubs.models import Club, LeagueChoices, SeasonFixture, WatchToken

# utils
from utilities.utils import increase_season_year, start_season_year, watch_token


@dataclass
class CreateFixtures:
    club_qs: Club = None
    _CLUBS: Club = None

    def _fixtures(cls):
        clubs = [clubs.name for clubs in cls._CLUBS]  # list of clubs.

        fixtures = []  # initializer to store fixtures.

        # Loop through each team in the list
        for i in range(len(clubs)):
            # Loop through each other team in the list
            for j in range(len(clubs)):
                # If the other team is not the same as the current team
                if i != j:
                    # Create a tuple with the current team as the home team and the other team as the away team
                    fixture = (clubs[i], clubs[j])
                    # Add the tuple to the list of fixtures
                    fixtures.append(fixture)

        # Shuffle the list of fixtures
        random.shuffle(fixtures)

        # Calculate the number of match days required
        num_clubs = len(clubs) * 2
        num_match_days = num_clubs - 2

        # Divide the fixtures into match days using the standard round-robin algorithm
        match_days = []
        played_clubs = set()
        for match_day in range(num_match_days):
            games = []
            for i in range(num_clubs // 4):
                home_club, away_club = fixtures[i + match_day * (num_clubs // 4)]
                while home_club in played_clubs or away_club in played_clubs:
                    new_fixture = random.choice(fixtures)
                    home_club, away_club = new_fixture

                games.append((home_club, away_club))
                played_clubs.add(home_club)
                played_clubs.add(away_club)
            match_days.append(games)
            played_clubs.clear()

        return match_days

    def create(cls, league=LeagueChoices.PREMIER_LEAGUE):
        clubs = cls.club_qs
        if clubs is None:
            if league == LeagueChoices.UCL:
                prem_rankings = rank_clubs(LeagueChoices.PREMIER_LEAGUE)
                la_liga_rankings = rank_clubs(LeagueChoices.LA_LIGA)

            else:
                clubs = Club.objects.filter(league=league)
        cls._CLUBS = clubs
        fixtures = cls._fixtures()

        results = []
        start_year, end_year = None, None
        for idx, fixture in enumerate(fixtures):
            gw = idx + 1

            for club in fixture:
                home_club, away_club = club
                league_gw = 38
                if league == LeagueChoices.CHAMPIONSHIP:
                    league_gw = 46
                elif (
                    league == LeagueChoices.BUNDESLIGA
                    or league == LeagueChoices.LIGA_PORTUGAL
                    or league == LeagueChoices.EREDIVISIE
                ):
                    league_gw = 34
                elif league == LeagueChoices.SUPER_LIG:
                    league_gw = 6
                elif league == LeagueChoices.SCOTTISH_PREMIERSHIP:
                    league_gw = 22
                elif league == LeagueChoices.RUSSIAN_PREMIER_LEAGUE:
                    league_gw = 10
                elif league == LeagueChoices.UCL:
                    league_gw = 10
                prev_season = SeasonFixture.objects.filter(
                    league=league, played=True, gw=league_gw
                ).order_by("-end")
                season_date = start_season_year()["start_year"]
                if prev_season.exists():
                    season_date = prev_season[0].end
                # start_year = increase_season_year(2026)["start_year"]
                # end_year = increase_season_year(season_date)["end_year"]
                season_year = increase_season_year(season_date)
                start_year = season_year["start_year"]
                end_year = season_year["end_year"]

                wt = WatchToken.objects.create(token=watch_token())
                results.append(
                    SeasonFixture(
                        watch_token=wt,
                        slug=f"{league}".replace(" ", "-").lower(),
                        start=start_year,
                        end=end_year,
                        gw=gw,
                        league=league,
                        home=Club.objects.get(name=home_club),
                        away=Club.objects.get(name=away_club),
                    )
                )

        SeasonFixture.objects.bulk_create(results)
