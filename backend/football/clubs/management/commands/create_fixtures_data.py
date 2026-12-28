from django.core.management.base import BaseCommand
from django.db import transaction

# game
from game.fixtures.fixtures import CreateFixtures

# models
from clubs.models import LeagueChoices, WatchToken


class Command(BaseCommand):
    help = "Generate fixtures for leagues with seeded player data."

    @transaction.atomic
    def handle(self, *args, **kwargs):
        self.stdout.write("Deleting fixtures...")
        WatchToken.objects.all().delete()

        CreateFixtures().create()  # Premier League
        CreateFixtures().create(LeagueChoices.CHAMPIONSHIP)
        CreateFixtures().create(LeagueChoices.LA_LIGA)
        CreateFixtures().create(LeagueChoices.BUNDESLIGA)

        self.stdout.write(
            self.style.SUCCESS("Successfully created fixtures for all leagues with seeded player data!")
        )
