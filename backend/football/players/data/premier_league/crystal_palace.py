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

_path = Path("players/static/players/images/premier_league/crystal_palace/")


PLAYERS = [
    {
        "full_name": "Dean Henderson",
        "image": _path.joinpath("dean_henderson.webp"),
        "age": 1997,
        "height": 188,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CRYSTAL_PALACE,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 8.0,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.8,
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
        "speed": 7.1,
        # Crossing
        "crossing": 5.4,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 18000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Sam Johnstone",
        "image": _path.joinpath("sam_johnstone.webp"),
        "age": 1993,
        "height": 193,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CRYSTAL_PALACE,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 8.2,
        # Passing
        "passing": 6.9,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 8.0,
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
        "speed": 6.5,
        # Crossing
        "crossing": 5.4,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 10000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    # {
    #     "full_name": "Joe Whitworth",
    #     "image": _path.joinpath("joe_whiteworth.webp"),
    #     "age": 2004,
    #     "height": 179,
    #     "strong_foot": FootChoices.RIGHT,
    #     "morale": MoraleChoices.VERY_HAPPY,
    #     "club":  Clubs.CRYSTAL_PALACE,
    #
    #     "position": PositionChoices.GK,
    #     "alt_position": [],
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
    #     "value": 900000,
    #     "transfer_status":  TransferStatusChoices.LOAN_LISTED
    # },
    {
        "full_name": "Marc Guéhi",
        "image": _path.joinpath("marc_guehi.webp"),
        "age": 2000,
        "height": 182,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_CITY,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.7,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 6.5,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 8.2,
        # Tackling
        "tackling": 8.2,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 6.0,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 35000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Joachim Andersen",
        "image": _path.joinpath("joachim_andersen.webp"),
        "age": 1996,
        "height": 192,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CRYSTAL_PALACE,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 6.5,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 30000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Chris Richards",
        "image": _path.joinpath("chris_richards.webp"),
        "age": 2000,
        "height": 188,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CRYSTAL_PALACE,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.RB],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 6.0,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 8.0,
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
        "full_name": "Rob Holding",
        "image": _path.joinpath("rob_holding.webp"),
        "age": 1995,
        "height": 189,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CRYSTAL_PALACE,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.RB],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 5.5,
        # Finshing.
        "finishing": 5.5,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 8.0,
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
        "full_name": "Nathan Ferguson",
        "image": _path.joinpath("nathan_ferguson.webp"),
        "age": 2000,
        "height": 184,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CRYSTAL_PALACE,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.RB, PositionChoices.LB],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 6.9,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 6.5,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 1200000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "James Tomkins",
        "image": _path.joinpath("james_tomkins.webp"),
        "age": 1989,
        "height": 192,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.CRYSTAL_PALACE,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.RB],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.0,
        # Vision
        "vision": 6.5,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 6.9,
        # Shooting
        "shooting": 4.5,
        # Finshing.
        "finishing": 4.5,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.1,
        # Crossing
        "crossing": 4.0,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 800000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Tyrick Mitchell",
        "image": _path.joinpath("tyrick_mitchell.webp"),
        "age": 1999,
        "height": 175,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CRYSTAL_PALACE,
        "position": PositionChoices.LB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 6.5,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 8.4,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 22000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Nathaniel Clyne",
        "image": _path.joinpath("nathaniel_clyne.webp"),
        "age": 1991,
        "height": 175,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.CRYSTAL_PALACE,
        "position": PositionChoices.RB,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 4.5,
        # Finshing.
        "finishing": 5.5,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 2000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Joel Ward",
        "image": _path.joinpath("joel_ward.webp"),
        "age": 1989,
        "height": 186,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.CRYSTAL_PALACE,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.LB, PositionChoices.RM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 6.9,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 6.5,
        # Finshing.
        "finishing": 5.5,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.0,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 1200000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Cheick Doucouré",
        "image": _path.joinpath("cheick_doucoure.webp"),
        "age": 2000,
        "height": 180,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CRYSTAL_PALACE,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CB],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 8.0,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 7.3,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 35000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jairo Riedewald",
        "image": _path.joinpath("jairo_riedewald.webp"),
        "age": 1996,
        "height": 182,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.CRYSTAL_PALACE,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CB, PositionChoices.LB],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 6.0,
        # Finshing.
        "finishing": 6.3,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 3000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Naouirou Ahamada",
        "image": _path.joinpath("naouirou_ahamada.webp"),
        "age": 2002,
        "height": 183,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CRYSTAL_PALACE,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 6.5,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 7.1,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 10000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Will Hughes",
        "image": _path.joinpath("will_hughes.webp"),
        "age": 1995,
        "height": 185,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CRYSTAL_PALACE,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.LM, PositionChoices.RM],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.5,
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
        "speed": 7.1,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 5000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jeffrey Schlupp",
        "image": _path.joinpath("jeffrey_schlupp.webp"),
        "age": 1992,
        "height": 178,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CRYSTAL_PALACE,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.LB, PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 6.9,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 7.1,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 7000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Eberechi Eze",
        "image": _path.joinpath("eze.webp"),
        "age": 1998,
        "height": 178,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.ARSENAL,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.LM, PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 8.1,
        # Postioning
        "positioning": 8.1,
        # Dribbling
        "dribbling": 8.4,
        # Shooting
        "shooting": 7.9,
        # Finshing.
        "finishing": 7.7,
        # Interceptions
        "interceptions": 6.0,
        # Tackling
        "tackling": 6.0,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 8.1,
        # Physicality
        "physicality": 7.8,
        "fitness": 7.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 48000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Matheus Franca",
        "image": _path.joinpath("matheus_franca.webp"),
        "age": 2004,
        "height": 184,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CRYSTAL_PALACE,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 7.3,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 15000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Michael Olise",
        "image": _path.joinpath("michael_olise.webp"),
        "age": 2001,
        "height": 184,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CRYSTAL_PALACE,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.CAM, PositionChoices.RM],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.6,
        # Vision
        "vision": 8.5,
        # Postioning
        "positioning": 8.8,
        # Dribbling
        "dribbling": 8.9,
        # Shooting
        "shooting": 8.6,
        # Finshing.
        "finishing": 8.0,
        # Interceptions
        "interceptions": 6.9,
        # Tackling
        "tackling": 6.9,
        # Sprint Speed
        "speed": 8.1,
        # Crossing
        "crossing": 8.5,
        # Physicality
        "physicality": 7.1,
        "traits": [TraitChoices.CREATIVE_MACHINE],
        "form": 6.0,
        # Market
        "value": 50000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    # {
    #     "full_name": "Malcolm Ebiowei",
    #     "image": _path.joinpath("malcolm_ebiowei.webp"),
    #     "age": 2003,
    #     "height": 185,
    #     "strong_foot": FootChoices.LEFT,
    #     "morale": MoraleChoices.VERY_HAPPY,
    #     "club":  Clubs.CRYSTAL_PALACE,
    #
    #     "position": PositionChoices.RW,
    #     "alt_position": [
    #         PositionChoices.LW, PositionChoices.ST
    #     ],
    #     "xg": 0,
    #
    #
    #     "squad_status": SquadStatusChoices.ROTATIONAL,
    #
    #
    #
    #
    #     "traits": [],
    #     "form": 6.0,
    #     # Market
    #     "value": 3000000,
    #     "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    # },
    {
        "full_name": "Jesurun Rak-Sakyi",
        "image": _path.joinpath("rak_sakyi.webp"),
        "age": 2002,
        "height": 178,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CRYSTAL_PALACE,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.LW, PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.0,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 6.9,
        # Finshing.
        "finishing": 7.3,
        # Interceptions
        "interceptions": 6.5,
        # Tackling
        "tackling": 6.5,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 6.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 2000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Odsonne Édouard",
        "image": _path.joinpath("odsonne_edouard.webp"),
        "age": 1998,
        "height": 187,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CRYSTAL_PALACE,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 8.0,
        # Interceptions
        "interceptions": 6.5,
        # Tackling
        "tackling": 6.5,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 20000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jean-Philippe Mateta",
        "image": _path.joinpath("mateta.webp"),
        "age": 1997,
        "height": 192,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CRYSTAL_PALACE,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.4,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.9,
        # Finshing.
        "finishing": 8.3,
        # Interceptions
        "interceptions": 6.3,
        # Tackling
        "tackling": 6.0,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 7000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jordan Ayew",
        "image": _path.joinpath("ayew.webp"),
        "age": 1991,
        "height": 182,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CRYSTAL_PALACE,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.RW, PositionChoices.LW],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 7.1,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 5000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Adam Wharton",
        "image": _path.joinpath("wharton.webp"),
        "age": 2004,
        "height": 182,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.CRYSTAL_PALACE,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM, PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.3,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 6.4,
        # Finshing.
        "finishing": 6.3,
        # Interceptions
        "interceptions": 8.3,
        # Tackling
        "tackling": 8.2,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.7,
        # Physicality
        "physicality": 7.8,
        # Fitness
        "fitness": 7.7,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 30000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
]
