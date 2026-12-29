from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from clubs.models import Club
from managers.academy import ensure_world_academies
from managers.models import AcademyProspect


class Command(BaseCommand):
    help = (
        "Delete every existing academy prospect and regenerate 44 prospects "
        "for each club (11 each for U15, U16, U17 and U18)."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--yes",
            action="store_true",
            help="Skip the interactive confirmation.",
        )

    def handle(self, *args, **options):
        club_count = Club.objects.count()
        old_count = AcademyProspect.objects.count()

        if not options["yes"]:
            self.stdout.write(
                self.style.WARNING(
                    f"This will permanently replace {old_count} academy "
                    f"prospects across {club_count} clubs."
                )
            )
            confirmation = input('Type "yes" to continue: ').strip().lower()
            if confirmation != "yes":
                self.stdout.write(self.style.WARNING("Academy regeneration cancelled."))
                return

        try:
            with transaction.atomic():
                AcademyProspect.objects.all().delete()
                ensure_world_academies()

                new_count = AcademyProspect.objects.count()
                expected_count = club_count * 44
                if new_count != expected_count:
                    raise CommandError(
                        f"Expected {expected_count} prospects after regeneration, "
                        f"but found {new_count}. The transaction has been rolled back."
                    )
        except Exception as exc:
            if isinstance(exc, CommandError):
                raise
            raise CommandError(
                f"Academy regeneration failed; all deletions were rolled back: {exc}"
            ) from exc

        self.stdout.write(self.style.SUCCESS("Academies regenerated successfully."))
        self.stdout.write(f"Clubs: {club_count}")
        self.stdout.write(f"Deleted: {old_count} prospects")
        self.stdout.write(f"Created: {new_count} prospects")
        self.stdout.write("Each club now has 11 prospects in each age group: U15, U16, U17 and U18.")
