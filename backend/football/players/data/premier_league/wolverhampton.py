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

_path = Path("players/static/players/images/premier_league/wolverhampton/")


PLAYERS = [
    {
        "full_name": "José Sá",
        "image": _path.joinpath("jose_sa.webp"),
        "age": 1993,
        "height": 192,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WOLVES,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 8.2,
        # Passing
        "passing": 6.6,
        # Vision
        "vision": 5.5,
        # Postioning
        "positioning": 8.1,
        # Dribbling
        "dribbling": 4.9,
        # Shooting
        "shooting": 5.7,
        # Finshing.
        "finishing": 4.5,
        # Interceptions
        "interceptions": 5.0,
        # Tackling
        "tackling": 5.9,
        # Sprint Speed
        "speed": 6.6,
        # Crossing
        "crossing": 5.7,
        # Physicality
        "physicality": 7.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 18000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Daniel Bentley",
        "image": _path.joinpath("daniel_bentley.webp"),
        "age": 1993,
        "height": 193,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.WOLVES,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 5.5,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 4.9,
        # Shooting
        "shooting": 5.7,
        # Finshing.
        "finishing": 4.5,
        # Interceptions
        "interceptions": 5.0,
        # Tackling
        "tackling": 5.9,
        # Sprint Speed
        "speed": 6.4,
        # Crossing
        "crossing": 4.7,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 2000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Max Kilman",
        "image": _path.joinpath("max_kilman.webp"),
        "age": 1997,
        "height": 194,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.LB],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.6,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 6.0,
        # Finshing.
        "finishing": 5.6,
        # Interceptions
        "interceptions": 8.2,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 30000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Santiago Bueno",
        "image": _path.joinpath("santiago_bueno.webp"),
        "age": 1998,
        "height": 190,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WOLVES,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.LB],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.2,
        # Vision
        "vision": 6.6,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 6.4,
        # Shooting
        "shooting": 6.6,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 6.0,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 8000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Toti",
        "image": _path.joinpath("toti.webp"),
        "age": 1999,
        "height": 187,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WOLVES,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.LB],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 4.5,
        # Finshing.
        "finishing": 5.6,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.2,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 6000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Craig Dawson",
        "image": _path.joinpath("craig_dawson.webp"),
        "age": 1990,
        "height": 188,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WOLVES,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.RB],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 6.6,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 6.6,
        # Shooting
        "shooting": 5.6,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.1,
        # Crossing
        "crossing": 7.2,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 2000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Rayan Aït-Nouri",
        "image": _path.joinpath("ait_nouri.webp"),
        "age": 2001,
        "height": 180,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_CITY,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.LM],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.7,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 8.1,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 6.6,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 7.5,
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
        "value": 22000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jonny Otto",
        "image": _path.joinpath("jonny_otto.webp"),
        "age": 1994,
        "height": 175,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WOLVES,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.LM, PositionChoices.RB],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 6.6,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 6.6,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.2,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 7.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 13000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Hugo Bueno",
        "image": _path.joinpath("hugo_bueno.webp"),
        "age": 2002,
        "height": 180,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WOLVES,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.LM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 7.2,
        # Postioning
        "positioning": 7.1,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 6.6,
        # Interceptions
        "interceptions": 7.2,
        # Tackling
        "tackling": 7.0,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 6000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Nélson Semedo",
        "image": _path.joinpath("nelsen_semedo.webp"),
        "age": 1993,
        "height": 177,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WOLVES,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.RM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.2,
        # Vision
        "vision": 7.2,
        # Postioning
        "positioning": 7.2,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 6.6,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 7.2,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 15000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Matt Doherty",
        "image": _path.joinpath("matt_doherty.webp"),
        "age": 1992,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WOLVES,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.RM, PositionChoices.LB],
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
        "dribbling": 8.0,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 7.2,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.2,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 5000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Mario Lemina",
        "image": _path.joinpath("mario_lemina.webp"),
        "age": 1993,
        "height": 184,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WOLVES,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.1,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.2,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 7.2,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 6.6,
        # Physicality
        "physicality": 8.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 10000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Boubacar Traoré",
        "image": _path.joinpath("boubacar_traore.webp"),
        "age": 2000,
        "height": 183,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WOLVES,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.0,
        # Dribbling
        "dribbling": 7.2,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 6.4,
        # Interceptions
        "interceptions": 6.6,
        # Tackling
        "tackling": 7.1,
        # Sprint Speed
        "speed": 7.0,
        # Crossing
        "crossing": 5.6,
        # Physicality
        "physicality": 7.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 5000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Joe Hodge",
        "image": _path.joinpath("joe_hodge.webp"),
        "age": 2002,
        "height": 172,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WOLVES,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.2,
        # Postioning
        "positioning": 7.2,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 7.2,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 6.4,
        # Tackling
        "tackling": 7.2,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 6.4,
        # Physicality
        "physicality": 6.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 2000000,
        "transfer_status": TransferStatusChoices.LOAN_LISTED,
    },
    {
        "full_name": "Joao Gomes",
        "image": _path.joinpath("joao_gomez.webp"),
        "age": 2001,
        "height": 176,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ASTON_VILLA,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 7.2,
        # Postioning
        "positioning": 7.9,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.2,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 7.9,
        # Tackling
        "tackling": 8.1,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.7,
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 18000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jean-Ricner Bellegarde",
        "image": _path.joinpath("jean_rica_bellegarde.webp"),
        "age": 1998,
        "height": 172,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WOLVES,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.LM, PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 6.4,
        # Dribbling
        "dribbling": 8.2,
        # Shooting
        "shooting": 7.2,
        # Finshing.
        "finishing": 6.6,
        # Interceptions
        "interceptions": 6.0,
        # Tackling
        "tackling": 6.6,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.2,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 10000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Tommy Doyle",
        "image": _path.joinpath("tommy_doyle.webp"),
        "age": 2001,
        "height": 172,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WOLVES,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM, PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 7.2,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 6.6,
        # Tackling
        "tackling": 7.2,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 7.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 7000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Bruno Jordao",
        "image": _path.joinpath("bruno_jordao.webp"),
        "age": 1998,
        "height": 180,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.WOLVES,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CAM, PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 7.0,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.2,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 6.4,
        # Tackling
        "tackling": 7.0,
        # Sprint Speed
        "speed": 7.2,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 1300000,
        "transfer_status": TransferStatusChoices.TRANSFER_LISTED,
    },
    # {
    #     "full_name": "Enso González",
    #     "image": _path.joinpath(".webp"),
    #     "age": 2005,
    #     "height": 169,
    #     "strong_foot": FootChoices.LEFT,
    #     "morale": MoraleChoices.VERY_HAPPY,
    #     "club":  Clubs.WOLVES,
    #
    #     "position": PositionChoices.LW,
    #     "alt_position": [
    #         PositionChoices.CAM, PositionChoices.RW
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
    #     "value": 1900000,
    #     "transfer_status":  TransferStatusChoices.LOAN_LISTED
    # },
    {
        "full_name": "Pedro Neto",
        "image": _path.joinpath("pedro_neto.webp"),
        "age": 2000,
        "height": 172,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CHELSEA,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.LW, PositionChoices.ST],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.9,
        # Vision
        "vision": 7.2,
        # Postioning
        "positioning": 8.1,
        # Dribbling
        "dribbling": 8.1,
        # Shooting
        "shooting": 7.8,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.5,
        # Sprint Speed
        "speed": 8.5,
        # Crossing
        "crossing": 7.9,
        # Physicality
        "physicality": 6.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 38000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Pablo Sarabia",
        "image": _path.joinpath("pablo_sarabia.webp"),
        "age": 1992,
        "height": 174,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.WOLVES,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.LW, PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 8.2,
        # Postioning
        "positioning": 6.4,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 8.0,
        # Interceptions
        "interceptions": 6.0,
        # Tackling
        "tackling": 5.6,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 8.0,
        # Physicality
        "physicality": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 14000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Matheus Cunha",
        "image": _path.joinpath("matheus_cunha.webp"),
        "age": 1999,
        "height": 183,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_UTD,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.CAM, PositionChoices.RW, PositionChoices.ST],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.4,
        # Vision
        "vision": 8.1,
        # Postioning
        "positioning": 8.5,
        # Dribbling
        "dribbling": 8.6,
        # Shooting
        "shooting": 8.4,
        # Finshing.
        "finishing": 8.3,
        # Interceptions
        "interceptions": 5.0,
        # Tackling
        "tackling": 5.6,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.7,
        # Physicality
        "physicality": 7.2,
        "fitness": 7.7,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 25000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Sasa Kalajzic",
        "image": _path.joinpath("sasa_kalajdzic.webp"),
        "age": 1997,
        "height": 200,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WOLVES,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 6.0,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 6.0,
        # Tackling
        "tackling": 6.0,
        # Sprint Speed
        "speed": 7.2,
        # Crossing
        "crossing": 6.6,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 15000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Fábio Silva",
        "image": _path.joinpath("fabio_silva.webp"),
        "age": 2002,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.WOLVES,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.LW],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.2,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 7.9,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 6.4,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 13000000,
        "transfer_status": TransferStatusChoices.LOAN_LISTED,
    },
    {
        "full_name": "Mateus Mané",
        "image": _path.joinpath("mateus.webp"),
        "age": 2007,
        "height": 175,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WOLVES,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.ST, PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 8.3,
        # Shooting
        "shooting": 8.0,
        # Finshing.
        "finishing": 7.3,
        # Interceptions
        "interceptions": 6.5,
        # Tackling
        "tackling": 6.4,
        # Sprint Speed
        "speed": 8.3,
        # Crossing
        "crossing": 7.2,
        # Physicality
        "physicality": 7.2,
        "fitness": 7.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 12000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Hee-Chan Hwang",
        "image": _path.joinpath("hee_chan_hwang.webp"),
        "age": 1996,
        "height": 177,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WOLVES,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.LW, PositionChoices.RW],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 7.2,
        # Postioning
        "positioning": 7.9,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 7.8,
        # Interceptions
        "interceptions": 5.6,
        # Tackling
        "tackling": 6.4,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 12000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Kegan Overberg",
        "image": _path.joinpath("kegan.jpeg"),
        "age": 1998,
        "height": 180,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.CAM, PositionChoices.RW],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.7,
        # Postioning
        "positioning": 8.3,
        # Dribbling
        "dribbling": 8.3,
        # Shooting
        "shooting": 8.4,
        # Finshing.
        "finishing": 8.0,
        # Interceptions
        "interceptions": 5.6,
        # Tackling
        "tackling": 6.4,
        # Sprint Speed
        "speed": 7.9,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 7.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 12000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Matthew Hendricks",
        "image": Path(
            "players/static/players/images/premier_league/nottingham_forest/"
        ).joinpath("matthew.webp"),
        "age": 2008,
        "height": 155,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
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
        "positioning": 8.5,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.8,
        # Finshing.
        "finishing": 8.4,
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
    {
        "full_name": "Pedro Lima",
        "image": _path.joinpath("pedro-lima.webp"),
        "age": 2006,
        "height": 174,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.WOLVES,
        "position": PositionChoices.RB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.4,
        # Vision
        "vision": 6.7,
        # Postioning
        "positioning": 7.2,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 6.7,
        # Finshing.
        "finishing": 6.2,
        # Interceptions
        "interceptions": 6.9,
        # Tackling
        "tackling": 7.3,
        # Sprint Speed
        "speed": 7.7,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 7.2,
        # Fitness
        "fitness": 6.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 2500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
]
