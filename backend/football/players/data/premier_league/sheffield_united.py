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


_path = Path("players/static/players/images/premier_league/sheffield_united/")


PLAYERS = [
    {
        "full_name": "Wes Foderingham",
        "image": _path.joinpath("foderingham.webp"),
        "age": 1991,
        "height": 185,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.SHEFFIELD_UTD,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,


        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 8.0,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.8,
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
        "value": 700000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Adam Davies",
        "image": _path.joinpath("adam_davies.webp"),
        "age": 1992,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.SHEFFIELD_UTD,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,


        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 7.8,
        # Passing
        "passing": 7.0,
        # Vision
        "vision": 5.9,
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
        "physicality": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jordan Amissah",
        "image": _path.joinpath("amissah.webp"),
        "age": 2001,
        "height": 198,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.SHEFFIELD_UTD,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,


        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 7.0,
        # Passing
        "passing": 6.9,
        # Vision
        "vision": 5.5,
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
        "speed": 6.0,
        # Crossing
        "crossing": 5.4,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 250000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Anel Ahmedhodzic",
        "image": _path.joinpath("ahmedhozic.webp"),
        "age": 1999,
        "height": 190,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.SHEFFIELD_UTD,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,


        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 6.3,
        # Finshing.
        "finishing": 5.5,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 20000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Auston Trusty",
        "image": _path.joinpath("auston_trusty.webp"),
        "age": 1998,
        "height": 190,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.SHEFFIELD_UTD,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.LB],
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
        "dribbling": 6.5,
        # Shooting
        "shooting": 6.0,
        # Finshing.
        "finishing": 5.5,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 6.3,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 8000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "John Egan",
        "image": _path.joinpath("john_egan.webp"),
        "age": 1992,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.SHEFFIELD_UTD,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.RB],
        "xg": 0,


        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.3,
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
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 6000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jack Robinson",
        "image": _path.joinpath("jack_robinson.webp"),
        "age": 1993,
        "height": 180,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.SHEFFIELD_UTD,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.LB],
        "xg": 0,


        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 6.5,
        # Shooting
        "shooting": 6.9,
        # Finshing.
        "finishing": 6.5,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 700000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Chris Basham",
        "image": _path.joinpath("chris_basham.webp"),
        "age": 1988,
        "height": 190,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.SHEFFIELD_UTD,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.CDM],
        "xg": 0,


        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 6.5,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 6.9,
        # Shooting
        "shooting": 6.5,
        # Finshing.
        "finishing": 6.3,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.1,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 300000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Luke Thomas",
        "image": _path.joinpath("luke_thomas.webp"),
        "age": 2001,
        "height": 181,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.SHEFFIELD_UTD,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.LM],
        "xg": 0,


        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.3,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 12000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Yasser Larouci",
        "image": _path.joinpath("larouci.webp"),
        "age": 2001,
        "height": 176,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.SHEFFIELD_UTD,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.LM],
        "xg": 0,


        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 6.3,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 7.0,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 3500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Max Lowe",
        "image": _path.joinpath("max_lowe.webp"),
        "age": 1997,
        "height": 175,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.SHEFFIELD_UTD,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.LM],
        "xg": 0,


        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 6.5,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 3000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Rhys Norrington-Davies",
        "image": _path.joinpath("norrington_davies.webp"),
        "age": 1999,
        "height": 181,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.SHEFFIELD_UTD,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.LM, PositionChoices.CB],
        "xg": 0,


        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 5.5,
        # Finshing.
        "finishing": 6.3,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 3000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jayden Bogle",
        "image": _path.joinpath("jayden_bogle.webp"),
        "age": 2000,
        "height": 178,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.SHEFFIELD_UTD,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.RM],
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
        "shooting": 5.5,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 3800000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    # {
    #     "full_name": "Femi Seriki",
    #     "image": _path.joinpath(".webp"),
    #     "age": 2002,
    #     "height": 180,
    #     "strong_foot": FootChoices.RIGHT,
    #     "morale": MoraleChoices.CONTENT,
    #     "club":  Clubs.SHEFFIELD_UTD,
    #
    #     "position": PositionChoices.RB,
    #     "alt_position": [
    #         PositionChoices.RM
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
    #     "value": 200000,
    #     "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    # },
    {
        "full_name": "Gustavo Hamer",
        "image": _path.joinpath("gustavo_hamer.webp"),
        "age": 1997,
        "height": 169,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.SHEFFIELD_UTD,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM, PositionChoices.RB],
        "xg": 0,


        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 8.0,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 16000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Vini Souza",
        "image": _path.joinpath("vini_souza.webp"),
        "age": 1999,
        "height": 187,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.SHEFFIELD_UTD,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CB, PositionChoices.CM],
        "xg": 0,


        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 12000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "James McAtee",
        "image": _path.joinpath("james_mcatee.webp"),
        "age": 2002,
        "height": 180,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NOTTINGHAM_FOREST,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CAM],
        "xg": 0,


        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.4,
        # Dribbling
        "dribbling": 7.6,
        # Shooting
        "shooting": 7.3,
        # Finshing.
        "finishing": 7.3,
        # Interceptions
        "interceptions": 7.4,
        # Tackling
        "tackling": 6.9,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 6.9,
        "fitness": 6.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 12000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Tom Davies",
        "image": _path.joinpath("tom_davies.webp"),
        "age": 1998,
        "height": 180,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.SHEFFIELD_UTD,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CAM, PositionChoices.CDM],
        "xg": 0,


        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 6.3,
        # Finshing.
        "finishing": 6.5,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.8,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 9000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Anis Slimane",
        "image": _path.joinpath("anis_slimane.webp"),
        "age": 2001,
        "height": 188,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.SHEFFIELD_UTD,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CAM, PositionChoices.CDM],
        "xg": 0,


        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.1,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 7.1,
        # Tackling
        "tackling": 7.1,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 2500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Oliver Norwood",
        "image": _path.joinpath("oliver_norwood.webp"),
        "age": 1991,
        "height": 175,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.SHEFFIELD_UTD,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM, PositionChoices.CAM],
        "xg": 0,


        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 7.3,
        # Sprint Speed
        "speed": 7.1,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 2000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "John Fleck",
        "image": _path.joinpath("john_fleck.webp"),
        "age": 1991,
        "height": 169,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.SHEFFIELD_UTD,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.LM, PositionChoices.CAM],
        "xg": 0,


        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 1000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Ismaila Coulibaly",
        "image": _path.joinpath("coulibaly.webp"),
        "age": 2000,
        "height": 183,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.SHEFFIELD_UTD,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM],
        "xg": 0,


        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 6.5,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 1000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Ben Osborn",
        "image": _path.joinpath("ben_osborn.webp"),
        "age": 1994,
        "height": 176,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.SHEFFIELD_UTD,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.LM, PositionChoices.LB],
        "xg": 0,


        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 7.1,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 6.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 1000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "George Baldock",
        "image": _path.joinpath("george_baldock.webp"),
        "age": 1993,
        "height": 178,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.SHEFFIELD_UTD,
        "position": PositionChoices.RM,
        "alt_position": [PositionChoices.RB],
        "xg": 0,


        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 6.5,
        # Finshing.
        "finishing": 6.5,
        # Interceptions
        "interceptions": 7.5,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 3500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },

    {
        "full_name": "Oli McBurnie",
        "image": _path.joinpath("oli_mcburni.webp"),
        "age": 1996,
        "height": 188,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.SHEFFIELD_UTD,
        "position": PositionChoices.CM,
        "alt_position": [],
        "xg": 0,


        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 6.5,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 6.9,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 7.1,
        # Tackling
        "tackling": 5.8,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 5000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Rhian Brewster",
        "image": _path.joinpath("rhian_brewster.webp"),
        "age": 2000,
        "height": 180,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.SHEFFIELD_UTD,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0,


        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 7.3,
        # Finshing.
        "finishing": 8.2,
        # Interceptions
        "interceptions": 6.5,
        # Tackling
        "tackling": 6.5,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 6.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 4000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Bénie Traoré",
        "image": _path.joinpath("benie_traore.webp"),
        "age": 2002,
        "height": 172,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.SHEFFIELD_UTD,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.RW],
        "xg": 0,


        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 6.5,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 4000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "William Osula",
        "image": _path.joinpath("william_osula.webp"),
        "age": 2003,
        "height": 186,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.NEWCASTLE,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.LW],
        "xg": 0,

        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.6,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 6.5,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.6,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 7.7,
        # Interceptions
        "interceptions": 6.3,
        # Tackling
        "tackling": 6.0,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 6.9,
        "fitness": 7.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 1000000,
        "transfer_status": TransferStatusChoices.LOAN_LISTED,
    },
    # {
    #     "full_name": "Daniel Jebbison",
    #     "image": _path.joinpath(".webp"),
    #     "age": 2003,
    #     "height": 190,
    #     "strong_foot": FootChoices.RIGHT,
    #     "morale": MoraleChoices.VERY_HAPPY,
    #     "club":  Clubs.SHEFFIELD_UTD,
    #
    #     "position": PositionChoices.ST,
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
    #     "value": 1000000,
    #     "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    # },
]
