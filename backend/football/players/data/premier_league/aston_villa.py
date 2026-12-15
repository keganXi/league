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
    Position,
    PositionChoices,
    SquadStatusChoices,
    TraitChoices,
    TransferStatusChoices,
)

_path = Path("players/static/players/images/premier_league/aston_villa/")


PLAYERS = [
    {
        "full_name": "Emiliano Martinez",
        "image": _path.joinpath("emi_martinez.webp"),
        "age": 1992,
        "height": 195,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 8.6,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 5.5,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 5.4,
        # Shooting
        "shooting": 5.3,
        # Finshing.
        "finishing": 5.1,
        # Interceptions
        "interceptions": 5.4,
        # Tackling
        "tackling": 5.5,
        # Sprint Speed
        "speed": 7.0,
        # Crossing
        "crossing": 5.4,
        # Physicality
        "physicality": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 28000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Robin Olsen",
        "image": _path.joinpath("robin_olsen.webp"),
        "age": 1990,
        "height": 196,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 8.0,
        # Passing
        "passing": 7.0,
        # Vision
        "vision": 5.5,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 5.4,
        # Shooting
        "shooting": 5.3,
        # Finshing.
        "finishing": 5.1,
        # Interceptions
        "interceptions": 5.4,
        # Tackling
        "tackling": 5.5,
        # Sprint Speed
        "speed": 7.0,
        # Crossing
        "crossing": 5.4,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 1500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Pau Torres",
        "image": _path.joinpath("pau_torres.webp"),
        "age": 1997,
        "height": 192,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 5.5,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 6.3,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 8.3,
        # Tackling
        "tackling": 8.2,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 8.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 45000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Ezri Konsa",
        "image": _path.joinpath("konsa.webp"),
        "age": 1997,
        "height": 183,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ARSENAL,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.RB],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 5.5,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 3.4,
        # Finshing.
        "finishing": 5.5,
        # Interceptions
        "interceptions": 8.1,
        # Tackling
        "tackling": 8.3,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 6.3,
        # Physicality
        "physicality": 8.3,
        "fitness": 7.7,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 25000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Tyrone Mings",
        "image": _path.joinpath("tyrone_mings.webp"),
        "age": 1993,
        "height": 196,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.LB],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 5.5,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 6.9,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 8.1,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 22000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Diego Carlos",
        "image": _path.joinpath("diego_carlos.webp"),
        "age": 1993,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 5.5,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 6.5,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 6.3,
        # Shooting
        "shooting": 6.5,
        # Finshing.
        "finishing": 5.5,
        # Interceptions
        "interceptions": 8.2,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 5.6,
        # Physicality
        "physicality": 8.6,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 20000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Clément Lenglet",
        "image": _path.joinpath("clement_lenglet.webp"),
        "age": 1995,
        "height": 186,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 5.5,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 6.5,
        # Finshing.
        "finishing": 6.5,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 10000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Kortney Hause",
        "image": _path.joinpath("kortney_hause.webp"),
        "age": 1995,
        "height": 191,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.LB],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 5.5,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 6.9,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 5.5,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 6.0,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 2200000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Lucas Digne",
        "image": _path.joinpath("lucas_digne.webp"),
        "age": 1993,
        "height": 178,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.LB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 5.5,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 6.5,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 8.2,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 15000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Alex Moreno",
        "image": _path.joinpath("alex_moreno.webp"),
        "age": 1993,
        "height": 179,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.LB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 5.5,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 6.9,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 8.4,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 150000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Matty Cash",
        "image": _path.joinpath("matty_cash.webp"),
        "age": 1997,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.RM, PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 5.5,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.3,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 8.0,
        # Physicality
        "physicality": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 25000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Calum Chambers",
        "image": _path.joinpath("calum_chambers.webp"),
        "age": 1995,
        "height": 182,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": None,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.CB, PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 5.5,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 8000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Boubacar Kamara",
        "image": _path.joinpath("boubacar_kamara.webp"),
        "age": 1999,
        "height": 184,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CB],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 5.5,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 8.3,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 7.2,
        # Finshing.
        "finishing": 5.5,
        # Interceptions
        "interceptions": 8.4,
        # Tackling
        "tackling": 8.1,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.8,
        "fitness": 7.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 30000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Leander Dendoncker",
        "image": _path.joinpath("leander_dendoncker.webp"),
        "age": 1995,
        "height": 188,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM, PositionChoices.CB],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 5.5,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 6.5,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 15000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jacob Ramsey",
        "image": _path.joinpath("jacob_ramsey.webp"),
        "age": 2002,
        "height": 180,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.CM, PositionChoices.LM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 5.5,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 7.9,
        # Shooting
        "shooting": 7.3,
        # Finshing.
        "finishing": 7.8,
        # Interceptions
        "interceptions": 7.0,
        # Tackling
        "tackling": 7.0,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 42000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Douglas Luiz",
        "image": _path.joinpath("douglas_luiz.webp"),
        "age": 1998,
        "height": 177,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 5.5,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.8,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 7.4,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 40000000,
        "transfer_status": TransferStatusChoices.FREE_AGENT,
    },
    {
        "full_name": "John McGinn",
        "image": _path.joinpath("john_mcginn.webp"),
        "age": 1994,
        "height": 178,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM, PositionChoices.LM],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 5.5,
        # Passing
        "passing": 8.3,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 8.4,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 27000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Youri Tielemans",
        "image": _path.joinpath("youri_tielemans.webp"),
        "age": 1997,
        "height": 177,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM, PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 5.5,
        # Passing
        "passing": 8.6,
        # Vision
        "vision": 8.4,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 8.3,
        # Finshing.
        "finishing": 7.3,
        # Interceptions
        "interceptions": 8.2,
        # Tackling
        "tackling": 7.6,
        # Sprint Speed
        "speed": 7.0,
        # Crossing
        "crossing": 8.4,
        # Physicality
        "physicality": 7.0,
        "fitness": 7.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 25000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Nicolo Zaniolo",
        "image": _path.joinpath("nicolo_zaniolo.webp"),
        "age": 1999,
        "height": 190,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.RW],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 5.5,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 8.2,
        # Shooting
        "shooting": 8.2,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.5,
        # Sprint Speed
        "speed": 8.4,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 8.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 27000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Morgan Rogers",
        "image": _path.joinpath("morgan_rogers.webp"),
        "age": 2002,
        "height": 187,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.LW, PositionChoices.RW],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 8.2,
        # Postioning
        "positioning": 8.3,
        # Dribbling
        "dribbling": 8.5,
        # Shooting
        "shooting": 8.2,
        # Finshing.
        "finishing": 7.6,
        # Interceptions
        "interceptions": 7.0,
        # Tackling
        "tackling": 6.8,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 7.5,
        # Fitness
        "fitness": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 2800000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Leon Bailey",
        "image": _path.joinpath("leon_bailey.webp"),
        "age": 1997,
        "height": 178,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.LW],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 5.5,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.2,
        # Dribbling
        "dribbling": 8.3,
        # Shooting
        "shooting": 7.3,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 4.8,
        # Tackling
        "tackling": 6.3,
        # Sprint Speed
        "speed": 8.6,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 6.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 28000000,
        "transfer_status": TransferStatusChoices.LOAN_LISTED,
    },

    {
        "full_name": "Emiliano Buendía",
        "image": _path.joinpath("emi_buendia.webp"),
        "age": 1996,
        "height": 172,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.LW, PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 5.5,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 8.2,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 8.2,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 4.9,
        # Tackling
        "tackling": 6.5,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 8.0,
        # Physicality
        "physicality": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 28000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Leon Goretzka",
        "image": _path.joinpath("goretzka.webp"),
        "age": 1995,
        "height": 189,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CAM, PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 5.5,
        # Passing
        "passing": 8.4,
        # Vision
        "vision": 7.7,
        # Postioning
        "positioning": 7.9,
        # Dribbling
        "dribbling": 7.6,
        # Shooting
        "shooting": 7.7,
        # Finshing.
        "finishing": 6.6,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 7.2,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 8.1,
        # Physicality
        "physicality": 7.9,
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 28000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Ibrahim Mbaye",
        "image": _path.joinpath("mbaye.webp"),
        "age": 2008,
        "height": 175,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.LW],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 5.5,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 6.5,
        # Postioning
        "positioning": 7.4,
        # Dribbling
        "dribbling": 8.3,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 7.2,
        # Interceptions
        "interceptions": 4.9,
        # Tackling
        "tackling": 6.5,
        # Sprint Speed
        "speed": 8.6,
        # Crossing
        "crossing": 7.6,
        # Physicality
        "physicality": 6.9,
        "fitness": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 28000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Brian Madjo",
        "image": _path.joinpath("brian_madjo.webp"),
        "age": 2009,
        "height": 193,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.LW, PositionChoices.RW],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 5.5,
        # Passing
        "passing": 6.7,
        # Vision
        "vision": 5.9,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 7.6,
        # Interceptions
        "interceptions": 4.9,
        # Tackling
        "tackling": 5.5,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 8.4,
        "fitness": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 28000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },



    {
        "full_name": "Ross Barkley",
        "image": _path.joinpath("ross_barkley.webp"),
        "age": 1993,
        "height": 189,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 7.9,
        # Postioning
        "positioning": 7.6,
        # Dribbling
        "dribbling": 7.7,
        # Shooting
        "shooting": 8.0,
        # Finshing.
        "finishing": 7.3,
        # Interceptions
        "interceptions": 7.7,
        # Tackling
        "tackling": 7.2,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 8.2,
        "fitness": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 4500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "George Hemmings",
        "image": _path.joinpath("hemmings.webp"),
        "age": 2007,
        "height": 182,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CAM, PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.4,
        # Vision
        "vision": 7.2,
        # Postioning
        "positioning": 6.9,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 7.6,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 7.4,
        # Tackling
        "tackling": 7.1,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 6.8,
        # Physicality
        "physicality": 7.3,
        "fitness": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 4500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
]
