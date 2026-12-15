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


_path = Path("players/static/players/images/premier_league/luton_town/")



PLAYERS = [
    {
        "full_name": "Thomas Kiminski",
        "image": _path.joinpath("kaminski.webp"),
        "age": 1992,
        "height": 190,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LUTON_TOWN,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,
        
        
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 8.2,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 6.1,
        # Postioning
        "positioning": 7.1,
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
        "value": 2800000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Tim Krul",
        "image": _path.joinpath("tim_krul.webp"),
        "age": 1988,
        "height": 193,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.LUTON_TOWN,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,
        
        
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 8.0,
        # Passing
        "passing": 6.5,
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
        "speed": 6.3,
        # Crossing
        "crossing": 5.4,
        # Physicality
        "physicality": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 600000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "James Shea",
        "image": _path.joinpath("james_shea.webp"),
        "age": 1991,
        "height": 186,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.LUTON_TOWN,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,
        
        
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 7.3,
        # Passing
        "passing": 6.3,
        # Vision
        "vision": 5.8,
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
        "speed": 6.5,
        # Crossing
        "crossing": 5.4,
        # Physicality
        "physicality": 6.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 200000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Tom Lockyer",
        "image": _path.joinpath("tom_lockyer.webp"),
        "age": 1994,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LUTON_TOWN,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.CDM, PositionChoices.RB],
        "xg": 0,
        
        
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 6.5,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.0,
        # Shooting
        "shooting": 6.0,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.0,
        # Crossing
        "crossing": 6.3,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 3000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Mads Andersen",
        "image": _path.joinpath("mads_andersen.webp"),
        "age": 1997,
        "height": 194,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LUTON_TOWN,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        
        
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 6.9,
        # Shooting
        "shooting": 5.5,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.1,
        # Crossing
        "crossing": 6.3,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 3000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Teden Mengi",
        "image": _path.joinpath("teden_mengi.webp"),
        "age": 2002,
        "height": 186,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LUTON_TOWN,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0,
        
        
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 6.0,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 6.3,
        # Shooting
        "shooting": 2.3,
        # Finshing.
        "finishing": 5.5,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.3,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 4.4,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 2000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Reece Burke",
        "image": _path.joinpath("reece_burke.webp"),
        "age": 1996,
        "height": 189,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LUTON_TOWN,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.RB],
        "xg": 0,
        
        
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 3.5,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 6.5,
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
        "crossing": 6.5,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 1800000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Gabriel Osho",
        "image": _path.joinpath("gabriel_osho.webp"),
        "age": 1998,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LUTON_TOWN,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.CDM, PositionChoices.RB],
        "xg": 0,
        
        
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 3.5,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 6.5,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 6.0,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 7.3,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 600000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Ryan Giles",
        "image": _path.joinpath("ryan_giles.webp"),
        "age": 2000,
        "height": 179,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LUTON_TOWN,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.LM, PositionChoices.LW],
        "xg": 0,
        
        
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 3.5,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.3,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 7.1,
        # Tackling
        "tackling": 6.5,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 8.0,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 6000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Alfie Doughty",
        "image": _path.joinpath("alfie_doughty.webp"),
        "age": 1999,
        "height": 183,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LUTON_TOWN,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.LM, PositionChoices.RB],
        "xg": 0,
        
        
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 3.5,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.8,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.3,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 7.1,
        # Tackling
        "tackling": 6.5,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 8.0,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 2200000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Amari'i Bell",
        "image": _path.joinpath("amari_bell.webp"),
        "age": 1994,
        "height": 180,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.LUTON_TOWN,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.LM],
        "xg": 0,
        
        
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 3.5,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 6.9,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 6.0,
        # Finshing.
        "finishing": 6.0,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 7.3,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 2000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Dan Potts",
        "image": _path.joinpath("dan_potts.webp"),
        "age": 1994,
        "height": 173,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.LUTON_TOWN,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.CB],
        "xg": 0,
        
        
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 3.5,
        # Passing
        "passing": 6.9,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 6.3,
        # Finshing.
        "finishing": 6.5,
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
        "value": 1000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Issa Kaboré",
        "image": _path.joinpath("issa_kabore.webp"),
        "age": 2001,
        "height": 180,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LUTON_TOWN,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.RM],
        "xg": 0,
        
        
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 3.5,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 6.9,
        # Postioning
        "positioning": 7.8,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 6.5,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 7.1,
        # Tackling
        "tackling": 7.1,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 7.1,
        # Physicality
        "physicality": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 7000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Marvelous Nakamba",
        "image": _path.joinpath("marvelous_nakamba.webp"),
        "age": 1994,
        "height": 177,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LUTON_TOWN,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM],
        "xg": 0,
        
        
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 8.0,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 6.9,
        # Finshing.
        "finishing": 6.3,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 8.0,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 4000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Pelly Ruddock Mpanzu",
        "image": _path.joinpath("mpanzu.webp"),
        "age": 1994,
        "height": 175,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LUTON_TOWN,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CB, PositionChoices.CM],
        "xg": 0,
        
        
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 6.5,
        # Interceptions
        "interceptions": 7.3,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 6.3,
        # Physicality
        "physicality": 8.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 1000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Albert Lokonga",
        "image": _path.joinpath("lokonga.webp"),
        "age": 1999,
        "height": 183,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LUTON_TOWN,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM],
        "xg": 0,
        
        
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.3,
        # Finshing.
        "finishing": 6.5,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 15000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    
    {
        "full_name": "Jordan Clark",
        "image": _path.joinpath("jordan_clark.webp"),
        "age": 1993,
        "height": 183,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.LUTON_TOWN,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CAM, PositionChoices.RM],
        "xg": 0,
        
        
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.3,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 7.3,
        # Interceptions
        "interceptions": 7.0,
        # Tackling
        "tackling": 6.5,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 7.5,
        # Physicality
        "physicality": 6.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 900000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Luke Berry",
        "image": _path.joinpath("luke_berry.webp"),
        "age": 1992,
        "height": 177,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LUTON_TOWN,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.RM, PositionChoices.CAM],
        "xg": 0,
        
        
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 7.3,
        # Interceptions
        "interceptions": 6.9,
        # Tackling
        "tackling": 7.1,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 400000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Tahith Chong",
        "image": _path.joinpath("tahith_chong.webp"),
        "age": 1999,
        "height": 185,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LUTON_TOWN,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.RW, PositionChoices.LW],
        "xg": 0,
        
        
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 7.0,
        # Interceptions
        "interceptions": 3.3,
        # Tackling
        "tackling": 6.3,
        # Sprint Speed
        "speed": 8.0,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 6.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 4500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Chiedozie Ogbene",
        "image": _path.joinpath("ogbene.webp"),
        "age": 1997,
        "height": 181,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LUTON_TOWN,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.LW],
        "xg": 0,
        
        
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.0,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 7.3,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 6.3,
        # Tackling
        "tackling": 6.3,
        # Sprint Speed
        "speed": 8.4,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 2000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Andros Townsend",
        "image": _path.joinpath("andros_townsend.webp"),
        "age": 1991,
        "height": 181,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LUTON_TOWN,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.LW, PositionChoices.ST],
        "xg": 0,
        
        
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.1,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 7.8,
        # Finshing.
        "finishing": 6.9,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 6.0,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 8.0,
        # Physicality
        "physicality": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 1500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Carlton Morris",
        "image": _path.joinpath("carlton_morris.webp"),
        "age": 1995,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LUTON_TOWN,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.RW, PositionChoices.LW],
        "xg": 0,
        
        
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 6.3,
        # Tackling
        "tackling": 6.5,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 10000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Elijah Adebayo",
        "image": _path.joinpath("adebayo.webp"),
        "age": 1998,
        "height": 193,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LUTON_TOWN,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0,
        
        
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.0,
        # Vision
        "vision": 6.5,
        # Postioning
        "positioning": 7.0,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 6.9,
        # Finshing.
        "finishing": 7.8,
        # Interceptions
        "interceptions": 6.9,
        # Tackling
        "tackling": 6.9,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 6.3,
        # Physicality
        "physicality": 7.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 6000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jacob Brown",
        "image": _path.joinpath("jacob_brown.webp"),
        "age": 1998,
        "height": 178,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LUTON_TOWN,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.RW],
        "xg": 0,
        
        
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.0,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.5,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 6.0,
        # Tackling
        "tackling": 6.3,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 4000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Cauley Woodrow",
        "image": _path.joinpath("woodrow.webp"),
        "age": 1994,
        "height": 184,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.LUTON_TOWN,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0,
        
        
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.5,
        # Passing
        "passing": 7.1,
        # Vision
        "vision": 7.3,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.1,
        # Shooting
        "shooting": 7.3,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 6.3,
        # Tackling
        "tackling": 6.3,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 1200000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
]
