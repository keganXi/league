from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Avg

# models
from clubs.models import Club, LeagueChoices, SeasonExpectancy
from players.models import Player
from utilities.utils import season_year


def rank_clubs(league: str):
    return (
        Player.objects.filter(club__isnull=False, club__league=league)
        .overall()
        .values("club__name")
        .annotate(avg_overall=Avg("overall"))
        .order_by("-avg_overall")
    )


def save_rankings(ranking: list):
    for rank, club_data in enumerate(ranking, start=1):
        club_name = club_data["club__name"]
        try:
            club = Club.objects.get(name=club_name)
        except Club.DoesNotExist:
            continue

        expectancy = SeasonExpectancy.objects.create(
            start=season_year()["start"],
            end=season_year()["end"],
            expectancy=rank,
            finished=0,
        )
        club.objective.add(expectancy)


class Command(BaseCommand):
    help = "Generate initial league objectives from seeded squad strength."

    @transaction.atomic
    def handle(self, *args, **kwargs):
        self.stdout.write("Creating club objectives...")
        rankings = [
            rank_clubs(LeagueChoices.PREMIER_LEAGUE),
            rank_clubs(LeagueChoices.CHAMPIONSHIP),
            rank_clubs(LeagueChoices.LA_LIGA),
            rank_clubs(LeagueChoices.BUNDESLIGA),
        ]

        SeasonExpectancy.objects.all().delete()
        for ranking in rankings:
            save_rankings(ranking)

        self.stdout.write(
            self.style.SUCCESS("Successfully created club objectives!")
        )
