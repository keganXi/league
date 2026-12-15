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

from clubs.models import LaLigaChoices
from clubs.models import PremierLeagueChoices as Clubs

from players.models import (
    FootChoices,
    MoraleChoices,
    PositionChoices,
    SquadStatusChoices,
    TraitChoices,
    TransferStatusChoices,
)

_path = Path("players/static/players/images/premier_league/newcastle/")


PLAYERS = [
    {
        "full_name": "Alexander Isak",
        "image": _path.joinpath("isak.webp"),
        "age": 1999,
        "height": 192,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LIVERPOOL,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.LW],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 8.0,
        # Postioning
        "positioning": 8.7,
        # Dribbling
        "dribbling": 8.9,
        # Shooting
        "shooting": 8.5,
        # Finshing.
        "finishing": 8.7,
        # Interceptions
        "interceptions": 6.1,
        # Tackling
        "tackling": 5.5,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 7.3,
        # Fitness
        "fitness": 7.6,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 70000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Callum Wilson",
        "image": _path.joinpath("callum_wilson.webp"),
        "age": 1992,
        "height": 180,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 8.1,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 8.2,
        # Interceptions
        "interceptions": 6.2,
        # Tackling
        "tackling": 5.6,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 8.2,
        # Fitness
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 16000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Bazoumana Touré",
        "image": _path.joinpath("bazoumana.webp"),
        "age": 2006,
        "height": 178,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.RW],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 7.6,
        # Vision
        "vision": 6.8,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 8.2,
        # Shooting
        "shooting": 7.4,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 6.6,
        # Tackling
        "tackling": 6.5,
        # Sprint Speed
        "speed": 8.6,
        # Crossing
        "crossing": 8.2,
        # Physicality
        "physicality": 7.3,
        # Fitness
        "fitness": 7.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 35000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Harvey Barnes",
        "image": _path.joinpath("harvey_barnes.webp"),
        "age": 1997,
        "height": 182,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.LM, PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 8.1,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 8.1,
        # Shooting
        "shooting": 7.8,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 6.0,
        # Tackling
        "tackling": 6.3,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 7.9,
        # Physicality
        "physicality": 7.3,
        # Fitness
        "fitness": 7.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 35000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },

    {
        "full_name": "Jacob Murphy",
        "image": _path.joinpath("jacob_murphy.webp"),
        "age": 1995,
        "height": 173,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.LW, PositionChoices.RM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 5.6,
        # Tackling
        "tackling": 5.6,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 7.0,
        # Fitness
        "fitness": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 15000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Anthony Gordon",
        "image": _path.joinpath("anthony_gordon.webp"),
        "age": 2001,
        "height": 182,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": LaLigaChoices.BARCA,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.RW, PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 7.9,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 8.2,
        # Shooting
        "shooting": 7.9,
        # Finshing.
        "finishing": 7.7,
        # Interceptions
        "interceptions": 6.5,
        # Tackling
        "tackling": 7.1,
        # Sprint Speed
        "speed": 9.0,
        # Crossing
        "crossing": 8.2,
        # Physicality
        "physicality": 6.9,
        # Fitness
        "fitness": 7.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 38000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Nick Woltemade",
        "image": _path.joinpath("woltemade.webp"),
        "age": 2001,
        "height": 198,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 6.4,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 7.9,
        # Shooting
        "shooting": 7.7,
        # Finshing.
        "finishing": 8.1,
        # Interceptions
        "interceptions": 6.1,
        # Tackling
        "tackling": 5.1,
        # Sprint Speed
        "speed": 7.6,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 8.2,
        # Fitness
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 38000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Sandro Tonali",
        "image": _path.joinpath("sandro_tonali.webp"),
        "age": 2000,
        "height": 181,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.TOTTS,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 8.3,
        # Vision
        "vision": 7.9,
        # Postioning
        "positioning": 8.3,
        # Dribbling
        "dribbling": 7.7,
        # Shooting
        "shooting": 8.2,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 8.4,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 7.8,
        # Fitness
        "fitness": 7.6,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 50000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Bruno Guimaraes",
        "image": _path.joinpath("guimaraes.webp"),
        "age": 1997,
        "height": 182,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ARSENAL,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 8.5,
        # Vision
        "vision": 8.3,
        # Postioning
        "positioning": 8.5,
        # Dribbling
        "dribbling": 7.7,
        # Shooting
        "shooting": 7.8,
        # Finshing.
        "finishing": 6.8,
        # Interceptions
        "interceptions": 8.5,
        # Tackling
        "tackling": 7.9,
        # Sprint Speed
        "speed": 7.6,
        # Crossing
        "crossing": 8.1,
        # Physicality
        "physicality": 8.2,
        # Fitness
        "fitness": 8.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 70000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Nico González",
        "image": _path.joinpath("nico_gonzalez.webp"),
        "age": 2002,
        "height": 188,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM, PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.2,
        # Finshing.
        "finishing": 6.6,
        # Interceptions
        "interceptions": 8.2,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.9,
        # Fitness
        "fitness": 7.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 70000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Sean Steur",
        "image": _path.joinpath("sean_steur.webp"),
        "age": 2008,
        "height": 183,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM, PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 8.1,
        # Vision
        "vision": 7.2,
        # Postioning
        "positioning": 6.7,
        # Dribbling
        "dribbling": 7.2,
        # Shooting
        "shooting": 7.2,
        # Finshing.
        "finishing": 6.6,
        # Interceptions
        "interceptions": 6.8,
        # Tackling
        "tackling": 6.4,
        # Sprint Speed
        "speed": 7.1,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 6.7,
        # Fitness
        "fitness": 6.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 70000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Lewis Miley",
        "image": _path.joinpath("lewis_miley.webp"),
        "age": 2006,
        "height": 189,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CAM, PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.4,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.2,
        # Finshing.
        "finishing": 6.7,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.4,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 6.4,
        # Physicality
        "physicality": 7.6,
        # Fitness
        "fitness": 7.6,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 70000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Matias Fernandez-Pardo",
        "image": _path.joinpath("pardo.webp"),
        "age": 2005,
        "height": 188,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.LW, PositionChoices.RW],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.4,
        # Postioning
        "positioning": 7.9,
        # Dribbling
        "dribbling": 8.3,
        # Shooting
        "shooting": 7.9,
        # Finshing.
        "finishing": 8.2,
        # Interceptions
        "interceptions": 5.8,
        # Tackling
        "tackling": 5.4,
        # Sprint Speed
        "speed": 8.4,
        # Crossing
        "crossing": 7.4,
        # Physicality
        "physicality": 7.5,
        # Fitness
        "fitness": 7.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 70000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Johan Manzambi",
        "image": _path.joinpath("manzambi.webp"),
        "age": 2005,
        "height": 182,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 7.6,
        # Postioning
        "positioning": 8.1,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 7.6,
        # Finshing.
        "finishing": 6.7,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.2,
        # Sprint Speed
        "speed": 8.1,
        # Crossing
        "crossing": 7.2,
        # Physicality
        "physicality": 7.6,
        # Fitness
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 70000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Elliot Anderson",
        "image": _path.joinpath("elliot_anderson.webp"),
        "age": 2002,
        "height": 179,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_CITY,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM, PositionChoices.LM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 5.1,
        # Control
        "control": 8.2,
        # Passing
        "passing": 8.6,
        # Vision
        "vision": 8.4,
        # Postioning
        "positioning": 8.5,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 8.0,
        # Finshing.
        "finishing": 7.3,
        # Heading
        "heading": 7.3,
        # Interceptions
        "interceptions": 8.3,
        # Tackling
        "tackling": 8.2,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 7.8,
        "fitness": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 8000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Sean Longstaff",
        "image": _path.joinpath("longstaff.webp"),
        "age": 1997,
        "height": 187,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CAM, PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 7.3,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 25000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Joe Willock",
        "image": _path.joinpath("willock.webp"),
        "age": 1999,
        "height": 192,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CAM, PositionChoices.RM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 7.6,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 7.6,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 7.3,
        # Interceptions
        "interceptions": 6.5,
        # Tackling
        "tackling": 7.0,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 38000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Joelinton",
        "image": _path.joinpath("joelinton.webp"),
        "age": 1996,
        "height": 186,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CAM, PositionChoices.LW],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 8.2,
        # Shooting
        "shooting": 7.8,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 6.3,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 8.6,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 42000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Aladji Bamba",
        "image": _path.joinpath("aladji_bamba.webp"),
        "age": 2006,
        "height": 181,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 7.4,
        # Postioning
        "positioning": 7.6,
        # Dribbling
        "dribbling": 8.1,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 6.1,
        # Interceptions
        "interceptions": 7.4,
        # Tackling
        "tackling": 7.7,
        # Sprint Speed
        "speed": 8.3,
        # Crossing
        "crossing": 7.2,
        # Physicality
        "physicality": 7.7,
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 42000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Lewis Hall",
        "image": _path.joinpath("lewis_hall.webp"),
        "age": 2004,
        "height": 179,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.LM, PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 8.3,
        # Vision
        "vision": 7.7,
        # Postioning
        "positioning": 8.3,
        # Dribbling
        "dribbling": 8.4,
        # Shooting
        "shooting": 7.8,
        # Finshing.
        "finishing": 7.3,
        # Interceptions
        "interceptions": 8.4,
        # Tackling
        "tackling": 8.4,
        # Sprint Speed
        "speed": 8.3,
        # Crossing
        "crossing": 8.3,
        # Physicality
        "physicality": 7.6,
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 10000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Tino Livramento",
        "image": _path.joinpath("livrmento.webp"),
        "age": 2002,
        "height": 182,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.RM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 7.7,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 7.6,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 5.5,
        # Finshing.
        "finishing": 6.3,
        # Interceptions
        "interceptions": 7.6,
        # Tackling
        "tackling": 7.7,
        # Sprint Speed
        "speed": 8.0,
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
        "full_name": "Sven Botman",
        "image": _path.joinpath("sven_botman.webp"),
        "age": 2000,
        "height": 195,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 8.1,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 6.0,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 7.9,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 8.2,
        # Fitness
        "fitness": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 45000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Kieran Trippier",
        "image": _path.joinpath("kieran_trippier.webp"),
        "age": 1990,
        "height": 173,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.RM],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 8.2,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 7.3,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 8.2,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 8.4,
        # Physicality
        "physicality": 7.5,
        # Fitness
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 11000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Matt Targett",
        "image": _path.joinpath("matt_targett.webp"),
        "age": 1995,
        "height": 183,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.LM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 6.0,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 13000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Dan Burn",
        "image": _path.joinpath("dan_burn.webp"),
        "age": 1992,
        "height": 201,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.CB],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 6.9,
        # Shooting
        "shooting": 4.3,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 8.1,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 8.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 10000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Fabian Schar",
        "image": _path.joinpath("fabian_schar.webp"),
        "age": 1991,
        "height": 186,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 8.0,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 7.3,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 8.2,
        # Tackling
        "tackling": 8.2,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 10000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Nick Pope",
        "image": _path.joinpath("nick_pope.webp"),
        "age": 1992,
        "height": 198,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 8.6,
        # Passing
        "passing": 7.0,
        # Vision
        "vision": 5.5,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 5.7,
        # Shooting
        "shooting": 5.2,
        # Finshing.
        "finishing": 5.6,
        # Interceptions
        "interceptions": 5.8,
        # Tackling
        "tackling": 5.8,
        # Sprint Speed
        "speed": 6.9,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 20000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Martin Dubravka",
        "image": _path.joinpath("dubravka.webp"),
        "age": 1989,
        "height": 191,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 8.4,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 5.5,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 5.7,
        # Shooting
        "shooting": 5.2,
        # Finshing.
        "finishing": 5.6,
        # Interceptions
        "interceptions": 5.8,
        # Tackling
        "tackling": 5.8,
        # Sprint Speed
        "speed": 6.9,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 1500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jamaal Lascelles",
        "image": _path.joinpath("lascelles.webp"),
        "age": 1993,
        "height": 188,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 5.5,
        # Passing
        "passing": 7.0,
        # Vision
        "vision": 4.3,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 6.5,
        # Shooting
        "shooting": 3.2,
        # Finshing.
        "finishing": 5.5,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 4.2,
        # Physicality
        "physicality": 8.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 4500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Javier Manquillo",
        "image": _path.joinpath("manquillo.webp"),
        "age": 1994,
        "height": 178,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.LB, PositionChoices.RM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 6.9,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 6.5,
        # Finshing.
        "finishing": 5.5,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 2500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Emil Krafth",
        "image": _path.joinpath("emil_krafth.webp"),
        "age": 1994,
        "height": 184,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.CB],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 6.3,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 3000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Paul Dummett",
        "image": _path.joinpath("dummett.webp"),
        "age": 1991,
        "height": 183,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.LB],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 5.1,
        # Passing
        "passing": 7.0,
        # Vision
        "vision": 6.5,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 5.5,
        # Finshing.
        "finishing": 5.5,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 1000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
]
