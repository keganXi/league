from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from clubs.models import Club
from players.models import AttributeRating, Player, PlayerForm


class Command(BaseCommand):
    help = (
        "Interactively select a club and permanently delete one player "
        "and that player's dependent records."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "club_name",
            nargs="?",
            help='Club name, e.g. "Manchester United".',
        )
        parser.add_argument(
            "--club-id",
            type=int,
            help="Select a club by its database ID instead of its name.",
        )
        parser.add_argument(
            "--yes",
            action="store_true",
            help="Skip the final confirmation prompt.",
        )

    def handle(self, *args, **options):
        if options["club_name"] and options["club_id"]:
            raise CommandError("Use either a club name or --club-id, not both.")

        if options["club_id"] is not None:
            try:
                club = Club.objects.get(pk=options["club_id"])
            except Club.DoesNotExist as exc:
                raise CommandError(
                    f"No club exists with ID {options['club_id']}."
                ) from exc
        elif options["club_name"]:
            matching_clubs = Club.objects.filter(
                name__iexact=options["club_name"]
            )
            if matching_clubs.count() == 0:
                raise CommandError(
                    f'No club found with the name "{options["club_name"]}".'
                )
            if matching_clubs.count() > 1:
                raise CommandError(
                    f'More than one club matches "{options["club_name"]}". '
                    "Use --club-id to select the correct club."
                )
            club = matching_clubs.first()
        else:
            clubs = list(Club.objects.order_by("name"))
            if not clubs:
                self.stdout.write(self.style.WARNING("No clubs found."))
                return

            self.stdout.write("\nAvailable clubs:")
            for index, listed_club in enumerate(clubs, start=1):
                player_count = Player.objects.filter(club=listed_club).count()
                self.stdout.write(
                    f"  {index}. {listed_club.name} ({player_count} players)"
                )

            club_index = self._read_selection(
                "Select a club number (0 to cancel): ", len(clubs)
            )
            if club_index == 0:
                self.stdout.write(self.style.WARNING("Deletion cancelled."))
                return

            club = clubs[club_index - 1]
        players = list(
            Player.objects.filter(club=club).order_by("position", "full_name", "id")
        )
        if not players:
            self.stdout.write(self.style.WARNING(f"{club.name} has no players."))
            return

        self.stdout.write(f"\nPlayers at {club.name}:")
        for index, player in enumerate(players, start=1):
            self.stdout.write(
                f"  {index}. {player.full_name} | {player.position} | "
                f"Age {player.age} | ID {player.pk}"
            )

        player_index = self._read_selection(
            "Select a player number (0 to cancel): ", len(players)
        )
        if player_index == 0:
            self.stdout.write(self.style.WARNING("Deletion cancelled."))
            return

        player = players[player_index - 1]
        self.stdout.write("")
        self.stdout.write(self.style.WARNING(
            f"You are about to permanently delete {player.full_name} "
            f"({player.position}, age {player.age}) from {club.name}."
        ))
        self.stdout.write(
            "The player's match performances, transfer/loan records, "
            "shortlist links and other cascading player references will be deleted. "
            "The club and its other players will be left untouched."
        )

        if not options["yes"]:
            confirmation = input('Type "DELETE" to confirm: ').strip()
            if confirmation != "DELETE":
                self.stdout.write(self.style.WARNING("Deletion cancelled."))
                return

        image_field = player.image
        image_name = image_field.name if image_field else None

        # Capture player-owned records that are not automatically removed when
        # the Player row is deleted. Only remove them if no other player uses them.
        attribute_ids = {
            getattr(player, field.attname)
            for field in Player._meta.concrete_fields
            if field.is_relation
            and field.many_to_one
            and field.remote_field.model is AttributeRating
            and getattr(player, field.attname) is not None
        }
        attribute_fields = [
            field
            for field in Player._meta.concrete_fields
            if field.is_relation
            and field.many_to_one
            and field.remote_field.model is AttributeRating
        ]
        form_ids = list(player.form.values_list("id", flat=True))

        try:
            with transaction.atomic():
                player.delete()

                for attribute_id in attribute_ids:
                    still_used = any(
                        Player.objects.filter(
                            **{field.name: attribute_id}
                        ).exists()
                        for field in attribute_fields
                    )
                    if not still_used:
                        AttributeRating.objects.filter(pk=attribute_id).delete()

                for form_id in form_ids:
                    form = PlayerForm.objects.filter(pk=form_id).first()
                    if form and not form.player_set.exists():
                        form.delete()
        except Exception as exc:
            raise CommandError(
                f"Could not delete the player; the database transaction was rolled back: {exc}"
            ) from exc

        # File storage is outside the database transaction, so remove the image
        # only after the database deletion has committed.
        if image_name:
            try:
                image_field.storage.delete(image_name)
            except Exception as exc:
                self.stdout.write(self.style.WARNING(
                    f"Player deleted, but the portrait file could not be removed: {exc}"
                ))

        self.stdout.write(self.style.SUCCESS(
            f"Successfully deleted {player.full_name} (ID {player.pk}) from {club.name}."
        ))

    def _read_selection(self, prompt, maximum):
        while True:
            raw_value = input(prompt).strip()
            if raw_value == "0":
                return 0
            try:
                selection = int(raw_value)
            except ValueError:
                self.stdout.write(self.style.ERROR("Enter a valid number."))
                continue
            if 1 <= selection <= maximum:
                return selection
            self.stdout.write(
                self.style.ERROR(f"Choose a number between 1 and {maximum}, or 0 to cancel.")
            )
