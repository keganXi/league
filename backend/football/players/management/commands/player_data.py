from django.core.files.images import ImageFile
from django.core.management.base import BaseCommand
from django.db import transaction

# models
from clubs.models import Club
from players.data.championship import (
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
from players.data.bundesliga import (
    bayern,
    leipzig,
    leverkusen,
    dortmund,
    freiburg,
    hoffenheim,
    koln,
    hamburger,
    schalke,
    stuttgart,
    augsburg,
    frankfurt,
    berlin,
    elversberg,
    gladbach,
    bremen,
    paderborn,
    mainz
)
from players.data.free_agents import players
from players.data.la_liga import (
    almeria,
    athletic_club,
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

# PLAYERS data
from players.data.premier_league import (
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
from players.models import (
    AttributeRating,
    Player,
    PlayerSeasonStats,
    PlayerTrait,
    Position,
    Shortlist,
    PlayerForm,
    PlayerAwards,
    ShortlistRecommendation
)

ALL_PLAYERS_DATA = [
    manchester_city.PLAYERS,
    manchester_united.PLAYERS,
    liverpool.PLAYERS,
    arsenal.PLAYERS,
    chelsea.PLAYERS,
    tottenham.PLAYERS,
    newcastle.PLAYERS,
    aston_villa.PLAYERS,
    brighton.PLAYERS,
    brentford.PLAYERS,
    west_ham.PLAYERS,
    bournemouth.PLAYERS,
    wolverhampton.PLAYERS,
    everton.PLAYERS,
    nottingham_forest.PLAYERS,
    crystal_palace.PLAYERS,
    fulham.PLAYERS,
    luton_town.PLAYERS,
    burnley.PLAYERS,
    sheffield_united.PLAYERS,
    players.PLAYERS,
    gladbach.PLAYERS,
    bremen.PLAYERS
]

CHAMPIONSHIP_PLAYERS_DATA = [
    sunderland.PLAYERS,
    southampton.PLAYERS,
    norwich.PLAYERS,
    ipswich.PLAYERS,
    middlesbrough.PLAYERS,
    leeds.PLAYERS,
    leicester.PLAYERS,
    oxford.PLAYERS,
    derby.PLAYERS,
    stoke.PLAYERS,
    portsmouth.PLAYERS,
    preston.PLAYERS,
    qpr.PLAYERS,
    hull_city.PLAYERS,
    plymouth.PLAYERS,
    sheffield_wed.PLAYERS,
    swansea.PLAYERS,
    west_brom.PLAYERS,
    watford.PLAYERS,
    coventry.PLAYERS,
    blackburn.PLAYERS,
    bristol.PLAYERS,
    millwall.PLAYERS,
    cardiff.PLAYERS,
]

LA_LIGA_PLAYERS_DATA = [
    real_madrid.PLAYERS,
    barcelona.PLAYERS,
    atleti.PLAYERS,
    valencia.PLAYERS,
    betis.PLAYERS,
    villarreal.PLAYERS,
    celta.PLAYERS,
    getafe.PLAYERS,
    athletic_club.PLAYERS,
    sociedad.PLAYERS,
    girona.PLAYERS,
    mallorca.PLAYERS,
    espanyol.PLAYERS,
    osasuna.PLAYERS,
    almeria.PLAYERS,
    elche.PLAYERS,
    cadiz.PLAYERS,
    valladolid.PLAYERS,
    rayo.PLAYERS,
    sevilla.PLAYERS,
]

BUNDESLIGA_PLAYERS_DATA = [
    bayern.PLAYERS,
    leipzig.PLAYERS,
    leverkusen.PLAYERS,
    dortmund.PLAYERS,
    freiburg.PLAYERS,
    hoffenheim.PLAYERS,
    koln.PLAYERS,
    hamburger.PLAYERS,
    schalke.PLAYERS,
    stuttgart.PLAYERS,
    augsburg.PLAYERS,
    frankfurt.PLAYERS,
    berlin.PLAYERS,
    elversberg.PLAYERS,
    paderborn.PLAYERS,
    mainz.PLAYERS
]

class Command(BaseCommand):
    @transaction.atomic
    def handle(self, *args, **kwargs):
        all_players = (
            CHAMPIONSHIP_PLAYERS_DATA + ALL_PLAYERS_DATA + LA_LIGA_PLAYERS_DATA + BUNDESLIGA_PLAYERS_DATA
        )
        self.stdout.write("Deleting Players...")
        Shortlist.objects.all().delete()
        Player.objects.all().delete()
        PlayerTrait.objects.all().delete()
        AttributeRating.objects.all().delete()
        Position.objects.all().delete()
        PlayerSeasonStats.objects.all().delete()
        PlayerForm.objects.all().delete()
        PlayerAwards.objects.all().delete()
        ShortlistRecommendation.objects.all().delete()

        if Club.objects.all().count() > 0:
            for players in all_players:
                for item in players:
                    copy_dict = {**item}
                    copy_dict.setdefault("suspended_matches", 0)

                    fitness = AttributeRating.objects.create(
                        rating=item["fitness"] if "fitness" in item else 6.5
                    )
                    heading = AttributeRating.objects.create(
                        rating=item["heading"] if "heading" in item else 6.5
                    )
                    control = AttributeRating.objects.create(
                        rating=item["control"] if "control" in item else 6.5
                    )
                    copy_dict["gk"] = AttributeRating.objects.create(rating=item["gk"])
                    copy_dict["passing"] = AttributeRating.objects.create(
                        rating=item["passing"]
                    )
                    copy_dict["vision"] = AttributeRating.objects.create(
                        rating=item["vision"]
                    )
                    copy_dict["positioning"] = AttributeRating.objects.create(
                        rating=item["positioning"]
                    )
                    copy_dict["dribbling"] = AttributeRating.objects.create(
                        rating=item["dribbling"]
                    )
                    copy_dict["shooting"] = AttributeRating.objects.create(
                        rating=item["shooting"]
                    )
                    copy_dict["finishing"] = AttributeRating.objects.create(
                        rating=item["finishing"]
                    )
                    copy_dict["interceptions"] = AttributeRating.objects.create(
                        rating=item["interceptions"]
                    )
                    copy_dict["tackling"] = AttributeRating.objects.create(
                        rating=item["tackling"]
                    )
                    copy_dict["speed"] = AttributeRating.objects.create(
                        rating=item["speed"]
                    )
                    copy_dict["fitness"] = fitness
                    copy_dict["heading"] = heading
                    copy_dict["control"] = control
                    copy_dict["stamina"] = AttributeRating.objects.create(rating=10.0)
                    copy_dict["crossing"] = AttributeRating.objects.create(
                        rating=item["crossing"]
                    )
                    copy_dict["physicality"] = AttributeRating.objects.create(
                        rating=item["physicality"]
                    )

                    with copy_dict["image"].open(mode="rb") as file:
                        image = ImageFile(file, name=copy_dict["image"].name)
                        copy_dict["image"] = image

                        if copy_dict["club"]:
                            copy_dict["club"] = Club.objects.get(
                                name=copy_dict["club"]
                            )  # get club instance and assign to ['club'] key.

                        del copy_dict[
                            "traits"
                        ]  # remove traits attribute from player data.
                        del copy_dict["form"]  # remove form attribute from player data.
                        del copy_dict[
                            "alt_position"
                        ]  # remove alt_position attribute from player data.

                        player = Player.objects.create(**copy_dict)

                        # added many2many records.
                        if len(item["traits"]) > 0:
                            for trait in item["traits"]:
                                player.traits.add(
                                    PlayerTrait.objects.trait_get_or_create(trait)
                                )
                                player.save()

                        if len(item["alt_position"]) > 0:
                            for alt_position in item["alt_position"]:
                                player.alt_position.add(
                                    Position.objects.position_get_or_create(
                                        alt_position
                                    )
                                )
                                player.save()

            self.stdout.write(self.style.SUCCESS("Successfully created Players!"))

        else:
            self.stdout.write(self.style.ERROR("No Club Data!"))
