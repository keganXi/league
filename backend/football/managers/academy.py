import random

from django.db import transaction

from clubs.models import Club
from managers.models import AcademyProspect
from players.models import (
    AttributeRating, Player, PositionChoices, MoraleChoices,
    SquadStatusChoices, TransferStatusChoices,
)


ACADEMY_POSITIONS = (
    "GK", "LB", "CB", "CB", "RB", "CDM", "CM", "CAM", "LW", "ST", "RW",
)
ATTRIBUTE_NAMES = (
    "gk", "passing", "control", "vision", "positioning", "dribbling",
    "shooting", "finishing", "heading", "interceptions", "tackling",
    "speed", "fitness", "stamina", "crossing", "physicality",
)
FIRST_NAMES = (
    "Aiden", "Amari", "Benjamin", "Callum", "Daniel", "Ethan", "Gabriel",
    "Isaac", "Jayden", "Leo", "Luca", "Malik", "Mason", "Noah", "Oliver",
    "Rafael", "Theo", "Zane", "Alexander", "Kai", "Samuel", "Tariq",
)
LAST_NAMES = (
    "Adams", "Bennett", "Clarke", "Dlamini", "Edwards", "Fernandes",
    "Garcia", "Hughes", "Jackson", "Khumalo", "Lewis", "Mokoena",
    "Nkosi", "Parker", "Reed", "Silva", "Smith", "Taylor", "Williams",
    "Young", "Costa", "Miller",
)


def _new_prospect(club, slot, position):
    # Most intakes sit between 5.5 and 6.9; exceptional intakes are deliberately rare.
    overall = round(random.uniform(7.0, 7.5), 1) if random.random() < 0.08 else round(random.uniform(5.5, 6.9), 1)
    attributes = {
        name: round(max(1.0, min(10.0, overall + random.uniform(-1.1, 1.1))), 1)
        for name in ATTRIBUTE_NAMES
    }
    # Core position attributes are centred on the generated overall, so
    # the game's position-specific calculation never exceeds the 7.5 cap.
    core_attributes = {
        "GK": ("positioning", "gk"),
        "CB": ("positioning", "tackling", "interceptions", "physicality"),
        "LB": ("positioning", "tackling", "interceptions", "crossing", "passing", "speed"),
        "RB": ("positioning", "tackling", "interceptions", "crossing", "passing", "speed"),
        "CDM": ("positioning", "interceptions", "physicality", "passing"),
        "CM": ("positioning", "vision", "passing"),
        "CAM": ("positioning", "vision", "passing"),
        "LW": ("positioning", "shooting", "dribbling", "crossing", "passing", "speed"),
        "RW": ("positioning", "shooting", "dribbling", "crossing", "passing", "speed"),
        "ST": ("positioning", "finishing", "shooting"),
    }.get(position, ())
    for name in core_attributes:
        attributes[name] = overall

    return AcademyProspect.objects.create(
        club=club,
        slot=slot,
        full_name=f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}",
        age=random.randint(15, 18),
        position=position,
        overall=overall,
        potential=round(random.uniform(max(overall, 6.5), 9.8), 1),
        attributes=attributes,
        strong_foot=random.choice(("Right", "Left")),
        height=random.randint(165, 198),
    )


def ensure_club_academy(club):
    """Idempotently fill each club's eleven academy slots."""
    existing = {row.slot: row for row in AcademyProspect.objects.filter(club=club)}
    for slot, position in enumerate(ACADEMY_POSITIONS):
        if slot not in existing:
            _new_prospect(club, slot, position)
    return list(AcademyProspect.objects.filter(club=club).order_by("slot"))


def ensure_world_academies():
    """Create academy intakes for every club without touching senior squad counts."""
    for club in Club.objects.all().only("id").iterator():
        ensure_club_academy(club)


def promote_academy_prospect(club, prospect_id):
    with transaction.atomic():
        prospect = AcademyProspect.objects.select_for_update().get(pk=prospect_id, club=club)
        if prospect.age < 16:
            raise ValueError("Academy players can only be promoted from age 16.")
        if club.player_club.count() >= 40:
            raise ValueError("Your senior squad is already at the 40-player limit.")
        attrs = prospect.attributes or {}
        ratings = {
            name: AttributeRating.objects.create(rating=float(attrs.get(name, prospect.overall)))
            for name in ATTRIBUTE_NAMES
        }
        player = Player.objects.create(
            full_name=prospect.full_name,
            image="",
            age=prospect.age,
            height=prospect.height,
            strong_foot=prospect.strong_foot,
            morale=MoraleChoices.CONTENT,
            club=club,
            position=prospect.position,
            squad_status=SquadStatusChoices.SPORADIC,
            value=max(10000, int((prospect.overall ** 3) * 10000)),
            transfer_status=TransferStatusChoices.NOT_FOR_SALE,
            potential=prospect.potential,
            **ratings,
        )
        slot, position = prospect.slot, prospect.position
        prospect.delete()
        _new_prospect(club, slot, position)
        return player
