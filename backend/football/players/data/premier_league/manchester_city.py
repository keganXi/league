from pathlib import Path

from clubs.models import LaLigaChoices, PremierLeagueChoices as Clubs
from players.models import (
    FootChoices,
    MoraleChoices,
    PositionChoices,
    SquadStatusChoices,
    TraitChoices,
    TransferStatusChoices,
)

_path = Path("players/static/players/images/premier_league/manchester_city/")


PLAYERS = [
    {
        "full_name": "Erling Haaland",
        "image": _path.joinpath("haaland.webp"),
        "age": 2000,
        "height": 195,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_CITY,
        "position": PositionChoices.ST,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.0,
        # Control
        "control": 7.9,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 6.5,
        # Postioning
        "positioning": 9.2,
        # Dribbling
        "dribbling": 7.2,
        # Shooting
        "shooting": 9.0,
        # Finshing.
        "finishing": 9.2,
        # Heading
        "heading": 9.1,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.4,
        # Sprint Speed
        "speed": 8.9,
        # Crossing
        "crossing": 6.5,
        # Physicality
        "physicality": 8.5,
        # Fitness
        "fitness": 8.8,
        "traits": [TraitChoices.GOAL_MACHINE],
        "form": 6.0,
        # Market
        "value": 180000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Phil Foden",
        "image": _path.joinpath("phil_foden.webp"),
        "age": 2000,
        "height": 171,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_CITY,
        "position": PositionChoices.CAM,
        "alt_position": [PositionChoices.CM, PositionChoices.RW],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.5,
        # Vision
        "vision": 8.3,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 8.6,
        # Shooting
        "shooting": 8.5,
        # Finshing.
        "finishing": 8.2,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.0,
        # Sprint Speed
        "speed": 8.1,
        # Crossing
        "crossing": 8.4,
        # Physicality
        "physicality": 6.3,
        # Fitness
        "fitness": 7.4,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 110000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Cherki",
        "image": _path.joinpath("cherki.webp"),
        "age": 2003,
        "height": 177,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_CITY,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.CAM, PositionChoices.LW],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Control
        "control": 8.8,
        # Passing
        "passing": 8.5,
        # Vision
        "vision": 8.4,
        # Postioning
        "positioning": 8.5,
        # Dribbling
        "dribbling": 9.0,
        # Shooting
        "shooting": 8.5,
        # Finshing.
        "finishing": 7.9,
        # Goal Keeping
        "heading": 7.1,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.0,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 8.4,
        # Physicality
        "physicality": 7.2,
        # Fitness
        "fitness": 7.0,
        "traits": [TraitChoices.CREATIVE_MACHINE],
        "form": 6.0,
        # Market
        "value": 110000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Omar Marmoush",
        "image": _path.joinpath("marmoush.webp"),
        "age": 1999,
        "height": 183,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.TOTTS,
        "position": PositionChoices.ST,
        "alt_position": [PositionChoices.LW, PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.9,
        # Vision
        "vision": 7.2,
        # Postioning
        "positioning": 7.9,
        # Dribbling
        "dribbling": 8.2,
        # Shooting
        "shooting": 8.4,
        # Finshing.
        "finishing": 8.1,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.0,
        # Sprint Speed
        "speed": 8.4,
        # Crossing
        "crossing": 7.4,
        # Physicality
        "physicality": 6.9,
        # Fitness
        "fitness": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 110000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jack Grealish",
        "image": _path.joinpath("jack_grealish.webp"),
        "age": 1995,
        "height": 180,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.4,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 8.2,
        # Shooting
        "shooting": 8.2,
        # Finshing.
        "finishing": 7.6,
        # Interceptions
        "interceptions": 5.3,
        # Tackling
        "tackling": 5.0,
        # Sprint Speed
        "speed": 7.9,
        # Crossing
        "crossing": 8.2,
        # Physicality
        "physicality": 7.0,
        # Fitness
        "fitness": 7.6,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 75000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jeremy Doku",
        "image": _path.joinpath("jeremy_doku.webp"),
        "age": 2002,
        "height": 173,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_CITY,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.RW],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Control
        "control": 8.4,
        # Passing
        "passing": 7.5,
        # Vision
        "vision": 7.1,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 8.8,
        # Shooting
        "shooting": 8.1,
        # Finshing.
        "finishing": 7.5,
        # Heading
        "heading": 6.3,
        # Interceptions
        "interceptions": 5.3,
        # Tackling
        "tackling": 4.4,
        # Sprint Speed
        "speed": 9.0,
        # Crossing
        "crossing": 8.0,
        # Physicality
        "physicality": 6.9,
        # Fitness
        "fitness": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 28000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Ryan McAidoo",
        "image": _path.joinpath("mcaidoo.webp"),
        "age": 2008,
        "height": 174,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_CITY,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.LW],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Control
        "control": 7.9,
        # Passing
        "passing": 6.8,
        # Vision
        "vision": 6.3,
        # Postioning
        "positioning": 6.7,
        # Dribbling
        "dribbling": 8.2,
        # Shooting
        "shooting": 7.2,
        # Finshing.
        "finishing": 6.7,
        # Heading
        "heading": 6.3,
        # Interceptions
        "interceptions": 5.3,
        # Tackling
        "tackling": 4.4,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 6.6,
        # Fitness
        "fitness": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 28000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Jeremy Monga",
        "image": _path.joinpath("monga.webp"),
        "age": 2009,
        "height": 179,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_CITY,
        "position": PositionChoices.LW,
        "alt_position": [PositionChoices.RW],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Control
        "control": 7.3,
        # Passing
        "passing": 6.5,
        # Vision
        "vision": 6.3,
        # Postioning
        "positioning": 6.5,
        # Dribbling
        "dribbling": 7.7,
        # Shooting
        "shooting": 6.8,
        # Finshing.
        "finishing": 6.5,
        # Heading
        "heading": 5.5,
        # Interceptions
        "interceptions": 5.3,
        # Tackling
        "tackling": 4.4,
        # Sprint Speed
        "speed": 8.1,
        # Crossing
        "crossing": 6.4,
        # Physicality
        "physicality": 6.5,
        # Fitness
        "fitness": 6.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 28000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Rodri",
        "image": _path.joinpath("rodri.webp"),
        "age": 1996,
        "height": 191,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": LaLigaChoices.BARCA,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM, PositionChoices.CB],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 9.0,
        # Vision
        "vision": 8.4,
        # Postioning
        "positioning": 9.3,
        # Dribbling
        "dribbling": 7.6,
        # Shooting
        "shooting": 8.3,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 9.1,
        # Tackling
        "tackling": 8.5,
        # Sprint Speed
        "speed": 7.4,
        # Crossing
        "crossing": 8.4,
        # Physicality
        "physicality": 8.4,
        # Fitness
        "fitness": 9.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 90000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Ayyoub Bouaddi",
        "image": _path.joinpath("bouaddi.webp"),
        "age": 2007,
        "height": 191,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_CITY,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 6.9,
        # Postioning
        "positioning": 7.9,
        # Dribbling
        "dribbling": 8.2,
        # Shooting
        "shooting": 7.1,
        # Finshing.
        "finishing": 6.2,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 8.1,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 6.7,
        # Physicality
        "physicality": 7.5,
        # Fitness
        "fitness": 7.6,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 90000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Rico Lewis",
        "image": _path.joinpath("rico_lewis.webp"),
        "age": 2004,
        "height": 169,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_CITY,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.RM, PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 8.3,
        # Dribbling
        "dribbling": 7.3,
        # Shooting
        "shooting": 6.6,
        # Finshing.
        "finishing": 6.4,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 7.7,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 7.4,
        # Physicality
        "physicality": 6.8,
        # Fitness
        "fitness": 8.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 20000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Kyle Walker",
        "image": _path.joinpath("kyle_walker.webp"),
        "age": 1990,
        "height": 183,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.BURNLEY,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.RM, PositionChoices.CB],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 6.5,
        # Postioning
        "positioning": 8.9,
        # Dribbling
        "dribbling": 8.0,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 6.5,
        # Interceptions
        "interceptions": 8.5,
        # Tackling
        "tackling": 8.8,
        # Sprint Speed
        "speed": 9.2,
        # Crossing
        "crossing": 8.3,
        # Physicality
        "physicality": 8.2,
        # Fitness
        "fitness": 8.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 13000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Matheus Nunes",
        "image": _path.joinpath("matheus_nunes.webp"),
        "age": 1998,
        "height": 183,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_CITY,
        "position": PositionChoices.RB,
        "alt_position": [PositionChoices.CM, PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 8.1,
        # Postioning
        "positioning": 8.1,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.2,
        # Finshing.
        "finishing": 6.6,
        # Interceptions
        "interceptions": 7.8,
        # Tackling
        "tackling": 7.7,
        # Sprint Speed
        "speed": 7.9,
        # Crossing
        "crossing": 6.6,
        # Physicality
        "physicality": 7.5,
        # Fitness
        "fitness": 7.7,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 45000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Ruben Dias",
        "image": _path.joinpath("ruben_dias.webp"),
        "age": 1997,
        "height": 187,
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
        "passing": 8.1,
        # Vision
        "vision": 5.5,
        # Postioning
        "positioning": 8.4,
        # Dribbling
        "dribbling": 6.3,
        # Shooting
        "shooting": 6.8,
        # Finshing.
        "finishing": 5.9,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 8.2,
        # Sprint Speed
        "speed": 6.7,
        # Crossing
        "crossing": 6.3,
        # Physicality
        "physicality": 8.7,
        # Fitness
        "fitness": 8.1,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 80000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Manuel Akanji",
        "image": _path.joinpath("manuel_akanji.webp"),
        "age": 1995,
        "height": 188,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": None,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.RB, PositionChoices.LB],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.0,
        # Vision
        "vision": 5.1,
        # Postioning
        "positioning": 8.5,
        # Dribbling
        "dribbling": 6.3,
        # Shooting
        "shooting": 6.2,
        # Finshing.
        "finishing": 5.6,
        # Interceptions
        "interceptions": 8.4,
        # Tackling
        "tackling": 8.4,
        # Sprint Speed
        "speed": 8.2,
        # Crossing
        "crossing": 7.0,
        # Physicality
        "physicality": 8.3,
        # Fitness
        "fitness": 8.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 38000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Nico O'Reilly",
        "image": _path.joinpath("nico-oreilly.webp"),
        "age": 2005,
        "height": 193,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_CITY,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.CM, PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 7.5,
        # Postioning
        "positioning": 8.1,
        # Dribbling
        "dribbling": 8.2,
        # Shooting
        "shooting": 7.8,
        # Finshing.
        "finishing": 7.1,
        # Interceptions
        "interceptions": 8.2,
        # Tackling
        "tackling": 8.2,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 7.9,
        # Physicality
        "physicality": 8.2,
        # Fitness
        "fitness": 7.9,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 40000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Josko Gvardiol",
        "image": _path.joinpath("gvardiol.webp"),
        "age": 2002,
        "height": 185,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_CITY,
        "position": PositionChoices.LB,
        "alt_position": [PositionChoices.CB],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.2,
        # Vision
        "vision": 6.5,
        # Postioning
        "positioning": 8.4,
        # Dribbling
        "dribbling": 8.2,
        # Shooting
        "shooting": 8.1,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 8.4,
        # Tackling
        "tackling": 8.2,
        # Sprint Speed
        "speed": 7.3,
        # Crossing
        "crossing": 8.2,
        # Physicality
        "physicality": 8.4,
        # Fitness
        "fitness": 7.7,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 75000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Kalvin Phillips",
        "image": _path.joinpath("kalvin_phillips.webp"),
        "age": 1995,
        "height": 179,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.CONTENT,
        "club": Clubs.WEST_HAM,
        "position": PositionChoices.CDM,
        "alt_position": [PositionChoices.CM, PositionChoices.CB],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.0,
        # Postioning
        "positioning": 7.5,
        # Dribbling
        "dribbling": 7.8,
        # Shooting
        "shooting": 7.0,
        # Finshing.
        "finishing": 6.6,
        # Interceptions
        "interceptions": 7.6,
        # Tackling
        "tackling": 7.5,
        # Sprint Speed
        "speed": 7.9,
        # Crossing
        "crossing": 7.3,
        # Physicality
        "physicality": 7.0,
        # Fitness
        "fitness": 7.0,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 32000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Mateo Kovacic",
        "image": _path.joinpath("mateo_kovacic.webp"),
        "age": 1994,
        "height": 177,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_CITY,
        "position": PositionChoices.CM,
        "alt_position": [PositionChoices.CAM, PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SQUAD,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 8.3,
        # Vision
        "vision": 8.0,
        # Postioning
        "positioning": 7.9,
        # Dribbling
        "dribbling": 7.9,
        # Shooting
        "shooting": 8.2,
        # Finshing.
        "finishing": 7.3,
        # Interceptions
        "interceptions": 7.2,
        # Tackling
        "tackling": 6.3,
        # Sprint Speed
        "speed": 7.5,
        # Crossing
        "crossing": 8.1,
        # Physicality
        "physicality": 7.8,
        # Fitness
        "fitness": 7.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 38000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Nathan Ake",
        "image": _path.joinpath("nathan_ake.webp"),
        "age": 1995,
        "height": 180,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_CITY,
        "position": PositionChoices.CB,
        "alt_position": [PositionChoices.LB, PositionChoices.CDM],
        "xg": 0,
        "squad_status": SquadStatusChoices.IMPORTANT,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 5.5,
        # Postioning
        "positioning": 8.2,
        # Dribbling
        "dribbling": 6.1,
        # Shooting
        "shooting": 5.8,
        # Finshing.
        "finishing": 5.5,
        # Interceptions
        "interceptions": 8.0,
        # Tackling
        "tackling": 8.2,
        # Sprint Speed
        "speed": 7.7,
        # Crossing
        "crossing": 6.9,
        # Physicality
        "physicality": 8.1,
        # Fitness
        "fitness": 8.5,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 42000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Donnarumma",
        "image": _path.joinpath("donnarumma.webp"),
        "age": 1999,
        "height": 196,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_CITY,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.STAR,
        # Goal Keeping
        "gk": 9.1,
        # Passing
        "passing": 8.3,
        # Vision
        "vision": 5.0,
        # Postioning
        "positioning": 9.0,
        # Dribbling
        "dribbling": 4.0,
        # Shooting
        "shooting": 3.9,
        # Finshing.
        "finishing": 3.5,
        # Interceptions
        "interceptions": 5.0,
        # Tackling
        "tackling": 4.4,
        # Sprint Speed
        "speed": 4.5,
        # Crossing
        "crossing": 5.5,
        # Physicality
        "physicality": 8.8,
        # Fitness
        "fitness": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 40000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Stefan Ortega",
        "image": _path.joinpath("stefan_ortega.webp"),
        "age": 1992,
        "height": 185,
        "strong_foot": FootChoices.RIGHT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.MAN_CITY,
        "position": PositionChoices.GK,
        "alt_position": [],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 8.1,
        # Passing
        "passing": 7.0,
        # Vision
        "vision": 4.4,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 4.4,
        # Shooting
        "shooting": 4.8,
        # Finshing.
        "finishing": 4.5,
        # Interceptions
        "interceptions": 4.9,
        # Tackling
        "tackling": 5.0,
        # Sprint Speed
        "speed": 4.8,
        # Crossing
        "crossing": 5.4,
        # Physicality
        "physicality": 7.8,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 9000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Oscar Bobb",
        "image": _path.joinpath("oscar_bobb.webp"),
        "age": 2003,
        "height": 175,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.FULHAM,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.ST, PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.SPORADIC,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.9,
        # Vision
        "vision": 7.2,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 8.5,
        # Shooting
        "shooting": 7.5,
        # Finshing.
        "finishing": 7.5,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 4.9,
        # Sprint Speed
        "speed": 7.8,
        # Crossing
        "crossing": 7.9,
        # Physicality
        "physicality": 6.2,
        # Fitness
        "fitness": 7.2,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 2700000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
    {
        "full_name": "Savinho",
        "image": _path.joinpath("savinho.webp"),
        "age": 2004,
        "height": 176,
        "strong_foot": FootChoices.LEFT,
        "morale": MoraleChoices.VERY_HAPPY,
        "club": Clubs.TOTTS,
        "position": PositionChoices.RW,
        "alt_position": [PositionChoices.LW, PositionChoices.CAM],
        "xg": 0,
        "squad_status": SquadStatusChoices.ROTATIONAL,
        # Goal Keeping
        "gk": 4.0,
        # Passing
        "passing": 7.8,
        # Vision
        "vision": 7.4,
        # Postioning
        "positioning": 7.7,
        # Dribbling
        "dribbling": 8.5,
        # Shooting
        "shooting": 7.8,
        # Finshing.
        "finishing": 7.4,
        # Interceptions
        "interceptions": 5.5,
        # Tackling
        "tackling": 5.5,
        # Sprint Speed
        "speed": 8.5,
        # Crossing
        "crossing": 7.8,
        # Physicality
        "physicality": 6.8,
        # Fitness
        "fitness": 7.3,
        "traits": [],
        "form": 6.0,
        # Market
        "value": 50000000,
        "transfer_status": TransferStatusChoices.NOT_FOR_SALE,
    },
]
