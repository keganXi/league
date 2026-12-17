from typing import Dict, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


TacticalIdentity = Literal[
    "balanced",
    "gegenpress",
    "possession",
    "counter_attack",
    "explosive_counter",
    "park_the_bus",
    "positional_play",
    "direct_play",
]


class TacticalModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class InPossessionInstructions(TacticalModel):
    passing_directness: Literal["short", "mixed", "direct"] = "mixed"
    tempo: Literal["slow", "standard", "fast"] = "standard"
    attacking_width: Literal["narrow", "balanced", "wide"] = "balanced"
    build_up: Literal["play_out", "mixed", "long_kick"] = "mixed"
    chance_creation: Literal[
        "work_ball_into_box", "mixed", "early_crosses", "shoot_on_sight"
    ] = "mixed"
    wide_support: Literal["overlap", "underlap", "balanced", "none"] = "balanced"


class OutOfPossessionInstructions(TacticalModel):
    pressing_intensity: Literal["low", "standard", "high", "maximum"] = "standard"
    defensive_line: Literal["deep", "standard", "high"] = "standard"
    defensive_width: Literal["narrow", "balanced", "wide"] = "balanced"
    pressing_trigger: Literal[
        "standard", "back_pass", "poor_touch", "wide_area", "goalkeeper"
    ] = "standard"
    marking: Literal["zonal", "man_to_man"] = "zonal"
    defensive_compactness: Literal["narrow", "standard", "wide"] = "standard"
    offside_trap: bool = False
    block: Literal["low", "mid", "high"] = "mid"


class TransitionInstructions(TacticalModel):
    after_possession_lost: Literal["counter_press", "regroup"] = "regroup"
    after_possession_won: Literal["counter", "explosive_counter", "hold_shape"] = "hold_shape"
    goalkeeper_distribution: Literal["short", "mixed", "long"] = "mixed"


PositionSlot = Literal[
    "GK", "LB", "LWB", "LCB", "CB", "RCB", "RWB", "RB",
    "LCDM", "CDM", "RCDM", "LM", "LW", "LAM", "LCM", "CM",
    "CAM", "RCM", "RAM", "RM", "RW", "LS", "ST", "RS",
]


class PlayerTacticalInstructions(TacticalModel):
    # These are positional destinations, not changes to the player's registered position.
    # None preserves the existing role/instruction-driven movement behaviour.
    in_possession_position: Optional[PositionSlot] = None
    out_of_possession_position: Optional[PositionSlot] = None
    role: Literal[
        "none",
        "ball_playing_defender",
        "no_nonsense_centre_back",
        "deep_lying_playmaker",
        "box_to_box_midfielder",
        "inside_forward",
        "target_forward",
        "sweeper_keeper",
        "attacking_fullback",
        "underlapping_fullback",
        "inverted_fullback",
        "defensive_fullback",
    ] = "none"
    pressing: Literal["standard", "press_more", "hold_position"] = "standard"
    attacking_movement: Literal[
        "balanced", "stay_wide", "cut_inside", "get_forward", "roam"
    ] = "balanced"
    defensive_duty: Literal["balanced", "stay_back", "join_attack", "mark_tighter"] = "balanced"


class TacticalSettings(TacticalModel):
    """Serializable team tactics; tactical identity is a preset label, not an engine shortcut."""

    identity: TacticalIdentity = "balanced"
    in_possession: InPossessionInstructions = Field(
        default_factory=InPossessionInstructions
    )
    out_of_possession: OutOfPossessionInstructions = Field(
        default_factory=OutOfPossessionInstructions
    )
    transitions: TransitionInstructions = Field(
        default_factory=TransitionInstructions
    )
    player_instructions: Dict[str, PlayerTacticalInstructions] = Field(
        default_factory=dict
    )
