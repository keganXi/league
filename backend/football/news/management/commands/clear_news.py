from django.core.files.images import ImageFile
from django.core.management.base import BaseCommand
from django.db import transaction

# models
from news.models import News


class Command(BaseCommand):
    @transaction.atomic
    def handle(self, *args, **kwargs):
        self.stdout.write("Deleting news...")
        News.objects.all().delete()
        self.stdout.write(self.style.SUCCESS("Successfully deleted news!"))
