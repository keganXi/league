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

from players.models import (
    FootChoices,
    MoraleChoices,
    PositionChoices,
    SquadStatusChoices,
    TraitChoices,
    TransferStatusChoices,
)

_path = Path("players/static/players/images/premier_league/manchester_united/")


PLAYERS = [
    {
        "full_name": "Bruno Fernandes",
        "image": _path.joinpath("bruno_fernandes.webp"),
        "age": 1994,
        "height": 179,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.CM],
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.0,
        # Control.
        "control": 8.8,
        # Passing
        "passing": 9.2,
        # Vision
        "vision": 9.2,
        # Postioning
        "positioning": 9.0,
        # Dribbling
        "dribbling": 8.1,
        # Shooting
        "shooting": 9.0,
        # Finshing.
        "finishing": 8.3,
        # Heading.
        "heading": 6.7,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 6.9,
        # Sprint Speed
        "speed": 7.6,
        # Crossing
        "crossing": 9.0,
        # Physicality
        "physicality": 6.9,
        # Fitness
        "fitness": 9.0,
        "traits": [TraitChoices.CREATIVE_MACHINE],
        "form": 6.0,
        # Market
        "value": 80000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Marcus Rashford",
        "image": _path.joinpath("rashford.webp"),
        "age": 1997,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.RW, PositionChoices.ST],
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.3,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 8.1,
        # Dribbling
        "dribbling": 8.6,
        # Shooting
        "shooting": 8.5,
        # Finshing.
        "finishing": 7.7,
        # Interceptions
        "interceptions": 5.4,
        # Tackling
        "tackling": 4.5,
        # Sprint Speed
        "speed": 8.8,
        # Crossing
        "crossing": 8.2,
        # Physicality
        "physicality": 7.0,
        # Fitness
        "fitness": 8.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 90000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Rasmus Højlund",
        "image": _path.joinpath("rasmus_hojlund.webp"),
        "age": 2003,
        "height": 191,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.ST,
        "alt_position": [],
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 6.7,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 7.2,
        # Shooting
        "shooting": 7.3,
        # Finshing.
        "finishing": 7.9,
        # Interceptions
        "interceptions": 5.4,
        # Tackling
        "tackling": 4.5,
        # Sprint Speed
        "speed": 8.7,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 7.8,
        # Fitness
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 45000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Alejandro Garnacho",
        "image": _path.joinpath("garnacho.webp"),
        "age": 2004,
        "height": 180,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.RW],
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 6.4,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.8,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 5.4,
        # Tackling
        "tackling": 4.5,
        # Sprint Speed
        "speed": 8.4,
        # Crossing
        "crossing": 7.6,
        # Physicality
        "physicality": 6.7,
        # Fitness
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 45000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Mason Mount",
        "image": _path.joinpath("mason_mount.webp"),
        "age": 1999,
        "height": 181,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.CM, PositionChoices.LM],
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 8.0,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 7.6,
        # Shooting
        "shooting": 8.2,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 6.5,
        # Sprint Speed
        "speed": 7.6,
        # Crossing
        "crossing": 8.2,
        # Physicality
        "physicality": 6.7,
        # Fitness
        "fitness": 6.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 40000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Casemiro",
        "image": _path.joinpath("casemiro.webp"),
        "age": 1992,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.CDM,
        "alt_position": [],
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.3,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 8.5,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 8.3,
        # Tackling
        "tackling": 8.1,
        # Sprint Speed
        "speed": 6.6,
        # Crossing
        "crossing": 7.7,
        # Physicality
        "physicality": 8.3,
        # Fitness
        "fitness": 8.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 60000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Cristian Orozco",
        "image": _path.joinpath("orozco.webp"),
        "age": 2008,
        "height": 178,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM],
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 6.7,
        # Vision
        "vision": 5.9,
        # Postioning
        "positioning": 6.6,
        # Dribbling
        "dribbling": 6.8,
        # Shooting
        "shooting": 6.0,
        # Finshing.
        "finishing": 5.3,
        # Interceptions
        "interceptions": 7.0,
        # Tackling
        "tackling": 6.9,
        # Sprint Speed
        "speed": 6.7,
        # Crossing
        "crossing": 5.7,
        # Physicality
        "physicality": 7.1,
        # Fitness
        "fitness": 7.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 60000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Sékou Koné",
        "image": _path.joinpath("kone.webp"),
        "age": 2006,
        "height": 176,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM],
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 6.9,
        # Postioning
        "positioning": 6.6,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 6.4,
        # Finshing.
        "finishing": 5.9,
        # Interceptions
        "interceptions": 6.9,
        # Tackling
        "tackling": 7.0,
        # Sprint Speed
        "speed": 7.4,
        # Crossing
        "crossing": 5.7,
        # Physicality
        "physicality": 6.6,
        # Fitness
        "fitness": 6.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 60000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Facundo Pellistri",
        "image": _path.joinpath("pelistri.webp"),
        "age": 2001,
        "height": 175,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": None,
        "position": PositionChoices.RW,
        "alt_position": [],
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.2,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 8.2,
        # Shooting
        "shooting": 7.2,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 5.4,
        # Tackling
        "tackling": 4.5,
        # Sprint Speed
        "speed": 8.3,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 6.7,
        # Fitness
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 6000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "Anthony Martial",
        "image": _path.joinpath("martial.webp"),
        "age": 1995,
        "height": 181,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": None,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.LW, PositionChoices.RW],
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 8.5,
        # Shooting
        "shooting": 8.1,
        # Finshing.
        "finishing": 8.4,
        # Interceptions
        "interceptions": 5.4,
        # Tackling
        "tackling": 4.5,
        # Sprint Speed
        "speed": 8.3,
        # Crossing
        "crossing": 7.2,
        # Physicality
        "physicality": 6.8,
        # Fitness
        "fitness": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 15000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "Antony",
        "image": _path.joinpath("antony.webp"),
        "age": 2000,
        "height": 172,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.LW],
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 8.5,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 7.3,
        # Interceptions
        "interceptions": 5.9,
        # Tackling
        "tackling": 6.7,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 6.9,
        # Fitness
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 5000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Hannibal Mejbri",
        "image": _path.joinpath("hannibal.webp"),
        "age": 2003,
        "height": 183,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.CM, PositionChoices.RW],
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.6,
        # Vision
        "vision": 7.4,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.8,
        # Finshing.
        "finishing": 6.7,
        # Interceptions
        "interceptions": 6.4,
        # Tackling
        "tackling": 6.2,
        # Sprint Speed
        "speed": 7.7,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 6.6,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 8000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Kobbie Mainoo",
        "image": _path.joinpath("kobbie_mainoo.webp"),
        "age": 2005,
        "height": 183,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CAM, PositionChoices.CDM],
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Control
        "control": 8.4,
        # Passing
        "passing": 8.3,
        # Vision
        "vision": 7.7,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 8.5,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 6.6,
        # Heading
        "heading": 6.5,
        # Interceptions
        "interceptions": 8.3,
        # Tackling
        "tackling": 8.1,
        # Sprint Speed
        "speed": 7.2,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 8.3,
        # Fitness
        "fitness": 7.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 50000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Andre Onana",
        "image": _path.joinpath("andre_onana.webp"),
        "age": 1996,
        "height": 190,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.GK,
        "alt_position": [],
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 8.2,
        # Passing
        "passing": 8.1,
        # Vision
        "vision": 4.4,
        # Postioning
        "positioning": 7.9,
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
        "physicality": 8.4,
        # Fitness
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 45000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Senne Lammens",
        "image": _path.joinpath("lammens.webp"),
        "age": 2002,
        "height": 193,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.GK,
        "alt_position": [],
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 8.4,
        # Passing
        "passing": 8.3,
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
        "physicality": 8.3,
        # Fitness
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 45000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },

    {
        "full_name": "Amad Diallo",
        "image": _path.joinpath("diallo.webp"),
        "age": 2002,
        "height": 173,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.LW, PositionChoices.CAM],
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.7,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 8.4,
        # Shooting
        "shooting": 7.7,
        # Finshing.
        "finishing": 7.4,
        # Interceptions
        "interceptions": 6.1,
        # Tackling
        "tackling": 6.0,
        # Sprint Speed
        "speed": 8.4,
        # Crossing
        "crossing": 7.6,
        # Physicality
        "physicality": 5.9,
        # Fitness
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 18000000,
        "transfer_status": TransferStatusChoices.LOAN_LISTED,
    },
    {
        "full_name": "Shea Lacey",
        "image": _path.joinpath("lacey.webp"),
        "age": 2007,
        "height": 167,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.CAM, PositionChoices.LW],
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 7.1,
        # Dribbling
        "dribbling": 8.2,
        # Shooting
        "shooting": 7.4,
        # Finshing.
        "finishing": 6.8,
        # Interceptions
        "interceptions": 5.0,
        # Tackling
        "tackling": 5.3,
        # Sprint Speed
        "speed": 7.6,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 5.9,
        # Fitness
        "fitness": 6.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 18000000,
        "transfer_status": TransferStatusChoices.LOAN_LISTED,
    },
    {
        "full_name": "Patrick Dorgu",
        "image": _path.joinpath("dorgu.webp"),
        "age": 2004,
        "height": 185,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.LB, PositionChoices.RW, PositionChoices.RB],
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.7,
        # Vision
        "vision": 6.9,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.9,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 7.6,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 8.6,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 7.5,
        # Fitness
        "fitness": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 18000000,
        "transfer_status": TransferStatusChoices.LOAN_LISTED,
    },
    {
        "full_name": "Lisandro Martinez",
        "image": _path.joinpath("lisandro_martinez.webp"),
        "age": 1998,
        "height": 175,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.LB, PositionChoices.CDM],
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.3,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 8.1,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 6.3,
        # Finshing.
        "finishing": 5.9,
        # Interceptions
        "interceptions": 8.2,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.4,
        # Physicality
        "physicality": 8.2,
        # Fitness
        "fitness": 8.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 50000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Benjamin Sesko",
        "image": _path.joinpath("sesko.webp"),
        "age": 2003,
        "height": 195,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.2,
        # Finshing.
        "control": 7.7,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 6.3,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 7.9,
        # Shooting
        "shooting": 8.0,
        # Finshing.
        "finishing": 8.2,
        # Heading.
        "heading": 8.5,
        # Interceptions
        "interceptions": 6.2,
        # Tackling
        "tackling": 6.0,
        # Sprint Speed
        "speed": 8.4,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.9,
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 40000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Aaron Wan-Bissaka",
        "image": _path.joinpath("wan_bissaka.webp"),
        "age": 1997,
        "height": 183,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.RB,
        "alt_position": [],
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 6.4,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 6.5,
        # Finshing.
        "finishing": 5.8,
        # Interceptions
        "interceptions": 8.3,
        # Tackling
        "tackling": 8.7,
        # Sprint Speed
        "speed": 7.9,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 7.6,
        # Fitness
        "fitness": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 15000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Diogo Dalot",
        "image": _path.joinpath("diogo_dalot.webp"),
        "age": 1999,
        "height": 183,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.RM, PositionChoices.LB],
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.6,
        # Vision
        "vision": 6.9,
        # Postioning
        "positioning": 7.6,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 6.4,
        # Interceptions
        "interceptions": 7.9,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 7.7,
        # Fitness
        "fitness": 8.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 40000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Tyrell Malacia",
        "image": _path.joinpath("malacia.webp"),
        "age": 1999,
        "height": 169,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.LB,
        "alt_position": [],
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Postioning
        "positioning": 7.8,
        # Vision
        "vision": 6.2,
        # Dribbling
        "dribbling": 7.9,
        # Shooting
        "shooting": 6.0,
        # Finshing.
        "finishing": 5.9,
        # Interceptions
        "interceptions": 7.7,
        # Tackling
        "tackling": 7.7,
        # Sprint Speed
        "speed": 8.1,
        # Crossing
        "crossing": 7.6,
        # Physicality
        "physicality": 7.0,
        # Fitness
        "fitness": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 22000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Luke Shaw",
        "image": _path.joinpath("luke_shaw.webp"),
        "age": 1995,
        "height": 178,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.LM, PositionChoices.CB],
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.1,
        # Vision
        "vision": 6.6,
        # Postioning
        "positioning": 7.6,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 6.8,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 7.9,
        # Sprint Speed
        "speed": 7.9,
        # Crossing
        "crossing": 8.2,
        # Physicality
        "physicality": 8.0,
        # Fitness
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 42000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Harry Maguire",
        "image": _path.joinpath("harry_maguire.webp"),
        "age": 1993,
        "height": 194,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.CB,
        "alt_position": [],
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 5.5,
        # Postioning
        "positioning": 8.1,
        # Dribbling
        "dribbling": 6.4,
        # Shooting
        "shooting": 6.2,
        # Finshing.
        "finishing": 5.5,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 6.5,
        # Crossing
        "crossing": 6.4,
        # Physicality
        "physicality": 8.8,
        # Fitness
        "fitness": 8.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 20000000,
        "transfer_status": TransferStatusChoices.TRANSFER_LISTED,
    },
    {
        "full_name": "Victor Lindelof",
        "image": _path.joinpath("lindelof.webp"),
        "age": 1994,
        "height": 187,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.CDM, PositionChoices.RB],
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.4,
        # Vision
        "vision": 5.5,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 6.4,
        # Shooting
        "shooting": 6.2,
        # Finshing.
        "finishing": 5.6,
        # Interceptions
        "interceptions": 7.7,
        # Tackling
        "tackling": 7.9,
        # Sprint Speed
        "speed": 6.6,
        # Crossing
        "crossing": 6.6,
        # Physicality
        "physicality": 8.2,
        # Fitness
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 18000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },

    {
        "full_name": "Altay Bayindir",
        "image": _path.joinpath("altay_bayindir.webp"),
        "age": 1998,
        "height": 198,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.GK,
        "alt_position": [],
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 7.9,
        # Passing
        "passing": 7.7,
        # Vision
        "vision": 4.4,
        # Postioning
        "positioning": 8.3,
        # Dribbling
        "dribbling": 4.4,
        # Shooting
        "shooting": 4.0,
        # Finshing.
        "finishing": 4.0,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.5,
        # Sprint Speed
        "speed": 4.4,
        # Crossing
        "crossing": 5.9,
        # Physicality
        "physicality": 8.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 11000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Donny Van De Beek",
        "image": _path.joinpath("van_de_beek.webp"),
        "age": 1997,
        "height": 184,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": None,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CAM, PositionChoices.CDM],
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.3,
        # Vision
        "vision": 8.1,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.4,
        # Finshing.
        "finishing": 6.6,
        # Interceptions
        "interceptions": 6.5,
        # Tackling
        "tackling": 6.3,
        # Sprint Speed
        "speed": 7.2,
        # Crossing
        "crossing": 8.1,
        # Physicality
        "physicality": 6.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 13000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "Jadon Sancho",
        "image": _path.joinpath("jadon_sancho.webp"),
        "age": 2000,
        "height": 180,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.UNHAPPY,
        "club": None,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.CAM, PositionChoices.RW],
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 7.7,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 8.6,
        # Shooting
        "shooting": 7.6,
        # Finshing.
        "finishing": 7.8,
        # Interceptions
        "interceptions": 6.3,
        # Tackling
        "tackling": 5.5,
        # Sprint Speed
        "speed": 8.1,
        # Crossing
        "crossing": 8.1,
        # Physicality
        "physicality": 6.8,
        # Fitness
        "fitness": 6.7,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 45000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "Christian Eriksen",
        "image": _path.joinpath("eriksen.webp"),
        "age": 1992,
        "height": 182,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": None,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CAM, PositionChoices.LM],
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.4,
        # Vision
        "vision": 8.5,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 7.8,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 6.1,
        # Tackling
        "tackling": 5.9,
        # Sprint Speed
        "speed": 6.8,
        # Crossing
        "crossing": 8.4,
        # Physicality
        "physicality": 6.7,
        # Fitness
        "fitness": 6.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 22000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "Mason Greenwood",
        "image": _path.joinpath("mason-greenwood.webp"),
        "age": 2002,
        "height": 185,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.GOOD,
        "club": None,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.ST, PositionChoices.LW],
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.4,
        # Vision
        "vision": 8.2,
        # Postioning
        "positioning": 8.3,
        # Dribbling
        "dribbling": 8.6,
        # Shooting
        "shooting": 8.5,
        # Finshing.
        "finishing": 8.3,
        # Interceptions
        "interceptions": 6.1,
        # Tackling
        "tackling": 5.9,
        # Sprint Speed
        "speed": 8.4,
        # Crossing
        "crossing": 8.5,
        # Physicality
        "physicality": 7.0,
        # Fitness
        "fitness": 6.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 45000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "Ethan Wheatley",
        "image": _path.joinpath("ethan-wheatley.webp"),
        "age": 2006,
        "height": 187,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.ST,
        "alt_position": [],
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 6.1,
        # Vision
        "vision": 6.2,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 6.7,
        # Shooting
        "shooting": 6.7,
        # Finshing.
        "finishing": 7.2,
        # Interceptions
        "interceptions": 5.7,
        # Tackling
        "tackling": 5.4,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 5.8,
        # Physicality
        "physicality": 7.0,
        # Fitness
        "fitness": 6.7,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 1200000,
        "transfer_status": TransferStatusChoices.LOAN_LISTED,
    },
    {
        "full_name": "Willy Kambwala",
        "image": _path.joinpath("willy-kambwala.webp"),
        "age": 2004,
        "height": 192,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.RB],
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 6.2,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 6.3,
        # Finshing.
        "finishing": 6.2,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.7,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 5.8,
        # Physicality
        "physicality": 8.0,
        # Fitness
        "fitness": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 5000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Harry Amass",
        "image": _path.joinpath("amass.webp"),
        "age": 2007,
        "height": 181,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.LB,
        "alt_position": [],
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.2,
        # Vision
        "vision": 6.3,
        # Postioning
        "positioning": 6.7,
        # Dribbling
        "dribbling": 7.6,
        # Shooting
        "shooting": 5.9,
        # Finshing.
        "finishing": 5.7,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 7.2,
        # Sprint Speed
        "speed": 7.2,
        # Crossing
        "crossing": 6.8,
        # Physicality
        "physicality": 6.6,
        # Fitness
        "fitness": 6.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Toby Collyer",
        "image": _path.joinpath("collyer.webp"),
        "age": 2004,
        "height": 180,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM, PositionChoices.CB],
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.6,
        # Vision
        "vision": 6.7,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 7.4,
        # Shooting
        "shooting": 5.9,
        # Finshing.
        "finishing": 5.7,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 6.8,
        # Sprint Speed
        "speed": 7.2,
        # Crossing
        "crossing": 6.6,
        # Physicality
        "physicality": 7.3,
        # Fitness
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 200000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Mitthijs de Ligt",
        "image": _path.joinpath("de-ligt.webp"),
        "age": 1999,
        "height": 189,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.CB,
        "alt_position": [],
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.2,
        # Vision
        "vision": 6.2,
        # Postioning
        "positioning": 8.1,
        # Dribbling
        "dribbling": 6.4,
        # Shooting
        "shooting": 5.9,
        # Finshing.
        "finishing": 5.7,
        # Interceptions
        "interceptions": 8.1,
        # Tackling
        "tackling": 8.1,
        # Sprint Speed
        "speed": 7.7,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 8.4,
        # Fitness
        "fitness": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 45000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Noussair Mazraoui",
        "image": _path.joinpath("mazraoui.webp"),
        "age": 1997,
        "height": 183,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.LB],
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 7.4,
        # Postioning
        "positioning": 8.1,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 6.2,
        # Finshing.
        "finishing": 5.7,
        # Interceptions
        "interceptions": 8.2,
        # Tackling
        "tackling": 8.2,
        # Sprint Speed
        "speed": 7.7,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 7.7,
        # Fitness
        "fitness": 7.6,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 15000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Manuel Ugarte",
        "image": _path.joinpath("ugarte.webp"),
        "age": 2001,
        "height": 182,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM],
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.3,
        # Vision
        "vision": 6.7,
        # Postioning
        "positioning": 7.9,
        # Dribbling
        "dribbling": 7.7,
        # Shooting
        "shooting": 6.2,
        # Finshing.
        "finishing": 6.1,
        # Interceptions
        "interceptions": 8.2,
        # Tackling
        "tackling": 8.2,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.7,
        # Fitness
        "fitness": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 45000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },

    {
        "full_name": "Chido Obi-Martin",
        "image": _path.joinpath("chido.webp"),
        "age": 2007,
        "height": 188,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.ST,
        "alt_position": [],
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.2,
        # Vision
        "vision": 5.9,
        # Postioning
        "positioning": 7.0,
        # Dribbling
        "dribbling": 6.8,
        # Shooting
        "shooting": 6.8,
        # Finshing.
        "finishing": 7.3,
        # Interceptions
        "interceptions": 5.2,
        # Tackling
        "tackling": 5.2,
        # Sprint Speed
        "speed": 7.9,
        # Crossing
        "crossing": 6.2,
        # Physicality
        "physicality": 7.3,
        # Fitness
        "fitness": 6.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 400000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jim Thwaites",
        "image": _path.joinpath("thwaites.webp"),
        "age": 2007,
        "height": 175,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM, PositionChoices.CAM],
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 6.7,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 6.6,
        # Finshing.
        "finishing": 5.9,
        # Interceptions
        "interceptions": 6.9,
        # Tackling
        "tackling": 6.2,
        # Sprint Speed
        "speed": 7.0,
        # Crossing
        "crossing": 7.2,
        # Physicality
        "physicality": 5.9,
        # Fitness
        "fitness": 6.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 400000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Tyler Fletcher",
        "image": _path.joinpath("tyler_fletcher.webp"),
        "age": 2007,
        "height": 189,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM],
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.4,
        # Vision
        "vision": 6.7,
        # Postioning
        "positioning": 6.5,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 6.9,
        # Finshing.
        "finishing": 5.7,
        # Interceptions
        "interceptions": 6.9,
        # Tackling
        "tackling": 6.5,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.5,
        # Fitness
        "fitness": 7.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 400000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
]
