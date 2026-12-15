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


from django.db.models.functions.text import Left
from clubs.models import ChampionshipChoices as Clubs
from players.models import (
    FootChoices,
    PositionChoices,
    SquadStatusChoices,
    TraitChoices,
    TransferStatusChoices,
    MoraleChoices,
)
from pathlib import Path


_path = Path("players/static/players/images/championship/watford/")

# Error in line 625: `Squad onStatusChoices.SQUAD` is a syntax error
# should be: `SquadStatusChoices.SQUAD`
PLAYERS = [
     # Goalkeepers (3)
     {
         "full_name": "Daniel Bachmann",
         "image": _path.joinpath("daniel_bachmann.webp"),
         "age": 1994,
         "height": 191,
         "strong_foot": FootChoices.RIGHT,
         "morale": MoraleChoices.VERY_HAPPY,
         "club": Clubs.WATFORD,
         "position": PositionChoices.GK,
         "alt_position": [],
         "xg": 0.0,
         "squad_status": SquadStatusChoices.STAR,
         "gk": 7.8,
         "passing": 6.8,
         "vision": 6.0,
         "positioning": 7.5,
         "dribbling": 2.0,
         "shooting": 1.5,
         "finishing": 1.0,
         "interceptions": 2.5,
         "tackling": 2.0,
         "speed": 6.5,
         "crossing": 2.0,
         "physicality": 7.5,
         "fitness": 7.8,
         "traits": [],
         "form": 7.5,
         "value": 2500000,
         "transfer_status": TransferStatusChoices.NOT_FOR_SALE
     },
     # Defenders (9)
     {
         "full_name": "Ryan Porteous",
         "image": _path.joinpath("ryan_porteous.webp"),
         "age": 1999,
         "height": 188,
         "strong_foot": FootChoices.RIGHT,
         "morale": MoraleChoices.GOOD,
         "club": Clubs.WATFORD,
         "position": PositionChoices.CB,
         "alt_position": [],
         "xg": 0.1,
         "squad_status": SquadStatusChoices.IMPORTANT,
         "gk":1.5,
         "passing": 6.5,
         "vision": 6.0,
         "positioning": 7.5,
         "dribbling": 5.0,
         "shooting": 4.5,
         "finishing": 4.0,
         "interceptions": 7.2,
         "tackling": 7.5,
         "speed": 6.5,
         "crossing": 5.0,
         "physicality": 7.8,
         "fitness": 7.5,
         "traits": [],
         "form": 7.2,
         "value": 2000000,
         "transfer_status": TransferStatusChoices.NOT_FOR_SALE
     },
     {
         "full_name": "Mattie Pollock",
         "image": _path.joinpath("mattie_pollock.webp"),
         "age": 2001,
         "height": 190,
         "strong_foot": FootChoices.RIGHT,
         "morale": MoraleChoices.CONTENT,
         "club": Clubs.WATFORD,
         "position": PositionChoices.CB,
         "alt_position": [],
         "xg": 0.1,
         "squad_status": SquadStatusChoices.SQUAD,
         "gk": 1.5,
         "passing": 6.5,
         "vision": 6.0,
         "positioning": 7.0,
         "dribbling": 5.5,
         "shooting": 4.0,
         "finishing": 4.5,
         "interceptions": 6.8,
         "tackling": 7.2,
         "speed": 6.5,
         "crossing": 5.0,
         "physicality": 7.5,
         "fitness": 7.0,
         "traits": [],
         "form": 6.8,
         "value": 1000000,
         "transfer_status": TransferStatusChoices.NOT_FOR_SALE
     },
     {
         "full_name": "James Morris",
         "image": _path.joinpath("james_morris.webp"),
         "age": 2001,
         "height": 177,
         "strong_foot": FootChoices.LEFT,
         "morale": MoraleChoices.GOOD,
         "club": Clubs.WATFORD,
         "position": PositionChoices.LB,
         "alt_position": [PositionChoices.LWB],
         "xg": 0.1,
         "squad_status": SquadStatusChoices.IMPORTANT,
         "gk": 1.5,
         "passing": 6.8,
         "vision": 6.5,
         "positioning": 7.0,
         "dribbling": 6.8,
         "shooting": 5.5,
         "finishing": 5.0,
         "interceptions": 6.8,
         "tackling": 7.2,
         "speed": 7.2,
         "crossing": 7.0,
         "physicality": 6.8,
         "fitness": 7.2,
         "traits": [],
         "form": 7.0,
         "value": 800000,
         "transfer_status": TransferStatusChoices.NOT_FOR_SALE
     },
     {
         "full_name": "Jeremy Ngakia",
         "image": _path.joinpath("jeremy_ngakia.webp"),
         "age": 2000,
         "height": 184,
         "strong_foot": FootChoices.RIGHT,
         "morale": MoraleChoices.CONTENT,
         "club": Clubs.WATFORD,
         "position": PositionChoices.RB,
         "alt_position": [],
         "xg": 0.1,
         "squad_status": SquadStatusChoices.SQUAD,
         "gk": 1.5,
         "passing": 6.5,
         "vision": 6.2,
         "positioning": 6.8,
         "dribbling": 7.0,
         "shooting": 5.0,
         "finishing": 4.5,
         "interceptions": 6.5,
         "tackling": 6.8,
         "speed": 7.5,
         "crossing": 6.8,
         "physicality": 6.8,
         "fitness": 7.0,
         "traits": [],
         "form": 6.8,
         "value": 1000000,
         "transfer_status": TransferStatusChoices.NOT_FOR_SALE
     },
     {
         "full_name": "Kevin Keben",
         "image": _path.joinpath("kevin_keben.webp"),
         "age": 2004,
         "height": 187,
         "strong_foot": FootChoices.RIGHT,
         "morale": MoraleChoices.CONTENT,
         "club": Clubs.WATFORD,
         "position": PositionChoices.CB,
         "alt_position": [],
         "xg": 0.1,
         "squad_status": SquadStatusChoices.ROTATIONAL,
         "gk": 1.5,
         "passing": 6.2,
         "vision": 5.8,
         "positioning": 6.8,
         "dribbling": 5.5,
         "shooting": 4.0,
         "finishing": 4.0,
         "interceptions": 6.5,
         "tackling": 6.8,
         "speed": 6.8,
         "crossing": 5.0,
         "physicality": 7.2,
         "fitness": 6.8,
         "traits": [],
         "form": 6.5,
         "value": 500000,
         "transfer_status": TransferStatusChoices.NOT_FOR_SALE
     },
     {
         "full_name": "Antonio Tikvić",
         "image": _path.joinpath("antonio_tikvic.webp"),
         "age": 2004,
         "height": 195,
         "strong_foot": FootChoices.RIGHT,
         "morale": MoraleChoices.CONTENT,
         "club": Clubs.WATFORD,
         "position": PositionChoices.CB,
         "alt_position": [],
         "xg": 0.1,
         "squad_status": SquadStatusChoices.ROTATIONAL,
         "gk": 1.5,
         "passing": 6.5,
         "vision": 6.0,
         "positioning": 6.8,
         "dribbling": 5.0,
         "shooting": 4.0,
         "finishing": 4.5,
         "interceptions": 6.5,
         "tackling": 7.0,
         "speed": 6.5,
         "crossing": 5.0,
         "physicality": 7.5,
         "fitness": 7.0,
         "traits": [],
         "form": 6.8,
         "value": 600000,
         "transfer_status": TransferStatusChoices.NOT_FOR_SALE
     },
     {
         "full_name": "Albert Eames",
         "image": _path.joinpath("albert_eames.jpeg"),
         "age": 2006,
         "height": 178,
         "strong_foot": FootChoices.RIGHT,
         "morale": MoraleChoices.GOOD,
         "club": Clubs.WATFORD,
         "position": PositionChoices.LB,
         "alt_position": [],
         "xg": 0.1,
         "squad_status": SquadStatusChoices.SPORADIC,
         "gk": 1.5,
         "passing": 6.5,
         "vision": 6.2,
         "positioning": 6.5,
         "dribbling": 6.8,
         "shooting": 5.0,
         "finishing": 4.5,
         "interceptions": 6.5,
         "tackling": 6.8,
         "speed": 7.2,
         "crossing": 6.5,
         "physicality": 6.5,
         "fitness": 7.0,
         "traits": [],
         "form": 6.5,
         "value": 400000,
         "transfer_status": TransferStatusChoices.NOT_FOR_SALE
     },
     # Midfielders (7)
     {
         "full_name": "Tom Dele-Bashiru",
         "image": _path.joinpath("tom_dele_bashiru.webp"),
         "age": 1999,
         "height": 183,
         "strong_foot": FootChoices.RIGHT,
         "morale": MoraleChoices.VERY_HAPPY,
         "club": Clubs.WATFORD,
         "position": PositionChoices.CM,
         "alt_position": [PositionChoices.CAM],
         "xg": 0.3,
         "squad_status": SquadStatusChoices.STAR,
         "gk": 1.5,
         "passing": 7.5,
         "vision": 7.2,
         "positioning": 7.5,
         "dribbling": 7.5,
         "shooting": 7.0,
         "finishing": 6.8,
         "interceptions": 6.8,
         "tackling": 7.0,
         "speed": 7.5,
         "crossing": 6.8,
         "physicality": 7.5,
         "fitness": 7.8,
         "traits": [],
         "form": 7.5,
         "value": 3000000,
         "transfer_status": TransferStatusChoices.NOT_FOR_SALE
     },
     {
         "full_name": "Imran Louza",
         "image": _path.joinpath("imran_louza.webp"),
         "age": 1999,
         "height": 178,
         "strong_foot": FootChoices.LEFT,
         "morale": MoraleChoices.GOOD,
         "club": Clubs.WATFORD,
         "position": PositionChoices.CAM,
         "alt_position": [PositionChoices.CM],
         "xg": 0.2,
         "squad_status": SquadStatusChoices.IMPORTANT,
         "gk": 1.5,
         "passing": 7.5,
         "vision": 7.8,
         "positioning": 7.2,
         "dribbling": 7.5,
         "shooting": 7.0,
         "finishing": 6.5,
         "interceptions": 6.0,
         "tackling": 6.2,
         "speed": 7.0,
         "crossing": 7.2,
         "physicality": 6.8,
         "fitness": 7.5,
         "traits": [],
         "form": 7.2,
         "value": 2500000,
         "transfer_status": TransferStatusChoices.NOT_FOR_SALE
     },
     {
         "full_name": "Jake Livermore",
         "image": _path.joinpath("jake_livermore.webp"),
         "age": 1989,
         "height": 180,
         "strong_foot": FootChoices.RIGHT,
         "morale": MoraleChoices.CONTENT,
         "club": Clubs.WATFORD,
         "position": PositionChoices.CDM,
         "alt_position": [PositionChoices.CM],
         "xg": 0.1,
         "squad_status": SquadStatusChoices.SQUAD,
         "gk": 1.5,
         "passing": 7.0,
         "vision": 6.8,
         "positioning": 7.2,
         "dribbling": 6.5,
         "shooting": 6.0,
         "finishing": 5.5,
         "interceptions": 7.2,
         "tackling": 7.5,
         "speed": 6.5,
         "crossing": 6.0,
         "physicality": 7.2,
         "fitness": 7.0,
         "traits": [],
         "form": 6.8,
         "value": 500000,
         "transfer_status": TransferStatusChoices.NOT_FOR_SALE
     },
     {
         "full_name": "Pierre Dwomoh",
         "image": _path.joinpath("pierre_dwomoh.webp"),
         "age": 2004,
         "height": 188,
         "strong_foot": FootChoices.RIGHT,
         "morale": MoraleChoices.GOOD,
         "club": Clubs.WATFORD,
         "position": PositionChoices.CM,
         "alt_position": [],
         "xg": 0.1,
         "squad_status": SquadStatusChoices.ROTATIONAL,
         "gk": 1.5,
         "passing": 6.8,
         "vision": 6.5,
         "positioning": 6.8,
         "dribbling": 7.0,
         "shooting": 6.0,
         "finishing": 5.5,
         "interceptions": 6.5,
         "tackling": 6.8,
         "speed": 7.0,
         "crossing": 6.0,
         "physicality": 7.2,
         "fitness": 7.2,
         "traits": [],
         "form": 6.8,
         "value": 600000,
         "transfer_status": TransferStatusChoices.NOT_FOR_SALE
     },
     {
         "full_name": "Edo Kayembe",
         "image": _path.joinpath("edo_kayembe.webp"),
         "age": 1998,
         "height": 183,
         "strong_foot": FootChoices.LEFT,
         "morale": MoraleChoices.GOOD,
         "club": Clubs.WATFORD,
         "position": PositionChoices.CDM,
         "alt_position": [PositionChoices.CM],
         "xg": 0.2,
         "squad_status": SquadStatusChoices.IMPORTANT,
         "gk": 1.5,
         "passing": 7.2,
         "vision": 7.0,
         "positioning": 7.5,
         "dribbling": 6.8,
         "shooting": 6.5,
         "finishing": 6.0,
         "interceptions": 7.5,
         "tackling": 7.5,
         "speed": 7.0,
         "crossing": 6.5,
         "physicality": 7.5,
         "fitness": 7.5,
         "traits": [],
         "form": 7.2,
         "value": 2000000,
         "transfer_status": TransferStatusChoices.NOT_FOR_SALE
     },
     {
         "full_name": "Giorgi Chakvetadze",
         "image": _path.joinpath("giorgi_chakvetadze.webp"),
         "age": 1999,
         "height": 183,
         "strong_foot": FootChoices.RIGHT,
         "morale": MoraleChoices.GOOD,
         "club": Clubs.WATFORD,
         "position": PositionChoices.CAM,
         "alt_position": [PositionChoices.LW],
         "xg": 0.3,
         "squad_status": SquadStatusChoices.STAR,
         "gk": 1.5,
         "passing": 7.5,
         "vision": 7.8,
         "positioning": 7.2,
         "dribbling": 7.8,
         "shooting": 7.2,
         "finishing": 6.8,
         "interceptions": 5.5,
         "tackling": 5.8,
         "speed": 7.5,
         "crossing": 7.2,
         "physicality": 6.8,
         "fitness": 7.5,
         "traits": [],
         "form": 7.5,
         "value": 3000000,
         "transfer_status": TransferStatusChoices.NOT_FOR_SALE
     },
     # Forwards (6)
     {
         "full_name": "Mileta Rajović",
         "image": _path.joinpath("mileta_rajovic.webp"),
         "age": 1999,
         "height": 189,
         "strong_foot": FootChoices.RIGHT,
         "morale": MoraleChoices.GOOD,
         "club": Clubs.WATFORD,
         "position": PositionChoices.ST,
         "alt_position": [],
         "xg": 0.5,
         "squad_status": SquadStatusChoices.STAR,
         "gk": 1.5,
         "passing": 6.5,
         "vision": 6.5,
         "positioning": 7.2,
         "dribbling": 6.5,
         "shooting": 7.0,
         "finishing": 7.2,
         "interceptions": 4.0,
         "tackling": 3.5,
         "speed": 6.8,
         "crossing": 5.5,
         "physicality": 7.8,
         "fitness": 7.5,
         "traits": [],
         "form": 7.2,
         "value": 2500000,
         "transfer_status": TransferStatusChoices.NOT_FOR_SALE
     },
     {
         "full_name": "Rocco Vata",
         "image": _path.joinpath("rocco_vata.webp"),
         "age": 2005,
         "height": 175,
         "strong_foot": FootChoices.RIGHT,
         "morale": MoraleChoices.GOOD,
         "club": Clubs.WATFORD,
         "position": PositionChoices.ST,
         "alt_position": [PositionChoices.RW],
         "xg": 0.2,
         "squad_status": SquadStatusChoices.ROTATIONAL,
         "gk": 1.5,
         "passing": 6.5,
         "vision": 6.5,
         "positioning": 6.8,
         "dribbling": 7.2,
         "shooting": 6.8,
         "finishing": 7.0,
         "interceptions": 4.0,
         "tackling": 3.5,
         "speed": 7.5,
         "crossing": 6.5,
         "physicality": 6.5,
         "fitness": 7.2,
         "traits": [],
         "form": 6.8,
         "value": 800000,
         "transfer_status": TransferStatusChoices.NOT_FOR_SALE
     },
     {
         "full_name": "Amin Nabizada",
         "image": _path.joinpath("amin_nabizada.png"),
         "age": 2007,
         "height": 182,
         "strong_foot": FootChoices.RIGHT,
         "morale": MoraleChoices.CONTENT,
         "club": Clubs.WATFORD,
         "position": PositionChoices.ST,
         "alt_position": [],
         "xg": 0.1,
         "squad_status": SquadStatusChoices.SPORADIC,
         "gk": 1.5,
         "passing": 6.0,
         "vision": 6.0,
         "positioning": 6.5,
         "dribbling": 6.8,
         "shooting": 6.5,
         "finishing": 6.8,
         "interceptions": 4.0,
         "tackling": 3.5,
         "speed": 7.0,
         "crossing": 5.5,
         "physicality": 6.5,
         "fitness": 7.0,
         "traits": [],
         "form": 6.5,
         "value": 300000,
         "transfer_status": TransferStatusChoices.NOT_FOR_SALE
     }
 ]
