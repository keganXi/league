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

from django.db.models.functions.text import Left

from clubs.models import ChampionshipChoices as Clubs
from clubs.models import PremierLeagueChoices as PremClubs
from players.models import (
    FootChoices,
    MoraleChoices,
    PositionChoices,
    SquadStatusChoices,
    TraitChoices,
    TransferStatusChoices,
)

_path = Path("players/static/players/images/championship/ipswich/")


PLAYERS = [
    # Goalkeepers
    {
        "full_name": "Arijanet Muric",
        "image": _path.joinpath("arijanet_muric.webp"),
        "age": 1998,
        "height": 198,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.IPSWICH_TOWN,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.STAR,
        "gk": 7.5,  # Adjusted from 8.5 (Good, not elite)
        "passing": 7.0,  # Unchanged (Slightly above average)
        "vision": 6.5,  # Adjusted from 6.5 (Average)
        "positioning": 7.5,  # Adjusted from 8.2 (Good)
        "dribbling": 2.0,  # Unchanged (Irrelevant for GK)
        "shooting": 1.5,  # Unchanged (Irrelevant for GK)
        "finishing": 1.0,  # Unchanged (Irrelevant for GK)
        "interceptions": 2.5,  # Unchanged (Irrelevant for GK)
        "tackling": 2.0,  # Unchanged (Irrelevant for GK)
        "speed": 6.5,  # Adjusted from 6.8 (Average)
        "crossing": 2.0,  # Unchanged (Irrelevant for GK)
        "physicality": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "fitness": 8.0,  # Adjusted from 8.0 (Very good)
        "traits": [],
        "form": 7.8,  # Unchanged (Good)
        "value": 6000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Christian Walton",
        "image": _path.joinpath("christian_walton.webp"),
        "age": 1995,
        "height": 196,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.IPSWICH_TOWN,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.SQUAD,
        "gk": 6.8,  # Adjusted from 7.5 (Average)
        "passing": 6.5,  # Unchanged (Average)
        "vision": 6.0,  # Unchanged (Poor)
        "positioning": 6.8,  # Adjusted from 7.2 (Average)
        "dribbling": 1.8,  # Unchanged
        "shooting": 1.0,  # Unchanged
        "finishing": 1.0,  # Unchanged
        "interceptions": 2.0,  # Unchanged
        "tackling": 1.8,  # Unchanged
        "speed": 6.0,  # Unchanged (Poor)
        "crossing": 1.5,  # Unchanged
        "physicality": 6.8,  # Adjusted from 7.0 (Average)
        "fitness": 7.5,  # Unchanged (Good)
        "traits": [],
        "form": 6.8,  # Unchanged (Average)
        "value": 1000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Cieran Slicker",
        "image": _path.joinpath("cieran_slicker.webp"),
        "age": 2002,
        "height": 188,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.IPSWICH_TOWN,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        "gk": 6.5,  # Adjusted from 7.0 (Average)
        "passing": 6.2,  # Unchanged (Poor)
        "vision": 5.8,  # Unchanged (Poor)
        "positioning": 6.5,  # Adjusted from 6.8 (Average)
        "dribbling": 1.5,  # Unchanged
        "shooting": 1.0,  # Unchanged
        "finishing": 1.0,  # Unchanged
        "interceptions": 2.0,  # Unchanged
        "tackling": 1.5,  # Unchanged
        "speed": 6.0,  # Unchanged (Poor)
        "crossing": 1.5,  # Unchanged
        "physicality": 6.5,  # Adjusted from 6.8 (Average)
        "fitness": 7.2,  # Unchanged (Slightly above average)
        "traits": [],
        "form": 6.5,  # Unchanged (Average)
        "value": 800000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    # Defenders
    {
        "full_name": "Leif Davis",
        "image": _path.joinpath("leif_davis.webp"),
        "age": 2000,
        "height": 177,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.IPSWICH_TOWN,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.LWB],
        "xg": 0.2,
        "squad_status": SquadStatusChoices.STAR,
        "gk": 1.5,  # Unchanged
        "passing": 7.5,  # Adjusted from 8.2 (Good)
        "vision": 7.2,  # Adjusted from 7.8 (Slightly above average)
        "positioning": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "dribbling": 7.5,  # Unchanged (Good)
        "shooting": 6.0,  # Unchanged (Poor)
        "finishing": 5.5,  # Unchanged (Poor)
        "interceptions": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "tackling": 7.2,  # Adjusted from 7.8 (Slightly above average)
        "speed": 7.5,  # Adjusted from 8.0 (Good)
        "crossing": 8.0,  # Adjusted from 8.5 (Very good)
        "physicality": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "fitness": 8.0,  # Adjusted from 8.2 (Very good)
        "traits": [],
        "form": 8.0,  # Unchanged (Very good)
        "value": 10000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Luke Woolfenden",
        "image": _path.joinpath("luke_woolfenden.webp"),
        "age": 1998,
        "height": 193,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.IPSWICH_TOWN,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0.1,
        "squad_status": SquadStatusChoices.STAR,
        "gk": 1.5,  # Unchanged
        "passing": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "vision": 6.5,  # Adjusted from 6.8 (Average)
        "positioning": 7.8,  # Adjusted from 8.2 (Good)
        "dribbling": 6.0,  # Unchanged (Poor)
        "shooting": 4.5,  # Unchanged (Poor)
        "finishing": 4.8,  # Unchanged (Poor)
        "interceptions": 7.5,  # Adjusted from 8.0 (Good)
        "tackling": 7.5,  # Adjusted from 8.2 (Good)
        "speed": 6.8,  # Adjusted from 7.0 (Average)
        "crossing": 5.5,  # Unchanged (Poor)
        "physicality": 7.8,  # Adjusted from 8.0 (Good)
        "fitness": 7.8,  # Adjusted from 8.0 (Good)
        "traits": [],
        "form": 7.8,  # Unchanged (Good)
        "value": 7000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jacob Greaves",
        "image": _path.joinpath("jacob_greaves.webp"),
        "age": 2000,
        "height": 193,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.IPSWICH_TOWN,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0.2,
        "squad_status": SquadStatusChoices.IMPORTANT,
        "gk": 1.5,  # Unchanged
        "passing": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "vision": 6.5,  # Unchanged (Average)
        "positioning": 7.5,  # Adjusted from 8.0 (Good)
        "dribbling": 6.0,  # Unchanged (Poor)
        "shooting": 5.0,  # Unchanged (Poor)
        "finishing": 5.2,  # Unchanged (Poor)
        "interceptions": 7.2,  # Adjusted from 7.8 (Slightly above average)
        "tackling": 7.2,  # Adjusted from 8.0 (Slightly above average)
        "speed": 6.8,  # Unchanged (Average)
        "crossing": 5.0,  # Unchanged (Poor)
        "physicality": 7.8,  # Adjusted from 8.2 (Good)
        "fitness": 7.5,  # Adjusted from 7.8 (Good)
        "traits": [],
        "form": 7.5,  # Unchanged (Good)
        "value": 8000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Dara O'Shea",
        "image": _path.joinpath("dara_oshea.webp"),
        "age": 1999,
        "height": 188,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.IPSWICH_TOWN,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.RB],
        "xg": 0.2,
        "squad_status": SquadStatusChoices.IMPORTANT,
        "gk": 1.5,  # Unchanged
        "passing": 6.8,  # Adjusted from 7.0 (Average)
        "vision": 6.5,  # Unchanged (Average)
        "positioning": 7.2,  # Adjusted from 7.8 (Slightly above average)
        "dribbling": 6.0,  # Unchanged (Poor)
        "shooting": 5.0,  # Unchanged (Poor)
        "finishing": 5.5,  # Unchanged (Poor)
        "interceptions": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "tackling": 7.2,  # Adjusted from 7.8 (Slightly above average)
        "speed": 6.8,  # Adjusted from 7.0 (Average)
        "crossing": 6.0,  # Unchanged (Poor)
        "physicality": 7.5,  # Adjusted from 8.0 (Good)
        "fitness": 7.5,  # Adjusted from 7.8 (Good)
        "traits": [],
        "form": 7.5,  # Unchanged (Good)
        "value": 7000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Conor Townsend",
        "image": _path.joinpath("conor_townsend.webp"),
        "age": 1993,
        "height": 180,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.IPSWICH_TOWN,
        "position": PositionChoices.LB,
        "alt_position": [],
        "xg": 0.1,
        "squad_status": SquadStatusChoices.SQUAD,
        "gk": 1.5,  # Unchanged
        "passing": 6.8,  # Adjusted from 7.0 (Average)
        "vision": 6.5,  # Unchanged (Average)
        "positioning": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "dribbling": 6.5,  # Unchanged (Average)
        "shooting": 5.0,  # Unchanged (Poor)
        "finishing": 5.0,  # Unchanged (Poor)
        "interceptions": 6.8,  # Adjusted from 7.0 (Average)
        "tackling": 7.0,  # Adjusted from 7.5 (Slightly above average)
        "speed": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "crossing": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "physicality": 7.0,  # Unchanged (Slightly above average)
        "fitness": 7.5,  # Unchanged (Good)
        "traits": [],
        "form": 6.8,  # Unchanged (Average)
        "value": 2000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Axel Tuanzebe",
        "image": _path.joinpath("axel_tuanzebe.webp"),
        "age": 1997,
        "height": 186,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.IPSWICH_TOWN,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.RB],
        "xg": 0.1,
        "squad_status": SquadStatusChoices.SQUAD,
        "gk": 1.5,  # Unchanged
        "passing": 6.8,  # Adjusted from 7.0 (Average)
        "vision": 6.5,  # Unchanged (Average)
        "positioning": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "dribbling": 6.5,  # Unchanged (Average)
        "shooting": 4.5,  # Unchanged (Poor)
        "finishing": 4.8,  # Unchanged (Poor)
        "interceptions": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "tackling": 7.5,  # Adjusted from 7.8 (Good)
        "speed": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "crossing": 6.0,  # Unchanged (Poor)
        "physicality": 7.5,  # Adjusted from 7.8 (Good)
        "fitness": 7.5,  # Unchanged (Good)
        "traits": [],
        "form": 7.0,  # Unchanged (Slightly above average)
        "value": 3000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Cameron Burgess",
        "image": _path.joinpath("cameron_burgess.webp"),
        "age": 1995,
        "height": 194,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.IPSWICH_TOWN,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0.1,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        "gk": 1.5,  # Unchanged
        "passing": 6.5,  # Adjusted from 6.8 (Average)
        "vision": 6.0,  # Unchanged (Poor)
        "positioning": 7.0,  # Adjusted from 7.5 (Slightly above average)
        "dribbling": 5.5,  # Unchanged (Poor)
        "shooting": 4.0,  # Unchanged (Poor)
        "finishing": 4.5,  # Unchanged (Poor)
        "interceptions": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "tackling": 7.0,  # Adjusted from 7.5 (Slightly above average)
        "speed": 6.5,  # Unchanged (Average)
        "crossing": 5.0,  # Unchanged (Poor)
        "physicality": 7.5,  # Adjusted from 8.0 (Good)
        "fitness": 7.5,  # Unchanged (Good)
        "traits": [],
        "form": 6.8,  # Unchanged (Average)
        "value": 1500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    # Midfielders
    {
        "full_name": "Sam Morsy",
        "image": _path.joinpath("sam_morsy.webp"),
        "age": 1991,
        "height": 175,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.IPSWICH_TOWN,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM],
        "xg": 0.2,
        "squad_status": SquadStatusChoices.STAR,
        "gk": 1.5,  # Unchanged
        "passing": 7.5,  # Adjusted from 8.0 (Good)
        "vision": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "positioning": 7.8,  # Adjusted from 8.0 (Good)
        "dribbling": 7.0,  # Unchanged (Slightly above average)
        "shooting": 6.5,  # Unchanged (Average)
        "finishing": 6.0,  # Unchanged (Poor)
        "interceptions": 7.5,  # Adjusted from 7.8 (Good)
        "tackling": 7.8,  # Adjusted from 8.2 (Good)
        "speed": 7.0,  # Unchanged (Slightly above average)
        "crossing": 6.5,  # Unchanged (Average)
        "physicality": 7.8,  # Adjusted from 8.0 (Good)
        "fitness": 8.2,  # Adjusted from 8.5 (Very good)
        "traits": [],
        "form": 7.8,  # Unchanged (Good)
        "value": 4000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Kalvin Phillips",
        "image": _path.joinpath("kalvin_phillips.webp"),
        "age": 1995,
        "height": 178,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.IPSWICH_TOWN,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM],
        "xg": 0.1,
        "squad_status": SquadStatusChoices.IMPORTANT,
        "gk": 1.5,  # Unchanged
        "passing": 7.8,  # Adjusted from 8.0 (Good)
        "vision": 7.0,  # Adjusted from 7.5 (Slightly above average)
        "positioning": 7.5,  # Adjusted from 7.8 (Good)
        "dribbling": 7.0,  # Unchanged (Slightly above average)
        "shooting": 6.5,  # Unchanged (Average)
        "finishing": 5.5,  # Unchanged (Poor)
        "interceptions": 7.5,  # Adjusted from 7.8 (Good)
        "tackling": 7.5,  # Adjusted from 8.0 (Good)
        "speed": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "crossing": 6.5,  # Unchanged (Average)
        "physicality": 7.5,  # Adjusted from 8.0 (Good)
        "fitness": 7.5,  # Adjusted from 7.8 (Good)
        "traits": [],
        "form": 7.5,  # Unchanged (Good)
        "value": 6000000,
        "transfer_status": TransferStatusChoices.LOAN_LISTED,
    },
    {
        "full_name": "Jens Cajuste",
        "image": _path.joinpath("jens_cajuste.webp"),
        "age": 1999,
        "height": 188,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.IPSWICH_TOWN,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM],
        "xg": 0.2,
        "squad_status": SquadStatusChoices.IMPORTANT,
        "gk": 1.5,  # Unchanged
        "passing": 7.5,  # Adjusted from 7.8 (Good)
        "vision": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "positioning": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "dribbling": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "shooting": 6.5,  # Unchanged (Average)
        "finishing": 6.0,  # Unchanged (Poor)
        "interceptions": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "tackling": 7.2,  # Adjusted from 7.8 (Slightly above average)
        "speed": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "crossing": 6.5,  # Unchanged (Average)
        "physicality": 7.5,  # Adjusted from 8.0 (Good)
        "fitness": 7.8,  # Adjusted from 8.0 (Good)
        "traits": [],
        "form": 7.5,  # Unchanged (Good)
        "value": 5000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Massimo Luongo",
        "image": _path.joinpath("massimo_luongo.webp"),
        "age": 1992,
        "height": 176,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.IPSWICH_TOWN,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM],
        "xg": 0.1,
        "squad_status": SquadStatusChoices.SQUAD,
        "gk": 1.5,  # Unchanged
        "passing": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "vision": 6.8,  # Adjusted from 7.0 (Average)
        "positioning": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "dribbling": 7.0,  # Unchanged (Slightly above average)
        "shooting": 6.0,  # Unchanged (Poor)
        "finishing": 5.8,  # Unchanged (Poor)
        "interceptions": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "tackling": 7.0,  # Adjusted from 7.5 (Slightly above average)
        "speed": 6.8,  # Adjusted from 7.0 (Average)
        "crossing": 6.0,  # Unchanged (Poor)
        "physicality": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "fitness": 7.5,  # Adjusted from 7.8 (Good)
        "traits": [],
        "form": 7.0,  # Unchanged (Slightly above average)
        "value": 2000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jack Taylor",
        "image": _path.joinpath("jack_taylor.webp"),
        "age": 1998,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.IPSWICH_TOWN,
        "position": PositionChoices.CM,
        "alt_position": [],
        "xg": 0.2,
        "squad_status": SquadStatusChoices.SQUAD,
        "gk": 1.5,  # Unchanged
        "passing": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "vision": 6.8,  # Adjusted from 7.0 (Average)
        "positioning": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "dribbling": 6.8,  # Unchanged (Average)
        "shooting": 6.2,  # Adjusted from 6.5 (Poor)
        "finishing": 6.0,  # Adjusted from 6.2 (Poor)
        "interceptions": 6.8,  # Adjusted from 7.0 (Average)
        "tackling": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "speed": 6.8,  # Adjusted from 7.0 (Average)
        "crossing": 6.0,  # Unchanged (Poor)
        "physicality": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "fitness": 7.5,  # Adjusted from 7.8 (Good)
        "traits": [],
        "form": 6.8,  # Unchanged (Average)
        "value": 2500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Omari Hutchinson",
        "image": _path.joinpath("omari_hutchinson.webp"),
        "age": 2003,
        "height": 174,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.IPSWICH_TOWN,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.RW],
        "xg": 0.4,
        "squad_status": SquadStatusChoices.STAR,
        "gk": 1.5,  # Unchanged
        "passing": 7.5,  # Adjusted from 8.0 (Good)
        "vision": 8.0,  # Adjusted from 8.2 (Very good)
        "positioning": 7.5,  # Adjusted from 7.8 (Good)
        "dribbling": 8.2,  # Adjusted from 8.5 (Very good)
        "shooting": 7.5,  # Unchanged (Good)
        "finishing": 7.8,  # Unchanged (Good)
        "interceptions": 5.0,  # Unchanged (Poor)
        "tackling": 4.5,  # Unchanged (Poor)
        "speed": 7.8,  # Adjusted from 8.0 (Good)
        "crossing": 7.5,  # Unchanged (Good)
        "physicality": 7.0,  # Unchanged (Slightly above average)
        "fitness": 8.0,  # Unchanged (Very good)
        "traits": [],
        "form": 8.2,  # Unchanged (Very good)
        "value": 20000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    # Forwards
    {
        "full_name": "Liam Delap",
        "image": _path.joinpath("liam_delap.webp"),
        "age": 2003,
        "height": 186,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": PremClubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0.6,
        "squad_status": SquadStatusChoices.STAR,
        "gk": 1.5,  # Unchanged
        "passing": 7.3,  # Adjusted from 6.8 (Average)
        "vision": 7.0,  # Unchanged (Slightly above average)
        "positioning": 7.6,  # Adjusted from 8.2 (Very good)
        "dribbling": 7.5,  # Adjusted from 7.8 (Good)
        "shooting": 7.7,  # Adjusted from 8.2 (Very good)
        "finishing": 8.1,  # Adjusted from 8.5 (Very good)
        "interceptions": 4.0,  # Unchanged (Poor)
        "tackling": 3.5,  # Unchanged (Poor)
        "speed": 7.8,  # Adjusted from 8.0 (Good)
        "crossing": 6.0,  # Unchanged (Poor)
        "physicality": 8.0,  # Adjusted from 8.2 (Very good)
        "fitness": 8.0,  # Adjusted from 8.2 (Very good)
        "traits": [],
        "form": 8.5,  # Unchanged (Elite good)
        "value": 15000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Sammie Szmodics",
        "image": _path.joinpath("sammie_szmodics.webp"),
        "age": 1995,
        "height": 168,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.IPSWICH_TOWN,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.ST],
        "xg": 0.4,
        "squad_status": SquadStatusChoices.IMPORTANT,
        "gk": 1.5,  # Unchanged
        "passing": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "vision": 7.5,  # Adjusted from 7.8 (Good)
        "positioning": 7.8,  # Adjusted from 8.0 (Good)
        "dribbling": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "shooting": 7.5,  # Adjusted from 7.8 (Good)
        "finishing": 7.5,  # Adjusted from 8.0 (Good)
        "interceptions": 5.0,  # Unchanged (Poor)
        "tackling": 4.5,  # Unchanged (Poor)
        "speed": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "crossing": 6.8,  # Unchanged (Average)
        "physicality": 7.0,  # Unchanged (Slightly above average)
        "fitness": 7.8,  # Adjusted from 8.0 (Good)
        "traits": [],
        "form": 7.8,  # Unchanged (Good)
        "value": 9000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Wes Burns",
        "image": _path.joinpath("wes_burns.webp"),
        "age": 1994,
        "height": 173,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.IPSWICH_TOWN,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.RWB],
        "xg": 0.3,
        "squad_status": SquadStatusChoices.IMPORTANT,
        "gk": 1.5,  # Unchanged
        "passing": 7.0,  # Unchanged (Slightly above average)
        "vision": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "positioning": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "dribbling": 7.5,  # Adjusted from 7.8 (Good)
        "shooting": 6.8,  # Adjusted from 7.0 (Average)
        "finishing": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "interceptions": 5.5,  # Unchanged (Poor)
        "tackling": 6.0,  # Unchanged (Poor)
        "speed": 8.0,  # Adjusted from 8.2 (Very good)
        "crossing": 7.5,  # Adjusted from 7.8 (Good)
        "physicality": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "fitness": 7.8,  # Adjusted from 8.0 (Good)
        "traits": [],
        "form": 7.5,  # Unchanged (Good)
        "value": 4000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Nathan Broadhead",
        "image": _path.joinpath("nathan_broadhead.webp"),
        "age": 1998,
        "height": 178,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.IPSWICH_TOWN,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.ST],
        "xg": 0.3,
        "squad_status": SquadStatusChoices.SQUAD,
        "gk": 1.5,  # Unchanged
        "passing": 7.0,  # Unchanged (Slightly above average)
        "vision": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "positioning": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "dribbling": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "shooting": 6.8,  # Adjusted from 7.0 (Average)
        "finishing": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "interceptions": 4.5,  # Unchanged (Poor)
        "tackling": 4.0,  # Unchanged (Poor)
        "speed": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "crossing": 7.0,  # Unchanged (Slightly above average)
        "physicality": 7.0,  # Unchanged (Slightly above average)
        "fitness": 7.5,  # Adjusted from 7.8 (Good)
        "traits": [],
        "form": 7.2,  # Unchanged (Slightly above average)
        "value": 3500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Conor Chaplin",
        "image": _path.joinpath("conor_chaplin.webp"),
        "age": 1997,
        "height": 168,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.IPSWICH_TOWN,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.CAM],
        "xg": 0.3,
        "squad_status": SquadStatusChoices.SQUAD,
        "gk": 1.5,  # Unchanged
        "passing": 7.0,  # Unchanged (Slightly above average)
        "vision": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "positioning": 7.5,  # Adjusted from 7.8 (Good)
        "dribbling": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "shooting": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "finishing": 7.5,  # Adjusted from 7.8 (Good)
        "interceptions": 4.5,  # Unchanged (Poor)
        "tackling": 4.0,  # Unchanged (Poor)
        "speed": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "crossing": 6.5,  # Unchanged (Average)
        "physicality": 6.8,  # Unchanged (Average)
        "fitness": 7.5,  # Adjusted from 7.8 (Good)
        "traits": [],
        "form": 7.2,  # Unchanged (Slightly above average)
        "value": 4000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "George Hirst",
        "image": _path.joinpath("george_hirst.webp"),
        "age": 1999,
        "height": 191,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.IPSWICH_TOWN,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0.2,
        "squad_status": SquadStatusChoices.SQUAD,
        "gk": 1.5,  # Unchanged
        "passing": 6.5,  # Unchanged (Average)
        "vision": 6.5,  # Unchanged (Average)
        "positioning": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "dribbling": 6.8,  # Unchanged (Average)
        "shooting": 6.8,  # Adjusted from 7.0 (Average)
        "finishing": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "interceptions": 4.0,  # Unchanged (Poor)
        "tackling": 3.5,  # Unchanged (Poor)
        "speed": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "crossing": 5.5,  # Unchanged (Poor)
        "physicality": 7.5,  # Adjusted from 8.0 (Good)
        "fitness": 7.5,  # Unchanged (Good)
        "traits": [],
        "form": 6.8,  # Unchanged (Average)
        "value": 3000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Chiedozie Ogbene",
        "image": _path.joinpath("chiedozie_ogbene.webp"),
        "age": 1997,
        "height": 181,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.IPSWICH_TOWN,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.LW],
        "xg": 0.3,
        "squad_status": SquadStatusChoices.SQUAD,
        "gk": 1.5,  # Unchanged
        "passing": 6.8,  # Unchanged (Average)
        "vision": 7.0,  # Unchanged (Slightly above average)
        "positioning": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "dribbling": 7.5,  # Adjusted from 7.8 (Good)
        "shooting": 6.8,  # Adjusted from 7.0 (Average)
        "finishing": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "interceptions": 5.0,  # Unchanged (Poor)
        "tackling": 4.5,  # Unchanged (Poor)
        "speed": 8.2,  # Adjusted from 8.5 (Very good)
        "crossing": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "physicality": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "fitness": 7.8,  # Adjusted from 8.0 (Good)
        "traits": [],
        "form": 7.5,  # Unchanged (Good)
        "value": 5000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Ali Al-Hamadi",
        "image": _path.joinpath("ali_al_hamadi.webp"),
        "age": 2002,
        "height": 187,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.IPSWICH_TOWN,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0.2,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        "gk": 1.5,  # Unchanged
        "passing": 6.5,  # Unchanged (Average)
        "vision": 6.5,  # Unchanged (Average)
        "positioning": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "dribbling": 6.8,  # Adjusted from 7.0 (Average)
        "shooting": 6.8,  # Adjusted from 7.0 (Average)
        "finishing": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "interceptions": 4.0,  # Unchanged (Poor)
        "tackling": 3.5,  # Unchanged (Poor)
        "speed": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "crossing": 5.5,  # Unchanged (Poor)
        "physicality": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "fitness": 7.5,  # Unchanged (Good)
        "traits": [],
        "form": 6.8,  # Unchanged (Average)
        "value": 2500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Marcus Harness",
        "image": _path.joinpath("marcus_harness.webp"),
        "age": 1996,
        "height": 182,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.IPSWICH_TOWN,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.RW],
        "xg": 0.2,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        "gk": 1.5,  # Unchanged
        "passing": 7.0,  # Unchanged (Slightly above average)
        "vision": 7.0,  # Adjusted from 7.2 (Slightly above average)
        "positioning": 6.8,  # Adjusted from 7.0 (Average)
        "dribbling": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "shooting": 6.5,  # Unchanged (Average)
        "finishing": 6.8,  # Unchanged (Average)
        "interceptions": 4.5,  # Unchanged (Poor)
        "tackling": 4.0,  # Unchanged (Poor)
        "speed": 7.2,  # Adjusted from 7.5 (Slightly above average)
        "crossing": 7.0,  # Unchanged (Slightly above average)
        "physicality": 6.8,  # Unchanged (Average)
        "fitness": 7.5,  # Unchanged (Good)
        "traits": [],
        "form": 6.8,  # Unchanged (Average)
        "value": 2000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
]
