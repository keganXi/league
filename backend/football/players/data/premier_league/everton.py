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

from clubs.models import PremierLeagueChoices as Clubs
from clubs.models import ChampionshipChoices as C_Clubs

from players.models import (
    FootChoices,
    MoraleChoices,
    PositionChoices,
    SquadStatusChoices,
    TraitChoices,
    TransferStatusChoices,
)

_path = Path("players/static/players/images/premier_league/everton/")


PLAYERS = [
    {
        "full_name": "Jordan Pickford",
        "image": _path.joinpath("pickford.webp"),
        "age": 1994,
        "height": 185,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.EVERTON,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 8.3,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 5.4,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 5.2,
        # Shooting
        "shooting": 5.3,
        # Finshing.
        "finishing": 4.4,
        # Interceptions
        "interceptions": 5.1,
        # Tackling
        "tackling": 5.5,
        # Sprint Speed
        "speed": 4.8,
        # Crossing
        "crossing": 5.6,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 22000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    # {
    #     "full_name": "Joao Virgínia",
    #     "image": _path.joinpath(".webp"),
    #     "age": 1999,
    #     "height": 192,
    #     "strong_foot": FootChoices.RIGHT,
    #     "morale": MoraleChoices.VERY_HAPPY,
    #     "club":  Clubs.EVERTON,
    #
    #     "position": PositionChoices.GK,
    #     "alt_position": [],
    #     "xg": 0,
    #
    #
    #     "squad_status": SquadStatusChoices.SPORADIC,
    #
    #
    #
    #
    #     "traits": [],
    #     "form": 6.0,
    #     # Market
    #     "value": 600000,
    #     "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    # },
    {
        "full_name": "James Tarkowski",
        "image": _path.joinpath("james_tarkowski.webp"),
        "age": 1992,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.EVERTON,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 5.6,
        # Finshing.
        "finishing": 6.4,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 5.6,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 18000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jarrad Branthwaite",
        "image": _path.joinpath("branthwaite.webp"),
        "age": 2002,
        "height": 195,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.EVERTON,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.7,
        # Vision
        "vision": 7.2,
        # Postioning
        "positioning": 8.1,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 5.5,
        # Finshing.
        "finishing": 6.5,
        # Interceptions
        "interceptions": 7.9,
        # Tackling
        "tackling": 8.2,
        # Sprint Speed
        "speed": 7.2,
        # Crossing
        "crossing": 6.0,
        # Physicality
        "physicality": 8.1,
        # fitness
        "fitness": 8.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 55000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Harrison Armstrong",
        "image": _path.joinpath("armstrong.webp"),
        "age": 2007,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.EVERTON,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.6,
        # Vision
        "vision": 6.7,
        # Postioning
        "positioning": 7.6,
        # Dribbling
        "dribbling": 7.4,
        # Shooting
        "shooting": 6.7,
        # Finshing.
        "finishing": 5.5,
        # Interceptions
        "interceptions": 7.7,
        # Tackling
        "tackling": 7.4,
        # Sprint Speed
        "speed": 7.4,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 7.8,
        "fitness": 7.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 13000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Ben Godfrey",
        "image": _path.joinpath("ben_godfrey.webp"),
        "age": 1998,
        "height": 184,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.EVERTON,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM, PositionChoices.RB],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.2,
        # Dribbling
        "dribbling": 6.6,
        # Shooting
        "shooting": 7.2,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 8.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 13000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Michael Keane",
        "image": _path.joinpath("michael_keane.webp"),
        "age": 1993,
        "height": 188,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.EVERTON,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.2,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 6.5,
        # Shooting
        "shooting": 6.0,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 7.6,
        # Tackling
        "tackling": 8.2,
        # Sprint Speed
        "speed": 7.2,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 10000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Vitaliy Mykolenko",
        "image": _path.joinpath("vitaliy_mykolenko.webp"),
        "age": 1999,
        "height": 180,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.EVERTON,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.CB],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 6.9,
        # Finshing.
        "finishing": 6.4,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 7.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 25000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Ashley Young",
        "image": _path.joinpath("ashley_young.webp"),
        "age": 1985,
        "height": 175,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.EVERTON,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.RB, PositionChoices.LM],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.2,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 7.0,
        # Tackling
        "tackling": 7.2,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 7.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 600000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Nathan Patterson",
        "image": _path.joinpath("nathan_patterson.webp"),
        "age": 2001,
        "height": 189,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.EVERTON,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.RM, PositionChoices.LB],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.2,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 7.2,
        # Dribbling
        "dribbling": 7.2,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 7.0,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 7.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 16000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Séamus Coleman",
        "image": _path.joinpath("seamus_coleman.webp"),
        "age": 1988,
        "height": 177,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.EVERTON,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.RM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.2,
        # Vision
        "vision": 6.9,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 7.2,
        # Interceptions
        "interceptions": 7.2,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 1000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Amadou Onana",
        "image": _path.joinpath("amadou_onana.webp"),
        "age": 2001,
        "height": 195,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM, PositionChoices.CB],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.7,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 8.1,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.7,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 7.7,
        # Sprint Speed
        "speed": 8.4,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 7.8,
        # Fitness
        "fitness": 8.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 50000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "James Garner",
        "image": _path.joinpath("james_garner.webp"),
        "age": 2001,
        "height": 182,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.EVERTON,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM, PositionChoices.RB],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 7.4,
        # Shooting
        "shooting": 7.9,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 8.2,
        # Tackling
        "tackling": 8.1,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 7.6,
        "fitness": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 16000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },


    # {
    #     "full_name": "Tim Iroegbunam",
    #     "image": _path.joinpath("tim_ireogbunam.webp"),
    #     "age": 2003,
    #     "height": 183,
    #     "strong_foot": FootChoices.RIGHT,
    #     "morale": MoraleChoices.VERY_HAPPY,
    #     "club":  Clubs.ASTON_VILLA,
    #
    #     "position": PositionChoices.CM,
    #     "alt_position": [
    #         PositionChoices.CDM
    #     ],
    #     "xg": 0,
    #
    #
    #     "squad_status": SquadStatusChoices.SPORADIC,
    #
    #
    #
    #
    #     "traits": [],
    #     "form": 6.0,
    #     # Market
    #     "value": 5000000,
    #     "transfer_status":  TransferStatusChoices.LOAN_LISTED
    # },
    # {
    #     "full_name": "Tyler Onyango",
    #     "image": _path.joinpath(".webp"),
    #     "age": 2003,
    #     "height": 190,
    #     "strong_foot": FootChoices.RIGHT,
    #     "morale": MoraleChoices.VERY_HAPPY,
    #     "club":  Clubs.EVERTON,
    #
    #     "position": PositionChoices.CM,
    #     "alt_position": [
    #         PositionChoices.CAM, PositionChoices.CDM
    #     ],
    #     "xg": 0,
    #
    #
    #     "squad_status": SquadStatusChoices.SPORADIC,
    #
    #
    #
    #
    #     "traits": [],
    #     "form": 6.0,
    #     # Market
    #     "value": 450000,
    #     "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    # },
    {
        "full_name": "Jack Harrison",
        "image": _path.joinpath("jack_harrison.webp"),
        "age": 1996,
        "height": 175,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.EVERTON,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.RW],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.7,
        # Postioning
        "positioning": 7.0,
        # Dribbling
        "dribbling": 8.2,
        # Shooting
        "shooting": 8.0,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 5.1,
        # Tackling
        "tackling": 5.6,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.9,
        # Physicality
        "physicality": 6.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 22000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Dwight McNeil",
        "image": _path.joinpath("dwight_mcneil.webp"),
        "age": 1999,
        "height": 183,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.EVERTON,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.LM, PositionChoices.RW],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.1,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 7.2,
        # Interceptions
        "interceptions": 7.0,
        # Tackling
        "tackling": 7.2,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 20000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Iliman Ndiaye",
        "image": _path.joinpath("ndiaye.webp"),
        "age": 2000,
        "height": 180,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_CITY,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.CAM, PositionChoices.RW],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 8.5,
        # Shooting
        "shooting": 8.0,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 5.6,
        # Tackling
        "tackling": 6.0,
        # Sprint Speed
        "speed": 8.1,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 6.9,
        "fitness": 7.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 20000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Kiernan Dewsbury-Hall",
        "image": _path.joinpath("dewsbury.webp"),
        "age": 1998,
        "height": 178,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.EVERTON,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.CDM, PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.6,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 7.9,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 8.1,
        # Tackling
        "tackling": 7.7,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.9,
        # Physicality
        "physicality": 7.5,
        "fitness": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 20000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Dominic Calvert-Lewin",
        "image": _path.joinpath("calvert_lewin.webp"),
        "age": 1997,
        "height": 189,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": C_Clubs.LEEDS,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.LW],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.7,
        # Finshing.
        "finishing": 8.3,
        # Interceptions
        "interceptions": 5.8,
        # Tackling
        "tackling": 5.5,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 8.2,
        # Fitness
        "fitness": 6.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 28000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Beto",
        "image": _path.joinpath("beto.webp"),
        "age": 1998,
        "height": 194,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.2,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 6.6,
        # Dribbling
        "dribbling": 7.2,
        # Shooting
        "shooting": 7.2,
        # Finshing.
        "finishing": 8.0,
        # Interceptions
        "interceptions": 5.8,
        # Tackling
        "tackling": 5.8,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 6.0,
        # Physicality
        "physicality": 8.2,
        # Fitness
        "fitness": 7.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 25000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Thierno Barry",
        "image": _path.joinpath("thierno.webp"),
        "age": 2002,
        "height": 195,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.EVERTON,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.4,
        # Vision
        "vision": 6.4,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 5.8,
        # Tackling
        "tackling": 5.8,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 6.3,
        # Physicality
        "physicality": 7.9,
        # Fitness
        "fitness": 7.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 25000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    # {
    #     "full_name": "Youssef Chermiti",
    #     "image": _path.joinpath(".webp"),
    #     "age": 2004,
    #     "height": 192,
    #     "strong_foot": FootChoices.RIGHT,
    #     "morale": MoraleChoices.VERY_HAPPY,
    #     "club":  Clubs.EVERTON,
    #
    #     "position": PositionChoices.ST,
    #     "alt_position": [],
    #     "xg": 0,
    #
    #
    #     "squad_status": SquadStatusChoices.SPORADIC,
    #
    #
    #
    #
    #     "traits": [],
    #     "form": 6.0,
    #     # Market
    #     "value": 9000000,
    #     "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    # },
]
