from django.core.files.images import ImageFile
from django.core.management.base import BaseCommand
from django.db import transaction

from clubs.data.championship import (
    blackburn,
    bristol,
    cardiff,
    coventry,
    derby,
    hull_city,
    ipswich,
    leeds,
    leicester,
    middlesbrough,
    millwall,
    norwich,
    oxford,
    plymouth,
    portsmouth,
    preston,
    qpr,
    sheffield_wed,
    southampton,
    stoke,
    sunderland,
    swansea,
    watford,
    west_brom,
)
from clubs.data.la_liga import (
    ahtletic_club,
    almeria,
    atleti,
    barcelona,
    betis,
    cadiz,
    celta,
    elche,
    espanyol,
    getafe,
    girona,
    mallorca,
    osasuna,
    rayo,
    real_madrid,
    sevilla,
    sociedad,
    valencia,
    valladolid,
    villarreal,
)

from clubs.data.bundesliga import (
    bayern_munich,
    hamburger,
    leipzig,
    mainz,
    stuttgart,
    dortmund,
    paderborn,
    gladbach,
    bremen,
    augsburg,
    schalke,
    leverkusen,
    elversberg,
    hoffenheim,
    frankfurt,
    freiburg,
    koln,
    berlin,
)

# club data
from clubs.data.premier_league import (
    arsenal,
    aston_villa,
    bournemouth,
    brentford,
    brighton,
    burnley,
    chelsea,
    crystal_palace,
    everton,
    fulham,
    liverpool,
    luton_town,
    manchester_city,
    manchester_united,
    newcastle,
    nottingham_forest,
    sheffield_united,
    tottenham,
    west_ham,
    wolverhampton,
)

# models
from clubs.models import ALL_CLUBS, Club

ALL_CLUB_DATA = [
    manchester_united.CLUB,
    manchester_city.CLUB,
    arsenal.CLUB,
    liverpool.CLUB,
    chelsea.CLUB,
    tottenham.CLUB,
    newcastle.CLUB,
    wolverhampton.CLUB,
    nottingham_forest.CLUB,
    luton_town.CLUB,
    sheffield_united.CLUB,
    aston_villa.CLUB,
    west_ham.CLUB,
    fulham.CLUB,
    crystal_palace.CLUB,
    brighton.CLUB,
    brentford.CLUB,
    bournemouth.CLUB,
    everton.CLUB,
    burnley.CLUB,
    girona.CLUB,
    mallorca.CLUB,
]

CHAMPIONSHIP_DATA = [
    sunderland.CLUB,
    southampton.CLUB,
    norwich.CLUB,
    ipswich.CLUB,
    middlesbrough.CLUB,
    leeds.CLUB,
    leicester.CLUB,
    oxford.CLUB,
    derby.CLUB,
    stoke.CLUB,
    portsmouth.CLUB,
    preston.CLUB,
    qpr.CLUB,
    hull_city.CLUB,
    plymouth.CLUB,
    sheffield_wed.CLUB,
    swansea.CLUB,
    west_brom.CLUB,
    watford.CLUB,
    coventry.CLUB,
    blackburn.CLUB,
    bristol.CLUB,
    millwall.CLUB,
    cardiff.CLUB,
]

LA_LIGA_DATA = [
    real_madrid.CLUB,
    barcelona.CLUB,
    atleti.CLUB,
    valencia.CLUB,
    betis.CLUB,
    villarreal.CLUB,
    celta.CLUB,
    getafe.CLUB,
    ahtletic_club.CLUB,
    sociedad.CLUB,
    valladolid.CLUB,
    espanyol.CLUB,
    rayo.CLUB,
    osasuna.CLUB,
    elche.CLUB,
    cadiz.CLUB,
    almeria.CLUB,
    sevilla.CLUB,
]

BUNDESLIGA_DATA = [
    bayern_munich.CLUB,
    berlin.CLUB,
    stuttgart.CLUB,
    dortmund.CLUB,
    schalke.CLUB,
    elversberg.CLUB,
    leverkusen.CLUB,
    bremen.CLUB,
    augsburg.CLUB,
    paderborn.CLUB,
    mainz.CLUB,
    gladbach.CLUB,
    frankfurt.CLUB,
    freiburg.CLUB,
    koln.CLUB,
    hoffenheim.CLUB,
    leipzig.CLUB,
    hamburger.CLUB,
]


class Command(BaseCommand):
    @transaction.atomic
    def handle(self, *args, **kwargs):
        self.stdout.write("Deleting clubs...")
        Club.objects.all().delete()
        clubs = ALL_CLUB_DATA + CHAMPIONSHIP_DATA + LA_LIGA_DATA + BUNDESLIGA_DATA
        for item in clubs:
            # Dataset dictionaries are module-level constants reused by every
            # invocation of this command. Never replace their Path image value
            # with an ImageFile wrapping a temporary, soon-to-be-closed handle.
            image_path = item["image"]
            with image_path.open(mode="rb") as file:
                club_fields = {
                    **item,
                    "image": ImageFile(file, name=image_path.name),
                }
                Club(**club_fields).save()
        self.stdout.write(self.style.SUCCESS("Successfully created clubs!"))
