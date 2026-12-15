from django.core.management.base import BaseCommand
from django.db import transaction

# game
from game.fixtures.fixtures import CreateFixtures

# models
from clubs.models import LeagueChoices, SeasonFixture, WatchToken


class Command(BaseCommand):
    help = "Generating test data"

    @transaction.atomic
    def handle(self, *args, **kwargs):
        self.stdout.write("Deleting fixtures...")
        WatchToken.objects.all().delete()  # delete all fixtures
        CreateFixtures().create()  # create fixtures premier league
        CreateFixtures().create(
            LeagueChoices.CHAMPIONSHIP
        )  # create fixtures championship
        CreateFixtures().create(LeagueChoices.LA_LIGA)  # create fixtures championship
        # UEFA Champions League
        # CreateFixtures().create(
        #     LeagueChoices.UCL
        # )  # create fixtures uefa champions league
        self.stdout.write(self.style.SUCCESS("Successfully created fixtures :)"))
