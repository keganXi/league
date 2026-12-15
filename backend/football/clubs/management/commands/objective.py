from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Avg, F

# models
from clubs.models import Club, LeagueChoices, SeasonExpectancy
from players.models import Player
from utilities.utils import season_year


def rank_clubs(league: str):
    return (
        Player.objects.filter(
            club__isnull=False, club__league=league
        )  # Exclude players without a club
        .overall()  # Use the custom overall() method from PlayerQuerySet
        .values("club__name")  # Group by club name
        .annotate(avg_overall=Avg("overall"))  # Calculate average overall per club
        .order_by("-avg_overall")  # Sort by average overall in descending order
    )


def save_rankings(ranking: list):
    for rank, club_data in enumerate(ranking, start=1):
        club_name = club_data["club__name"]
        avg_overall = club_data["avg_overall"]

        # Find the club instance
        try:
            club = Club.objects.get(name=club_name)
        except Club.DoesNotExist:
            print(f"Club {club_name} not found, skipping.")
            continue

        # Create a new SeasonExpectancy instance
        expectancy = SeasonExpectancy.objects.create(
            start=season_year()["start"],
            end=season_year()["end"],
            expectancy=rank,  # Target position based on ranking
            finished=0,  # Default, as the season hasn't finished
        )

        # Associate the SeasonExpectancy with the club's objective field
        club.objective.add(expectancy)


class Command(BaseCommand):
    help = "Generating test data"

    @transaction.atomic
    def handle(self, *args, **kwargs):
        self.stdout.write("Creating club objectives...")
        prem_rankings = rank_clubs(LeagueChoices.PREMIER_LEAGUE)
        champ_rankings = rank_clubs(LeagueChoices.CHAMPIONSHIP)
        la_liga_rankings = rank_clubs(LeagueChoices.LA_LIGA)

        SeasonExpectancy.objects.all().delete()  # remove all season expectancy data

        # Iterate through rankings and create SeasonExpectancy instances
        save_rankings(prem_rankings)
        save_rankings(champ_rankings)
        save_rankings(la_liga_rankings)

        self.stdout.write(self.style.SUCCESS("Successfully created club objectives :)"))
