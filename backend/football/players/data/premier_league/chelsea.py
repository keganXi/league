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

_path = Path("players/static/players/images/premier_league/chelsea/")


PLAYERS = [
    {
        "full_name": "Robert Sanchez",
        "image": _path.joinpath("robert_sanchez.webp"),
        "age": 1997,
        "height": 197,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 8.2,
        # Passing
        "passing": 8.1,
        # Vision
        "vision": 4.4,
        # Postioning
        "positioning": 8.3,
        # Dribbling
        "dribbling": 5.5,
        # Shooting
        "shooting": 5.0,
        # Finshing.
        "finishing": 5.0,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.9,
        # Sprint Speed
        "speed": 4.4,
        # Crossing
        "crossing": 5.9,
        # Physicality
        "physicality": 8.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 22000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Djordje Petrovic",
        "image": _path.joinpath("petrovic.webp"),
        "age": 1999,
        "height": 194,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 7.7,
        # Passing
        "passing": 6.8,
        # Vision
        "vision": 4.4,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 5.5,
        # Shooting
        "shooting": 5.0,
        # Finshing.
        "finishing": 5.0,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.9,
        # Sprint Speed
        "speed": 4.4,
        # Crossing
        "crossing": 5.9,
        # Physicality
        "physicality": 7.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 6000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Maxence Lacroix",
        "image": _path.joinpath("lacroix.webp"),
        "age": 2000,
        "height": 190,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.7,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 6.4,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 6.5,
        # Shooting
        "shooting": 5.8,
        # Finshing.
        "finishing": 5.0,
        # Interceptions
        "interceptions": 8.3,
        # Tackling
        "tackling": 8.2,
        # Sprint Speed
        "speed": 8.3,
        # Crossing
        "crossing": 5.9,
        # Physicality
        "physicality": 8.1,
        "fitness": 7.7,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 6000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Wesley Fofana",
        "image": _path.joinpath("wesley_fofana.webp"),
        "age": 2000,
        "height": 186,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 5.5,
        # Finshing.
        "finishing": 6.3,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 6.0,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 55000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Axel Disasi",
        "image": _path.joinpath("axel_disasi.webp"),
        "age": 1998,
        "height": 190,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.RB],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 6.5,
        # Shooting
        "shooting": 6.5,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 7.7,
        # Tackling
        "tackling": 7.6,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 6.0,
        # Physicality
        "physicality": 8.6,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 30000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jorrel Hato",
        "image": _path.joinpath("hato.webp"),
        "age": 2006,
        "height": 182,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.CB],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 6.6,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 7.6,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 8.1,
        # Crossing
        "crossing": 6.8,
        # Physicality
        "physicality": 7.8,
        "fitness": 7.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 30000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Levi Colwill",
        "image": _path.joinpath("levi_colwill.webp"),
        "age": 2003,
        "height": 187,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.LB],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.9,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.9,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 2.0,
        # Finshing.
        "finishing": 5.5,
        # Interceptions
        "interceptions": 8.2,
        # Tackling
        "tackling": 8.1,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 6.3,
        # Physicality
        "physicality": 7.9,
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 35000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Thiago Silva",
        "image": _path.joinpath("thiago_silva.webp"),
        "age": 1984,
        "height": 181,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 6.3,
        # Postioning
        "positioning": 9.0,
        # Dribbling
        "dribbling": 5.8,
        # Shooting
        "shooting": 5.7,
        # Finshing.
        "finishing": 5.5,
        # Interceptions
        "interceptions": 8.5,
        # Tackling
        "tackling": 8.7,
        # Sprint Speed
        "speed": 6.6,
        # Crossing
        "crossing": 6.0,
        # Physicality
        "physicality": 8.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 2000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Reece James",
        "image": _path.joinpath("reece_james.webp"),
        "age": 1999,
        "height": 180,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.RM, PositionChoices.CB],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 8.6,
        # Vision
        "vision": 7.7,
        # Postioning
        "positioning": 8.5,
        # Dribbling
        "dribbling": 8.2,
        # Shooting
        "shooting": 8.1,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 8.5,
        # Tackling
        "tackling": 8.4,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 8.5,
        # Physicality
        "physicality": 8.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 65000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Ben Chilwell",
        "image": _path.joinpath("ben_chilwell.webp"),
        "age": 1996,
        "height": 180,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.FULHAM,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.LM],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 7.4,
        # Postioning
        "positioning": 8.6,
        # Dribbling
        "dribbling": 8.3,
        # Shooting
        "shooting": 7.8,
        # Finshing.
        "finishing": 7.2,
        # Interceptions
        "interceptions": 8.4,
        # Tackling
        "tackling": 8.3,
        # Sprint Speed
        "speed": 8.3,
        # Crossing
        "crossing": 8.5,
        # Physicality
        "physicality": 8.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 35000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Malang Sarr",
        "image": _path.joinpath("malang_sarr.webp"),
        "age": 1999,
        "height": 183,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.LB],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 7.3,
        # Finshing.
        "finishing": 6.3,
        # Shooting
        "shooting": 6.3,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 6000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Marc Cucurella",
        "image": _path.joinpath("cucurella.webp"),
        "age": 1998,
        "height": 173,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.GOOD,
        "club": LL_Clubs.REAL_MADRID,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.LM, PositionChoices.CB],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 8.1,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 6.7,
        # Interceptions
        "interceptions": 8.2,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.9,
        # Crossing
        "crossing": 8.3,
        # Physicality
        "physicality": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 35000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Geovany Quenda",
        "image": _path.joinpath("quenda.webp"),
        "age": 2007,
        "height": 172,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.RWB, PositionChoices.RB, PositionChoices.RM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 7.2,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 8.1,
        # Shooting
        "shooting": 7.4,
        # Finshing.
        "finishing": 6.4,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 6.7,
        # Sprint Speed
        "speed": 8.5,
        # Crossing
        "crossing": 7.7,
        # Physicality
        "physicality": 7.0,
        "fitness": 7.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 35000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Malo Gusto",
        "image": _path.joinpath("malo_gusto.webp"),
        "age": 2003,
        "height": 178,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.RM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.9,
        # Shooting
        "shooting": 7.2,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 7.7,
        # Tackling
        "tackling": 7.6,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 25000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Moises Caicedo",
        "image": _path.joinpath("caicedo.webp"),
        "age": 2001,
        "height": 178,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 8.4,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 8.4,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.6,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 8.4,
        # Tackling
        "tackling": 8.3,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 8.0,
        # Fitness
        "fitness": 8.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 75000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Mahdi Nicoll-Jazuli",
        "image": _path.joinpath("jazuli.webp"),
        "age": 2010,
        "height": 187,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM, PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.4,
        # Vision
        "vision": 6.9,
        # Postioning
        "positioning": 6.3,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 6.1,
        # Finshing.
        "finishing": 5.6,
        # Interceptions
        "interceptions": 7.0,
        # Tackling
        "tackling": 6.4,
        # Sprint Speed
        "speed": 7.6,
        # Crossing
        "crossing": 6.1,
        # Physicality
        "physicality": 7.3,
        # Fitness
        "fitness": 7.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 12000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Enzo Fernandez",
        "image": _path.joinpath("enzo_fernandez.webp"),
        "age": 2001,
        "height": 178,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_CITY,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 8.4,
        # Vision
        "vision": 8.3,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.9,
        # Finshing.
        "finishing": 6.6,
        # Interceptions
        "interceptions": 6.3,
        # Tackling
        "tackling": 6.0,
        # Sprint Speed
        "speed": 7.4,
        # Crossing
        "crossing": 8.3,
        # Physicality
        "physicality": 6.9,
        # Fitness
        "fitness": 8.1,
        "traits": [TraitChoices.CREATIVE_MACHINE],
        "form": 6.0,
        # Market
        "value": 80000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Romeo Lavia",
        "image": _path.joinpath("romeo_lavia.webp"),
        "age": 2004,
        "height": 181,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 6.5,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 6.3,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 32000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Conor Gallagher",
        "image": _path.joinpath("conor_gallagher.webp"),
        "age": 2000,
        "height": 182,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.TOTTS,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM, PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 8.1,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.9,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.7,
        # Finshing.
        "finishing": 7.2,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.7,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 7.5,
        # Fitness
        "fitness": 8.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 32000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Cole Palmer",
        "image": _path.joinpath("cole_palmer.webp"),
        "age": 2002,
        "height": 189,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.RW, PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 8.6,
        # Vision
        "vision": 8.4,
        # Postioning
        "positioning": 8.4,
        # Dribbling
        "dribbling": 8.5,
        # Shooting
        "shooting": 8.6,
        # Finshing.
        "finishing": 8.2,
        # Interceptions
        "interceptions": 5.6,
        # Tackling
        "tackling": 4.3,
        # Sprint Speed
        "speed": 7.6,
        # Crossing
        "crossing": 8.3,
        # Physicality
        "physicality": 6.7,
        # Fitness
        "fitness": 7.5,
        "traits": [TraitChoices.CREATIVE_MACHINE],
        "form": 6.0,
        # Market
        "value": 50000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Marco Palestra",
        "image": _path.joinpath("marco_palestra.webp"),
        "age": 2005,
        "height": 186,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.RWB, PositionChoices.RW, PositionChoices.LW],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 8.0,
        # Postioning
        "positioning": 7.6,
        # Dribbling
        "dribbling": 8.1,
        # Shooting
        "shooting": 7.4,
        # Finshing.
        "finishing": 6.6,
        # Interceptions
        "interceptions": 7.6,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 7.7,
        # Physicality
        "physicality": 6.9,
        # Fitness
        "fitness": 7.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 50000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Raheem Sterling",
        "image": _path.joinpath("sterling.webp"),
        "age": 1994,
        "height": 170,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.RW, PositionChoices.ST],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 8.5,
        # Dribbling
        "dribbling": 9.0,
        # Shooting
        "shooting": 8.1,
        # Finshing.
        "finishing": 7.6,
        # Interceptions
        "interceptions": 4.5,
        # Tackling
        "tackling": 4.0,
        # Sprint Speed
        "speed": 9.0,
        # Crossing
        "crossing": 8.2,
        # Physicality
        "physicality": 6.8,
        # Fitness
        "fitness": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 55000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Harrison Bettoni",
        "image": _path.joinpath("bettoni.webp"),
        "age": 2007,
        "height": 191,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.RW, PositionChoices.ST],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 6.2,
        # Vision
        "vision": 5.9,
        # Postioning
        "positioning": 6.3,
        # Dribbling
        "dribbling": 7.7,
        # Shooting
        "shooting": 6.4,
        # Finshing.
        "finishing": 5.9,
        # Interceptions
        "interceptions": 5.9,
        # Tackling
        "tackling": 5.5,
        # Sprint Speed
        "speed": 7.2,
        # Crossing
        "crossing": 6.6,
        # Physicality
        "physicality": 6.5,
        # Fitness
        "fitness": 6.6,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 50000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Mykhaylo Mudryk",
        "image": _path.joinpath("mudryk.webp"),
        "age": 2001,
        "height": 175,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.TOTTS,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.RW],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 8.3,
        # Shooting
        "shooting": 7.7,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 4.9,
        # Tackling
        "tackling": 4.5,
        # Sprint Speed
        "speed": 9.4,
        # Crossing
        "crossing": 7.6,
        # Physicality
        "physicality": 7.5,
        # Fitness
        "fitness": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 50000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Noni Madueke",
        "image": _path.joinpath("madueke.webp"),
        "age": 2002,
        "height": 182,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ARSENAL,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.ST],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 6.5,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 8.4,
        # Shooting
        "shooting": 7.7,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 5.2,
        # Tackling
        "tackling": 4.9,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 7.8,
        # Fitness
        "fitness": 7.6,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 30000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Christopher Nkunku",
        "image": _path.joinpath("nkunku.webp"),
        "age": 1997,
        "height": 178,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.CAM, PositionChoices.LW],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 6.9,
        # Postioning
        "positioning": 7.6,
        # Dribbling
        "dribbling": 8.4,
        # Shooting
        "shooting": 8.2,
        # Finshing.
        "finishing": 8.1,
        # Interceptions
        "interceptions": 5.0,
        # Tackling
        "tackling": 4.9,
        # Sprint Speed
        "speed": 8.9,
        # Crossing
        "crossing": 7.7,
        # Physicality
        "physicality": 6.9,
        # Fitness
        "fitness": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 80000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Nicolas Jackson",
        "image": _path.joinpath("nicolas_jackson.webp"),
        "age": 2001,
        "height": 188,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.RW, PositionChoices.LW],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 8.3,
        # Dribbling
        "dribbling": 8.2,
        # Shooting
        "shooting": 7.7,
        # Finshing.
        "finishing": 8.0,
        # Interceptions
        "interceptions": 5.7,
        # Tackling
        "tackling": 5.4,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 6.3,
        # Physicality
        "physicality": 7.5,
        # Fitness
        "fitness": 7.7,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 30000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Armando Broja",
        "image": _path.joinpath("armando_broja.webp"),
        "age": 2001,
        "height": 191,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": None,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 6.3,
        # Vision
        "vision": 6.9,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 6.5,
        # Finshing.
        "finishing": 7.8,
        # Interceptions
        "interceptions": 5.7,
        # Tackling
        "tackling": 5.4,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 28000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Deivid Washington",
        "image": _path.joinpath("deivid_washington.webp"),
        "age": 2005,
        "height": 187,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.LW, PositionChoices.RW],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 6.9,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.2,
        # Dribbling
        "dribbling": 6.9,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 7.2,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.4,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 4000000,
        "transfer_status": TransferStatusChoices.LOAN_LISTED,
    },
    {
        "full_name": "Carney Chukwuemeka",
        "image": _path.joinpath("chukweumeka.webp"),
        "age": 2003,
        "height": 187,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 6.9,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 7.0,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 6.0,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 15000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Lesley Ugochukwu",
        "image": _path.joinpath("ugochukwu.webp"),
        "age": 2004,
        "height": 191,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 7.3,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 9000000,
        "transfer_status": TransferStatusChoices.LOAN_LISTED,
    },
    {
        "full_name": "Valentín Barco",
        "image": _path.joinpath("barco.webp"),
        "age": 2004,
        "height": 170,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.LB, PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 8.1,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 6.8,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.7,
        # Sprint Speed
        "speed": 7.6,
        # Crossing
        "crossing": 7.7,
        # Physicality
        "physicality": 7.3,
        "fitness": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 9000000,
        "transfer_status": TransferStatusChoices.LOAN_LISTED,
    },
    {
        "full_name": "Trevoh Chalobah",
        "image": _path.joinpath("trevor_chalobah.webp"),
        "age": 1999,
        "height": 192,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.CDM, PositionChoices.RB],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 6.9,
        # Finshing.
        "finishing": 6.5,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 18000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Benoit Badiashile",
        "image": _path.joinpath("badiashile.webp"),
        "age": 2001,
        "height": 194,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.6,
        # Dribbling
        "dribbling": 6.9,
        # Shooting
        "shooting": 6.3,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.9,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 5.5,
        # Physicality
        "physicality": 8.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 40000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Willian Estêvão",
        "image": _path.joinpath("estevao.webp"),
        "age": 2007,
        "height": 176,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 6.7,
        # Postioning
        "positioning": 8.1,
        # Dribbling
        "dribbling": 8.5,
        # Shooting
        "shooting": 7.7,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 5.0,
        # Tackling
        "tackling": 5.7,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 8.0,
        # Physicality
        "physicality": 6.6,
        # Fitness
        "fitness": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 30000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Tosin Adarabioyo",
        "image": _path.joinpath("tosin_adarabioyo.webp"),
        "age": 1997,
        "height": 196,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.9,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 6.9,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 8.1,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 12000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Marc Guiu",
        "image": _path.joinpath("guiu.webp"),
        "age": 2006,
        "height": 187,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 6.7,
        # Vision
        "vision": 5.8,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 7.4,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.9,
        # Sprint Speed
        "speed": 7.9,
        # Crossing
        "crossing": 6.1,
        # Physicality
        "physicality": 7.5,
        # Fitness
        "fitness": 7.6,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 7500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jesse Derry",
        "image": _path.joinpath("derry.webp"),
        "age": 2007,
        "height": 183,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.CAM, PositionChoices.RW],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 6.7,
        # Vision
        "vision": 6.2,
        # Postioning
        "positioning": 6.9,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 6.6,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.9,
        # Sprint Speed
        "speed": 7.7,
        # Crossing
        "crossing": 7.2,
        # Physicality
        "physicality": 6.8,
        # Fitness
        "fitness": 6.7,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 7500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
]
