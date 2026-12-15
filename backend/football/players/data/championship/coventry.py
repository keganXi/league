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


_path = Path("players/static/players/images/championship/coventry/")


PLAYERS = [
    # Goalkeepers
    {
        "full_name": "Oliver Dovin",
        "image": _path.joinpath("oliver_dovin.webp"),
        "age": 2002,
        "height": 188,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.COVENTRY,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.STAR,
        "gk": 7.5,  # Good; young keeper with solid Championship performances
        "passing": 6.8,  # Average; decent distribution
        "vision": 6.0,  # Poor; not a playmaker
        "positioning": 7.2,  # Slightly above average; reliable shot-stopper
        "dribbling": 2.0,  # Poor; typical for GK
        "shooting": 1.5,  # Poor
        "finishing": 1.0,  # Poor
        "interceptions": 2.5,  # Poor
        "tackling": 2.0,  # Poor
        "speed": 6.5,  # Average
        "crossing": 2.0,  # Poor
        "physicality": 7.0,  # Slightly above average; holds his own
        "fitness": 7.5,  # Good; young and durable
        "traits": [],
        "form": 7.5,  # Good; consistent starter
        "value": 4000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    },
    {
        "full_name": "Ben Wilson",
        "image": _path.joinpath("ben_wilson.webp"),
        "age": 1992,
        "height": 186,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.COVENTRY,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.SPORADIC,
        "gk": 6.8,  # Average; backup keeper with limited starts
        "passing": 6.5,  # Average
        "vision": 5.8,  # Poor
        "positioning": 6.8,  # Average; dependable when called upon
        "dribbling": 1.8,  # Poor
        "shooting": 1.0,  # Poor
        "finishing": 1.0,  # Poor
        "interceptions": 2.0,  # Poor
        "tackling": 1.8,  # Poor
        "speed": 6.0,  # Poor
        "crossing": 1.5,  # Poor
        "physicality": 6.8,  # Average
        "fitness": 7.0,  # Slightly above average
        "traits": [],
        "form": 6.5,  # Average; rarely plays
        "value": 500000,
        "transfer_status": TransferStatusChoices.TRANSFER_LISTED
    },
    {
        "full_name": "Brad Collins",
        "image": _path.joinpath("brad_collins.webp"),
        "age": 1997,
        "height": 184,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.COVENTRY,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0.0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        "gk": 6.8,  # Average; competes for backup role
        "passing": 6.5,  # Average
        "vision": 5.5,  # Poor
        "positioning": 6.8,  # Average
        "dribbling": 1.5,  # Poor
        "shooting": 1.0,  # Poor
        "finishing": 1.0,  # Poor
        "interceptions": 2.0,  # Poor
        "tackling": 1.5,  # Poor
        "speed": 6.0,  # Poor
        "crossing": 1.5,  # Poor
        "physicality": 6.8,  # Average
        "fitness": 7.0,  # Slightly above average
        "traits": [],
        "form": 6.5,  # Average; occasional appearances
        "value": 750000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    },
    # Defenders
    {
        "full_name": "Jake Bidwell",
        "image": _path.joinpath("jake_bidwell.webp"),
        "age": 1993,
        "height": 183,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.COVENTRY,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.LWB],
        "xg": 0.1,
        "squad_status": SquadStatusChoices.IMPORTANT,
        "gk": 1.5,
        "passing": 7.0,  # Slightly above average; reliable distributor
        "vision": 6.8,  # Average
        "positioning": 7.2,  # Slightly above average; experienced
        "dribbling": 6.5,  # Average
        "shooting": 5.5,  # Poor
        "finishing": 5.0,  # Poor
        "interceptions": 7.0,  # Slightly above average
        "tackling": 7.5,  # Good; strong defender
        "speed": 6.8,  # Average; aging but mobile
        "crossing": 7.2,  # Slightly above average; key for overlaps
        "physicality": 7.2,  # Slightly above average
        "fitness": 7.2,  # Slightly above average
        "traits": [],
        "form": 7.2,  # Slightly above average; steady
        "value": 1000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    },
    {
        "full_name": "Bobby Thomas",
        "image": _path.joinpath("bobby_thomas.webp"),
        "age": 2001,
        "height": 186,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.COVENTRY,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0.2,
        "squad_status": SquadStatusChoices.STAR,
        "gk": 1.5,
        "passing": 7.0,  # Slightly above average; comfortable on ball
        "vision": 6.5,  # Average
        "positioning": 7.5,  # Good; reads game well
        "dribbling": 5.5,  # Poor
        "shooting": 4.5,  # Poor
        "finishing": 4.5,  # Poor
        "interceptions": 7.5,  # Good; proactive
        "tackling": 7.8,  # Good; strong in duels
        "speed": 6.8,  # Average
        "crossing": 5.0,  # Poor
        "physicality": 7.8,  # Good; physical presence
        "fitness": 7.5,  # Good
        "traits": [],
        "form": 7.8,  # Good; key defender
        "value": 5000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    },
    {
        "full_name": "Joel Latibeaudiere",
        "image": _path.joinpath("joel_latibeaudiere.webp"),
        "age": 2000,
        "height": 180,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.COVENTRY,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.RB],
        "xg": 0.1,
        "squad_status": SquadStatusChoices.IMPORTANT,
        "gk": 1.5,
        "passing": 6.8,  # Average
        "vision": 6.0,  # Poor
        "positioning": 7.2,  # Slightly above average
        "dribbling": 6.0,  # Poor
        "shooting": 4.5,  # Poor
        "finishing": 4.5,  # Poor
        "interceptions": 7.2,  # Slightly above average
        "tackling": 7.5,  # Good
        "speed": 7.0,  # Slightly above average
        "crossing": 5.5,  # Poor
        "physicality": 7.5,  # Good
        "fitness": 7.5,  # Good
        "traits": [],
        "form": 7.2,  # Slightly above average
        "value": 3000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    },
    {
        "full_name": "Milan van Ewijk",
        "image": _path.joinpath("milan_van_ewijk.webp"),
        "age": 2000,
        "height": 175,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.COVENTRY,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.RWB],
        "xg": 0.2,
        "squad_status": SquadStatusChoices.STAR,
        "gk": 1.5,
        "passing": 7.2,  # Slightly above average; supports attack
        "vision": 7.0,  # Slightly above average
        "positioning": 7.5,  # Good; balances defense and attack
        "dribbling": 7.5,  # Good; skillful
        "shooting": 5.5,  # Poor
        "finishing": 5.5,  # Poor
        "interceptions": 7.2,  # Slightly above average
        "tackling": 7.5,  # Good
        "speed": 8.0,  # Very good; rapid wing-back
        "crossing": 7.5,  # Good; delivers quality balls
        "physicality": 7.2,  # Slightly above average
        "fitness": 8.0,  # Very good; tireless
        "traits": [],
        "form": 7.8,  # Good; standout performer
        "value": 6000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    },
    {
        "full_name": "Luis Binks",
        "image": _path.joinpath("luis_binks.webp"),
        "age": 2001,
        "height": 190,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.COVENTRY,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0.1,
        "squad_status": SquadStatusChoices.SQUAD,
        "gk": 1.5,
        "passing": 6.8,  # Average
        "vision": 6.0,  # Poor
        "positioning": 7.0,  # Slightly above average
        "dribbling": 5.5,  # Poor
        "shooting": 4.0,  # Poor
        "finishing": 4.0,  # Poor
        "interceptions": 7.0,  # Slightly above average
        "tackling": 7.2,  # Slightly above average
        "speed": 6.5,  # Average
        "crossing": 5.0,  # Poor
        "physicality": 7.5,  # Good
        "fitness": 7.2,  # Slightly above average
        "traits": [],
        "form": 6.8,  # Average; rotational
        "value": 2000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    },
    {
        "full_name": "Jay Dasilva",
        "image": _path.joinpath("jay_dasilva.webp"),
        "age": 1998,
        "height": 170,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.COVENTRY,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.LWB],
        "xg": 0.1,
        "squad_status": SquadStatusChoices.SQUAD,
        "gk": 1.5,
        "passing": 7.0,  # Slightly above average
        "vision": 6.8,  # Average
        "positioning": 7.0,  # Slightly above average
        "dribbling": 7.0,  # Slightly above average
        "shooting": 5.0,  # Poor
        "finishing": 5.0,  # Poor
        "interceptions": 6.8,  # Average
        "tackling": 7.2,  # Slightly above average
        "speed": 7.5,  # Good; quick for a full-back
        "crossing": 7.0,  # Slightly above average
        "physicality": 6.8,  # Average
        "fitness": 7.5,  # Good
        "traits": [],
        "form": 7.0,  # Slightly above average
        "value": 2500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    },
    {
        "full_name": "Liam Kitching",
        "image": _path.joinpath("liam_kitching.webp"),
        "age": 1999,
        "height": 191,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.COVENTRY,
        "position": PositionChoices.CB,
        "alt_position": [],
        "xg": 0.1,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        "gk": 1.5,
        "passing": 6.5,  # Average
        "vision": 6.0,  # Poor
        "positioning": 7.0,  # Slightly above average
        "dribbling": 5.5,  # Poor
        "shooting": 4.0,  # Poor
        "finishing": 4.0,  # Poor
        "interceptions": 7.0,  # Slightly above average
        "tackling": 7.2,  # Slightly above average
        "speed": 6.5,  # Average
        "crossing": 5.0,  # Poor
        "physicality": 7.8,  # Good; aerially strong
        "fitness": 7.2,  # Slightly above average
        "traits": [],
        "form": 6.8,  # Average
        "value": 2000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    },
    # Midfielders
    {
        "full_name": "Ben Sheaf",
        "image": _path.joinpath("ben_sheaf.webp"),
        "age": 1998,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.COVENTRY,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM],
        "xg": 0.2,
        "squad_status": SquadStatusChoices.STAR,
        "gk": 1.5,
        "passing": 7.8,  # Good; dictates play
        "vision": 7.5,  # Good; reads game well
        "positioning": 7.8,  # Good; anchors midfield
        "dribbling": 7.2,  # Slightly above average
        "shooting": 6.5,  # Average
        "finishing": 6.0,  # Poor
        "interceptions": 7.5,  # Good; breaks up play
        "tackling": 7.8,  # Good; tenacious
        "speed": 7.0,  # Slightly above average
        "crossing": 6.5,  # Average
        "physicality": 7.5,  # Good
        "fitness": 8.0,  # Very good; covers ground
        "traits": [],
        "form": 8.0,  # Very good; team linchpin
        "value": 8000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    },
    {
        "full_name": "Josh Eccles",
        "image": _path.joinpath("josh_eccles.webp"),
        "age": 2000,
        "height": 181,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.COVENTRY,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM],
        "xg": 0.1,
        "squad_status": SquadStatusChoices.IMPORTANT,
        "gk": 1.5,
        "passing": 7.2,  # Slightly above average
        "vision": 7.0,  # Slightly above average
        "positioning": 7.2,  # Slightly above average
        "dribbling": 6.8,  # Average
        "shooting": 6.0,  # Poor
        "finishing": 5.5,  # Poor
        "interceptions": 7.0,  # Slightly above average
        "tackling": 7.2,  # Slightly above average
        "speed": 7.0,  # Slightly above average
        "crossing": 6.5,  # Average
        "physicality": 7.0,  # Slightly above average
        "fitness": 7.8,  # Good
        "traits": [],
        "form": 7.2,  # Slightly above average
        "value": 3000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    },
    {
        "full_name": "Jamie Allen",
        "image": _path.joinpath("jamie_allen.webp"),
        "age": 1995,
        "height": 180,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.COVENTRY,
        "position": PositionChoices.CM,
        "alt_position": [],
        "xg": 0.1,
        "squad_status": SquadStatusChoices.SQUAD,
        "gk": 1.5,
        "passing": 7.0,  # Slightly above average
        "vision": 6.8,  # Average
        "positioning": 7.0,  # Slightly above average
        "dribbling": 6.5,  # Average
        "shooting": 6.0,  # Poor
        "finishing": 5.5,  # Poor
        "interceptions": 6.8,  # Average
        "tackling": 7.0,  # Slightly above average
        "speed": 6.8,  # Average
        "crossing": 6.5,  # Average
        "physicality": 7.0,  # Slightly above average
        "fitness": 7.5,  # Good
        "traits": [],
        "form": 6.8,  # Average
        "value": 1500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    },
    {
        "full_name": "Jack Rudoni",
        "image": _path.joinpath("jack_rudoni.webp"),
        "age": 2001,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.COVENTRY,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.CM],
        "xg": 0.3,
        "squad_status": SquadStatusChoices.STAR,
        "gk": 1.5,
        "passing": 7.5,  # Good; creative outlet
        "vision": 7.8,  # Good; finds key passes
        "positioning": 7.2,  # Slightly above average
        "dribbling": 7.5,  # Good; carries ball well
        "shooting": 7.0,  # Slightly above average
        "finishing": 7.0,  # Slightly above average
        "interceptions": 5.5,  # Poor
        "tackling": 5.5,  # Poor
        "speed": 7.2,  # Slightly above average
        "crossing": 7.0,  # Slightly above average
        "physicality": 7.0,  # Slightly above average
        "fitness": 7.8,  # Good
        "traits": ["Creative Machine"],
        "form": 7.8,  # Good; impactful signing
        "value": 6000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    },
    {
        "full_name": "Victor Torp",
        "image": _path.joinpath("victor_torp.webp"),
        "age": 1999,
        "height": 178,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.COVENTRY,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CDM],
        "xg": 0.2,
        "squad_status": SquadStatusChoices.IMPORTANT,
        "gk": 1.5,
        "passing": 7.5,  # Good; precise
        "vision": 7.2,  # Slightly above average
        "positioning": 7.2,  # Slightly above average
        "dribbling": 7.0,  # Slightly above average
        "shooting": 6.8,  # Average
        "finishing": 6.0,  # Poor
        "interceptions": 7.0,  # Slightly above average
        "tackling": 7.2,  # Slightly above average
        "speed": 7.0,  # Slightly above average
        "crossing": 6.8,  # Average
        "physicality": 7.0,  # Slightly above average
        "fitness": 7.8,  # Good
        "traits": [],
        "form": 7.5,  # Good
        "value": 4000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    },
    # Forwards
    {
        "full_name": "Haji Wright",
        "image": _path.joinpath("haji_wright.webp"),
        "age": 1998,
        "height": 193,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.COVENTRY,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.ST],
        "xg": 0.6,
        "squad_status": SquadStatusChoices.STAR,
        "gk": 1.5,
        "passing": 7.0,  # Slightly above average
        "vision": 7.2,  # Slightly above average
        "positioning": 7.8,  # Good; finds space
        "dribbling": 7.8,  # Good; dangerous on wing
        "shooting": 8.0,  # Very good; clinical
        "finishing": 8.2,  # Very good; top scorer
        "interceptions": 4.5,  # Poor
        "tackling": 4.0,  # Poor
        "speed": 8.0,  # Very good; explosive
        "crossing": 7.0,  # Slightly above average
        "physicality": 7.8,  # Good; strong
        "fitness": 8.0,  # Very good
        "traits": ["Goal Machine"],
        "form": 8.2,  # Very good; in-form
        "value": 10000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    },
    {
        "full_name": "Ellis Simms",
        "image": _path.joinpath("ellis_simms.webp"),
        "age": 2001,
        "height": 191,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.COVENTRY,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0.5,
        "squad_status": SquadStatusChoices.STAR,
        "gk": 1.5,
        "passing": 6.5,  # Average
        "vision": 6.5,  # Average
        "positioning": 7.5,  # Good; poacher
        "dribbling": 7.0,  # Slightly above average
        "shooting": 7.5,  # Good
        "finishing": 7.8,  # Good; reliable scorer
        "interceptions": 4.0,  # Poor
        "tackling": 3.5,  # Poor
        "speed": 7.5,  # Good; quick for size
        "crossing": 6.0,  # Poor
        "physicality": 7.8,  # Good; physical presence
        "fitness": 7.8,  # Good
        "traits": [],
        "form": 7.8,  # Good; consistent
        "value": 7000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    },
    {
        "full_name": "Tatsuhiro Sakamoto",
        "image": _path.joinpath("tatsuhiro_sakamoto.webp"),
        "age": 1996,
        "height": 170,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.COVENTRY,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.LW],
        "xg": 0.3,
        "squad_status": SquadStatusChoices.IMPORTANT,
        "gk": 1.5,
        "passing": 7.0,  # Slightly above average
        "vision": 7.0,  # Slightly above average
        "positioning": 7.2,  # Slightly above average
        "dribbling": 7.5,  # Good; tricky winger
        "shooting": 6.8,  # Average
        "finishing": 7.0,  # Slightly above average
        "interceptions": 5.0,  # Poor
        "tackling": 4.5,  # Poor
        "speed": 7.8,  # Good; pacey
        "crossing": 7.2,  # Slightly above average
        "physicality": 6.8,  # Average
        "fitness": 7.5,  # Good
        "traits": [],
        "form": 7.2,  # Slightly above average
        "value": 4000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    },
    {
        "full_name": "Ephron Mason-Clark",
        "image": _path.joinpath("ephron_mason_clark.webp"),
        "age": 1999,
        "height": 178,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.GOOD,
        "club": Clubs.COVENTRY,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.RW],
        "xg": 0.3,
        "squad_status": SquadStatusChoices.SQUAD,
        "gk": 1.5,
        "passing": 6.8,  # Average
        "vision": 7.0,  # Slightly above average
        "positioning": 7.0,  # Slightly above average
        "dribbling": 7.5,  # Good; skillful
        "shooting": 6.8,  # Average
        "finishing": 7.0,  # Slightly above average
        "interceptions": 4.5,  # Poor
        "tackling": 4.0,  # Poor
        "speed": 7.8,  # Good; quick
        "crossing": 7.0,  # Slightly above average
        "physicality": 7.0,  # Slightly above average
        "fitness": 7.5,  # Good
        "traits": [],
        "form": 7.0,  # Slightly above average
        "value": 3500000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    },
    {
        "full_name": "Fabio Tavares",
        "image": _path.joinpath("fabio_tavares.webp"),
        "age": 2001,
        "height": 180,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.COVENTRY,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0.2,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        "gk": 1.5,
        "passing": 6.5,  # Average
        "vision": 6.5,  # Average
        "positioning": 6.8,  # Average
        "dribbling": 6.8,  # Average
        "shooting": 6.5,  # Average
        "finishing": 6.8,  # Average
        "interceptions": 4.0,  # Poor
        "tackling": 3.5,  # Poor
        "speed": 7.2,  # Slightly above average
        "crossing": 6.0,  # Poor
        "physicality": 6.8,  # Average
        "fitness": 7.2,  # Slightly above average
        "traits": [],
        "form": 6.5,  # Average
        "value": 1000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE
    },
]
