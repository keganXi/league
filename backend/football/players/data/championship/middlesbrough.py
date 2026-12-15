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

from clubs.models import ChampionshipChoices as Clubs
from django.db.models.functions.text import Left

from players.models import (
    FootChoices,
    MoraleChoices,
    PositionChoices,
    SquadStatusChoices,
    TraitChoices,
    TransferStatusChoices,
)

_path = Path("players/static/players/images/championship/middlesbrough/")


PLAYERS = [
    # Goalkeepers
    {
        "full_name": "Seny Dieng",
        "image": _path.joinpath("seny_dieng.webp"),
        "age": 1994,
        "height": 193,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MIDDLESBROUGH,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.STAR,
        "gk": 7.8,  # Adjusted from 8.5 (Good, not elite in Championship)
        "passing": 6.8,  # Unchanged (Average)
        "vision": 6.0,  # Unchanged (Poor)
        "positioning": 7.5,  # Adjusted from 8.2 (Good)
        "dribbling": 2.0,  # Unchanged
        "shooting": 1.5,  # Unchanged
        "finishing": 1.0,  # Unchanged
        "interceptions": 2.5,  # Unchanged
        "tackling": 2.0,  # Unchanged
        "speed": 6.5,  # Unchanged (Average)
        "crossing": 2.0,  # Unchanged
        "physicality": 7.5,  # Adjusted from 7.8 (Good)
        "fitness": 7.8,  # Adjusted from 8.0 (Good)
        "traits": [],
        "form": 7.8,  # Unchanged (Good)
        "value": 5000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Sverre Nypan",
        "image": _path.joinpath("nypan.webp"),
        "age": 2006,
        "height": 182,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MIDDLESBROUGH,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CAM],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.SPORADIC,
        "gk": 4.8,  # Adjusted from 8.5 (Good, not elite in Championship)
        "passing": 7.5,  # Unchanged (Average)
        "vision": 7.3,  # Unchanged (Poor)
        "positioning": 6.8,  # Adjusted from 8.2 (Good)
        "dribbling": 7.6,  # Unchanged
        "shooting": 7.1,  # Unchanged
        "finishing": 6.7,  # Unchanged
        "interceptions": 6.9,  # Unchanged
        "tackling": 6.0,  # Unchanged
        "speed": 7.6,  # Unchanged (Average)
        "crossing": 7.3,  # Unchanged
        "physicality": 6.9,  # Adjusted from 7.8 (Good)
        "fitness": 7.1,  # Adjusted from 8.0 (Good)
        "traits": [],
        "form": 7.8,  # Unchanged (Good)
        "value": 5000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Tom Glover",
        "image": _path.joinpath("tom_glover.webp"),
        "age": 1997,
        "height": 190,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.MIDDLESBROUGH,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.SPORADIC,
        "gk": 6.8,  # Adjusted from 7.2 (Average)
        "passing": 6.5,  # Unchanged (Average)
        "vision": 5.8,  # Unchanged (Poor)
        "positioning": 6.8,  # Adjusted from 7.0 (Average)
        "dribbling": 1.8,  # Unchanged
        "shooting": 1.0,  # Unchanged
        "finishing": 1.0,  # Unchanged
        "interceptions": 2.0,  # Unchanged
        "tackling": 1.8,  # Unchanged
        "speed": 6.0,  # Unchanged (Poor)
        "crossing": 1.5,  # Unchanged
        "physicality": 6.8,  # Adjusted from 7.0 (Average)
        "fitness": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "traits": [],
        "form": 6.5,  # Unchanged (Average)
        "value": 300000,
        "transfer_status": TransferStatusChoices.TRANSFER_LISTED,
    },
    {
        "full_name": "Sol Brynn",
        "image": _path.joinpath("sol_brynn.webp"),
        "age": 2000,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.MIDDLESBROUGH,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        "gk": 6.5,  # Adjusted from 7.0 (Average)
        "passing": 6.2,  # Unchanged (Poor)
        "vision": 5.5,  # Unchanged (Poor)
        "positioning": 6.5,  # Adjusted from 6.8 (Average)
        "dribbling": 1.5,  # Unchanged
        "shooting": 1.0,  # Unchanged
        "finishing": 1.0,  # Unchanged
        "interceptions": 2.0,  # Unchanged
        "tackling": 1.5,  # Unchanged
        "speed": 6.0,  # Unchanged (Poor)
        "crossing": 1.5,  # Unchanged
        "physicality": 6.5,  # Adjusted from 6.8 (Average)
        "fitness": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "traits": [],
        "form": 6.2,  # Unchanged (Poor)
        "value": 500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    # Defenders
    {
        "full_name": "Luke Ayling",
        "image": _path.joinpath("luke_ayling.webp"),
        "age": 1991,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.MIDDLESBROUGH,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.CB],
        "xg": 0.1,
        "squad_status": SquadStatusChoices.IMPORTANT,
        "gk": 1.5,  # Unchanged
        "passing": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "vision": 6.8,  # Adjusted from 7.0 (Average)
        "positioning": 7.5,  # Adjusted from 7.8 (Good)
        "dribbling": 6.5,  # Unchanged (Average)
        "shooting": 5.5,  # Unchanged (Poor)
        "finishing": 5.0,  # Unchanged (Poor)
        "interceptions": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "tackling": 7.8,  # Adjusted from 8.0 (Good)
        "speed": 6.8,  # Adjusted from 7.0 (Average)
        "crossing": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "physicality": 7.5,  # Adjusted from 7.8 (Good)
        "fitness": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "traits": [],
        "form": 7.2,  # Unchanged (Slightly above average)
        "value": 2000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Darragh Lenihan",
        "image": _path.joinpath("darragh_lenihan.webp"),
        "age": 1994,
        "height": 187,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.MIDDLESBROUGH,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0.2,
        "squad_status": SquadStatusChoices.IMPORTANT,
        "gk": 1.5,  # Unchanged
        "passing": 6.8,  # Unchanged (Average)
        "vision": 6.0,  # Unchanged (Poor)
        "positioning": 7.5,  # Adjusted from 8.0 (Good)
        "dribbling": 5.0,  # Unchanged (Poor)
        "shooting": 4.5,  # Unchanged (Poor)
        "finishing": 5.0,  # Unchanged (Poor)
        "interceptions": 7.5,  # Adjusted from 8.0 (Good)
        "tackling": 7.8,  # Adjusted from 8.2 (Good)
        "speed": 6.5,  # Unchanged (Average)
        "crossing": 4.5,  # Unchanged (Poor)
        "physicality": 8.0,  # Adjusted from 8.5 (Very good)
        "fitness": 7.5,  # Unchanged (Good)
        "traits": [],
        "form": 7.5,  # Unchanged (Good)
        "value": 4000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Neto Borges",
        "image": _path.joinpath("neto_borges.webp"),
        "age": 1996,
        "height": 183,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.MIDDLESBROUGH,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.LWB],
        "xg": 0.1,
        "squad_status": SquadStatusChoices.IMPORTANT,
        "gk": 1.5,  # Unchanged
        "passing": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "vision": 6.8,  # Unchanged (Average)
        "positioning": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "dribbling": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "shooting": 5.0,  # Unchanged (Poor)
        "finishing": 5.5,  # Unchanged (Poor)
        "interceptions": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "tackling": 7.5,  # Adjusted from 7.8 (Good)
        "speed": 7.5,  # Adjusted from 7.8 (Good)
        "crossing": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "physicality": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "fitness": 7.8,  # Adjusted from 8.0 (Good)
        "traits": [],
        "form": 7.2,  # Unchanged (Slightly above average)
        "value": 3500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Anfernee Dijksteel",
        "image": _path.joinpath("anfernee_dijksteel.webp"),
        "age": 1996,
        "height": 183,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.MIDDLESBROUGH,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.CB],
        "xg": 0.1,
        "squad_status": SquadStatusChoices.SQUAD,
        "gk": 1.5,  # Unchanged
        "passing": 6.5,  # Unchanged (Average)
        "vision": 6.0,  # Unchanged (Poor)
        "positioning": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "dribbling": 7.0,  # Unchanged (Slightly above average)
        "shooting": 4.5,  # Unchanged (Poor)
        "finishing": 4.8,  # Unchanged (Poor)
        "interceptions": 6.8,  # Adjusted from 7.0 (Average)
        "tackling": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "speed": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "crossing": 6.5,  # Unchanged (Average)
        "physicality": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "fitness": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "traits": [],
        "form": 6.8,  # Unchanged (Average)
        "value": 2000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Rav van den Berg",
        "image": _path.joinpath("rav_van_den_berg.webp"),
        "age": 2004,
        "height": 191,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.MIDDLESBROUGH,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0.1,
        "squad_status": SquadStatusChoices.SQUAD,
        "gk": 1.5,  # Unchanged
        "passing": 6.8,  # Adjusted from 7.0 (Average)
        "vision": 6.5,  # Unchanged (Average)
        "positioning": 7.5,  # Adjusted from 7.8 (Good)
        "dribbling": 6.0,  # Unchanged (Poor)
        "shooting": 4.0,  # Unchanged (Poor)
        "finishing": 4.2,  # Unchanged (Poor)
        "interceptions": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "tackling": 7.5,  # Adjusted from 7.8 (Good)
        "speed": 6.8,  # Adjusted from 7.0 (Average)
        "crossing": 5.5,  # Unchanged (Poor)
        "physicality": 7.8,  # Adjusted from 8.0 (Good)
        "fitness": 7.5,  # Adjusted from 7.8 (Good)
        "traits": [],
        "form": 7.0,  # Unchanged (Slightly above average)
        "value": 3000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "George Edmundson",
        "image": _path.joinpath("george_edmundson.webp"),
        "age": 1997,
        "height": 190,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.MIDDLESBROUGH,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0.1,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        "gk": 1.5,  # Unchanged
        "passing": 6.5,  # Unchanged (Average)
        "vision": 6.0,  # Unchanged (Poor)
        "positioning": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "dribbling": 5.5,  # Unchanged (Poor)
        "shooting": 4.0,  # Unchanged (Poor)
        "finishing": 4.5,  # Unchanged (Poor)
        "interceptions": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "tackling": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "speed": 6.5,  # Unchanged (Average)
        "crossing": 5.0,  # Unchanged (Poor)
        "physicality": 7.8,  # Adjusted from 8.0 (Good)
        "fitness": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "traits": [],
        "form": 6.8,  # Unchanged (Average)
        "value": 1500000,
        "transfer_status": TransferStatusChoices.LOAN_LISTED,  # On loan from Ipswich
    },
    # Midfielders
    {
        "full_name": "Hayden Hackney",
        "image": _path.joinpath("hayden_hackney.webp"),
        "age": 2002,
        "height": 178,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM],
        "xg": 0.2,
        "squad_status": SquadStatusChoices.STAR,
        "gk": 1.5,  # Unchanged
        "passing": 7.8,  # Adjusted from 8.2 (Good)
        "vision": 7.5,  # Adjusted from 7.8 (Good)
        "positioning": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "dribbling": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "shooting": 6.5,  # Unchanged (Average)
        "finishing": 6.0,  # Unchanged (Poor)
        "interceptions": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "tackling": 7.5,  # Adjusted from 7.8 (Good)
        "speed": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "crossing": 6.5,  # Unchanged (Average)
        "physicality": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "fitness": 8.2,  # Adjusted from 8.5 (Very good)
        "traits": [],
        "form": 7.8,  # Unchanged (Good)
        "value": 8000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jonny Howson",
        "image": _path.joinpath("jonny_howson.webp"),
        "age": 1988,
        "height": 180,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MIDDLESBROUGH,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM],
        "xg": 0.1,
        "squad_status": SquadStatusChoices.IMPORTANT,
        "gk": 1.5,  # Unchanged
        "passing": 7.5,  # Adjusted from 7.8 (Good)
        "vision": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "positioning": 7.8,  # Adjusted from 8.0 (Good)
        "dribbling": 6.8,  # Unchanged (Average)
        "shooting": 6.0,  # Unchanged (Poor)
        "finishing": 5.5,  # Unchanged (Poor)
        "interceptions": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "tackling": 7.5,  # Adjusted from 7.8 (Good)
        "speed": 6.5,  # Unchanged (Average)
        "crossing": 6.5,  # Unchanged (Average)
        "physicality": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "fitness": 7.8,  # Adjusted from 8.0 (Good)
        "traits": [],
        "form": 7.5,  # Unchanged (Good)
        "value": 1000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Dan Barlaser",
        "image": _path.joinpath("dan_barlaser.webp"),
        "age": 1997,
        "height": 184,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.MIDDLESBROUGH,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM],
        "xg": 0.1,
        "squad_status": SquadStatusChoices.SQUAD,
        "gk": 1.5,  # Unchanged
        "passing": 7.8,  # Adjusted from 8.0 (Good)
        "vision": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "positioning": 6.8,  # Adjusted from 7.0 (Average)
        "dribbling": 6.5,  # Unchanged (Average)
        "shooting": 6.0,  # Unchanged (Poor)
        "finishing": 5.5,  # Unchanged (Poor)
        "interceptions": 6.5,  # Unchanged (Average)
        "tackling": 6.8,  # Unchanged (Average)
        "speed": 6.8,  # Unchanged (Average)
        "crossing": 6.8,  # Adjusted from 7.0 (Average)
        "physicality": 7.0,  # Unchanged (Slightly above average)
        "fitness": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "traits": [],
        "form": 6.8,  # Unchanged (Average)
        "value": 2500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Finn Azaz",
        "image": _path.joinpath("finn_azaz.webp"),
        "age": 2000,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.MIDDLESBROUGH,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.CM],
        "xg": 0.3,
        "squad_status": SquadStatusChoices.STAR,
        "gk": 1.5,  # Unchanged
        "passing": 7.8,  # Adjusted from 8.0 (Good)
        "vision": 8.0,  # Adjusted from 8.2 (Very good)
        "positioning": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "dribbling": 7.5,  # Adjusted from 7.8 (Good)
        "shooting": 7.0,  # Unchanged (Slightly above average)
        "finishing": 7.2,  # Unchanged (Slightly above average)
        "interceptions": 5.5,  # Unchanged (Poor)
        "tackling": 5.0,  # Unchanged (Poor)
        "speed": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "crossing": 6.8,  # Adjusted from 7.0 (Average)
        "physicality": 7.0,  # Unchanged (Slightly above average)
        "fitness": 7.8,  # Adjusted from 8.0 (Good)
        "traits": [],
        "form": 7.8,  # Unchanged (Good)
        "value": 7000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Aidan Morris",
        "image": _path.joinpath("aidan_morris.webp"),
        "age": 2001,
        "height": 175,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.MIDDLESBROUGH,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM],
        "xg": 0.2,
        "squad_status": SquadStatusChoices.IMPORTANT,
        "gk": 1.5,  # Unchanged
        "passing": 7.5,  # Adjusted from 7.8 (Good)
        "vision": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "positioning": 7.5,  # Adjusted from 7.8 (Good)
        "dribbling": 7.0,  # Unchanged (Slightly above average)
        "shooting": 6.5,  # Unchanged (Average)
        "finishing": 6.0,  # Unchanged (Poor)
        "interceptions": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "tackling": 7.5,  # Adjusted from 7.8 (Good)
        "speed": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "crossing": 6.5,  # Unchanged (Average)
        "physicality": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "fitness": 8.0,  # Adjusted from 8.2 (Very good)
        "traits": [],
        "form": 7.5,  # Unchanged (Good)
        "value": 5000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Riley McGree",
        "image": _path.joinpath("riley_mcgree.webp"),
        "age": 1998,
        "height": 178,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.MIDDLESBROUGH,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.LW],
        "xg": 0.2,
        "squad_status": SquadStatusChoices.SQUAD,
        "gk": 1.5,  # Unchanged
        "passing": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "vision": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "positioning": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "dribbling": 7.5,  # Adjusted from 7.8 (Good)
        "shooting": 6.8,  # Adjusted from 7.0 (Average)
        "finishing": 6.8,  # Unchanged (Average)
        "interceptions": 5.5,  # Unchanged (Poor)
        "tackling": 5.5,  # Unchanged (Poor)
        "speed": 7.5,  # Adjusted from 7.8 (Good)
        "crossing": 6.8,  # Adjusted from 7.0 (Average)
        "physicality": 7.0,  # Unchanged (Slightly above average)
        "fitness": 7.5,  # Adjusted from 7.8 (Good)
        "traits": [],
        "form": 7.2,  # Unchanged (Slightly above average)
        "value": 4000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Law McCabe",
        "image": _path.joinpath("law_mccabe.jpg"),
        "age": 2006,
        "height": 177,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.MIDDLESBROUGH,
        "position": PositionChoices.CM,
        "alt_position": [],
        "xg": 0.1,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        "gk": 1.5,  # Unchanged
        "passing": 6.8,  # Adjusted from 7.0 (Average)
        "vision": 6.8,  # Unchanged (Average)
        "positioning": 6.5,  # Adjusted from 6.8 (Average)
        "dribbling": 6.8,  # Adjusted from 7.0 (Average)
        "shooting": 6.0,  # Unchanged (Poor)
        "finishing": 5.8,  # Unchanged (Poor)
        "interceptions": 6.5,  # Unchanged (Average)
        "tackling": 6.5,  # Adjusted from 6.8 (Average)
        "speed": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "crossing": 6.0,  # Unchanged (Poor)
        "physicality": 6.5,  # Adjusted from 6.8 (Average)
        "fitness": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "traits": [],
        "form": 6.5,  # Unchanged (Average)
        "value": 1000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    # Forwards
    {
        "full_name": "Morgan Whittaker",
        "image": _path.joinpath("morgan_whittaker.webp"),
        "age": 2001,
        "height": 183,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.MIDDLESBROUGH,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.ST],
        "xg": 0.4,
        "squad_status": SquadStatusChoices.STAR,
        "gk": 1.5,  # Unchanged
        "passing": 7.0,  # Unchanged (Slightly above average)
        "vision": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "positioning": 7.5,  # Adjusted from 7.8 (Good)
        "dribbling": 7.8,  # Adjusted from 8.0 (Good)
        "shooting": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "finishing": 7.5,  # Adjusted from 7.8 (Good)
        "interceptions": 4.5,  # Unchanged (Poor)
        "tackling": 4.0,  # Unchanged (Poor)
        "speed": 7.5,  # Adjusted from 7.8 (Good)
        "crossing": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "physicality": 7.0,  # Unchanged (Slightly above average)
        "fitness": 7.8,  # Adjusted from 8.0 (Good)
        "traits": [],
        "form": 7.8,  # Unchanged (Good)
        "value": 8000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Ben Doak",
        "image": _path.joinpath("ben_doak.webp"),
        "age": 2005,
        "height": 173,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.MIDDLESBROUGH,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.LW],
        "xg": 0.3,
        "squad_status": SquadStatusChoices.SQUAD,
        "gk": 1.5,  # Unchanged
        "passing": 6.8,  # Adjusted from 7.0 (Average)
        "vision": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "positioning": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "dribbling": 8.2,  # Adjusted from 8.5 (Very good)
        "shooting": 6.5,  # Unchanged (Average)
        "finishing": 6.8,  # Unchanged (Average)
        "interceptions": 4.5,  # Unchanged (Poor)
        "tackling": 4.0,  # Unchanged (Poor)
        "speed": 8.2,  # Adjusted from 8.5 (Very good)
        "crossing": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "physicality": 6.8,  # Unchanged (Average)
        "fitness": 7.5,  # Adjusted from 7.8 (Good)
        "traits": [],
        "form": 7.5,  # Unchanged (Good)
        "value": 4000000,
        "transfer_status": TransferStatusChoices.LOAN_LISTED,
    },
    {
        "full_name": "Josh Coburn",
        "image": _path.joinpath("josh_coburn.webp"),
        "age": 2002,
        "height": 193,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.MIDDLESBROUGH,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0.2,
        "squad_status": SquadStatusChoices.SQUAD,
        "gk": 1.5,  # Unchanged
        "passing": 6.0,  # Unchanged (Poor)
        "vision": 6.0,  # Unchanged (Poor)
        "positioning": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "dribbling": 6.5,  # Unchanged (Average)
        "shooting": 6.8,  # Adjusted from 7.0 (Average)
        "finishing": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "interceptions": 4.0,  # Unchanged (Poor)
        "tackling": 3.5,  # Unchanged (Poor)
        "speed": 6.8,  # Adjusted from 7.0 (Average)
        "crossing": 5.5,  # Unchanged (Poor)
        "physicality": 7.8,  # Adjusted from 8.0 (Good)
        "fitness": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "traits": [],
        "form": 6.8,  # Unchanged (Average)
        "value": 3000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Delano Burgzorg",
        "image": _path.joinpath("delano_burgzorg.webp"),
        "age": 1998,
        "height": 186,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.MIDDLESBROUGH,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.ST],
        "xg": 0.3,
        "squad_status": SquadStatusChoices.SQUAD,
        "gk": 1.5,  # Unchanged
        "passing": 6.8,  # Unchanged (Average)
        "vision": 7.0,  # Unchanged (Slightly above average)
        "positioning": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "dribbling": 7.5,  # Adjusted from 7.8 (Good)
        "shooting": 6.8,  # Adjusted from 7.0 (Average)
        "finishing": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "interceptions": 4.5,  # Unchanged (Poor)
        "tackling": 4.0,  # Unchanged (Poor)
        "speed": 7.8,  # Adjusted from 8.0 (Good)
        "crossing": 6.8,  # Unchanged (Average)
        "physicality": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "fitness": 7.5,  # Adjusted from 7.8 (Good)
        "traits": [],
        "form": 7.2,  # Unchanged (Slightly above average)
        "value": 3500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Tommy Conway",
        "image": _path.joinpath("tommy_conway.webp"),
        "age": 2002,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.MIDDLESBROUGH,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0.3,
        "squad_status": SquadStatusChoices.SQUAD,
        "gk": 1.5,  # Unchanged
        "passing": 6.5,  # Unchanged (Average)
        "vision": 6.5,  # Unchanged (Average)
        "positioning": 7.5,  # Adjusted from 7.8 (Good)
        "dribbling": 6.8,  # Adjusted from 7.0 (Average)
        "shooting": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "finishing": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "interceptions": 4.0,  # Unchanged (Poor)
        "tackling": 3.5,  # Unchanged (Poor)
        "speed": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "crossing": 6.0,  # Unchanged (Poor)
        "physicality": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "fitness": 7.5,  # Adjusted from 7.8 (Good)
        "traits": [],
        "form": 7.0,  # Unchanged (Slightly above average)
        "value": 4000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },

    {
        "full_name": "Will Lankshear",
        "image": _path.joinpath("lankshear.webp"),
        "age": 2005,
        "height": 189,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.MIDDLESBROUGH,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0.3,
        "squad_status": SquadStatusChoices.SQUAD,
        "gk": 1.5,  # Unchanged
        "passing": 7.4,  # Unchanged (Average)
        "vision": 6.2,  # Unchanged (Average)
        "positioning": 7.9,  # Adjusted from 7.8 (Good)
        "dribbling": 7.5,  # Adjusted from 7.0 (Average)
        "shooting": 7.8,  # Adjusted from 7.2 (Slightly above average)
        "finishing": 8.1,  # Adjusted from 7.5 (Slightly above average)
        "interceptions": 4.0,  # Unchanged (Poor)
        "tackling": 3.5,  # Unchanged (Poor)
        "speed": 7.7,  # Adjusted from 7.5 (Slightly above average)
        "crossing": 6.4,  # Unchanged (Poor)
        "physicality": 7.8,  # Adjusted from 7.5 (Slightly above average)
        "fitness": 7.5,  # Adjusted from 7.8 (Good)
        "traits": [],
        "form": 7.0,  # Unchanged (Slightly above average)
        "value": 4000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Micah Hamilton",
        "image": _path.joinpath("micah_hamilton.webp"),
        "age": 2003,
        "height": 177,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.MIDDLESBROUGH,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.RW],
        "xg": 0.2,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        "gk": 1.5,  # Unchanged
        "passing": 6.8,  # Unchanged (Average)
        "vision": 7.0,  # Unchanged (Slightly above average)
        "positioning": 6.8,  # Adjusted from 7.0 (Average)
        "dribbling": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "shooting": 6.5,  # Unchanged (Average)
        "finishing": 6.8,  # Unchanged (Average)
        "interceptions": 4.5,  # Unchanged (Poor)
        "tackling": 4.0,  # Unchanged (Poor)
        "speed": 7.5,  # Adjusted from 7.8 (Good)
        "crossing": 6.5,  # Unchanged (Average)
        "physicality": 6.8,  # Unchanged (Average)
        "fitness": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "traits": [],
        "form": 6.8,  # Unchanged (Average)
        "value": 2000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Alex Gilbert",
        "image": _path.joinpath("alex_gilbert.webp"),
        "age": 2001,
        "height": 183,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.MIDDLESBROUGH,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.ST],
        "xg": 0.1,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        "gk": 1.5,  # Unchanged
        "passing": 6.8,  # Adjusted from 7.0 (Average)
        "vision": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "positioning": 6.5,  # Adjusted from 6.8 (Average)
        "dribbling": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "shooting": 6.5,  # Unchanged (Average)
        "finishing": 6.5,  # Unchanged (Average)
        "interceptions": 4.5,  # Unchanged (Poor)
        "tackling": 4.0,  # Unchanged (Poor)
        "speed": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "crossing": 6.5,  # Unchanged (Average)
        "physicality": 6.5,  # Unchanged (Average)
        "fitness": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "traits": [],
        "form": 6.5,  # Unchanged (Average)
        "value": 1500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
]
