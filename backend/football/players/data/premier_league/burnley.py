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
from clubs.models import PremierLeagueChoices as Clubs
from players.models import (
    FootChoices,
    SquadStatusChoices,
    TraitChoices,
    TransferStatusChoices,
    PositionChoices,
    MoraleChoices,
)
from pathlib import Path


_path = Path("players/static/players/images/premier_league/burnley/")


PLAYERS = [
    {
        "full_name": "James Trafford",
        "image": _path.joinpath("james_trafford.webp"),
        "age": 2002,
        "height": 192,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,


        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 7.5,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 5.8,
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
        "speed": 7.5,
        # Crossing
        "crossing": 5.4,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 15000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Arijanet Muric",
        "image": _path.joinpath("muric.webp"),
        "age": 1998,
        "height": 198,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,


        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 8.0,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.3,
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
        "speed": 7.8,
        # Crossing
        "crossing": 5.4,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 9000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jordan Beyer",
        "image": _path.joinpath("jordan_beyer.webp"),
        "age": 2000,
        "height": 187,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.RB],
        "xg": 0,


        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 6.0,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 8.2,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 16000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Ameen Al-Dakhil",
        "image": _path.joinpath("al_dakhil.jpeg"),
        "age": 2002,
        "height": 187,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.CB,
        "alt_position": [],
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
        "dribbling": 6.9,
        # Shooting
        "shooting": 6.9,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 5.5,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 11000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Hjalmar Ekdal",
        "image": _path.joinpath("ekdal.webp"),
        "age": 1998,
        "height": 187,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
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
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 6.3,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.3,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 8000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Dara O'Shea",
        "image": _path.joinpath("dara_oshea.webp"),
        "age": 1999,
        "height": 189,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.RB],
        "xg": 0,


        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 6.3,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 6.3,
        # Shooting
        "shooting": 6.0,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 6.0,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 5000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Hannes Delcroix",
        "image": _path.joinpath("delcoix.webp"),
        "age": 1999,
        "height": 183,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,


        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 6.5,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 6.5,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 2000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Charlie Taylor",
        "image": _path.joinpath("charlie_taylor.webp"),
        "age": 1993,
        "height": 183,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.CB],
        "xg": 0,


        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 6.3,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 6.9,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 8.0,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 3500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Connor Roberts",
        "image": _path.joinpath("connor_roberts.webp"),
        "age": 1995,
        "height": 175,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.LB, PositionChoices.LM],
        "xg": 0,


        "squad_status": SquadStatusChoices.SQUAD,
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
        "shooting": 6.5,
        # Finshing.
        "finishing": 6.5,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 6.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 8000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Vitinho",
        "image": _path.joinpath("vitinho.webp"),
        "age": 1999,
        "height": 174,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.LB],
        "xg": 0,


        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 6.5,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 6.3,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 6.3,
        # Tackling
        "tackling": 7.0,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 6.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 4000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    # {
    #     "full_name": "CJ Egan-Riley",
    #     "image": _path.joinpath(".webp"),
    #     "age": 2003,
    #     "height": 183,
    #     "strong_foot": FootChoices.RIGHT,
    #     "morale": MoraleChoices.VERY_HAPPY,
    #     "club":  Clubs.BURNLEY,
    #
    #     "position": PositionChoices.RB,
    #     "alt_position": [
    #         PositionChoices.CB, PositionChoices.CDM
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
    #     "value": 2500000,
    #     "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    # },
    {
        "full_name": "Sander Berge",
        "image": _path.joinpath("sander_berge.jpeg"),
        "age": 1998,
        "height": 195,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.FULHAM,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.9,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 8.1,
        # Tackling
        "tackling": 7.6,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 8.3,
        "fitness": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 20000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Han-Noah Massengo",
        "image": _path.joinpath("massengo.jpeg"),
        "age": 2001,
        "height": 178,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.CDM,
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
        "positioning": 7.8,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 6.3,
        # Finshing.
        "finishing": 6.3,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 5000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jack Cork",
        "image": _path.joinpath("jack_cork.jpeg"),
        "age": 1989,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM],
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
        "dribbling": 7.3,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.0,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 1000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Josh Brownhill",
        "image": _path.joinpath("josh_brownhill.jpeg"),
        "age": 1995,
        "height": 179,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM, PositionChoices.CAM],
        "xg": 0,


        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.3,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 6.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 18000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Josh Cullen",
        "image": _path.joinpath("josh_cullen.jpeg"),
        "age": 1996,
        "height": 175,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM, PositionChoices.CAM],
        "xg": 0,


        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 6.3,
        # Finshing.
        "finishing": 6.3,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.1,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 13000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Aaron Ramsey",
        "image": _path.joinpath("aaron_ramsey.jpeg"),
        "age": 2003,
        "height": 181,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.CM],
        "xg": 0,


        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 7.3,
        # Interceptions
        "interceptions": 6.5,
        # Tackling
        "tackling": 6.5,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 6.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 15000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Anass Zaroury",
        "image": _path.joinpath("anass_zaroury.jpeg"),
        "age": 2000,
        "height": 176,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.RW],
        "xg": 0,


        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 7.3,
        # Interceptions
        "interceptions": 6.3,
        # Tackling
        "tackling": 5.5,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 6.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 12000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Luca Koleosho",
        "image": _path.joinpath("koleosho.webp"),
        "age": 2004,
        "height": 175,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.RW],
        "xg": 0,


        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 6.3,
        # Finshing.
        "finishing": 6.5,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 6.0,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 6000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jacob Bruun Larsen",
        "image": _path.joinpath("bruun_larsen.webp"),
        "age": 1998,
        "height": 183,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.RW, PositionChoices.CAM],
        "xg": 0,


        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 6.5,
        # Tackling
        "tackling": 6.5,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 3000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Nathan Redmond",
        "image": _path.joinpath("redmond.webp"),
        "age": 1994,
        "height": 173,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.LW],
        "xg": 0,


        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 8.2,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 6.0,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 10000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Wilson Odobert",
        "image": _path.joinpath("odobert.webp"),
        "age": 2004,
        "height": 182,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.LW, PositionChoices.ST],
        "xg": 0,


        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.1,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 7.3,
        # Interceptions
        "interceptions": 6.0,
        # Tackling
        "tackling": 6.0,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 6.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 9000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Benson Manuel",
        "image": _path.joinpath("bensen_manuel.webp"),
        "age": 1997,
        "height": 166,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.LW],
        "xg": 0,


        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 6.5,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 7.8,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 4.5,
        # Tackling
        "tackling": 4.8,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 6.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 7000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jóhann Berg Gudmundsson",
        "image": _path.joinpath("gudmundsson.webp"),
        "age": 1990,
        "height": 186,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.LW, PositionChoices.CAM],
        "xg": 0,


        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 6.3,
        # Tackling
        "tackling": 6.3,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 1200000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    # {
    #     "full_name": "Enock Agyei",
    #     "image": _path.joinpath(".webp"),
    #     "age": 2005,
    #     "height": 172,
    #     "strong_foot": FootChoices.LEFT,
    #     "morale": MoraleChoices.VERY_HAPPY,
    #     "club":  Clubs.BURNLEY,
    #
    #     "position": PositionChoices.RW,
    #     "alt_position": [
    #         PositionChoices.LW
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
    #     "value": 800000,
    #     "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    # },
    {
        "full_name": "Zeki Amdouni",
        "image": _path.joinpath("amdouni.webp"),
        "age": 2000,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.CAM, PositionChoices.LW],
        "xg": 0,


        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 7.3,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 6.0,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 15000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Lyle Foster",
        "image": _path.joinpath("lyle_foster.webp"),
        "age": 2000,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0,


        "squad_status": SquadStatusChoices.STAR,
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
        "shooting": 7.5,
        # Finshing.
        "finishing": 7.8,
        # Interceptions
        "interceptions": 6.0,
        # Tackling
        "tackling": 6.0,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 6.3,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 25000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Michael Obafemi",
        "image": _path.joinpath("obafemi.webp"),
        "age": 2000,
        "height": 170,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.EXPLORING_OPTIONS,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.RW],
        "xg": 0,


        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 6.9,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 6.3,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 6.3,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 5000000,
        "transfer_status": TransferStatusChoices.TRANSFER_LISTED,
    },
    {
        "full_name": "Jay Rodríguez",
        "image": _path.joinpath("jay_rodriguez.webp"),
        "age": 1989,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.LW],
        "xg": 0,


        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 7.0,
        # Tackling
        "tackling": 7.0,
        # Sprint Speed
        "speed": 7.0,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 1000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
]
