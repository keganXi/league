from django.core.management.base import BaseCommand
from django.db.models import Count, Q

from clubs.models import SeasonFixture
from players.models import ScoutingRun, Shortlist, ShortlistRecommendation
from players.scouting import run_scouting
from utilities.utils import season_year


class Command(BaseCommand):
    help = (
        "Generate shortlist recommendations for completed GW18 (January) and "
        "GW19 (summer) scouting rounds."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--force",
            action="store_true",
            help="Regenerate rounds even when a ScoutingRun record already exists.",
        )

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
        skipped = 0
        if not rounds.exists():
            self.stdout.write(
                self.style.WARNING(
                    "No completed GW18/GW19 scouting rounds found for the current season."
                )
            )
            return

        for item in rounds:
            run_filter = {
                "league": item["league"],
                "season_start": item["start"],
                "gameweek": item["gw"],
            }
            existing_run = ScoutingRun.objects.filter(**run_filter).first()
            if existing_run and not options["force"]:
                skipped += 1
                self.stdout.write(
                    f"Skipped {item['league']} GW{item['gw']}: scouting was already "
                    "recorded. Use --force to regenerate it."
                )
                continue

            if existing_run:
                existing_run.delete()

            window = "JANUARY" if item["gw"] == 18 else "SUMMER"
            run_scouting(
                window=window,
                league=item["league"],
                season_start=item["start"],
                gameweek=item["gw"],
            )

            shortlist_ids = Shortlist.objects.filter(
                club__league=item["league"]
            ).values_list("id", flat=True)
            recommendation_count = ShortlistRecommendation.objects.filter(
                shortlist_id__in=shortlist_ids,
                season_start=item["start"],
                window=window,
            ).count()
            propagated_club_count = Shortlist.objects.filter(
                club__league=item["league"],
                players__isnull=False,
            ).distinct().count()

            generated += 1
            self.stdout.write(
                self.style.SUCCESS(
                    f"Generated {window.lower()} scouting for {item['league']} "
                    f"{item['start']}/{item['start'] + 1}: "
                    f"{recommendation_count} recommendations across "
                    f"{propagated_club_count} populated club shortlists."
                )
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Finished: {generated} generated, {skipped} already-recorded rounds skipped."
            )
        )
