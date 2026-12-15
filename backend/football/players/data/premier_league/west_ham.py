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

_path = Path("players/static/players/images/premier_league/west_ham/")


PLAYERS = [
    {
        "full_name": "Alphonse Aréola",
        "image": _path.joinpath("alphonse_areola.webp"),
        "age": 1993,
        "height": 195,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 7.8,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 5.4,
        # Postioning
        "positioning": 7.5,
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
        "physicality": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 8000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Lukasz Fabianski",
        "image": _path.joinpath("fabianski.webp"),
        "age": 1985,
        "height": 190,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 7.9,
        # Passing
        "passing": 6.9,
        # Vision
        "vision": 5.4,
        # Postioning
        "positioning": 7.4,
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
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 900000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Nayef Aguerd",
        "image": _path.joinpath("nayef_aguerd.webp"),
        "age": 1995,
        "height": 190,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.4,
        # Vision
        "vision": 7.4,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 6.1,
        # Finshing.
        "finishing": 7.2,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 8.2,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 6.6,
        # Physicality
        "physicality": 7.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 35000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Kurt Zouma",
        "image": _path.joinpath("kurt_zouma.webp"),
        "age": 1994,
        "height": 190,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.RB],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 6.6,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 6.4,
        # Shooting
        "shooting": 6.1,
        # Finshing.
        "finishing": 5.7,
        # Interceptions
        "interceptions": 8.1,
        # Tackling
        "tackling": 8.3,
        # Sprint Speed
        "speed": 6.6,
        # Crossing
        "crossing": 6.4,
        # Physicality
        "physicality": 8.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 22000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Thilo Kehrer",
        "image": _path.joinpath("thilo_kehrer.webp"),
        "age": 1996,
        "height": 186,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.RB, PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.4,
        # Vision
        "vision": 7.2,
        # Postioning
        "positioning": 7.2,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 6.2,
        # Finshing.
        "finishing": 5.8,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 18000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Konstantinos Mavropanos",
        "image": _path.joinpath("mavropanos.webp"),
        "age": 1997,
        "height": 194,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.4,
        # Vision
        "vision": 7.2,
        # Postioning
        "positioning": 7.4,
        # Dribbling
        "dribbling": 7.2,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 8.2,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 5.0,
        # Physicality
        "physicality": 8.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 15000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Angelo Ogbonna",
        "image": _path.joinpath("ogbonna.webp"),
        "age": 1988,
        "height": 191,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 5.5,
        # Finshing.
        "finishing": 5.1,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.2,
        # Crossing
        "crossing": 5.5,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 900000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Emerson",
        "image": _path.joinpath("emerson.webp"),
        "age": 1994,
        "height": 176,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.LM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.2,
        # Vision
        "vision": 7.2,
        # Postioning
        "positioning": 7.2,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.8,
        # Finshing.
        "finishing": 6.4,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 7.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 12000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Aaron Cresswell",
        "image": _path.joinpath("aaron_cresswell.webp"),
        "age": 1989,
        "height": 170,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.LM, PositionChoices.CB],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.2,
        # Vision
        "vision": 7.2,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.8,
        # Finshing.
        "finishing": 6.5,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 1200000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Ben Johnson",
        "image": _path.joinpath("ben_johnson.webp"),
        "age": 2000,
        "height": 184,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.LB],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.0,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.2,
        # Shooting
        "shooting": 6.7,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 7.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 10000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Edson Álvarez",
        "image": _path.joinpath("edson_alvarez.webp"),
        "age": 1997,
        "height": 187,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CB],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 6.5,
        # Shooting
        "shooting": 6.5,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.2,
        # Crossing
        "crossing": 6.4,
        # Physicality
        "physicality": 7.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 35000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Tomás Soucek",
        "image": _path.joinpath("tomas_soucek.webp"),
        "age": 1995,
        "height": 192,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.0,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 7.2,
        # Finshing.
        "finishing": 7.8,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.2,
        # Crossing
        "crossing": 6.6,
        # Physicality
        "physicality": 8.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 35000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "James Ward-Prowse",
        "image": _path.joinpath("ward_prowse.webp"),
        "age": 1994,
        "height": 177,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CAM, PositionChoices.RM],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 8.3,
        # Vision
        "vision": 8.2,
        # Postioning
        "positioning": 8.1,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 8.4,
        # Finshing.
        "finishing": 7.2,
        # Interceptions
        "interceptions": 6.5,
        # Tackling
        "tackling": 6.0,
        # Sprint Speed
        "speed": 7.1,
        # Crossing
        "crossing": 8.4,
        # Physicality
        "physicality": 6.7,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 38000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Lucas Paquetá",
        "image": _path.joinpath("paqueta.webp"),
        "age": 1997,
        "height": 180,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 8.4,
        # Vision
        "vision": 8.4,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 8.1,
        # Shooting
        "shooting": 7.6,
        # Finshing.
        "finishing": 7.2,
        # Interceptions
        "interceptions": 7.0,
        # Tackling
        "tackling": 7.2,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.2,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 45000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Mohammed Kudus",
        "image": _path.joinpath("kudus.webp"),
        "age": 2000,
        "height": 177,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.TOTTS,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.ST, PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.2,
        # Postioning
        "positioning": 8.1,
        # Dribbling
        "dribbling": 8.3,
        # Shooting
        "shooting": 8.1,
        # Finshing.
        "finishing": 7.8,
        # Interceptions
        "interceptions": 5.9,
        # Tackling
        "tackling": 5.5,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 40000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Pablo Fornals",
        "image": _path.joinpath("fornals.webp"),
        "age": 1996,
        "height": 178,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.LM,
        "alt_position": [PositionChoices.CAM, PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 7.2,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.2,
        # Finshing.
        "finishing": 7.2,
        # Interceptions
        "interceptions": 7.2,
        # Tackling
        "tackling": 7.4,
        # Sprint Speed
        "speed": 7.2,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 22000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Saïd Benrahma",
        "image": _path.joinpath("benrahma.webp"),
        "age": 1995,
        "height": 172,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.RW, PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.2,
        # Vision
        "vision": 7.2,
        # Postioning
        "positioning": 6.5,
        # Dribbling
        "dribbling": 8.5,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.5,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.2,
        # Physicality
        "physicality": 6.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 25000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Crysencio Summerville",
        "image": _path.joinpath("summerville.webp"),
        "age": 2001,
        "height": 172,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.RW],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.7,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.9,
        # Dribbling
        "dribbling": 8.4,
        # Shooting
        "shooting": 7.9,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.5,
        # Sprint Speed
        "speed": 8.5,
        # Crossing
        "crossing": 7.7,
        # Physicality
        "physicality": 6.8,
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 25000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Maxwel Cornet",
        "image": _path.joinpath("cornet.webp"),
        "age": 1996,
        "height": 179,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.LB, PositionChoices.ST],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.2,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.0,
        # Dribbling
        "dribbling": 7.2,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 7.8,
        # Interceptions
        "interceptions": 7.1,
        # Tackling
        "tackling": 7.1,
        # Sprint Speed
        "speed": 8.1,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 12000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jarrod Bowen",
        "image": _path.joinpath("jarrod_bowen.webp"),
        "age": 1996,
        "height": 182,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.ST],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 8.4,
        # Shooting
        "shooting": 8.1,
        # Finshing.
        "finishing": 8.0,
        # Interceptions
        "interceptions": 6.5,
        # Tackling
        "tackling": 5.5,
        # Sprint Speed
        "speed": 8.1,
        # Crossing
        "crossing": 8.2,
        # Physicality
        "physicality": 6.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 42000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Danny Ings",
        "image": _path.joinpath("danny_ings.webp"),
        "age": 1992,
        "height": 177,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 6.5,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 7.6,
        # Finshing.
        "finishing": 7.9,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.2,
        # Sprint Speed
        "speed": 8.5,
        # Crossing
        "crossing": 6.6,
        # Physicality
        "physicality": 6.7,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 12000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Michail Antonio",
        "image": _path.joinpath("antonio.webp"),
        "age": 1990,
        "height": 180,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.RW, PositionChoices.LW],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 7.8,
        # Interceptions
        "interceptions": 6.6,
        # Tackling
        "tackling": 5.2,
        # Sprint Speed
        "speed": 7.7,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 7000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Divin Mubama",
        "image": _path.joinpath("mubama.webp"),
        "age": 2004,
        "height": 182,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 6.5,
        # Dribbling
        "dribbling": 7.2,
        # Shooting
        "shooting": 6.7,
        # Finshing.
        "finishing": 7.4,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.5,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 6.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 250000,
        "transfer_status": TransferStatusChoices.LOAN_LISTED,
    },
    {
        "full_name": "Niclas Füllkrug",
        "image": _path.joinpath("fullkrug.webp"),
        "age": 1993,
        "height": 189,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 7.9,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 8.1,
        # Dribbling
        "dribbling": 7.4,
        # Shooting
        "shooting": 7.6,
        # Finshing.
        "finishing": 8.3,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.5,
        # Sprint Speed
        "speed": 7.2,
        # Crossing
        "crossing": 6.6,
        # Physicality
        "physicality": 7.7,
        "traits": [],
        "fitness": 8.0,
        "form": 6.0,
        # Market
        "value": 15000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jean-Clair Todibo",
        "image": _path.joinpath("todibo.webp"),
        "age": 1999,
        "height": 190,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.8,
        # Passing
        "passing": 8.1,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 6.6,
        # Finshing.
        "finishing": 5.3,
        # Interceptions
        "interceptions": 8.2,
        # Tackling
        "tackling": 8.3,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 6.4,
        # Physicality
        "physicality": 7.9,
        "traits": [],
        "fitness": 8.0,
        "form": 6.0,
        # Market
        "value": 35000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
]
