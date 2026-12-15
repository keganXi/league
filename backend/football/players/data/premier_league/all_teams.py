from typing import Any
from pydantic import ValidationError

# premier league teams.
from schema.clubs import Clubs
from schema.player_schema import Player
from .manchester_united import players as man_utd
from .chelsea import players as chelsea
from .manchester_city import players as man_city
from .liverpool import players as liverpool
from .arsenal import players as arsenal
from .tottenham import players as totts
from .aston_villa import players as villa
from .west_ham import players as west_ham
from .brighton import players as brighton
from .bournemouth import players as bournemouth
from .burnley import players as burnley
from .fulham import players as fulham
from .crystal_palace import players as crystal_palace
from .everton import players as everton
from .wolverhampton import players as wolverhampton
from .sheffield_united import players as sheffield_united
from .luton_town import players as luton_town
from .newcastle import players as newcastle
from .nottingham_forest import players as nottingham_forest


def team(club: Clubs):
    data: list[dict[str, Any]] = []
    if club == Clubs.MANCHESTER_UNITED:
        data = man_utd
    elif club == Clubs.MANCHESTER_CITY:
        data = man_city
    elif club == Clubs.LIVERPOOL:
        data = liverpool
    elif club == Clubs.CHELSEA:
        data = chelsea
    elif club == Clubs.ARSENAL:
        data = arsenal
    elif club == Clubs.TOTTENHAM:
        data = totts
    elif club == Clubs.ASTON_VILLA:
        data = villa
    elif club == Clubs.WEST_HAM:
        data = west_ham
    elif club == Clubs.BRIGHTON:
        data = brighton
    elif club == Clubs.NEWCASTLE:
        data = newcastle
    elif club == Clubs.LUTON_TOWN:
        data = luton_town
    elif club == Clubs.EVERTON:
        data = everton
    elif club == Clubs.BURNLEY:
        data = burnley
    elif club == Clubs.SHEFFIELD_UNITED:
        data = sheffield_united
    elif club == Clubs.NOTTINGHAM:
        data = nottingham_forest
    elif club == Clubs.WOLVERHAMPTON:
        data = wolverhampton
    elif club == Clubs.CRYSTAL_PALACE:
        data = crystal_palace
    elif club == Clubs.FULHAM:
        data = fulham
    elif club == Clubs.BOURNEMOUTH:
        data = bournemouth

    result: list[Player] = []
    for x in data:
        result.append(Player(**x))
    return result
