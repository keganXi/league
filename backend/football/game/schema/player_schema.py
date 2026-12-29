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
from pydantic import BaseModel, ConfigDict, field_validator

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
    alt_position: List[PositionChoices]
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

    @field_validator("alt_position", mode="before")
    @classmethod
    def normalize_alt_positions(cls, value):
        # Accept both a single code ("LB") and legacy character lists (["L", "B"]).
        valid_positions = {choice.value for choice in PositionChoices}
        if value is None or value == "":
            return []
        if isinstance(value, str):
            return [value] if value in valid_positions else []
        values = list(value)
        if values and all(isinstance(item, str) and len(item) == 1 for item in values):
            joined = "".join(values)
            if joined in valid_positions:
                return [joined]
        normalized = [
            item.value if hasattr(item, "value") else item
            for item in values
        ]
        return [item for item in normalized if item in valid_positions]

    def __new__(cls, *args, **kwargs):
        # for k, v in kwargs.items():
            # print(f"'{k}' : {v.__repr__()} ({type(v)})")
        return super().__new__(cls)

    # def __init__(__pydantic_self__, **data: Any) -> None:
    #     __pydantic_self__.__pydantic_validator__.validate_python(
    #         data, self_instance=__pydantic_self__, context=_init_context_var.get()
    #     )
