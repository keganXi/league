from typing import List
from django.test import TestCase
from clubs.tests.tests_models import ClubTestCase
from django.core.files.images import ImageFile

# utils
from utilities.utils import start_season_year

# models
from players.models import Player, PlayerTrait, PlayerForm, Position
from clubs.models import Club

# data
from players.data.premier_league import manchester_united


# Create your tests here.



# PLAYERS data
from players.data.premier_league import (
    arsenal,
    aston_villa,
    bournemouth,
    brentford,
    chelsea,
    liverpool,
    manchester_united,
    manchester_city,
    tottenham,
    newcastle,
    brighton,
    brentford,
    west_ham,
    wolverhampton,
    everton,
    nottingham_forest,
    crystal_palace,
    fulham,
    luton_town,
    burnley,
    sheffield_united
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
    sheffield_united.PLAYERS
]


class PlayerTestCase(ClubTestCase):
    test_trait_case: int = 0
    test_alt_position_case: int = 0

    def setUp(self, *args, **kwargs):
        super(PlayerTestCase, self).setUp(*args, *kwargs)
        if Club.objects.all().count() > 0:
            for players in ALL_PLAYERS_DATA:
                for item in players:
                    copy_dict = {**item}
                    with copy_dict["image"].open(mode="rb") as file:
                        image = ImageFile(file, name=copy_dict["image"].name)
                        copy_dict["image"] = image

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

    # def test_player_total(self):
    #     """
    #     NOTE:
    #         test to check if all players data has been saved
    #     """
    #     self.assertEqual(Player.objects.all().count(), len(manchester_united.PLAYERS))

    # def test_traits(self):
    #     """
    #     NOTE:
    #         test to check if a PlayerTrait was created.
    #     """
    #     self.assertEqual(PlayerTrait.objects.all().count(), self.test_trait_case)

    # def test_position(self):
    #     """
    #     NOTE:
    #         test to check if a Position was created.
    #     """
    #     self.assertEqual(Position.objects.all().count(), self.test_alt_position_case)
