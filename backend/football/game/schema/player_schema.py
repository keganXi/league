from enum import Enum
from typing import Any, List, Union

# models

# models
from players.models import (
    FootChoices,
    MoraleChoices,
    PositionChoices,
    SquadStatusChoices,
    TraitChoices,
    TransferStatusChoices,
)
from pydantic import BaseModel, ConfigDict

from clubs.models import BundesligaChoices, ChampionshipChoices, LaLigaChoices, PremierLeagueChoices

from .utils import _init_context_var


class Player(BaseModel):
    model_config = ConfigDict(extra="allow")
    id: int
    full_name: str
    image: str
    age: int
    height: int
    strong_foot: FootChoices
    morale: MoraleChoices
    club: Union[PremierLeagueChoices, ChampionshipChoices, LaLigaChoices, BundesligaChoices]
    awards: List
    position: PositionChoices
    alt_position: List[PositionChoices] or List
    xg: float
    squad_status: SquadStatusChoices

    gk: float
    control: float
    passing: float
    vision: float
    positioning: float
    dribbling: float
    shooting: float
    finishing: float
    heading: float
    interceptions: float
    tackling: float
    speed: float
    crossing: float
    physicality: float
    fitness: float
    stamina: float

    traits: List[str]
    form: List[float]

    # Market
    value: int
    transfer_status: TransferStatusChoices

    def __new__(cls, *args, **kwargs):
        # for k, v in kwargs.items():
            # print(f"'{k}' : {v.__repr__()} ({type(v)})")
        return super().__new__(cls)

    # def __init__(__pydantic_self__, **data: Any) -> None:
    #     __pydantic_self__.__pydantic_validator__.validate_python(
    #         data, self_instance=__pydantic_self__, context=_init_context_var.get()
    #     )
