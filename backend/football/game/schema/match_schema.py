from enum import Enum
from typing import Any, List, Optional, Union

# models
from clubs.models import BundesligaChoices, ChampionshipChoices, LaLigaChoices, PremierLeagueChoices
from players.models import PositionChoices
from pydantic import BaseModel, ConfigDict, Field, field_validator

# schema
from game.schema.player_schema import Player
from game.schema.tactical_schema import TacticalSettings

from .utils import _init_context_var

# Create schema below


class PlayerAction(Enum):
    DRIBBLE = "DRIBBLE"
    SHOOT = "SHOOT"
    PASS = "PASS"
    THROUGH = "THROUGH"
    CROSSING = "CROSSING"


class Scoreboard(BaseModel):
    model_config = ConfigDict(extra="allow")
    home_score: int
    away_score: int

    # def __init__(__pydantic_self__, **data: Any) -> None:
    #     __pydantic_self__.__pydantic_validator__.validate_python(
    #         data, self_instance=__pydantic_self__, context=_init_context_var.get()
    #     )


class PlayerMatchStats(Player):
    model_config = ConfigDict(extra="allow")
    match_position: str = ""
    form_stat: float = Field(default=6.5, ge=0.0, le=10.0)
    saves_stat: int = 0
    shots_stat: int = 0
    shots_on_target_stat: int = 0
    xg_stat: float = 0.0
    xa_stat: float = 0.0
    dribbles_stat: int = 0
    dribble_completion: int = 0
    progressive_carries_stat: int = 0
    progressive_passes_stat: int = 0
    progressive_carry_attempts_stat: int = 0
    progressive_pass_attempts_stat: int = 0
    interceptions_stat: int = 0
    tackles_stat: int = 0
    goals_stat: int = 0
    assists_stat: int = 0
    crosses_stat: int = 0
    cross_completion: int = 0
    passes_stat: int = 0
    pass_completion: int = 0
    chance_creation: int = 0
    chance_creation_completion: int = 0
    sub: bool = False
    minutes_played: float = 0.0
    fatigue_last_minute: float = 0.0
    last_press_fatigue_minute: Optional[float] = None

    # def __init__(__pydantic_self__, **data: Any) -> None:
    #     __pydantic_self__.__pydantic_validator__.validate_python(
    #         data, self_instance=__pydantic_self__, context=_init_context_var.get()
    #     )


class TotalAndCompletion(BaseModel):
    model_config = ConfigDict(extra="allow")
    total: int
    completion: int

    # def __init__(__pydantic_self__, **data: Any) -> None:
    #     __pydantic_self__.__pydantic_validator__.validate_python(
    #         data, self_instance=__pydantic_self__, context=_init_context_var.get()
    #     )


class SubChanges(BaseModel):
    model_config = ConfigDict(extra="allow")
    on: str
    off: str
    minute: float

    # def __init__(__pydantic_self__, **data: Any) -> None:
    #     __pydantic_self__.__pydantic_validator__.validate_python(
    #         data, self_instance=__pydantic_self__, context=_init_context_var.get()
    #     )


class Squad(BaseModel):
    model_config = ConfigDict(extra="allow")
    attack: List[PlayerMatchStats]
    midfield: List[PlayerMatchStats]
    defence: List[PlayerMatchStats]
    goalkeeper: List[PlayerMatchStats]
    subs: List[PlayerMatchStats]
    sub_changes: List[SubChanges] or List
    tactics: TacticalSettings = Field(default_factory=TacticalSettings)
    pre_match_assessment: dict = Field(default_factory=dict)
    runtime_context: dict = Field(default_factory=dict)

    # def __init__(__pydantic_self__, **data: Any) -> None:
    #     __pydantic_self__.__pydantic_validator__.validate_python(
    #         data, self_instance=__pydantic_self__, context=_init_context_var.get()
    #     )


class Stats(BaseModel):
    model_config = ConfigDict(extra="allow")
    name: Union[PremierLeagueChoices, ChampionshipChoices, LaLigaChoices, BundesligaChoices]
    squad: Squad
    passes: TotalAndCompletion
    crosses: TotalAndCompletion
    chance_creation: TotalAndCompletion
    shots: int
    corners: int = 0
    corners_against: int = 0
    xg: float = 0.0
    xa: float = 0.0
    assists: List
    scorers: List

    # def __init__(__pydantic_self__, **data: Any) -> None:
    #     __pydantic_self__.__pydantic_validator__.validate_python(
    #         data, self_instance=__pydantic_self__, context=_init_context_var.get()
    #     )


class HomeAndAway(BaseModel):
    model_config = ConfigDict(extra="allow")
    home: Stats
    away: Stats

    # def __init__(__pydantic_self__, **data: Any) -> None:
    #     __pydantic_self__.__pydantic_validator__.validate_python(
    #         data, self_instance=__pydantic_self__, context=_init_context_var.get()
    #     )


class Timeline(BaseModel):
    model_config = ConfigDict(extra="allow")
    commentary: str
    player: Optional[PlayerMatchStats] = None

    @field_validator("player", mode="before")
    @classmethod
    def empty_player_is_missing(cls, value):
        # Older match timelines can contain an empty object for events that
        # have no associated player. Treat it as an absent player instead of
        # attempting to validate it as a complete PlayerMatchStats record.
        return None if value == {} else value
    home_score: Optional[int] = 0
    away_score: Optional[int] = 0
    min: float
    goal_highlight: Optional[dict] = None

    # def __init__(__pydantic_self__, **data: Any) -> None:
    #     __pydantic_self__.__pydantic_validator__.validate_python(
    #         data, self_instance=__pydantic_self__, context=_init_context_var.get()
    #     )


class Match(BaseModel):
    model_config = ConfigDict(extra="allow")
    timeline: List[Timeline]
    scoreboard: Scoreboard
    stats: HomeAndAway
    tactical_snapshots: List[dict] = Field(default_factory=list)
    spatial_snapshots: List[dict] = Field(default_factory=list)
    # Current authoritative pitch state; spatial_snapshots remains the history.
    spatial_state: dict = Field(default_factory=dict)
    manager_impact: dict = Field(default_factory=dict)
    win_probability: dict = Field(default_factory=dict)
    # Serializable checkpoint state for live, resumable career matches.
    engine_state: Optional[dict] = None
    simulation_minute: float = 0.0
    simulation_limit: Optional[float] = None
    simulation_status: str = "ready"
    engine_context: dict = Field(default_factory=dict)

    # def __init__(__pydantic_self__, **data: Any) -> None:
    #     __pydantic_self__.__pydantic_validator__.validate_python(
    #         data, self_instance=__pydantic_self__, context=_init_context_var.get()
    #     )
