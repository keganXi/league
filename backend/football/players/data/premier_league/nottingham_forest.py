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
from clubs.models import ChampionshipChoices

from players.models import (
    FootChoices,
    MoraleChoices,
    PositionChoices,
    SquadStatusChoices,
    TraitChoices,
    TransferStatusChoices,
)

_path = Path("players/static/players/images/premier_league/nottingham_forest/")


PLAYERS = [
    {
        "full_name": "Matt Turner",
        "image": _path.joinpath("matt_turner.webp"),
        "age": 1994,
        "height": 191,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 8.2,
        # Passing
        "passing": 6.9,
        # Vision
        "vision": 5.4,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 5.5,
        # Shooting
        "shooting": 5.5,
        # Finshing.
        "finishing": 5.5,
        # Interceptions
        "interceptions": 5.8,
        # Tackling
        "tackling": 5.9,
        # Sprint Speed
        "speed": 7.0,
        # Crossing
        "crossing": 5.6,
        # Physicality
        "physicality": 8.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 10000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Wayne Hennessey",
        "image": _path.joinpath("hennessey.webp"),
        "age": 1987,
        "height": 198,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 7.3,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 5.4,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 5.5,
        # Shooting
        "shooting": 5.5,
        # Finshing.
        "finishing": 5.5,
        # Interceptions
        "interceptions": 5.8,
        # Tackling
        "tackling": 5.9,
        # Sprint Speed
        "speed": 7.1,
        # Crossing
        "crossing": 5.6,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 400000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Odysseas Vlachodimos",
        "image": _path.joinpath("vlachodimos.webp"),
        "age": 1994,
        "height": 191,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 8.6,
        # Passing
        "passing": 6.9,
        # Vision
        "vision": 5.4,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 5.5,
        # Shooting
        "shooting": 5.5,
        # Finshing.
        "finishing": 5.5,
        # Interceptions
        "interceptions": 5.8,
        # Tackling
        "tackling": 5.9,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 5.6,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 10000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Moussa Niakhate",
        "image": _path.joinpath("niakhate.webp"),
        "age": 1996,
        "height": 190,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.LB],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 6.0,
        # Finshing.
        "finishing": 6.3,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 18000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Joe Worrall",
        "image": _path.joinpath("joe_worral.webp"),
        "age": 1997,
        "height": 190,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 6.5,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 6.0,
        # Shooting
        "shooting": 5.5,
        # Finshing.
        "finishing": 5.5,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 6.3,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 12000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Andrew Omobamidele",
        "image": _path.joinpath("omobamidele.webp"),
        "age": 2002,
        "height": 188,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 6.5,
        # Shooting
        "shooting": 4.0,
        # Finshing.
        "finishing": 4.3,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 4.0,
        # Physicality
        "physicality": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 11000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Scott McKenna",
        "image": _path.joinpath("scott_mckenna.webp"),
        "age": 1996,
        "height": 189,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 6.5,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 6.3,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 5.5,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 10000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Murillo",
        "image": _path.joinpath("murillo.webp"),
        "age": 2002,
        "height": 184,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.LB, PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 8.1,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 6.3,
        # Finshing.
        "finishing": 6.3,
        # Interceptions
        "interceptions": 8.1,
        # Tackling
        "tackling": 8.3,
        # Sprint Speed
        "speed": 7.7,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 8.2,
        "fitness": 7.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 9000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Willy Boly",
        "image": _path.joinpath("willy_boly.jpeg"),
        "age": 1991,
        "height": 195,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 6.9,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 4.0,
        # Physicality
        "physicality": 8.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 2500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Filipe",
        "image": _path.joinpath("felipe.jpeg"),
        "age": 1989,
        "height": 190,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 6.9,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 6.3,
        # Finshing.
        "finishing": 6.5,
        # Interceptions
        "interceptions": 8.2,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 6.0,
        # Physicality
        "physicality": 8.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 2000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Nuno Tavares",
        "image": _path.joinpath("nuno_tavares.jpeg"),
        "age": 2000,
        "height": 183,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.LM, PositionChoices.RB],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 6.5,
        # Interceptions
        "interceptions": 7.0,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 8.2,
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
        "full_name": "Harry Toffolo",
        "image": _path.joinpath("harry_toffolo.jpeg"),
        "age": 1995,
        "height": 183,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.LM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 7.3,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 7.3,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 3500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Neco Williams",
        "image": _path.joinpath("neco_williams.jpeg"),
        "age": 2001,
        "height": 183,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.RM, PositionChoices.LB],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.1,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.3,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 7.1,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 20000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Gonzalo Montiel",
        "image": _path.joinpath("montiel.jpeg"),
        "age": 1997,
        "height": 175,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.RB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 6.5,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 6.9,
        # Shooting
        "shooting": 5.5,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 8.0,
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
        "value": 12000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Serge Aurier",
        "image": _path.joinpath("serge_aurier.jpeg"),
        "age": 1992,
        "height": 176,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.CB, PositionChoices.LB],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 6.9,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 8000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Ola Aina",
        "image": _path.joinpath("ola_aina.jpeg"),
        "age": 1996,
        "height": 184,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.LB, PositionChoices.RM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 7.1,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 6.0,
        # Finshing.
        "finishing": 6.3,
        # Interceptions
        "interceptions": 6.9,
        # Tackling
        "tackling": 7.3,
        # Sprint Speed
        "speed": 8.4,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 5000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Ibrahim Sangaré",
        "image": _path.joinpath("sangare.jpeg"),
        "age": 1997,
        "height": 191,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 7.3,
        # Finshing.
        "finishing": 6.3,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 8.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 35000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Andrey Santos",
        "image": _path.joinpath("andrey_santos.jpeg"),
        "age": 2004,
        "height": 180,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.6,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 8.1,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.7,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 7.8,
        "fitness": 8.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 15000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Cheikhou Kouyaté",
        "image": _path.joinpath("kouyate.webp"),
        "age": 1989,
        "height": 189,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM, PositionChoices.CB],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 6.3,
        # Finshing.
        "finishing": 6.3,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 2000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Danilo",
        "image": _path.joinpath("danilo.webp"),
        "age": 2001,
        "height": 177,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM, PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.2,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 28000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Orel Mangala",
        "image": _path.joinpath("mangala.webp"),
        "age": 1998,
        "height": 178,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 20000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Nicolás Domínguez",
        "image": _path.joinpath("nicolas_domingez.webp"),
        "age": 1998,
        "height": 179,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 8.2,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 6.5,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 8.4,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 17000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Ryan Yates",
        "image": _path.joinpath("ryan_yates.webp"),
        "age": 1997,
        "height": 190,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 6.9,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 11000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    # {
    #     "full_name": "Harry Arter",
    #     "image": _path.joinpath(".webp"),
    #     "age": 1989,,
    #     "height": 177,
    #     "strong_foot": FootChoices.LEFT,
    #     "morale": MoraleChoices.EXPLORING_OPTIONS,
    #     "club":  Clubs.NOTTINGHAM_FOREST,
    #
    #     "position": PositionChoices.CM,
    #     "alt_position": [
    #         PositionChoices.CDM
    #     ],
    #     "xg": 0,
    #
    #
    #     "squad_status": SquadStatusChoices.SPORADIC,
    #
    #
    #
    #
    #     "traits": [],
    #     "form": 6.0,
    #     # Market
    #     "value": 400000,
    #     "transfer_status": TransferStatusChoices.TRANSFER_LISTED
    # },
    {
        "full_name": "Morgan Gibbs-White",
        "image": _path.joinpath("gibbs_white.webp"),
        "age": 2000,
        "height": 178,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.4,
        # Vision
        "vision": 8.4,
        # Postioning
        "positioning": 8.3,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 8.3,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 6.0,
        # Tackling
        "tackling": 6.9,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.7,
        # Physicality
        "physicality": 7.5,
        "fitness": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 40000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    # {
    #     "full_name": "Brandon Aguilera",
    #     "image": _path.joinpath(".webp"),
    #     "age": 2003,
    #     "height": 179,
    #     "strong_foot": FootChoices.LEFT,
    #     "morale": MoraleChoices.VERY_HAPPY,
    #     "club":  Clubs.NOTTINGHAM_FOREST,
    #
    #     "position": PositionChoices.CAM,
    #     "alt_position": [
    #         PositionChoices.RM, PositionChoices.CM
    #     ],
    #     "xg": 0,
    #
    #
    #     "squad_status": SquadStatusChoices.SPORADIC,
    #
    #
    #
    #
    #     "traits": [],
    #     "form": 6.0,
    #     # Market
    #     "value": 275000,
    #     "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    # },
    {
        "full_name": "Anthony Elanga",
        "image": _path.joinpath("elanga.webp"),
        "age": 2002,
        "height": 178,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.ST, PositionChoices.LW],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 6.0,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 1.5,
        # Tackling
        "tackling": 5.8,
        # Sprint Speed
        "speed": 9.0,
        # Crossing
        "crossing": 8.0,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 18000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Callum Hudson-Odoi",
        "image": _path.joinpath("hudson_odoi.webp"),
        "age": 2000,
        "height": 178,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.RW, PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 7.3,
        # Finshing.
        "finishing": 7.2,
        # Interceptions
        "interceptions": 6.3,
        # Tackling
        "tackling": 6.3,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 6.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 12000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Taiwo Awoniyi",
        "image": _path.joinpath("awoniyi.webp"),
        "age": 1997,
        "height": 183,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": ChampionshipChoices.COVENTRY,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 8.2,
        # Interceptions
        "interceptions": 4.5,
        # Tackling
        "tackling": 4.8,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 8.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 30000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Chris Wood",
        "image": _path.joinpath("chris_wood.webp"),
        "age": 1991,
        "height": 191,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 6.9,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 7.4,
        # Finshing.
        "finishing": 8.0,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.8,
        # Sprint Speed
        "speed": 7.1,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 8000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Divock Origi",
        "image": _path.joinpath("origi.webp"),
        "age": 1995,
        "height": 189,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.LW, PositionChoices.RW],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.8,
        # Finshing.
        "finishing": 7.8,
        # Interceptions
        "interceptions": 6.3,
        # Tackling
        "tackling": 6.3,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 6000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
]
