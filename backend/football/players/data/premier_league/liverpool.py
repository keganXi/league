"""
PLAYER STATS
--------------

min_rating and rating
-------------------------
min_rating and rating is the range of what to expect to be
a players overall.

season xg
---------
A player's xg is the goals expected in a gw, if a player's scores a
goals every 2nd gw then his xg would be 2 (draft)

season objective
----------------
A player's objective is determined by his position and past performances
if the position is a striker his objective will be goal oriented, if the
position is a midfielder his objective might be goal envolvments, if the
position is defensive or gk the objectives might be cleansheets.

morale
------
A player's morale does'nt have an affect in a match but does have an affect
on his transfer status but it would have to be couples with other things.
- Very Happy
- Good
- Content
- Unhappy
- Exploring Options

squad_status
------------
squad_status is a way to determine where the player ranks in the squad if his
a star player, that would affect the managers decision to sell or other clubs
that would want to bring him in and would also affect whether he plays or not.
- Star
- Important
- Squad
- Rotational
- Sporadic

traits
------
traits is what's earned e.g. by scoring high number of goals he would receive the
goal machine stat but it can also go the other the other way if a player is inconsistant they
could receive that trait, traits affect's the player's overall indirectly and other stats as well
e.g. if a player would receive the goal machine trait the probability of that player scoring goals
would increase and therefore increasing overall.
- Goal Machine
- Creative Machine
- Shot Stopper

potential
---------
A player's potential can increase by exceeding expectations, potential can also have an impact on
a player's market value.

transfer_status
---------------
A player's transfer_status is dependent on morale specifically `Exploring Options` as well as
clubs squad depth also for young player's if in development stage there are also loan options,
as for the `Not For Sale` option a club needs to offer an additional 20 mil + player value.
- Transfer Listed
- Loan Listed
- Not For Sale

"""

from pathlib import Path
from typing import List

from clubs.models import LaLigaChoices as LL_Clubs
from clubs.models import PremierLeagueChoices as Clubs

from players.models import (
    FootChoices,
    MoraleChoices,
    PositionChoices,
    SquadStatusChoices,
    TraitChoices,
    TransferStatusChoices,
)

_path = Path("players/static/players/images/premier_league/liverpool/")


PLAYERS = [
    {
        "full_name": "Mohamed Salah",
        "image": _path.joinpath("salah.webp"),
        "age": 1992,
        "height": 175,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.RW,
        "alt_position": [
            PositionChoices.ST,
        ],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 9.0,
        # Vision
        "vision": 8.9,
        # Postioning
        "positioning": 9.2,
        # Dribbling
        "dribbling": 9.2,
        # Shooting
        "shooting": 9.0,
        # Finshing.
        "finishing": 9.0,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.4,
        # Sprint Speed
        "speed": 8.9,
        # Crossing
        "crossing": 9.0,
        # Physicality
        "physicality": 7.0,
        # Fitness
        "fitness": 8.9,
        "traits": [TraitChoices.GOAL_MACHINE, TraitChoices.CREATIVE_MACHINE],
        "form": 6.0,
        # Market
        "value": 15000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Yan Diomande",
        "image": _path.joinpath("diomande.webp"),
        "age": 2006,
        "height": 182,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": LL_Clubs.REAL_MADRID,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.RW],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.9,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 8.4,
        # Dribbling
        "dribbling": 8.8,
        # Shooting
        "shooting": 8.3,
        # Finshing.
        "finishing": 7.8,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.4,
        # Sprint Speed
        "speed": 8.8,
        # Crossing
        "crossing": 7.9,
        # Physicality
        "physicality": 7.3,
        # Fitness
        "fitness": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 65000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },

    {
        "full_name": "Cody Gakpo",
        "image": _path.joinpath("cody_gakpo.webp"),
        "age": 1999,
        "height": 193,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LIVERPOOL,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.ST, PositionChoices.CAM],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.3,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 8.2,
        # Shooting
        "shooting": 8.2,
        # Finshing.
        "finishing": 8.0,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.4,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 8.2,
        # Physicality
        "physicality": 7.3,
        # Fitness
        "fitness": 7.6,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 55000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Bradley Barcola",
        "image": _path.joinpath("barcola.webp"),
        "age": 1999,
        "height": 193,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LIVERPOOL,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.ST, PositionChoices.RW],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.3,
        # Vision
        "vision": 7.9,
        # Postioning
        "positioning": 8.5,
        # Dribbling
        "dribbling": 9.0,
        # Shooting
        "shooting": 8.5,
        # Finshing.
        "finishing": 7.7,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.4,
        # Sprint Speed
        "speed": 8.7,
        # Crossing
        "crossing": 8.4,
        # Physicality
        "physicality": 7.3,
        # Fitness
        "fitness": 7.7,
        "traits": [TraitChoices.CREATIVE_MACHINE],
        "form": 6.0,
        # Market
        "value": 55000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Trent Alexander-Arnold",
        "image": _path.joinpath("alexander_arnold.webp"),
        "age": 1998,
        "height": 180,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.CDM, PositionChoices.CM],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 9.0,
        # Vision
        "vision": 9.0,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 8.4,
        # Finshing.
        "finishing": 6.7,
        # Interceptions
        "interceptions": 7.7,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 9.2,
        # Physicality
        "physicality": 7.1,
        # Fitness
        "fitness": 7.4,
        "traits": [TraitChoices.CREATIVE_MACHINE],
        "form": 6.0,
        # Market
        "value": 65000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Harvey Elliot",
        "image": _path.joinpath("harvey_elliot.webp"),
        "age": 2003,
        "height": 170,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LIVERPOOL,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.RW, PositionChoices.LW],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.9,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 8.1,
        # Shooting
        "shooting": 7.7,
        # Finshing.
        "finishing": 7.2,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.4,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 6.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 35000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Luis Diaz",
        "image": _path.joinpath("luis_diaz.webp"),
        "age": 1996,
        "height": 180,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.LM],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 7.7,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 8.7,
        # Shooting
        "shooting": 8.2,
        # Finshing.
        "finishing": 7.7,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.4,
        # Sprint Speed
        "speed": 8.7,
        # Crossing
        "crossing": 8.2,
        # Physicality
        "physicality": 6.8,
        # Fitness
        "fitness": 7.6,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 75000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Diogo Jota",
        "image": _path.joinpath("diogo_jota.webp"),
        "age": 1996,
        "height": 178,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": None,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.LW],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.4,
        # Vision
        "vision": 8.1,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 8.5,
        # Shooting
        "shooting": 8.2,
        # Finshing.
        "finishing": 8.2,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.4,
        # Sprint Speed
        "speed": 8.4,
        # Crossing
        "crossing": 8.1,
        # Physicality
        "physicality": 6.7,
        # Fitness
        "fitness": 6.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 50000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Rio Ngumoha",
        "image": _path.joinpath("ngumoha.webp"),
        "age": 2008,
        "height": 170,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.LIVERPOOL,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.RW],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.7,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.6,
        # Dribbling
        "dribbling": 8.5,
        # Shooting
        "shooting": 7.7,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.4,
        # Sprint Speed
        "speed": 8.3,
        # Crossing
        "crossing": 7.6,
        # Physicality
        "physicality": 6.7,
        # Fitness
        "fitness": 6.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 50000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Dominik Szoboszlai",
        "image": _path.joinpath("szoboszlai.webp"),
        "age": 2000,
        "height": 187,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LIVERPOOL,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CAM, PositionChoices.RW],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.4,
        # Vision
        "vision": 8.6,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 8.4,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 6.9,
        # Sprint Speed
        "speed": 7.7,
        # Crossing
        "crossing": 8.3,
        # Physicality
        "physicality": 7.8,
        # Fitness
        "fitness": 8.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 50000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Alexis Mac Allister",
        "image": _path.joinpath("mac_allister.webp"),
        "age": 1998,
        "height": 176,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LIVERPOOL,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CAM, PositionChoices.CM],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.5,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 8.6,
        # Dribbling
        "dribbling": 7.6,
        # Shooting
        "shooting": 8.1,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 8.4,
        # Tackling
        "tackling": 8.1,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 8.2,
        # Physicality
        "physicality": 8.0,
        # Fitness
        "fitness": 8.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 65000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Trey Nyoni",
        "image": _path.joinpath("nyoni.webp"),
        "age": 2007,
        "height": 180,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LIVERPOOL,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CAM, PositionChoices.CDM],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.9,
        # Vision
        "vision": 7.6,
        # Postioning
        "positioning": 7.6,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 7.7,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.2,
        # Physicality
        "physicality": 7.1,
        # Fitness
        "fitness": 7.7,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 65000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Ryan Gravenberch",
        "image": _path.joinpath("gravenberch.webp"),
        "age": 2002,
        "height": 190,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LIVERPOOL,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 8.1,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 7.8,
        # Finshing.
        "finishing": 6.8,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 5.4,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.7,
        # Physicality
        "physicality": 7.5,
        # Fitness
        "fitness": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 35000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },

    {
        "full_name": "Florian Wirtz",
        "image": _path.joinpath("wirtz.webp"),
        "age": 2003,
        "height": 177,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LIVERPOOL,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.RW, PositionChoices.ST],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.6,
        # Vision
        "vision": 8.4,
        # Postioning
        "positioning": 8.4,
        # Dribbling
        "dribbling": 8.5,
        # Shooting
        "shooting": 8.3,
        # Finshing.
        "finishing": 7.9,
        # Interceptions
        "interceptions": 5.9,
        # Tackling
        "tackling": 5.4,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 8.2,
        # Physicality
        "physicality": 6.8,
        "fitness": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 25000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Hugo Ekitike",
        "image": _path.joinpath("ekitike.webp"),
        "age": 2002,
        "height": 190,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LIVERPOOL,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.6,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 8.3,
        # Shooting
        "shooting": 8.3,
        # Finshing.
        "finishing": 8.4,
        # Interceptions
        "interceptions": 5.9,
        # Tackling
        "tackling": 5.4,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 7.8,
        "fitness": 7.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 25000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Stefan Bajcetic",
        "image": _path.joinpath("bajcetic.webp"),
        "age": 2004,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LIVERPOOL,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CB, PositionChoices.CM],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.6,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 6.8,
        # Shooting
        "shooting": 6.9,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 6.6,
        # Sprint Speed
        "speed": 6.9,
        # Crossing
        "crossing": 6.6,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 13000000,
        "transfer_status": TransferStatusChoices.LOAN_LISTED,
    },
    {
        "full_name": "Alisson",
        "image": _path.joinpath("alisson.webp"),
        "age": 1992,
        "height": 193,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LIVERPOOL,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 8.9,
        # Passing
        "passing": 8.6,
        # Vision
        "vision": 4.4,
        # Postioning
        "positioning": 8.7,
        # Dribbling
        "dribbling": 5.2,
        # Shooting
        "shooting": 4.4,
        "finishing": 4.0,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.4,
        # Sprint Speed
        "speed": 4.3,
        # Crossing
        "crossing": 6.2,
        # Physicality
        "physicality": 8.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 35000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Virgil Van Dijk",
        "image": _path.joinpath("van_dijk.webp"),
        "age": 1991,
        "height": 195,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LIVERPOOL,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 5.5,
        # Postioning
        "positioning": 9.1,
        # Dribbling
        "dribbling": 6.3,
        # Shooting
        "shooting": 6.5,
        "finishing": 6.0,
        # Interceptions
        "interceptions": 9.0,
        # Tackling
        "tackling": 9.0,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 6.4,
        # Physicality
        "physicality": 8.8,
        # Fitness
        "fitness": 8.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 35000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Andrew Robertson",
        "image": _path.joinpath("andrew_robertson.webp"),
        "age": 1994,
        "height": 178,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.TOTTS,
        "position": PositionChoices.LB,
        "alt_position": [
            PositionChoices.LM,
        ],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.5,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 8.1,
        # Dribbling
        "dribbling": 7.9,
        # Shooting
        "shooting": 6.9,
        "finishing": 6.4,
        # Interceptions
        "interceptions": 8.1,
        # Tackling
        "tackling": 8.1,
        # Sprint Speed
        "speed": 7.9,
        # Crossing
        "crossing": 8.3,
        # Physicality
        "physicality": 7.7,
        "fitness": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 40000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Ibrahima Konate",
        "image": _path.joinpath("konate.webp"),
        "age": 1999,
        "height": 194,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": LL_Clubs.REAL_MADRID,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 5.2,
        # Postioning
        "positioning": 7.9,
        # Dribbling
        "dribbling": 7.6,
        # Shooting
        "shooting": 5.8,
        "finishing": 5.5,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 8.2,
        # Sprint Speed
        "speed": 7.6,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 8.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 38000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jérémy Jacquet",
        "image": _path.joinpath("jacquet.webp"),
        "age": 2005,
        "height": 190,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LIVERPOOL,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 5.2,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 6.6,
        # Shooting
        "shooting": 5.8,
        "finishing": 5.5,
        # Interceptions
        "interceptions": 7.9,
        # Tackling
        "tackling": 8.2,
        # Sprint Speed
        "speed": 8.3,
        # Crossing
        "crossing": 6.2,
        # Physicality
        "physicality": 7.9,
        "fitness": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 38000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Joel Matip",
        "image": _path.joinpath("joel_matip.webp"),
        "age": 1991,
        "height": 195,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LIVERPOOL,
        "position": PositionChoices.CB,
        "alt_position": [
            PositionChoices.CDM,
        ],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.4,
        # Vision
        "vision": 5.0,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 5.9,
        # Shooting
        "shooting": 5.3,
        "finishing": 5.0,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.7,
        # Sprint Speed
        "speed": 6.7,
        # Crossing
        "crossing": 6.2,
        # Physicality
        "physicality": 8.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 12000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Joe Gomez",
        "image": _path.joinpath("joe_gomez.webp"),
        "age": 1997,
        "height": 188,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.LIVERPOOL,
        "position": PositionChoices.CB,
        "alt_position": [
            PositionChoices.RB,
            PositionChoices.LB,
        ],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 5.3,
        "finishing": 5.0,
        # Interceptions
        "interceptions": 8.1,
        # Tackling
        "tackling": 8.2,
        # Sprint Speed
        "speed": 7.6,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 8.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 22000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jeremie Frimpong",
        "image": _path.joinpath("frimpong.webp"),
        "age": 2000,
        "height": 172,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.LIVERPOOL,
        "position": PositionChoices.RB,
        "alt_position": [
            PositionChoices.RW,
        ],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.9,
        # Vision
        "vision": 7.2,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.9,
        # Shooting
        "shooting": 6.9,
        "finishing": 6.5,
        # Interceptions
        "interceptions": 8.2,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 8.5,
        # Crossing
        "crossing": 7.7,
        # Physicality
        "physicality": 7.5,
        "fitness": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 22000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Konstantinos Tsimikas",
        "image": _path.joinpath("tsimikas.webp"),
        "age": 1996,
        "height": 179,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.LIVERPOOL,
        "position": PositionChoices.LB,
        "alt_position": [],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.1,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 6.2,
        "finishing": 6.0,
        # Interceptions
        "interceptions": 8.1,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 8.0,
        # Physicality
        "physicality": 6.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 18000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Wataru Endo",
        "image": _path.joinpath("wataru_endo.webp"),
        "age": 1993,
        "height": 178,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LIVERPOOL,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CB, PositionChoices.CM],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 7.4,
        # Shooting
        "shooting": 7.6,
        "finishing": 6.6,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 7.9,
        # Sprint Speed
        "speed": 7.2,
        # Crossing
        "crossing": 7.6,
        # Physicality
        "physicality": 6.9,
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 6500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },

    {
        "full_name": "Adrian",
        "image": _path.joinpath("adrian.webp"),
        "age": 1987,
        "height": 190,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.LIVERPOOL,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 7.8,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 4.4,
        # Postioning
        "positioning": 8.4,
        # Dribbling
        "dribbling": 4.5,
        # Shooting
        "shooting": 4.7,
        "finishing": 4.0,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.4,
        # Sprint Speed
        "speed": 5.6,
        # Crossing
        "crossing": 5.2,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 800000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jarell Quansah",
        "image": _path.joinpath("quansah.webp"),
        "age": 2003,
        "height": 190,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.RB],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 6.3,
        # Postioning
        "positioning": 8.1,
        # Dribbling
        "dribbling": 7.6,
        # Shooting
        "shooting": 6.3,
        "finishing": 5.9,
        # Interceptions
        "interceptions": 7.9,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 22000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Conor Bradley",
        "image": _path.joinpath("connor_bradley.webp"),
        "age": 2003,
        "height": 181,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LIVERPOOL,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.RM],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 7.6,
        # Postioning
        "positioning": 7.9,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.5,
        "finishing": 6.5,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 8.1,
        # Sprint Speed
        "speed": 7.7,
        # Crossing
        "crossing": 7.6,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 15000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Fábio Carvalho",
        "image": _path.joinpath("carvalho.webp"),
        "age": 2002,
        "height": 170,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BRENTFORD,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.LW, PositionChoices.RW],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.7,
        # Vision
        "vision": 8.3,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.9,
        # Shooting
        "shooting": 7.6,
        "finishing": 8.0,
        # Interceptions
        "interceptions": 7.0,
        # Tackling
        "tackling": 6.6,
        # Sprint Speed
        "speed": 7.7,
        # Crossing
        "crossing": 6.8,
        # Physicality
        "physicality": 6.9,
        # Fitness
        "fitness": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 14000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Federico Chiesa",
        "image": _path.joinpath("chiesa.webp"),
        "age": 1997,
        "height": 175,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LIVERPOOL,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.RW, PositionChoices.ST],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 7.7,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 8.1,
        # Shooting
        "shooting": 7.6,
        "finishing": 7.5,
        # Interceptions
        "interceptions": 6.0,
        # Tackling
        "tackling": 6.3,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 8.1,
        # Physicality
        "physicality": 6.9,
        # Fitness
        "fitness": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 35000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },

    {
        "full_name": "Will Wright",
        "image": _path.joinpath("will_wright.webp"),
        "age": 2008,
        "height": 193,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LIVERPOOL,  # Assign as needed (currently Liverpool academy / prospect)
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0.18,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        "gk": 1.5,
        "passing": 6.6,
        "vision": 6.4,
        "positioning": 7.1,
        "dribbling": 6.4,
        "shooting": 7.2,
        "finishing": 7.3,
        "interceptions": 3.6,
        "tackling": 3.3,
        "speed": 7.2,
        "crossing": 5.3,
        "physicality": 7.6,
        "fitness": 7.3,
        "traits": [],
        "form": 7.2,
        "value": 2500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    },
    {
        "full_name": "Lewis Koumas",
        "image": _path.joinpath("lewis_koumas.webp"),
        "age": 2005,
        "height": 182,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.LIVERPOOL,  # Assign as needed (currently Liverpool)
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.LW, PositionChoices.RW, PositionChoices.CAM],
        "xg": 0.12,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        "gk": 1.5,
        "passing": 7.0,
        "vision": 6.8,
        "positioning": 6.9,
        "dribbling": 7.2,
        "shooting": 6.8,
        "finishing": 6.6,
        "interceptions": 4.2,
        "tackling": 3.8,
        "speed": 7.4,
        "crossing": 6.7,
        "physicality": 6.7,
        "fitness": 7.3,
        "traits": [],
        "form": 6.8,
        "value": 8000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    }
]
