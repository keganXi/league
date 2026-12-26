import random

from django.db import transaction

from clubs.models import Club
from managers.models import AcademyProspect
from players.models import (
    AttributeRating, Player, MoraleChoices,
    SquadStatusChoices, TransferStatusChoices,
)


ACADEMY_POSITIONS = (
    "GK", "LB", "CB", "CB", "RB", "CDM", "CM", "CAM", "LW", "ST", "RW",
)
ACADEMY_AGE_GROUPS = (15, 16, 17)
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


def _new_prospect(club, slot, position, age):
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

    return AcademyProspect.objects.create(
        club=club,
        slot=slot,
        full_name=_generated_name(club),
        age=age,
        position=position,
        overall=overall,
        potential=round(random.uniform(max(overall, 6.5), 9.8), 1),
        attributes=attributes,
        strong_foot=random.choice(("Right", "Left")),
        height=random.randint(165, 198),
    )


def ensure_club_academy(club):
    """Maintain eleven positional prospects in each of the 15, 16 and 17 age groups."""
    existing = {row.slot: row for row in AcademyProspect.objects.filter(club=club)}
    for age_index, age in enumerate(ACADEMY_AGE_GROUPS):
        for position_index, position in enumerate(ACADEMY_POSITIONS):
            slot = age_index * len(ACADEMY_POSITIONS) + position_index
            prospect = existing.get(slot)
            if prospect is None:
                _new_prospect(club, slot, position, age)
            elif prospect.age != age:
                # Normalize the original eleven mixed-age slots into the U15 group
                # and keep every numbered slot tied to its designated age group.
                prospect.age = age
                prospect.save(update_fields=("age",))
    return list(AcademyProspect.objects.filter(club=club).order_by("age", "slot"))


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
        slot, position, age = prospect.slot, prospect.position, prospect.age
        prospect.delete()
        _new_prospect(club, slot, position, age)
        return player
