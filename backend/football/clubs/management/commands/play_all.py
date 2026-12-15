from django.db import transaction
from django.core.management.base import BaseCommand
from django.core.files.images import ImageFile

# models
from clubs.models import SeasonFixture

# Create all commands below.

class Command(BaseCommand):

    @transaction.atomic
    def handle(self, *args, **kwargs):
        self.stdout.write("Playing all fixtures")
        SeasonFixture.objects.all().update(played=True)
        self.stdout.write(self.style.SUCCESS("Successfully created clubs!"))
