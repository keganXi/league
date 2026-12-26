import random
from datetime import date, timedelta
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
        """Build a double round-robin schedule with one home and one away fixture per pair."""
        clubs = list(cls._CLUBS)
        if len(clubs) < 2:
            return []

        # The circle method schedules every club exactly once per round. An odd
        # number of clubs gets a bye, represented by None.
        random.shuffle(clubs)
        if len(clubs) % 2:
            clubs.append(None)

        rotation = clubs[:]
        first_half = []
        rounds_per_half = len(rotation) - 1
        clubs_per_round = len(rotation) // 2

        for round_index in range(rounds_per_half):
            games = []
            for pair_index in range(clubs_per_round):
                home_club = rotation[pair_index]
                away_club = rotation[-(pair_index + 1)]

                # Skip the bye when the league has an odd number of clubs.
                if home_club is None or away_club is None:
                    continue

                # Alternate home advantage across rounds and pairings.
                if (round_index + pair_index) % 2:
                    home_club, away_club = away_club, home_club

                games.append((home_club, away_club))

            first_half.append(games)

            # Keep the first club fixed and rotate all other positions.
            rotation = [rotation[0], rotation[-1], *rotation[1:-1]]

        # The second half repeats the same pairings with home and away reversed.
        second_half = [
            [(away_club, home_club) for home_club, away_club in match_day]
            for match_day in first_half
        ]
        return first_half + second_half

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

        # Use the generated schedule length rather than hard-coded league sizes.
        # This also handles leagues with an odd number of clubs.
        league_gw = len(fixtures)
        # Only completed league fixtures establish the previous league season.
        # Domestic cup ties share the club's league value but must not affect
        # the league scheduler's season boundary.
        prev_season = SeasonFixture.objects.filter(
            league=league, cup__isnull=True, played=True, gw=league_gw
        ).order_by("-end")

        season_date = start_season_year()["start_year"]
        if prev_season.exists():
            season_date = prev_season[0].end
        season_year = increase_season_year(season_date)
        start_year = season_year["start_year"]
        end_year = season_year["end_year"]

        results = []
        first_august = date(start_year, 8, 1)
        first_saturday = first_august + timedelta(days=(5 - first_august.weekday()) % 7)
        for gw, match_day in enumerate(fixtures, start=1):
            for match_index, (home_club, away_club) in enumerate(match_day):
                wt = WatchToken.objects.create(token=watch_token())
                match_offset = (-1, 0, 1)[match_index % 3]
                scheduled_date = first_saturday + timedelta(days=(gw - 1) * 7 + match_offset)
                results.append(
                    SeasonFixture(
                        watch_token=wt,
                        slug=f"{league}".replace(" ", "-").lower(),
                        start=start_year,
                        end=end_year,
                        gw=gw,
                        league=league,
                        home=home_club,
                        away=away_club,
                        scheduled_date=scheduled_date,
                    )
                )

        SeasonFixture.objects.bulk_create(results)
