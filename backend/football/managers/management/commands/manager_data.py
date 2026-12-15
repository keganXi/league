from django.db import transaction
from django.core.management.base import BaseCommand
from django.core.files.images import ImageFile

# models
from clubs.models import Club 
from managers.models import Manager
from players.models import AttributeRating

# manager data
from managers.data.managers import MANAGERS



class Command(BaseCommand):

    @transaction.atomic
    def handle(self, *args, **kwargs):
        self.stdout.write("Deleting managers...")
        Manager.objects.all().delete()

        for item in MANAGERS:
            player_dev = AttributeRating.objects.create(rating=item["player_development"])
            man_management = AttributeRating.objects.create(rating=item["man_management"])
            game_management = AttributeRating.objects.create(rating=item["game_management"])
            influence = AttributeRating.objects.create(rating=item["influence"])
            tactical_awareness = AttributeRating.objects.create(rating=item["tactical_awareness"])
            recruitment = AttributeRating.objects.create(rating=item["recruitment"])
            
            try:
                club = Club.objects.get(name=item["club"])
            except:
                club = None

            with item["image"].open(mode="rb") as file:
                image = ImageFile(file, name=item["image"].name)
                item["image"] = image
                Manager.objects.create(
                    slug=str(item["name"]).lower().replace(" ", "-"),
                    full_name=item["name"], image=image, club=club,
                    man_management=man_management, game_management=game_management,
                    influence=influence, recruitment=recruitment, player_development=player_dev,
                    tactical_awareness=tactical_awareness, formation=item["formation"]
                )

        self.stdout.write(self.style.SUCCESS("Successfully created managers!"))