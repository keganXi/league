from django.core.management.base import BaseCommand
from django.db.models import Count, Q

from clubs.models import SeasonFixture
from players.models import ScoutingRun
from players.scouting import run_scouting
from utilities.utils import season_year


class Command(BaseCommand):
    help = "Generate any scouting rounds whose gameweeks were already completed."

    def handle(self, *args, **options):
        rounds = (
            SeasonFixture.objects.filter(start=season_year()["start"], gw__in=(18, 19))
            .values("league", "start", "gw")
            .annotate(
                fixture_count=Count("id"),
                pending_count=Count("id", filter=Q(played=False)),
            )
            .filter(fixture_count__gt=0, pending_count=0)
            .order_by("start", "league", "gw")
        )
        generated = 0
        for item in rounds:
            if ScoutingRun.objects.filter(
                league=item["league"],
                season_start=item["start"],
                gameweek=item["gw"],
            ).exists():
                continue
            window = "JANUARY" if item["gw"] == 18 else "SUMMER"
            run_scouting(
                window=window,
                league=item["league"],
                season_start=item["start"],
                gameweek=item["gw"],
            )
            generated += 1
            self.stdout.write(
                f"Generated {window.lower()} scouting for {item['league']} "
                f"{item['start']}/{item['start'] + 1}."
            )
        self.stdout.write(self.style.SUCCESS(f"Completed {generated} scouting rounds."))
