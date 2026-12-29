import random

from django.db import transaction

from clubs.models import Club
from managers.models import AcademyProspect
from utilities.utils import season_year

from players.models import (
    AttributeRating, Player, MoraleChoices,
    SquadStatusChoices, TransferStatusChoices,
)


ACADEMY_POSITIONS = (
    "GK", "LB", "CB", "CB", "RB", "CDM", "CM", "CAM", "LW", "ST", "RW",
)
ACADEMY_AGE_GROUPS = (15, 16, 17, 18)
ATTRIBUTE_NAMES = (
    "gk", "passing", "control", "vision", "positioning", "dribbling",
    "shooting", "finishing", "heading", "interceptions", "tackling",
    "speed", "fitness", "stamina", "crossing", "physicality",
)
# Academy names are generated from the club's country so youth intakes feel
# local to the league they belong to. Keep a broad fallback for any future
# countries that do not yet have a dedicated pool.
NAME_POOLS = {
    "England": (
        ("Aiden", "Alfie", "Archie", "Benjamin", "Callum", "Charlie", "Daniel", "Ethan", "Harry", "Jack", "James", "Leo", "Oliver", "Oscar", "Theo"),
        ("Adams", "Bennett", "Clarke", "Davies", "Edwards", "Hughes", "Jackson", "Lewis", "Parker", "Robinson", "Smith", "Taylor", "Walker", "Williams", "Wilson"),
    ),
    "Spain": (
        ("Alejandro", "Alvaro", "Carlos", "Daniel", "Diego", "Hugo", "Iker", "Javier", "Jorge", "Leo", "Lucas", "Mateo", "Pablo", "Sergio", "Thiago"),
        ("Alonso", "Blanco", "Castro", "Diaz", "Fernandez", "Garcia", "Gomez", "Lopez", "Martin", "Moreno", "Navarro", "Perez", "Rodriguez", "Sanchez", "Torres"),
    ),
    "France": (
        ("Adam", "Antoine", "Enzo", "Gabriel", "Hugo", "Jules", "Lucas", "Mathis", "Nathan", "Noah", "Raphael", "Theo", "Tom", "Yanis", "Youssef"),
        ("Bernard", "Bertrand", "Dubois", "Fontaine", "Garcia", "Girard", "Laurent", "Leroy", "Michel", "Moreau", "Petit", "Richard", "Robert", "Roux", "Simon"),
    ),
    "Germany": (
        ("Ben", " Elias", "Felix", "Finn", "Jonas", "Leon", "Lukas", "Luca", "Max", "Moritz", "Noah", "Paul", "Theo", "Tim", "Tom"),
        ("Bauer", "Becker", "Fischer", "Hoffmann", "Koch", "Klein", "Meyer", "Muller", "Richter", "Schmidt", "Schneider", "Schulz", "Schwarz", "Wagner", "Weber"),
    ),
    "Italy": (
        ("Alessandro", "Andrea", "Davide", "Edoardo", "Federico", "Gabriele", "Lorenzo", "Luca", "Marco", "Matteo", "Riccardo", "Samuele", "Tommaso", "Valentino", "Vittorio"),
        ("Bianchi", "Bruno", "Conti", "Costa", "De Luca", "Esposito", "Ferrari", "Gallo", "Giordano", "Greco", "Lombardi", "Marino", "Moretti", "Romano", "Rossi"),
    ),
    "Portugal": (
        ("Afonso", "Andre", "Diogo", "Duarte", "Francisco", "Goncalo", "Joao", "Lucas", "Martim", "Mateus", "Miguel", "Rafael", "Rodrigo", "Tiago", "Tomas"),
        ("Almeida", "Alves", "Costa", "Fernandes", "Ferreira", "Gomes", "Lopes", "Martins", "Mendes", "Monteiro", "Moreira", "Pereira", "Silva", "Sousa", "Santos"),
    ),
    "Netherlands": (
        ("Bram", "Daan", "Finn", "Jesse", "Lars", "Luuk", "Mees", "Milan", "Sem", "Sven", "Thijs", "Timo", "Wout", "Xavi", "Youri"),
        ("Bakker", "Bos", "De Boer", "De Jong", "Dekker", "Jansen", "Meijer", "Mulder", "Peters", "Smit", "Visser", "Vos", "Van Dijk", "Van Leeuwen", "Willems"),
    ),
    "Scotland": (
        ("Aiden", "Callum", "Cameron", "Euan", "Finlay", "Fraser", "Hamish", "Jamie", "Lewis", "Logan", "Rory", "Scott", "Struan", "Angus", "Blair"),
        ("Brown", "Campbell", "Clark", "Davidson", "Fraser", "Graham", "Hamilton", "Mackenzie", "Murray", "Paterson", "Reid", "Robertson", "Stewart", "Thomson", "Wilson"),
    ),
    "Turkey": (
        ("Ahmet", "Arda", "Can", "Deniz", "Efe", "Emir", "Emre", "Kerem", "Mert", "Omer", "Yusuf", "Kaan", "Mehmet", "Tuna", "Eren"),
        ("Aydin", "Celik", "Demir", "Kaya", "Kilic", "Kurt", "Ozdemir", "Sahin", "Tas", "Yildirim", "Yilmaz", "Arslan", "Dogan", "Polat", "Yalcin"),
    ),
    "Russia": (
        ("Alexei", "Andrei", "Artem", "Daniil", "Dmitri", "Ivan", "Kirill", "Maksim", "Nikita", "Pavel", "Roman", "Sergei", "Timur", "Vladislav", "Yuri"),
        ("Alexandrov", "Ivanov", "Kozlov", "Kuznetsov", "Lebedev", "Morozov", "Novikov", "Orlov", "Pavlov", "Petrov", "Popov", "Smirnov", "Sokolov", "Volkov", "Zaitsev"),
    ),
    "Ukraine": (
        ("Andrii", "Artem", "Bohdan", "Danylo", "Denys", "Ivan", "Maksym", "Marko", "Mykhailo", "Nazar", "Oleksandr", "Roman", "Taras", "Yaroslav", "Yurii"),
        ("Bondarenko", "Boyko", "Koval", "Kovalenko", "Melnyk", "Moroz", "Petrenko", "Shevchenko", "Tkachenko", "Tymoshenko", "Vasyliev", "Zhuk", "Kravchenko", "Marchenko", "Polishchuk"),
    ),
    "Belgium": (
        ("Arthur", "Camille", "Clement", "Emile", "Felix", "Gabriel", "Louis", "Lucas", "Mathis", "Milan", "Noah", "Oscar", "Rune", "Victor", "William"),
        ("Bogaerts", "Claes", "De Smet", "Dubois", "Goossens", "Jacobs", "Janssens", "Maes", "Peeters", "Simon", "Willems", "Lambert", "Martens", "Mertens", "Vermeulen"),
    ),
    "Austria": (
        ("Alexander", "Andreas", "David", "Elias", "Felix", "Florian", "Jakob", "Jonas", "Julian", "Lukas", "Matteo", "Maximilian", "Noah", "Paul", "Tobias"),
        ("Bauer", "Berger", "Fischer", "Gruber", "Hofer", "Huber", "Leitner", "Mayer", "Moser", "Muller", "Pichler", "Schmid", "Steiner", "Wagner", "Weber"),
    ),
    "Denmark": (
        ("Albert", "Andreas", "August", "Carl", "Emil", "Frederik", "Lucas", "Magnus", "Mikkel", "Oliver", "Oscar", "Rasmus", "Theodor", "Victor", "William"),
        ("Andersen", "Christensen", "Hansen", "Jensen", "Johansen", "Knudsen", "Larsen", "Madsen", "Nielsen", "Olsen", "Pedersen", "Petersen", "Poulsen", "Sorensen", "Thomsen"),
    ),
    "Czech Republic": (
        ("Adam", "Daniel", "David", "Jakub", "Jan", "Jiri", "Lukas", "Matej", "Matyas", "Michal", "Ondrej", "Pavel", "Tomas", "Vojtech", "Filip"),
        ("Bartos", "Cerny", "Dvorak", "Horak", "Kral", "Krejci", "Marek", "Novak", "Pokorny", "Pospisil", "Prochazka", "Svoboda", "Vesely", "Zeman", "Benda"),
    ),
}
FALLBACK_NAME_POOL = (
    ("Aiden", "Amari", "Benjamin", "Callum", "Daniel", "Ethan", "Gabriel", "Isaac", "Jayden", "Leo", "Luca", "Malik", "Mason", "Noah", "Oliver", "Rafael", "Theo", "Zane"),
    ("Adams", "Bennett", "Clarke", "Dlamini", "Edwards", "Fernandes", "Garcia", "Hughes", "Jackson", "Khumalo", "Lewis", "Mokoena", "Nkosi", "Parker", "Reed", "Silva", "Smith", "Taylor", "Williams", "Young"),
)


def _generated_name(club):
    first_names, last_names = NAME_POOLS.get(club.country, FALLBACK_NAME_POOL)
    return f"{random.choice(first_names).strip()} {random.choice(last_names)}"


def _new_prospect(club, slot, position, age, season_start=None):
    # Most intakes sit between 5.5 and 6.9; 7.0+ prospects have a 1-in-20 chance.
    overall = round(random.uniform(7.0, 7.5), 1) if random.random() < 0.05 else round(random.uniform(5.5, 6.9), 1)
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

    season_start = season_start or season_year()["start"]
    return AcademyProspect.objects.create(
        club=club,
        slot=slot,
        full_name=_generated_name(club),
        # AcademyProspect.age stores the birth year, matching Player.age.
        age=season_start - age,
        position=position,
        overall=overall,
        potential=round(random.uniform(max(overall, 6.5), 9.8), 1),
        attributes=attributes,
        strong_foot=random.choice(("Right", "Left")),
        height=random.randint(165, 198),
    )


@transaction.atomic
def ensure_club_academy(club):
    """
    Keep eleven prospects in each U15–U18 group while allowing their ages
    to advance naturally each season.

    Older rows from the original academy implementation stored an age (15–18)
    in the age column. Convert those values to birth years once, then retain
    birth years permanently, just like the senior Player model.
    """
    season_start = season_year()["start"]
    prospects = list(AcademyProspect.objects.filter(club=club).order_by("slot", "id"))

    # Convert legacy age values to birth years. New rows already contain a
    # four-digit birth year, so this conversion is deliberately one-time.
    for prospect in prospects:
        if int(prospect.age) <= 18:
            prospect.age = season_start - int(prospect.age)

    # Move every existing row out of the numbered slot range before assigning
    # new slots. This prevents collisions even when legacy data has duplicate
    # positions or a row that cannot be retained in its current age group.
    occupied_slots = {prospect.slot for prospect in prospects}
    temporary_slots = (
        slot for slot in range(32767, -1, -1)
        if slot not in occupied_slots
    )
    for prospect in prospects:
        prospect.slot = next(temporary_slots)
    if prospects:
        AcademyProspect.objects.bulk_update(prospects, ("age", "slot"))

    kept = {}
    delete_ids = []
    for prospect in prospects:
        current_age = season_start - int(prospect.age)
        if current_age < 15 or current_age > 18:
            delete_ids.append(prospect.id)
            continue

        position_index = next(
            (index for index, position in enumerate(ACADEMY_POSITIONS)
             if position == prospect.position),
            None,
        )
        if position_index is None:
            delete_ids.append(prospect.id)
            continue

        key = (current_age, position_index)
        if key in kept:
            # Preserve one player for each age/position and replace duplicate
            # legacy rows with a fresh prospect for the vacant slot.
            delete_ids.append(prospect.id)
            continue
        kept[key] = prospect

    if delete_ids:
        AcademyProspect.objects.filter(id__in=delete_ids).delete()

    retained = list(kept.values())
    for prospect in retained:
        current_age = season_start - int(prospect.age)
        position_index = next(
            index for index, position in enumerate(ACADEMY_POSITIONS)
            if position == prospect.position
        )
        age_index = current_age - 15
        prospect.slot = age_index * len(ACADEMY_POSITIONS) + position_index

    if retained:
        AcademyProspect.objects.bulk_update(retained, ("slot",))

    existing_slots = {
        prospect.slot for prospect in retained
    }
    for age_index, age in enumerate(ACADEMY_AGE_GROUPS):
        for position_index, position in enumerate(ACADEMY_POSITIONS):
            slot = age_index * len(ACADEMY_POSITIONS) + position_index
            if slot not in existing_slots:
                _new_prospect(club, slot, position, age, season_start=season_start)

    return sorted(
        AcademyProspect.objects.filter(club=club),
        key=lambda row: (season_start - int(row.age), row.slot),
    )


def ensure_world_academies():
    """Create academy intakes for every club without touching senior squad counts."""
    for club in Club.objects.all().only("id").iterator():
        ensure_club_academy(club)


def promote_academy_prospect(club, prospect_id):
    with transaction.atomic():
        prospect = AcademyProspect.objects.select_for_update().get(pk=prospect_id, club=club)
        current_age = season_year()["start"] - int(prospect.age)
        if current_age < 16:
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
            is_academy_graduate=True,
            squad_status=SquadStatusChoices.SPORADIC,
            value=max(10000, int((prospect.overall ** 3) * 10000)),
            transfer_status=TransferStatusChoices.NOT_FOR_SALE,
            potential=prospect.potential,
            **ratings,
        )
        slot, position = prospect.slot, prospect.position
        prospect.delete()
        # Refill the vacated positional slot with a new U15 prospect.
        _new_prospect(club, slot, position, 15)
        return player
