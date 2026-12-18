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
    
    
    def __init__(
        self, rating_a: float, rating_b: float, shot_probability: float = 1.0,
        position=None,
    ):
        self.rating_a = rating_a
        self.rating_b = rating_b
        self.on_target = False
        self.shot_probability = max(0.0, min(1.0, float(shot_probability))) 

        # list of targets
        self.OFF_TARGET: List[None] = [None for _ in range(19)]
        self.ON_TARGET: List[str] = OnTargetChoices._member_names_
        
        # On & Off target weights.
        self.ON_TARGET_WEIGHTS: List[float] = [0.2 for _ in range(9)] # default
        self.OFF_TARGET_WEIGHTS: List[float] = [1.1 for _ in range(19)] # 1.1 x 19 = 20.9

        self._rank_weights()
        # Rebalance finishing influence by role: reduce striker conversion
        # dominance and give wide forwards / advanced midfielders more share.
        position_value = str(getattr(position, "value", position) or "").upper()
        if position_value in {"ST", "LS", "RS"}:
            accuracy_multiplier = 0.85
        elif position_value in {"LW", "RW", "LM", "RM"}:
            accuracy_multiplier = 1.75
        elif position_value in {"CAM", "LAM", "RAM"}:
            accuracy_multiplier = 1.65
        else:
            accuracy_multiplier = 1.0
        self.ON_TARGET_WEIGHTS = [
            weight * accuracy_multiplier for weight in self.ON_TARGET_WEIGHTS
        ]
    

    def _rank_weights(self):
        if self.rating_a > 9.2: 
            self.ON_TARGET_WEIGHTS: List[float] = [2.9 for _ in range(9)] # = 22.2
        
        elif self.rating_a > 8.9: 
            self.ON_TARGET_WEIGHTS: List[float] = [2.8 for _ in range(9)] # = 18.9

        elif self.rating_a > 8.6:
            self.ON_TARGET_WEIGHTS: List[float] = [2.7 for _ in range(9)] # = 18.0

        elif self.rating_a > 8.3: 
            self.ON_TARGET_WEIGHTS: List[float] = [2.6 for _ in range(9)] # = 17.1

        elif self.rating_a > 8.0:
            self.ON_TARGET_WEIGHTS: List[float] = [2.5 for _ in range(9)] # = 16.2

        elif self.rating_a > 7.7: 
            self.ON_TARGET_WEIGHTS: List[float] = [2.4 for _ in range(9)] # = 15.3

        elif self.rating_a > 7.4: 
            self.ON_TARGET_WEIGHTS: List[float] = [2.2 for _ in range(9)] # = 14.4

        elif self.rating_a > 7.1:
            self.ON_TARGET_WEIGHTS: List[float] = [2.0 for _ in range(9)] # = 12.6

        elif self.rating_a > 6.8:
            self.ON_TARGET_WEIGHTS: List[float] = [1.8 for _ in range(9)] # = 10.8

        elif self.rating_a > 6.5: 
            self.ON_TARGET_WEIGHTS: List[float] = [1.6 for _ in range(9)] # = 9.0

        elif self.rating_a > 6.2:
            self.ON_TARGET_WEIGHTS: List[float] = [1.4 for _ in range(9)] # = 7.2


    def target(self) -> bool:
        """
            NOTE:
                ...description
        """
        # Distance and angle are resolved by the match engine before this
        # target selection. A poor location can still produce a shot event,
        # but should almost never produce a goal.
        if random.random() > self.shot_probability:
            return False

        result = random.choices(
            [*self.OFF_TARGET, *self.ON_TARGET],
            weights=[*self.OFF_TARGET_WEIGHTS, *self.ON_TARGET_WEIGHTS])[0]
        self.on_target = result is not None

        goal = False
        if result == OnTargetChoices.TL.name:
            goal = self.rating_a > self.rating_b

        elif result == OnTargetChoices.ML.name:
            goal = self.rating_a > self.rating_b

        elif result == OnTargetChoices.BL.name:
            goal = self.rating_a > self.rating_b

        elif result == OnTargetChoices.TM.name:
            goal = self.rating_a > self.rating_b

        elif result == OnTargetChoices.MM.name:
            goal = self.rating_a > self.rating_b

        elif result == OnTargetChoices.BM.name:
            goal = self.rating_a > self.rating_b

        elif result == OnTargetChoices.TR.name:
            goal = self.rating_a > self.rating_b

        elif result == OnTargetChoices.MR.name:
            goal = self.rating_a > self.rating_b

        elif result == OnTargetChoices.BR.name:
            goal = self.rating_a > self.rating_b

        return goal
