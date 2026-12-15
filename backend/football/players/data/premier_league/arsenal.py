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
a star player, that would affect the managers decision to sell or other Clubs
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
Clubs squad depth also for young player's if in development stage there are also loan options,
as for the `Not For Sale` option a club needs to offer an additional 20 mil + player value.
- Transfer Listed
- Loan Listed
- Not For Sale

"""

from pathlib import Path

from clubs.models import PremierLeagueChoices as Clubs
from clubs.models import LaLigaChoices
from players.models import (
    FootChoices,
    MoraleChoices,
    PositionChoices,
    SquadStatusChoices,
    TraitChoices,
    TransferStatusChoices,
)

_path = Path("players/static/players/images/premier_league/arsenal/")


PLAYERS = [
    {
        "full_name": "Aaron Ramsdale",
        "image": _path.joinpath("ramsdale.webp"),
        "age": 1998,
        "height": 190,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ARSENAL,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 8.4,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 4.4,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 5.5,
        # Shooting
        "shooting": 5.0,
        # Finshing.
        "finishing": 5.5,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.9,
        # Sprint Speed
        "speed": 4.4,
        # Crossing
        "crossing": 5.9,
        # Physicality
        "physicality": 8.2,
        # Fitness
        "fitness": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 40000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "David Raya",
        "image": _path.joinpath("raya.webp"),
        "age": 1995,
        "height": 183,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ARSENAL,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 9.0,
        # Passing
        "passing": 8.3,
        # Vision
        "vision": 4.4,
        # Postioning
        "positioning": 8.9,
        # Dribbling
        "dribbling": 5.5,
        # Shooting
        "shooting": 5.0,
        # Finshing.
        "finishing": 5.5,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.9,
        # Sprint Speed
        "speed": 4.4,
        # Crossing
        "crossing": 5.9,
        # Physicality
        "physicality": 8.3,
        # Fitness
        "fitness": 7.7,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 30000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Eddie Nketiah",
        "image": _path.joinpath("eddie_nketiah.webp"),
        "age": 1999,
        "height": 175,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.CRYSTAL_PALACE,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.RW, PositionChoices.LW],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.6,
        # Vision
        "vision": 6.7,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 8.1,
        # Shooting
        "shooting": 7.6,
        # Finshing.
        "finishing": 7.6,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.9,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 6.9,
        # Fitness
        "fitness": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 25000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Gabriel Jesus",
        "image": _path.joinpath("gabriel_jesus.webp"),
        "age": 1997,
        "height": 175,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": LaLigaChoices.BARCA,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.RW, PositionChoices.LW],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.9,
        # Dribbling
        "dribbling": 8.6,
        # Shooting
        "shooting": 8.1,
        # Finshing.
        "finishing": 7.9,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.9,
        # Sprint Speed
        "speed": 8.5,
        # Crossing
        "crossing": 7.4,
        # Physicality
        "physicality": 7.0,
        # Fitness
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 75000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Bukayo Saka",
        "image": _path.joinpath("saka.webp"),
        "age": 2001,
        "height": 178,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ARSENAL,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.RM, PositionChoices.LW],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.3,
        # Passing
        "passing": 8.6,
        # Vision
        "vision": 8.4,
        # Postioning
        "positioning": 8.6,
        # Dribbling
        "dribbling": 8.7,
        # Shooting
        "shooting": 8.5,
        # Finshing.
        "finishing": 8.2,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.9,
        # Sprint Speed
        "speed": 8.5,
        # Crossing
        "crossing": 8.8,
        # Physicality
        "physicality": 6.8,
        # Fitness
        "fitness": 7.8,
        "traits": [TraitChoices.CREATIVE_MACHINE],
        "form": 6.0,
        # Market
        "value": 120000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Martin Ødegaard",
        "image": _path.joinpath("odegaard.webp"),
        "age": 1998,
        "height": 178,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ARSENAL,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.RW, PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 8.4,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 8.3,
        # Shooting
        "shooting": 8.2,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.9,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 8.5,
        # Physicality
        "physicality": 6.8,
        # Fitness
        "fitness": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 90000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Gabriel Martinelli",
        "image": _path.joinpath("martinelli.webp"),
        "age": 2001,
        "height": 178,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.RW, PositionChoices.ST],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.3,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.9,
        # Dribbling
        "dribbling": 8.2,
        # Shooting
        "shooting": 8.2,
        # Finshing.
        "finishing": 7.6,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.9,
        # Sprint Speed
        "speed": 8.5,
        # Crossing
        "crossing": 8.2,
        # Physicality
        "physicality": 6.7,
        # Fitness
        "fitness": 7.6,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 80000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Emile Smith Rowe",
        "image": _path.joinpath("smith_rowe.webp"),
        "age": 2000,
        "height": 182,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.FULHAM,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.CM, PositionChoices.LM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.4,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 7.6,
        # Postioning
        "positioning": 7.6,
        # Dribbling
        "dribbling": 8.1,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 7.3,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.9,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 6.8,
        # Fitness
        "fitness": 6.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 35000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Kai Haverts",
        "image": _path.joinpath("haverts.webp"),
        "age": 1999,
        "height": 193,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ARSENAL,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.CAM, PositionChoices.RW],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.3,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 7.6,
        # Postioning
        "positioning": 7.9,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 8.1,
        # Finshing.
        "finishing": 7.7,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.9,
        # Sprint Speed
        "speed": 7.7,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 7.8,
        # Fitness
        "fitness": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 55000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Declan Rice",
        "image": _path.joinpath("declan_rice.webp"),
        "age": 1999,
        "height": 188,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ARSENAL,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM, PositionChoices.CB],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.3,
        # Passing
        "passing": 8.6,
        # Vision
        "vision": 8.1,
        # Postioning
        "positioning": 8.8,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 8.2,
        # Finshing.
        "finishing": 7.3,
        # Interceptions
        "interceptions": 8.7,
        # Tackling
        "tackling": 8.5,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 8.2,
        # Fitness
        "fitness": 8.6,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 90000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Oleksandr Zinchenko",
        "image": _path.joinpath("zinchenko.webp"),
        "age": 1996,
        "height": 175,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ARSENAL,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.CM, PositionChoices.LM],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.3,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 8.2,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 8.2,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 7.0,
        # Fitness
        "fitness": 7.6,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 42000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jurrien Timber",
        "image": _path.joinpath("jurrien_timber.webp"),
        "age": 2001,
        "height": 182,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ARSENAL,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.CB, PositionChoices.LB],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.3,
        # Passing
        "passing": 8.1,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 8.3,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 6.3,
        # Finshing.
        "finishing": 6.3,
        # Interceptions
        "interceptions": 8.2,
        # Tackling
        "tackling": 8.3,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.3,
        # Fitness
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 42000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "William Saliba",
        "image": _path.joinpath("saliba.webp"),
        "age": 2001,
        "height": 192,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ARSENAL,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.3,
        # Passing
        "passing": 8.3,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 8.5,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 8.5,
        # Tackling
        "tackling": 8.7,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 8.2,
        # Fitness
        "fitness": 8.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 65000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Takehiro Tomiyasu",
        "image": _path.joinpath("tomiyasu.webp"),
        "age": 1998,
        "height": 188,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.ARSENAL,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.CB, PositionChoices.LB],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.3,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 6.9,
        # Finshing.
        "finishing": 6.5,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.5,
        # Fitness
        "fitness": 7.7,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 25000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Gabriel",
        "image": _path.joinpath("gabriel.webp"),
        "age": 1997,
        "height": 190,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ARSENAL,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.3,
        # Passing
        "passing": 7.9,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 8.5,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 6.0,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 8.4,
        # Tackling
        "tackling": 8.7,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 6.3,
        # Physicality
        "physicality": 8.6,
        # Fitness
        "fitness": 8.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 55000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Ben White",
        "image": _path.joinpath("ben_white.webp"),
        "age": 1997,
        "height": 186,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ARSENAL,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.CB, PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.3,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 8.4,
        # Dribbling
        "dribbling": 7.7,
        # Shooting
        "shooting": 7.7,
        # Finshing.
        "finishing": 5.5,
        # Interceptions
        "interceptions": 8.4,
        # Tackling
        "tackling": 8.2,
        # Sprint Speed
        "speed": 7.9,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 7.8,
        # Fitness
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 55000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },

    {
        "full_name": "Christos Tzolis",
        "image": _path.joinpath("tzolis.webp"),
        "age": 2002,
        "height": 179,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ARSENAL,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.RW, PositionChoices.ST],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.3,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 8.1,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 8.3,
        # Shooting
        "shooting": 8.2,
        # Finshing.
        "finishing": 8.0,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.9,
        # Sprint Speed
        "speed": 8.4,
        # Crossing
        "crossing": 8.1,
        # Physicality
        "physicality": 6.8,
        # Fitness
        "fitness": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 35000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Reiss Nelson",
        "image": _path.joinpath("reiss_nelson.webp"),
        "age": 1999,
        "height": 175,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.BRENTFORD,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.LW, PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.3,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.9,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 7.0,
        # Fitness
        "fitness": 6.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 12000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Fabio Viera",
        "image": _path.joinpath("fabio_viera.webp"),
        "age": 2000,
        "height": 170,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.ARSENAL,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.RM, PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.3,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.9,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 7.3,
        # Interceptions
        "interceptions": 6.0,
        # Tackling
        "tackling": 6.5,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 6.9,
        # Fitness
        "fitness": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 25000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jakub Kiwior",
        "image": _path.joinpath("jakub_kiwior.webp"),
        "age": 2000,
        "height": 189,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.ARSENAL,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.LB, PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.3,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 6.5,
        # Finshing.
        "finishing": 6.3,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 25000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Cedric Soares",
        "image": _path.joinpath("cedric.webp"),
        "age": 1991,
        "height": 171,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.EXPLORING_OPTIONS,
        "club": None,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.LB, PositionChoices.RM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.3,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 6.9,
        # Finshing.
        "finishing": 6.3,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 6.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 3000000,
        "transfer_status": TransferStatusChoices.TRANSFER_LISTED,
    },
    {
        "full_name": "Mohamed Elneny",
        "image": _path.joinpath("elneny.webp"),
        "age": 1992,
        "height": 179,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.UNHAPPY,
        "club": None,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.3,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 7.8,
        # Finshing.
        "finishing": 6.5,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 6.3,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 6000000,
        "transfer_status": TransferStatusChoices.TRANSFER_LISTED,
    },
    {
        "full_name": "Riccardo Calafiori",
        "image": _path.joinpath("calafiori.webp"),
        "age": 2002,
        "height": 188,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ARSENAL,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.CB],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.3,
        # Passing
        "passing": 8.1,
        # Vision
        "vision": 6.0,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 7.6,
        # Shooting
        "shooting": 6.6,
        # Finshing.
        "finishing": 6.1,
        # Interceptions
        "interceptions": 8.7,
        # Tackling
        "tackling": 8.3,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 7.8,
        # Fitness
        "fitness": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 45000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Mikel Merino",
        "image": _path.joinpath("merino.webp"),
        "age": 1996,
        "height": 189,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ARSENAL,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.3,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 7.6,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 6.1,
        # Interceptions
        "interceptions": 8.1,
        # Tackling
        "tackling": 8.2,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 8.0,
        # Fitness
        "fitness": 8.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 50000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Max Dowman",
        "image": _path.joinpath("dowman.webp"),
        "age": 2009,
        "height": 183,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ARSENAL,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.CAM, PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.3,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.2,
        # Postioning
        "positioning": 7.0,
        # Dribbling
        "dribbling": 8.4,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 7.2,
        # Interceptions
        "interceptions": 5.1,
        # Tackling
        "tackling": 5.2,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.2,
        # Physicality
        "physicality": 8.0,
        # Fitness
        "fitness": 6.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 50000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Ethan Nwaneri",
        "image": _path.joinpath("nwaneri.webp"),
        "age": 2007,
        "height": 176,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ARSENAL,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.RW, PositionChoices.ST],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.3,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 7.6,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 8.5,
        # Shooting
        "shooting": 7.6,
        # Finshing.
        "finishing": 7.3,
        # Interceptions
        "interceptions": 6.1,
        # Tackling
        "tackling": 6.2,
        # Sprint Speed
        "speed": 7.7,
        # Crossing
        "crossing": 8.1,
        # Physicality
        "physicality": 7.0,
        # Fitness
        "fitness": 6.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 50000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Martin Zubimendi",
        "image": _path.joinpath("zubimendi.webp"),
        "age": 1999,
        "height": 181,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ARSENAL,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.3,
        # Passing
        "passing": 8.3,
        # Vision
        "vision": 8.0,
        # Postioning
        "positioning": 8.3,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.7,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 8.4,
        # Tackling
        "tackling": 8.2,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.9,
        # Physicality
        "physicality": 7.9,
        # Fitness
        "fitness": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 50000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Myles Lewis-Skelly",
        "image": _path.joinpath("miles_skelly.webp"),
        "age": 2006,
        "height": 178,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ARSENAL,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.LB, PositionChoices.LWB],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.3,
        # Passing
        "passing": 7.9,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 7.9,
        # Shooting
        "shooting": 7.2,
        # Finshing.
        "finishing": 6.6,
        # Interceptions
        "interceptions": 8.1,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.1,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 7.5,
        # Fitness
        "fitness": 7.6,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 45000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
]
