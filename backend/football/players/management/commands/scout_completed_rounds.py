from django.core.management.base import BaseCommand, CommandError
from django.db.models import Count, Q

from clubs.models import Club, SeasonFixture
from players.models import ScoutingRun, Shortlist, ShortlistRecommendation
from players.scouting import run_scouting
from utilities.utils import season_year


class Command(BaseCommand):
    help = (
        "Generate manager-led shortlist recommendations automatically for "
        "completed GW18/GW19 rounds, or manually for any gameweek."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--gameweek",
            type=int,
            help="Manually scout a gameweek immediately, without requiring completed fixtures.",
        )
        parser.add_argument(
            "--window",
            choices=("JANUARY", "SUMMER"),
            help="Transfer window to use with --gameweek.",
        )
        parser.add_argument(
            "--league",
            help="Optionally limit a manual scouting run to one league (defaults to all leagues).",
        )
        parser.add_argument(
            "--force",
            action="store_true",
            help="Regenerate rounds even when a ScoutingRun record already exists.",
        )

    def handle(self, *args, **options):
        gameweek = options["gameweek"]
        window = options["window"]
        league = options["league"]
        season_start = season_year()["start"]

        if gameweek is not None and gameweek < 1:
            raise CommandError("--gameweek must be a positive integer.")
        if gameweek is not None and not window:
            raise CommandError(
                "--window is required with --gameweek (JANUARY or SUMMER)."
            )
        if gameweek is None and (window or league):
            raise CommandError("--window and --league can only be used with --gameweek.")

        if gameweek is not None:
            # Explicit/manual requests are not gated by fixture completion or
            # even by the existence of fixtures for that gameweek.
            leagues = (
                [league]
                if league
                else list(
                    Club.objects.order_by()
                    .values_list("league", flat=True)
                    .distinct()
                )
            )
            valid_leagues = set(
                Club.objects.filter(league__in=leagues)
                .values_list("league", flat=True)
                .distinct()
            )
            missing = sorted(set(leagues) - valid_leagues)
            if missing:
                raise CommandError(
                    f"No clubs found for league value(s): {', '.join(missing)}. "
                    "Use the exact league value stored on the clubs."
                )
            rounds = [
                {"league": item, "start": season_start, "gw": gameweek}
                for item in leagues
            ]
        else:
            rounds = list(
                SeasonFixture.objects.filter(
                    start=season_start, gw__in=(18, 19)
                )
                .values("league", "start", "gw")
                .annotate(
                    fixture_count=Count("id"),
                    pending_count=Count("id", filter=Q(played=False)),
                )
                .filter(fixture_count__gt=0, pending_count=0)
                .order_by("start", "league", "gw")
            )

        if not rounds:
            label = f"GW{gameweek}" if gameweek is not None else "GW18/GW19"
            self.stdout.write(
                self.style.WARNING(
                    f"No scouting targets found for {label} in the current season."
                )
            )
            return

        generated = 0
        skipped = 0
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

            round_window = window or (
                "JANUARY" if item["gw"] == 18 else "SUMMER"
            )
            run_scouting(
                window=round_window,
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
                window=round_window,
            ).count()
            propagated_club_count = Shortlist.objects.filter(
                club__league=item["league"],
                players__isnull=False,
            ).distinct().count()

            generated += 1
            self.stdout.write(
                self.style.SUCCESS(
                    f"Generated {round_window.lower()} scouting for {item['league']} "
                    f"{item['start']}/{item['start'] + 1}, GW{item['gw']}: "
                    f"{recommendation_count} recommendations across "
                    f"{propagated_club_count} populated club shortlists."
                )
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"Finished: {generated} generated, {skipped} already-recorded rounds skipped."
            )
        )
