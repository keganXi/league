from django.db import transaction
from django.core.management.base import BaseCommand

# utils.
from utilities.utils import start_season_year, watch_token

# models.
from clubs.models import Club, LeagueChoices, SeasonFixture, WatchToken


class Command(BaseCommand):

    @transaction.atomic
    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS("\nCreate exhibition\n"))
        all = Club.objects.all()
        
        club_dict = {}
        for idx, club in enumerate(all, 1):
            print(f"{idx}) {club.name}")
            club_dict[idx] = club.name

        home_select = int(input("\n(H) Choose Club:\t"))
        away_select = int(input("\n(A) Choose Club:\t"))

        home_value = club_dict.get(home_select)
        away_value = club_dict.get(away_select)

        home_club = Club.objects.get(name=home_value)
        away_club = Club.objects.get(name=away_value)
        wt = WatchToken.objects.create(token=watch_token())

        season_fixture = SeasonFixture.objects.create(
            start=start_season_year()["start_year"],
            end=start_season_year()["end_year"],
            watch_token=wt,
            gw=1,
            league=LeagueChoices.FRIENDLY,
            home=home_club,
            away=away_club)
        self.stdout.write(self.style.SUCCESS(f"\nSuccessfully created exhibition! (WATCH_TOKEN={season_fixture.watch_token})\n"))
        


