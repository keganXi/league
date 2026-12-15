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

_path = Path("players/static/players/images/premier_league/bournemouth/")


PLAYERS = [
    {
        "full_name": "Ionut Radu",
        "image": _path.joinpath("radu.webp"),
        "age": 1997,
        "height": 188,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BOURNEMOUTH,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 8.2,
        # Passing
        "passing": 6.9,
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
        "speed": 7.5,
        # Crossing
        "crossing": 5.4,
        # Physicality
        "physicality": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 3500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Neto",
        "image": _path.joinpath("neto.webp"),
        "age": 1989,
        "height": 190,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BOURNEMOUTH,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 8.2,
        # Passing
        "passing": 7.1,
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
        "speed": 7.5,
        # Crossing
        "crossing": 5.4,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 2500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Darren Randolph",
        "image": _path.joinpath("darren_randolph.webp"),
        "age": 1987,
        "height": 187,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.BOURNEMOUTH,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 8.2,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 5.5,
        # Postioning
        "positioning": 7.8,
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
        "speed": 6.9,
        # Crossing
        "crossing": 5.4,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 400000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Ilya Zabarnyi",
        "image": _path.joinpath("zabarnyi.webp"),
        "age": 2002,
        "height": 189,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BOURNEMOUTH,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 6.9,
        # Shooting
        "shooting": 5.5,
        # Finshing.
        "finishing": 5.5,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 3.0,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 20000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Lloyd Kelly",
        "image": _path.joinpath("lloyd_kelly.webp"),
        "age": 1998,
        "height": 190,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BOURNEMOUTH,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.LB],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 6.9,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 6.0,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 18000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Eli Kroupi",
        "image": _path.joinpath("kroupi.webp"),
        "age": 2006,
        "height": 179,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BOURNEMOUTH,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.CAM, PositionChoices.LW],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.7,
        # Vision
        "vision": 7.2,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 8.2,
        # Shooting
        "shooting": 8.0,
        # Finshing.
        "finishing": 7.9,
        # Interceptions
        "interceptions": 5.8,
        # Tackling
        "tackling": 5.5,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 7.2,
        "fitness": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 18000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Chris Mepham",
        "image": _path.joinpath("chris_mepham.webp"),
        "age": 1997,
        "height": 190,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.BOURNEMOUTH,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 4.3,
        # Finshing.
        "finishing": 6.3,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 5.5,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 8000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Milos Kerkez",
        "image": _path.joinpath("milos_kerkez.webp"),
        "age": 2003,
        "height": 180,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LIVERPOOL,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.LM],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.6,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.3,
        # Finshing.
        "finishing": 6.3,
        # Interceptions
        "interceptions": 7.9,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 8.5,
        # Crossing
        "crossing": 7.9,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 18000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Max Aarons",
        "image": _path.joinpath("max_aarons.webp"),
        "age": 2000,
        "height": 171,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BOURNEMOUTH,
        "position": PositionChoices.RB,
        "alt_position": {PositionChoices.LB},
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 6.3,
        # Finshing.
        "finishing": 5.5,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 6.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 16000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Ryan Fredericks",
        "image": _path.joinpath("ryan_fredericks.webp"),
        "age": 1992,
        "height": 181,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.BOURNEMOUTH,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.RM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 6.5,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 6.3,
        # Finshing.
        "finishing": 6.3,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 8.4,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 6.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 1500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Adam Smith",
        "image": _path.joinpath("adam_smith.webp"),
        "age": 1991,
        "height": 174,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.BOURNEMOUTH,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.LB, PositionChoices.RM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 6.9,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 6.9,
        # Finshing.
        "finishing": 6.3,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 6.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 1200000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Tyler Adams",
        "image": _path.joinpath("tyler_adams.webp"),
        "age": 1999,
        "height": 175,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BOURNEMOUTH,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.RB, PositionChoices.RM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.7,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.2,
        # Shooting
        "shooting": 6.5,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 8.1,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.3,
        "fitness": 7.6,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 20000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Alex Scott",
        "image": _path.joinpath("alex_scott.webp"),
        "age": 2003,
        "height": 178,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BOURNEMOUTH,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CAM, PositionChoices.RM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.6,
        # Control
        "control": 8.2,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 8.2,
        # Shooting
        "shooting": 7.6,
        # Heading
        "heading": 6.7,
        # Finshing.
        "finishing": 7.3,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.3,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 6.9,
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 20000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Philip Billing",
        "image": _path.joinpath("philip_billing.webp"),
        "age": 1996,
        "height": 193,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BOURNEMOUTH,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM, PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 7.1,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 20000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Lewis Cook",
        "image": _path.joinpath("lewis_cook.webp"),
        "age": 1997,
        "height": 175,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BOURNEMOUTH,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM, PositionChoices.RM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 6.9,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 10000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Joe Rothwell",
        "image": _path.joinpath("joe_rothwell.webp"),
        "age": 1995,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.BOURNEMOUTH,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.LM, PositionChoices.RM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 7.1,
        # Tackling
        "tackling": 7.1,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 4000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Gavin Kilkenny",
        "image": _path.joinpath("gavin_kilkenny.webp"),
        "age": 2000,
        "height": 175,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.BOURNEMOUTH,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CAM, PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 7.1,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 7.0,
        # Tackling
        "tackling": 7.3,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 400000,
        "transfer_status": TransferStatusChoices.TRANSFER_LISTED,
    },
    {
        "full_name": "Marcus Tavernier",
        "image": _path.joinpath("tavernier.webp"),
        "age": 1999,
        "height": 178,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BOURNEMOUTH,
        "position": PositionChoices.LM,
        "alt_position": [PositionChoices.CM, PositionChoices.RM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 7.0,
        # Tackling
        "tackling": 6.5,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 17000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Hamed Junior Traoré",
        "image": _path.joinpath("hamed_jr_traore.webp"),
        "age": 2000,
        "height": 177,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BOURNEMOUTH,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.CM, PositionChoices.LM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 7.8,
        # Interceptions
        "interceptions": 6.0,
        # Tackling
        "tackling": 6.5,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 22000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Ryan Christie",
        "image": _path.joinpath("ryan_christie.webp"),
        "age": 1995,
        "height": 178,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BOURNEMOUTH,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.RM, PositionChoices.LM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 8.0,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 6.3,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 10000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Emiliano Marcondes",
        "image": _path.joinpath("emi_marcondes.webp"),
        "age": 1995,
        "height": 182,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.EXPLORING_OPTIONS,
        "club": Clubs.BOURNEMOUTH,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.ST, PositionChoices.LW],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 7.8,
        # Interceptions
        "interceptions": 4.8,
        # Tackling
        "tackling": 4.8,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 6.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 1500000,
        "transfer_status": TransferStatusChoices.TRANSFER_LISTED,
    },
    {
        "full_name": "Luis Sinisterra",
        "image": _path.joinpath("luis_sinisterra.webp"),
        "age": 1999,
        "height": 172,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BOURNEMOUTH,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.RW],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 8.3,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 4.5,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 6.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 20000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Justin Kluivert",
        "image": _path.joinpath("justin_kluivert.webp"),
        "age": 1999,
        "height": 172,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BOURNEMOUTH,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.CAM, PositionChoices.RW],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 8.2,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 7.8,
        # Interceptions
        "interceptions": 3.0,
        # Tackling
        "tackling": 6.0,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 6.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 14000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Dango Ouattara",
        "image": _path.joinpath("dango_oattara.webp"),
        "age": 2002,
        "height": 177,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BOURNEMOUTH,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.LW],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 7.3,
        # Interceptions
        "interceptions": 7.0,
        # Tackling
        "tackling": 7.0,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 6.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 25000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "David Brooks",
        "image": _path.joinpath("david_brooks.webp"),
        "age": 1997,
        "height": 173,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BOURNEMOUTH,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 8.0,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 6.5,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 6.3,
        # Tackling
        "tackling": 6.9,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 6.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 12000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Dominic Solanke",
        "image": _path.joinpath("dominic_solanke.webp"),
        "age": 1997,
        "height": 186,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.TOTTS,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 8.1,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.7,
        # Finshing.
        "finishing": 8.2,
        # Interceptions
        "interceptions": 6.3,
        # Tackling
        "tackling": 6.5,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.8,
        # Fitness
        "fitness": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 25000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Antoine Semenyo",
        "image": _path.joinpath("semenyo.webp"),
        "age": 2000,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_CITY,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.ST, PositionChoices.RW],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.7,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 8.3,
        # Dribbling
        "dribbling": 8.3,
        # Shooting
        "shooting": 8.3,
        # Finshing.
        "finishing": 8.3,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 6.3,
        # Sprint Speed
        "speed": 8.3,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 9000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Rayan",
        "image": _path.joinpath("rayan.webp"),
        "age": 2006,
        "height": 187,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BOURNEMOUTH,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.LW],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.6,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 8.4,
        # Shooting
        "shooting": 7.6,
        # Finshing.
        "finishing": 7.2,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 6.3,
        # Sprint Speed
        "speed": 8.6,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 7.8,
        "fitness": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 9000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Kieffer Moore",
        "image": _path.joinpath("moore.webp"),
        "age": 1992,
        "height": 196,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.UNHAPPY,
        "club": None,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.CB],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 7.3,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 7.0,
        # Tackling
        "tackling": 6.5,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 4000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
]
