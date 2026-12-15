from django.test import TestCase

# models
from clubs.models import Club, LeagueChoices, SeasonFixture, SeasonExpectancy, WatchToken

# club data
from clubs.data.premier_league import (
    manchester_united, manchester_city, arsenal, chelsea, liverpool, tottenham,
    newcastle, wolverhampton, nottingham_forest, luton_town, sheffield_united, 
    aston_villa, west_ham, fulham, crystal_palace, brighton, brentford, bournemouth,
    everton, burnley
)

# utils
from utilities.utils import start_season_year, watch_token


# Create your tests here.


ALL_CLUB_DATA = [
    manchester_united.CLUB, manchester_city.CLUB, arsenal.CLUB,
    liverpool.CLUB, chelsea.CLUB, tottenham.CLUB, newcastle.CLUB,
    wolverhampton.CLUB, nottingham_forest.CLUB, luton_town.CLUB,
    sheffield_united.CLUB, aston_villa.CLUB, west_ham.CLUB, fulham.CLUB,
    crystal_palace.CLUB, brighton.CLUB, brentford.CLUB, bournemouth.CLUB,
    everton.CLUB, burnley.CLUB,
]


class ClubTestCase(TestCase):
    
    def setUp(self):
        for item in ALL_CLUB_DATA:
            item["image"] = ""
            Club(**item).save()
                

    def test_total(self):
        """
            NOTE:
                test to check if all club data has been saved
        """
        self.assertEqual(Club.objects.all().count(), len(ALL_CLUB_DATA))


    def test_objective(self):
        club = Club.objects.first()
        club.objective.create(
            expectancy=3, finished=4,
            start=start_season_year()["start_year"],
            end=start_season_year()["end_year"])

        self.assertEqual(club.objective.all().count(), 1)



class SeasonFixtureTestCase(TestCase):

    def setUp(self):
        home = manchester_united.CLUB
        home["image"] = None 
        away = manchester_city.CLUB
        away["image"] = None
        self.home = Club.objects.create(**home)
        self.away = Club.objects.create(**away)


    def test_create_season_fixture(self):
        """
            NOTE:
                test to check if fixture has been created
        """
        wt = WatchToken.objects.create(token=watch_token())
        SeasonFixture.objects.create(
            watch_token=wt,
            gw=1, league=LeagueChoices.PREMIER_LEAGUE,
            start=start_season_year()["start_year"],
            end=start_season_year()["end_year"],
            home=self.home, away=self.away, home_score=1, away_score=2,
            played=True)
        self.assertEqual(SeasonFixture.objects.all().count(), 1)
