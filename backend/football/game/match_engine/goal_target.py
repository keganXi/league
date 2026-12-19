from enum import Enum
import random
from typing import List


class OnTargetChoices(Enum):
    # Left side of goal
    TL = "TOP LEFT"
    ML = "MIDDLE LEFT"
    BL = "BOTTOM LEFT"

    # Middle side of goal
    TM = "TOP MIDDLE"
    MM = "MIDDLE MIDDLE"
    BM = "BOTTOM MIDDLE"

    # Right side of goal
    TR = "TOP RIGHT"
    MR = "MIDDLE RIGHT"
    BR = "BOTTOM RIGHT"


class GoalTarget:
    """Resolve shot accuracy separately from the goalkeeper's chance of saving it."""

    def __init__(
        self, rating_a: float, rating_b: float, shot_probability: float = 1.0,
        position=None, block_probability: float = 0.0,
    ):
        self.block_probability = max(0.0, min(0.25, float(block_probability)))
        self.rating_a = float(rating_a)
        self.rating_b = float(rating_b)
        # This is the location-based chance of converting an on-target effort,
        # not a gate that silently turns an attempt into an unclassified miss.
        self.shot_probability = max(0.0, min(1.0, float(shot_probability)))

        self.OFF_TARGET: List[None] = [None for _ in range(19)]
        self.ON_TARGET: List[str] = OnTargetChoices._member_names_
        self.ON_TARGET_WEIGHTS: List[float] = [0.9 for _ in range(9)]
        self.OFF_TARGET_WEIGHTS: List[float] = [0.85 for _ in range(19)]

        self._rank_weights()
        position_value = str(getattr(position, "value", position) or "").upper()
        if position_value in {"ST", "LS", "RS"}:
            accuracy_multiplier = 1.0
        elif position_value in {"LW", "RW", "LM", "RM"}:
            accuracy_multiplier = 1.35
        elif position_value in {"CAM", "LAM", "RAM"}:
            accuracy_multiplier = 1.25
        else:
            accuracy_multiplier = 1.0
        self.ON_TARGET_WEIGHTS = [
            weight * 1.2 * accuracy_multiplier
            for weight in self.ON_TARGET_WEIGHTS
        ]

    def _rank_weights(self):
        if self.rating_a > 9.2:
            self.ON_TARGET_WEIGHTS = [2.9 for _ in range(9)]
        elif self.rating_a > 8.9:
            self.ON_TARGET_WEIGHTS = [2.8 for _ in range(9)]
        elif self.rating_a > 8.6:
            self.ON_TARGET_WEIGHTS = [2.7 for _ in range(9)]
        elif self.rating_a > 8.3:
            self.ON_TARGET_WEIGHTS = [2.6 for _ in range(9)]
        elif self.rating_a > 8.0:
            self.ON_TARGET_WEIGHTS = [2.5 for _ in range(9)]
        elif self.rating_a > 7.7:
            self.ON_TARGET_WEIGHTS = [2.4 for _ in range(9)]
        elif self.rating_a > 7.4:
            self.ON_TARGET_WEIGHTS = [2.2 for _ in range(9)]
        elif self.rating_a > 7.1:
            self.ON_TARGET_WEIGHTS = [2.0 for _ in range(9)]
        elif self.rating_a > 6.8:
            self.ON_TARGET_WEIGHTS = [1.8 for _ in range(9)]
        elif self.rating_a > 6.5:
            self.ON_TARGET_WEIGHTS = [1.6 for _ in range(9)]
        elif self.rating_a > 6.2:
            self.ON_TARGET_WEIGHTS = [1.4 for _ in range(9)]

    def resolve(self) -> str:
        """Return goal, saved, off_target, or blocked for every recorded attempt."""
        self.on_target = False
        self.target_zone = None
        if self.block_probability and random.random() < self.block_probability:
            return "blocked"

        result = random.choices(
            [*self.OFF_TARGET, *self.ON_TARGET],
            weights=[*self.OFF_TARGET_WEIGHTS, *self.ON_TARGET_WEIGHTS],
        )[0]
        if result is None:
            return "off_target"

        self.target_zone = result
        # The effort was placed inside the goal frame, regardless of whether
        # the goalkeeper subsequently saves it.
        self.on_target = True

        # Finishing and goalkeeping now create a graded save probability rather
        # than a binary rating comparison. Location affects conversion only
        # after the shot has actually been placed on target.
        rating_difference = self.rating_a - self.rating_b
        conversion_chance = max(
            0.05,
            min(0.85, 0.42 + (rating_difference * 0.08)),
        )
        goal_chance = conversion_chance * self.shot_probability
        return "goal" if random.random() < goal_chance else "saved"

    def target(self) -> bool:
        """Backward-compatible boolean result for existing callers."""
        return self.resolve() == "goal"
