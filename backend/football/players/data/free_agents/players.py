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

from clubs.models import Club, PremierLeagueChoices
from clubs.models import PremierLeagueChoices as Clubs

from players.models import (
    FootChoices,
    MoraleChoices,
    PositionChoices,
    SquadStatusChoices,
    TraitChoices,
    TransferStatusChoices,
)

_path = Path("players/static/players/images/free_agents/")


PLAYERS = [
    {
        "full_name": "Jude Bellingham",
        "image": _path.joinpath("jude_bellingham.webp"),
        "age": 2003,
        "height": 186,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 8.8,
        # Vision
        "vision": 8.6,
        # Postioning
        "positioning": 8.8,
        # Dribbling
        "dribbling": 8.7,
        # Shooting
        "shooting": 8.4,
        # Finshing.
        "finishing": 8.3,
        # Interceptions
        "interceptions": 8.2,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.7,
        # Crossing
        "crossing": 8.3,
        # Physicality
        "physicality": 8.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 180000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "Dro",
        "image": _path.joinpath("dro.webp"),
        "age": 2008,
        "height": 180,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.LW],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 7.2,
        # Vision
        "vision": 6.9,
        # Postioning
        "positioning": 6.5,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 6.6,
        # Finshing.
        "finishing": 6.1,
        # Interceptions
        "interceptions": 5.2,
        # Tackling
        "tackling": 4.5,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 6.8,
        # Physicality
        "physicality": 6.5,
        "fitness": 6.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 180000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "Mezian Mesloub",
        "image": _path.joinpath("mesloub.webp"),
        "age": 2009,
        "height": 180,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 7.4,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 6.9,
        # Dribbling
        "dribbling": 8.3,
        # Shooting
        "shooting": 6.7,
        # Finshing.
        "finishing": 6.5,
        # Interceptions
        "interceptions": 5.2,
        # Tackling
        "tackling": 4.5,
        # Sprint Speed
        "speed": 7.9,
        # Crossing
        "crossing": 7.4,
        # Physicality
        "physicality": 6.5,
        "fitness": 6.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 180000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "Kylian Mbappé",
        "image": _path.joinpath("mbappe.webp"),
        "age": 1998,
        "height": 182,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.ST, PositionChoices.RW],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 8.5,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 9.0,
        # Dribbling
        "dribbling": 9.2,
        # Shooting
        "shooting": 9.2,
        # Finshing.
        "finishing": 9.0,
        # Interceptions
        "interceptions": 5.9,
        # Tackling
        "tackling": 5.6,
        # Sprint Speed
        "speed": 9.4,
        # Crossing
        "crossing": 8.6,
        # Physicality
        "physicality": 7.7,
        "traits": [TraitChoices.GOAL_MACHINE],
        "form": 6.0,
        # Market
        "value": 180000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "Vinicius Jr",
        "image": _path.joinpath("vini_jr.webp"),
        "age": 2000,
        "height": 176,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.RW, PositionChoices.ST],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 8.5,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 8.9,
        # Dribbling
        "dribbling": 9.2,
        # Shooting
        "shooting": 8.5,
        # Finshing.
        "finishing": 8.1,
        # Interceptions
        "interceptions": 6.2,
        # Tackling
        "tackling": 6.0,
        # Sprint Speed
        "speed": 8.8,
        # Crossing
        "crossing": 8.8,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 150000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "Hayden Hackney",
        "image": _path.joinpath("hackney.webp"),
        "age": 2002,
        "height": 178,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": PremierLeagueChoices.EVERTON,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM, PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 7.7,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.4,
        # Shooting
        "shooting": 7.2,
        # Finshing.
        "finishing": 6.5,
        # Interceptions
        "interceptions": 7.7,
        # Tackling
        "tackling": 7.6,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.8,
        "fitness": 7.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 7000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "Dusan Vlahovic",
        "image": _path.joinpath("vlahovic.webp"),
        "age": 2000,
        "height": 190,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 7.7,
        # Vision
        "vision": 6.6,
        # Postioning
        "positioning": 8.5,
        # Dribbling
        "dribbling": 7.6,
        # Shooting
        "shooting": 8.2,
        # Finshing.
        "finishing": 8.5,
        # Interceptions
        "interceptions": 6.2,
        # Tackling
        "tackling": 6.0,
        # Sprint Speed
        "speed": 7.7,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 8.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 65000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "Adrien Rabiot",
        "image": _path.joinpath("rabiot.webp"),
        "age": 1995,
        "height": 188,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 8.3,
        # Vision
        "vision": 8.0,
        # Postioning
        "positioning": 8.3,
        # Dribbling
        "dribbling": 7.2,
        # Shooting
        "shooting": 7.7,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 8.2,
        # Tackling
        "tackling": 8.1,
        # Sprint Speed
        "speed": 7.4,
        # Crossing
        "crossing": 7.2,
        # Physicality
        "physicality": 8.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 40000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "Harry Kane",
        "image": _path.joinpath("harry-kane.webp"),
        "age": 1993,
        "height": 188,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 8.5,
        # Vision
        "vision": 8.1,
        # Postioning
        "positioning": 9.2,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 9.0,
        # Finshing.
        "finishing": 9.2,
        # Interceptions
        "interceptions": 6.2,
        # Tackling
        "tackling": 6.1,
        # Sprint Speed
        "speed": 7.7,
        # Crossing
        "crossing": 8.2,
        # Physicality
        "physicality": 8.4,
        "traits": [TraitChoices.GOAL_MACHINE],
        "form": 6.0,
        # Market
        "value": 110000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "Viktor Gyökeres",
        "image": _path.joinpath("viktor-gyokeres.webp"),
        "age": 1998,
        "height": 187,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ARSENAL,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 7.7,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 8.2,
        # Shooting
        "shooting": 8.1,
        # Finshing.
        "finishing": 8.5,
        # Interceptions
        "interceptions": 6.2,
        # Tackling
        "tackling": 6.1,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 8.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 55000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "João Neves",
        "image": _path.joinpath("joao-neves.webp"),
        "age": 2005,
        "height": 174,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 8.1,
        # Dribbling
        "dribbling": 7.4,
        # Shooting
        "shooting": 7.2,
        # Finshing.
        "finishing": 6.6,
        # Interceptions
        "interceptions": 8.3,
        # Tackling
        "tackling": 7.7,
        # Sprint Speed
        "speed": 7.6,
        # Crossing
        "crossing": 6.7,
        # Physicality
        "physicality": 7.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 45000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "Lucas Bergvall",
        "image": _path.joinpath("bergvall.webp"),
        "age": 2006,
        "height": 187,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.TOTTS,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.6,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 6.9,
        # Finshing.
        "finishing": 6.2,
        # Interceptions
        "interceptions": 7.0,
        # Tackling
        "tackling": 6.9,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 7.4,
        "fitness": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 10000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Victor Osimhen",
        "image": _path.joinpath("osimhen.webp"),
        "age": 1999,
        "height": 186,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 8.1,
        # Vision
        "vision": 7.2,
        # Postioning
        "positioning": 8.9,
        # Dribbling
        "dribbling": 8.3,
        # Shooting
        "shooting": 8.6,
        # Finshing.
        "finishing": 8.9,
        # Interceptions
        "interceptions": 6.2,
        # Tackling
        "tackling": 6.1,
        # Sprint Speed
        "speed": 9.0,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 8.6,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 110000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "Philippe Coutinho",
        "image": _path.joinpath("coutinho.webp"),
        "age": 1992,
        "height": 172,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.LW, PositionChoices.RW],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 8.4,
        # Vision
        "vision": 8.2,
        # Postioning
        "positioning": 8.1,
        # Dribbling
        "dribbling": 8.4,
        # Shooting
        "shooting": 8.5,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 5.2,
        # Tackling
        "tackling": 5.7,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 8.2,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 7500000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "Joshua Zirkzee",
        "image": _path.joinpath("zirkzee.webp"),
        "age": 2001,
        "height": 193,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 8.1,
        # Vision
        "vision": 7.6,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 8.4,
        # Shooting
        "shooting": 7.6,
        # Finshing.
        "finishing": 7.7,
        # Interceptions
        "interceptions": 5.2,
        # Tackling
        "tackling": 6.2,
        # Sprint Speed
        "speed": 7.6,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 8.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 50000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "Jamal Musiala",
        "image": _path.joinpath("musiala.webp"),
        "age": 2003,
        "height": 184,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.LW, PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 8.6,
        # Vision
        "vision": 8.4,
        # Postioning
        "positioning": 8.4,
        # Dribbling
        "dribbling": 9.4,
        # Shooting
        "shooting": 8.2,
        # Finshing.
        "finishing": 8.2,
        # Interceptions
        "interceptions": 6.6,
        # Tackling
        "tackling": 6.2,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 120000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "Lamine Yamal",
        "image": _path.joinpath("yamal.webp"),
        "age": 2007,
        "height": 178,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.CAM, PositionChoices.LW],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 8.7,
        # Vision
        "vision": 8.6,
        # Postioning
        "positioning": 8.8,
        # Dribbling
        "dribbling": 9.4,
        # Shooting
        "shooting": 8.9,
        # Finshing.
        "finishing": 8.6,
        # Interceptions
        "interceptions": 5.2,
        # Tackling
        "tackling": 6.2,
        # Sprint Speed
        "speed": 8.5,
        # Crossing
        "crossing": 8.5,
        # Physicality
        "physicality": 6.9,
        "fitness": 7.7,
        "traits": [TraitChoices.CREATIVE_MACHINE],
        "form": 6.0,
        # Market
        "value": 90000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "Arda Güler",
        "image": _path.joinpath("arda-guler.webp"),
        "age": 2005,
        "height": 175,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.RW, PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 8.3,
        # Vision
        "vision": 8.2,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 8.5,
        # Shooting
        "shooting": 8.1,
        # Finshing.
        "finishing": 7.2,
        # Interceptions
        "interceptions": 5.2,
        # Tackling
        "tackling": 6.2,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 8.2,
        # Physicality
        "physicality": 6.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 30000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "Leny Yoro",
        "image": _path.joinpath("yoro.webp"),
        "age": 2005,
        "height": 190,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 7.7,
        # Vision
        "vision": 6.5,
        # Postioning
        "positioning": 7.9,
        # Dribbling
        "dribbling": 6.7,
        # Shooting
        "shooting": 6.3,
        # Finshing.
        "finishing": 6.2,
        # Interceptions
        "interceptions": 7.9,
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
        "value": 50000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "Endrick",
        "image": _path.joinpath("endrick.webp"),
        "age": 2006,
        "height": 173,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.RW],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 6.7,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 8.6,
        # Shooting
        "shooting": 7.8,
        # Finshing.
        "finishing": 8.2,
        # Interceptions
        "interceptions": 6.0,
        # Tackling
        "tackling": 5.7,
        # Sprint Speed
        "speed": 8.8,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 60000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "Archie Gray",
        "image": _path.joinpath("archie_gray.webp"),
        "age": 2006,
        "height": 187,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.TOTTS,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM, PositionChoices.RB],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 7.7,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.9,
        # Dribbling
        "dribbling": 7.7,
        # Shooting
        "shooting": 6.5,
        # Finshing.
        "finishing": 5.8,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.9,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 6.0,
        # Physicality
        "physicality": 7.5,
        "fitness": 7.6,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 18000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "Fermín López",
        "image": _path.joinpath("fermin-lopez.webp"),
        "age": 2003,
        "height": 174,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CAM, PositionChoices.LW],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 7.7,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 7.9,
        # Dribbling
        "dribbling": 8.3,
        # Shooting
        "shooting": 7.6,
        # Finshing.
        "finishing": 7.2,
        # Interceptions
        "interceptions": 6.8,
        # Tackling
        "tackling": 7.4,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.0,
        # Fitness
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 30000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "Nico Wiliiams",
        "image": _path.joinpath("nico-williams.webp"),
        "age": 2002,
        "height": 181,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.RW],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 6.9,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 8.3,
        # Shooting
        "shooting": 7.7,
        # Finshing.
        "finishing": 7.3,
        # Interceptions
        "interceptions": 6.5,
        # Tackling
        "tackling": 6.4,
        # Sprint Speed
        "speed": 8.3,
        # Crossing
        "crossing": 8.0,
        # Physicality
        "physicality": 7.5,
        # Fitness
        "fitness": 7.7,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 60000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "João Félix",
        "image": _path.joinpath("felix.webp"),
        "age": 1999,
        "height": 181,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.LW, PositionChoices.ST],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 8.5,
        # Vision
        "vision": 8.2,
        # Postioning
        "positioning": 8.4,
        # Dribbling
        "dribbling": 8.8,
        # Shooting
        "shooting": 8.3,
        # Finshing.
        "finishing": 8.1,
        # Interceptions
        "interceptions": 6.2,
        # Tackling
        "tackling": 6.0,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 8.1,
        # Physicality
        "physicality": 7.1,
        # Fitness
        "fitness": 7.7,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 30000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Vitor Roque",
        "image": _path.joinpath("roque.webp"),
        "age": 2005,
        "height": 172,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.RW, PositionChoices.LW],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.2,
        # Passing
        "passing": 6.9,
        # Vision
        "vision": 7.2,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 8.5,
        # Shooting
        "shooting": 7.3,
        # Finshing.
        "finishing": 8.2,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.4,
        # Sprint Speed
        "speed": 8.6,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.7,
        # Fitness
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 30000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
]
