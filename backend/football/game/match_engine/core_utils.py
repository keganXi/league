import random
from math import atan2, exp, sqrt
from typing import List

from game.match_engine.commentary import Commentary
from game.match_engine.goal_target import GoalTarget
from game.match_engine.match_form import MatchForm
from game.match_engine.spatial import spatial_action_modifier, spatial_interception_modifier
from game.match_engine.player_utils import effective_attribute

# schema
from game.schema.match_schema import Match, Player, PlayerMatchStats, Timeline

# models
from game.schema.player_schema import PositionChoices, TraitChoices


def find_position(position: PositionChoices):
    if position == PositionChoices.ST:
        return [PositionChoices.LS, PositionChoices.RS, PositionChoices.ST]
    elif position == PositionChoices.LW:
        return [PositionChoices.LM, PositionChoices.LW]
    elif position == PositionChoices.RW:
        return [PositionChoices.RM, PositionChoices.RW]
    elif position == PositionChoices.CAM:
        return [PositionChoices.CAM, PositionChoices.LAM, PositionChoices.RAM]
    elif position == PositionChoices.CM:
        return [PositionChoices.CM, PositionChoices.LCM, PositionChoices.RCM]
    elif position == PositionChoices.CDM:
        return [PositionChoices.RCDM, PositionChoices.LCDM, PositionChoices.CDM]
    elif position == PositionChoices.RB:
        return [PositionChoices.RB, PositionChoices.RWB]
    elif position == PositionChoices.LB:
        return [PositionChoices.LB, PositionChoices.LWB]
    elif position == PositionChoices.CB:
        return [PositionChoices.RCB, PositionChoices.LCB, PositionChoices.CB]
    elif position == PositionChoices.GK:
        return [PositionChoices.GK]

    # Unknown or missing positions can occur in transitional match states.
    # Return an empty list so receiver selection can use its safe fallback.
    return []


def search_player(name: str, players: list[PlayerMatchStats]):
    result: PlayerMatchStats
    for player in players:
        if name in player.full_name:
            result = player
    return result


def search_by_position(
    players: list[PlayerMatchStats], position: PositionChoices, exclude: str = "",
    target_player_id: str = None, exclude_player_id: str = None,
):
    """Select a player without ever reintroducing an explicitly excluded creator."""
    excluded_id = str(exclude_player_id) if exclude_player_id is not None else None

    def eligible(player):
        player_id = str(getattr(player, "id", ""))
        return player.full_name != exclude and (
            excluded_id is None or player_id != excluded_id
        )

    if target_player_id is not None:
        targeted = next(
            (player for player in players
             if str(getattr(player, "id", "")) == str(target_player_id)),
            None,
        )
        if targeted is not None and eligible(targeted):
            return targeted

    result = [
        player for player in players
        if eligible(player) and player.match_position in find_position(position)
    ]
    if not result:
        result = [player for player in players if eligible(player)]

    # No valid receiver is preferable to accidentally selecting the passer.
    return random.choice(result) if result else None


def defensive_tactical_score(player, positioning, interceptions):
    """Apply the defending team's press and line-height trade-offs to a duel."""
    pressing = float(getattr(player, "manager_pressing_bonus", 0.0))
    line_risk = float(getattr(player, "manager_line_risk", 0.0))
    adjusted_positioning = max(0.0, min(10.0, positioning - (line_risk * 0.5)))
    adjusted_interceptions = max(0.0, min(10.0, interceptions + pressing))
    return attribute_overall(adjusted_positioning, adjusted_interceptions)


def attribute_overall(min: float, max: float):
    overall = round(random.uniform(min, max), 1)
    if overall > 9.5:
        return 10.0
    elif overall > 9.2:
        return round(random.uniform(9.5, 10.0), 1)
    elif overall > 8.8:
        return round(random.uniform(9.0, 10.0), 1)
    elif overall > 8.5:
        return round(random.uniform(8.5, 10.0), 1)
    elif overall > 8.2:
        return round(random.uniform(8.0, 10.0), 1)
    elif overall > 7.9:
        return round(random.uniform(7.5, 10.0), 1)
    elif overall > 7.5:
        return round(random.uniform(7.0, 10.0), 1)
    elif overall > 7.2:
        return round(random.uniform(6.5, 10.0), 1)
    elif overall > 6.9:
        return round(random.uniform(6.0, 10.0), 1)
    elif overall > 6.4:
        return round(random.uniform(5.5, 10.0), 1)
    elif overall > 6.0:
        return round(random.uniform(5.0, 10.0), 1)
    else:
        return round(random.uniform(4.0, 10.0), 1)



def _apply_instruction_weights(weights, instruction, strength=1.0):
    """Adjust player intent while leaving execution quality to player attributes."""
    multipliers = {
        "attacking": [1.45, 0.88, 1.35, 1.05, 1.2],
        "creative": [0.92, 1.08, 1.65, 1.0, 1.05],
        "protect_lead": [0.72, 1.3, 0.62, 0.82, 0.72],
        "wide_play": [0.95, 1.0, 0.9, 1.12, 1.7],
        "central_play": [0.95, 1.0, 1.55, 1.05, 0.55],
    }.get(instruction, [1.0, 1.0, 1.0, 1.0, 1.0])
    return [max(0.1, weight * (1.0 + ((multiplier - 1.0) * strength))) for weight, multiplier in zip(weights, multipliers)]


def _apply_in_possession_decision_weights(weights, position, tactics, strength=1.0, player_role="none"):
    """Translate team instructions and a player's specialist role into action probabilities."""
    adjusted = list(weights)
    influence = max(0.5, min(1.5, float(strength)))

    # Decision order: SHOOT, PASS, THROUGH, DRIBBLE, CROSSING.
    role_multipliers = {
        "ball_playing_defender": (0.35, 1.25, 1.75, 0.45, 0.55),
        "no_nonsense_centre_back": (0.35, 1.25, 0.35, 0.35, 0.55),
        "deep_lying_playmaker": (0.65, 1.4, 1.7, 0.65, 0.7),
        "box_to_box_midfielder": (1.2, 0.95, 1.15, 1.3, 0.8),
        "inside_forward": (1.4, 0.9, 1.15, 1.4, 0.65),
        "target_forward": (1.25, 1.2, 0.65, 0.65, 0.85),
        "sweeper_keeper": (0.1, 1.0, 1.0, 0.1, 0.1),
    }
    for index, multiplier in enumerate(role_multipliers.get(player_role, (1, 1, 1, 1, 1))):
        adjusted[index] *= 1.0 + ((multiplier - 1.0) * influence)

    if tactics is None:
        return [max(0.1, weight) for weight in adjusted]

    directness = getattr(tactics, "passing_directness", "mixed")
    tempo = getattr(tactics, "tempo", "standard")
    chance_creation = getattr(tactics, "chance_creation", "mixed")

    def scale(index, multiplier):
        adjusted[index] *= 1.0 + ((multiplier - 1.0) * influence)

    if directness == "short":
        scale(1, 1.35)
        scale(2, 0.65)
    elif directness == "direct":
        scale(2, 1.65)
        scale(1, 0.82)
    if tempo == "slow":
        scale(1, 1.2)
        scale(2, 0.75)
        scale(3, 0.8)
    elif tempo == "fast":
        scale(2, 1.2)
        scale(3, 1.15)
    if chance_creation == "work_ball_into_box":
        if position not in (PositionChoices.ST, PositionChoices.RS, PositionChoices.LS):
            scale(0, 0.45)
            scale(1, 1.2)
    elif chance_creation == "shoot_on_sight":
        scale(0, 1.8)
    elif chance_creation == "early_crosses":
        scale(4, 1.7)
    return [max(0.1, weight) for weight in adjusted]


def _apply_transition_decision_weights(
    weights, position, transitions, transition_active, strength=1.0,
    shot_opportunity=0.0, shooting_attribute=5.0, goal_machine=False,
):
    """Apply situational shot intent and bias the first post-turnover decision."""
    adjusted = list(weights)
    # Reduce speculative attempts. Clear opportunities still restore a strong
    # shooting preference through the opportunity multiplier below.
    if position in (PositionChoices.ST, PositionChoices.RS, PositionChoices.LS):
        adjusted[0] *= 0.72
    elif position in (
        PositionChoices.LW, PositionChoices.RW, PositionChoices.LM, PositionChoices.RM,
        PositionChoices.CAM, PositionChoices.LAM, PositionChoices.RAM,
        PositionChoices.CM, PositionChoices.LCM, PositionChoices.RCM,
    ):
        # These roles previously had a separate 50/50 pre-resolution block.
        # With that discarded lottery removed, lower their baseline intent
        # enough to keep overall shot volume controlled.
        adjusted[0] *= 0.36
    else:
        adjusted[0] *= 0.3
    opportunity = max(0.0, min(1.0, float(shot_opportunity or 0.0)))
    if opportunity:
        forward_positions = (
            PositionChoices.ST, PositionChoices.RS, PositionChoices.LS,
            PositionChoices.LW, PositionChoices.RW, PositionChoices.LM,
            PositionChoices.RM, PositionChoices.CAM, PositionChoices.LAM,
            PositionChoices.RAM,
        )
        forward_factor = 1.2 if position in forward_positions else 1.0
        # At a clear chance, forwards should strongly favour the shot rather
        # than repeatedly recycling possession. Other roles still respond,
        # but remain more conservative.
        adjusted[0] *= 1.0 + (7.0 * opportunity * forward_factor)

        # Wide forwards and attacking midfielders should recognise a shooting
        # lane just outside the box. Better finishers are more willing to take
        # that attempt; Goal Machine players receive an additional instinctive bias.
        edge_of_box_positions = (
            PositionChoices.LW, PositionChoices.RW, PositionChoices.LM,
            PositionChoices.RM, PositionChoices.CAM, PositionChoices.LAM,
            PositionChoices.RAM,
        )
        if position in edge_of_box_positions and 0.10 <= opportunity <= 0.80:
            shooting = max(0.0, min(10.0, float(shooting_attribute or 0.0)))
            finishing_bias = 1.0 + max(-0.12, min(0.18, (shooting - 5.0) * 0.036))
            if goal_machine:
                finishing_bias *= 1.35
            adjusted[0] *= finishing_bias

    if transitions is None or not transition_active:
        return [max(0.1, weight) for weight in adjusted]
    transition = getattr(transitions, "after_possession_won", "hold_shape")
    influence = max(0.5, min(1.5, float(strength)))
    # Decision order: SHOOT, PASS, THROUGH, DRIBBLE, CROSSING.
    if transition == "counter":
        adjusted[1] *= 1.0 - (0.12 * influence)
        adjusted[2] *= 1.0 + (0.45 * influence)
        adjusted[3] *= 1.0 + (0.3 * influence)
    else:
        adjusted[1] *= 1.0 + (0.2 * influence)
        adjusted[2] *= 1.0 - (0.2 * influence)
        adjusted[3] *= 1.0 - (0.15 * influence)
    return [max(0.1, weight) for weight in adjusted]



def _apply_carry_decision_weights(
    weights,
    opportunity=0.0,
    position=None,
    dribbling_attribute=5.0,
    passing_attribute=5.0,
    carrier_attribute=5.0,
):
    """Balance fullback dribbling and carrying against the player's strengths."""
    adjusted = list(weights)
    opportunity = max(0.0, min(1.0, float(opportunity or 0.0)))
    position = getattr(position, "value", position)

    fullback_positions = {
        PositionChoices.RB, PositionChoices.LB,
        PositionChoices.RWB, PositionChoices.LWB,
    }
    if position in fullback_positions:
        dribbling = max(0.0, min(10.0, float(dribbling_attribute or 0.0)))
        passing = max(0.0, min(10.0, float(passing_attribute or 0.0)))
        carrier = max(0.0, min(10.0, float(carrier_attribute or 0.0)))

        # A fullback who is a better passer than dribbler should naturally
        # favour distribution. Strong dribblers receive the opposite bias.
        # Dribbling intent rises in clear ability bands; passing remains a
        # stronger alternative when the player's passing attribute is better.
        if dribbling < 6.0:
            dribble_tier = 0.55
        elif dribbling < 7.0:
            dribble_tier = 0.70
        elif dribbling < 8.0:
            dribble_tier = 0.88
        elif dribbling < 9.0:
            dribble_tier = 1.12
        else:
            dribble_tier = 1.35

        relative_dribbling = max(-0.35, min(0.35, (dribbling - passing) * 0.08))
        dribble_multiplier = max(0.35, min(1.55, dribble_tier + relative_dribbling))
        pass_multiplier = max(
            0.9,
            min(1.35, 1.0 + (max(0.0, passing - dribbling) * 0.06)),
        )
        adjusted[3] *= dribble_multiplier
        adjusted[1] *= pass_multiplier

        # The combined pace, dribbling and vision profile determines how much
        # an open lane tempts the player to carry the ball forward.
        if carrier < 6.0:
            carrier_fit = 0.0
        elif carrier < 7.0:
            carrier_fit = 0.2
        elif carrier < 8.0:
            carrier_fit = 0.45
        elif carrier < 9.0:
            carrier_fit = 0.8
        else:
            carrier_fit = 1.0
        passing_advantage = max(0.0, min(1.0, (passing - carrier) / 5.0))
        if opportunity:
            adjusted[3] *= 1.0 + (1.6 * opportunity * carrier_fit * (1.0 - 0.35 * passing_advantage))
            adjusted[1] *= 1.0 + (0.3 * opportunity * passing_advantage)
    elif opportunity:
        # Preserve the existing carry behaviour for other positions.
        adjusted[1] *= 1.0 - (0.18 * opportunity)
        adjusted[3] *= 1.0 + (1.6 * opportunity)

    return [max(0.1, weight) for weight in adjusted]


def player_decision(
    position: PositionChoices,
    traits: List[TraitChoices],
    instruction: str = "balanced",
    strength: float = 1.0,
    tactics=None,
    transitions=None,
    transition_active: bool = False,
    player_role: str = "none",
    shot_opportunity: float = 0.0,
    carry_opportunity: float = 0.0,
    shooting_attribute: float = 5.0,
    dribbling_attribute: float = 5.0,
    passing_attribute: float = 5.0,
    speed_attribute: float = 5.0,
    vision_attribute: float = 5.0,
):
    """
    NOTE:
        player_decision(), chooses between a weighted list of decisions based on
        player's position (player traits also influences decision making)

    @returns
        - SHOOT
        - PASS
        - THROUGH
        - DRIBBLE
        - CROSSING
    """

    DECISIONS = ["SHOOT", "PASS", "THROUGH", "DRIBBLE", "CROSSING"]

    if position in [PositionChoices.ST, PositionChoices.RS, PositionChoices.LS]:
        WEIGHTS = [
            6.0 if TraitChoices.GOAL_MACHINE in traits else 4.5,
            68.5,
            17 if TraitChoices.CREATIVE_MACHINE in traits else 4,
            18,
            15 if TraitChoices.CREATIVE_MACHINE in traits else 5,
        ]
        return random.choices(DECISIONS, weights=_apply_carry_decision_weights(_apply_transition_decision_weights(_apply_in_possession_decision_weights(_apply_instruction_weights(WEIGHTS, instruction, strength), position, tactics, strength, player_role), position, transitions, transition_active, strength, shot_opportunity, shooting_attribute, TraitChoices.GOAL_MACHINE in traits), carry_opportunity, position, dribbling_attribute, passing_attribute, (speed_attribute + dribbling_attribute + vision_attribute) / 3.0))[0]

    elif position in [
        PositionChoices.LW,
        PositionChoices.RW,
        PositionChoices.LM,
        PositionChoices.RM,
    ]:
        WEIGHTS = [
            12 if TraitChoices.GOAL_MACHINE in traits else 7.25,
            62 if TraitChoices.GOAL_MACHINE in traits else 62.75,
            18 if TraitChoices.CREATIVE_MACHINE in traits else 8.412,
            23,
            14 if TraitChoices.CREATIVE_MACHINE in traits else 7,
        ]
        return random.choices(DECISIONS, weights=_apply_carry_decision_weights(_apply_transition_decision_weights(_apply_in_possession_decision_weights(_apply_instruction_weights(WEIGHTS, instruction, strength), position, tactics, strength, player_role), position, transitions, transition_active, strength, shot_opportunity), carry_opportunity, position, dribbling_attribute, passing_attribute, (speed_attribute + dribbling_attribute + vision_attribute) / 3.0))[0]

    elif position in [PositionChoices.RWB, PositionChoices.LWB]:
        WEIGHTS = [
            12 if TraitChoices.GOAL_MACHINE in traits else 4.5,
            64,
            12 if TraitChoices.CREATIVE_MACHINE in traits else 6,
            19,
            12 if TraitChoices.CREATIVE_MACHINE in traits else 8,
        ]
        return random.choices(DECISIONS, weights=_apply_carry_decision_weights(_apply_transition_decision_weights(_apply_in_possession_decision_weights(_apply_instruction_weights(WEIGHTS, instruction, strength), position, tactics, strength, player_role), position, transitions, transition_active, strength, shot_opportunity), carry_opportunity, position, dribbling_attribute, passing_attribute, (speed_attribute + dribbling_attribute + vision_attribute) / 3.0))[0]

    elif position in [PositionChoices.CAM, PositionChoices.LAM, PositionChoices.RAM]:
        WEIGHTS = [
            11.5 if TraitChoices.GOAL_MACHINE in traits else 6.25,
            64.5 if TraitChoices.GOAL_MACHINE in traits else 67.75,
            20 if TraitChoices.CREATIVE_MACHINE in traits else 8,
            16,
            11 if TraitChoices.CREATIVE_MACHINE in traits else 5,
        ]
        return random.choices(DECISIONS, weights=_apply_carry_decision_weights(_apply_transition_decision_weights(_apply_in_possession_decision_weights(_apply_instruction_weights(WEIGHTS, instruction, strength), position, tactics, strength, player_role), position, transitions, transition_active, strength, shot_opportunity), carry_opportunity, position, dribbling_attribute, passing_attribute, (speed_attribute + dribbling_attribute + vision_attribute) / 3.0))[0]

    elif position in [PositionChoices.CM, PositionChoices.LCM, PositionChoices.RCM]:
        WEIGHTS = [
            12 if TraitChoices.GOAL_MACHINE in traits else 3.5,  # shoot
            80,  # pass
            14 if TraitChoices.CREATIVE_MACHINE in traits else 6.5,  # through
            14.5,  # dribble
            12 if TraitChoices.CREATIVE_MACHINE in traits else 3,
        ]  # crossing
        return random.choices(DECISIONS, weights=_apply_carry_decision_weights(_apply_transition_decision_weights(_apply_in_possession_decision_weights(_apply_instruction_weights(WEIGHTS, instruction, strength), position, tactics, strength, player_role), position, transitions, transition_active, strength, shot_opportunity), carry_opportunity, position, dribbling_attribute, passing_attribute, (speed_attribute + dribbling_attribute + vision_attribute) / 3.0))[0]

    elif position in [PositionChoices.CDM, PositionChoices.RCDM, PositionChoices.LCDM]:
        WEIGHTS = [
            2,
            84,
            12 if TraitChoices.CREATIVE_MACHINE in traits else 3,
            10,
            12 if TraitChoices.CREATIVE_MACHINE in traits else 3,
        ]
        return random.choices(DECISIONS, weights=_apply_carry_decision_weights(_apply_transition_decision_weights(_apply_in_possession_decision_weights(_apply_instruction_weights(WEIGHTS, instruction, strength), position, tactics, strength, player_role), position, transitions, transition_active, strength, shot_opportunity), carry_opportunity, position, dribbling_attribute, passing_attribute, (speed_attribute + dribbling_attribute + vision_attribute) / 3.0))[0]

    elif position in [PositionChoices.CB, PositionChoices.LCB, PositionChoices.RCB]:
        WEIGHTS = [1, 95, 1, 2, 1]
        return random.choices(DECISIONS, weights=_apply_carry_decision_weights(_apply_transition_decision_weights(_apply_in_possession_decision_weights(_apply_instruction_weights(WEIGHTS, instruction, strength), position, tactics, strength, player_role), position, transitions, transition_active, strength, shot_opportunity), carry_opportunity, position, dribbling_attribute, passing_attribute, (speed_attribute + dribbling_attribute + vision_attribute) / 3.0))[0]

    elif position in [PositionChoices.LB, PositionChoices.RB]:
        WEIGHTS = [
            2,
            76,
            12 if TraitChoices.CREATIVE_MACHINE in traits else 2,
            15,
            12 if TraitChoices.CREATIVE_MACHINE in traits else 5,
        ]
        return random.choices(DECISIONS, weights=_apply_carry_decision_weights(_apply_transition_decision_weights(_apply_in_possession_decision_weights(_apply_instruction_weights(WEIGHTS, instruction, strength), position, tactics, strength, player_role), position, transitions, transition_active, strength, shot_opportunity), carry_opportunity, position, dribbling_attribute, passing_attribute, (speed_attribute + dribbling_attribute + vision_attribute) / 3.0))[0]

    elif position == PositionChoices.GK:
        WEIGHTS = [0.1, 90, 1, 0.1, 0.5]
        return random.choices(DECISIONS, weights=_apply_carry_decision_weights(_apply_transition_decision_weights(_apply_in_possession_decision_weights(_apply_instruction_weights(WEIGHTS, instruction, strength), position, tactics, strength, player_role), position, transitions, transition_active, strength, shot_opportunity), carry_opportunity, position, dribbling_attribute, passing_attribute, (speed_attribute + dribbling_attribute + vision_attribute) / 3.0))[0]


def foul_tackle():  # TODO (not proper implementation)
    """
    NOTE:
        - Check if player was fouled on a tackle.

    return
        None - if no foul was committed.
        string - foul was comitted e.g. `WARNING`, `YELLOW` or `RED`.
    """
    tackle = random.choices(["CONTACT", "NO CONTACT"], weights=[40, 60])[0]
    if tackle == "CONTACT":
        card = random.choices(["WARNING", "YELLOW", "RED"], weights=[70, 20, 10])[0]
        return card

    return None



def _apply_pass_instruction(weights, instruction, strength=1.0):
    positions = [
        PositionChoices.ST, PositionChoices.LW, PositionChoices.RW,
        PositionChoices.CM, PositionChoices.CAM, PositionChoices.CDM,
        PositionChoices.RB, PositionChoices.LB, PositionChoices.CB,
        PositionChoices.GK,
    ]
    targets = {
        "attacking": {PositionChoices.ST: 1.35, PositionChoices.LW: 1.3, PositionChoices.RW: 1.3, PositionChoices.CAM: 1.25},
        "creative": {PositionChoices.ST: 1.2, PositionChoices.LW: 1.2, PositionChoices.RW: 1.2, PositionChoices.CAM: 1.35},
        "protect_lead": {PositionChoices.CM: 1.25, PositionChoices.CDM: 1.35, PositionChoices.CB: 1.2, PositionChoices.GK: 1.1},
        "wide_play": {PositionChoices.LW: 1.5, PositionChoices.RW: 1.5, PositionChoices.LB: 1.2, PositionChoices.RB: 1.2},
        "central_play": {PositionChoices.CAM: 1.5, PositionChoices.CM: 1.25, PositionChoices.ST: 1.15, PositionChoices.LW: 0.8, PositionChoices.RW: 0.8},
    }.get(instruction, {})
    adjusted = list(weights)
    for position, multiplier in targets.items():
        index = positions.index(position)
        adjusted[index] = weights[index] * (1.0 + ((multiplier - 1.0) * strength))
    return adjusted


def _apply_in_possession_pass_weights(weights, passer, tactics, strength=1.0, player_role="none"):
    """Bias target roles from team instructions and the passer's specialist role."""
    adjusted = list(weights)
    influence = max(0.5, min(1.5, float(strength)))
    positions = [
        PositionChoices.ST, PositionChoices.LW, PositionChoices.RW,
        PositionChoices.CM, PositionChoices.CAM, PositionChoices.CDM,
        PositionChoices.RB, PositionChoices.LB, PositionChoices.CB,
        PositionChoices.GK,
    ]

    role_targets = {
        "ball_playing_defender": {
            PositionChoices.CM: 1.25, PositionChoices.CAM: 1.3,
            PositionChoices.CDM: 1.3, PositionChoices.ST: 0.7,
        },
        "no_nonsense_centre_back": {
            PositionChoices.ST: 1.55, PositionChoices.LW: 1.25,
            PositionChoices.RW: 1.25, PositionChoices.CM: 0.75,
            PositionChoices.CDM: 0.75,
        },
        "deep_lying_playmaker": {
            PositionChoices.ST: 1.15, PositionChoices.LW: 1.15,
            PositionChoices.RW: 1.15, PositionChoices.CAM: 1.5,
            PositionChoices.CM: 1.25,
        },
        "box_to_box_midfielder": {
            PositionChoices.ST: 1.2, PositionChoices.CAM: 1.2,
            PositionChoices.CDM: 0.75,
        },
        "inside_forward": {
            PositionChoices.ST: 1.35, PositionChoices.CAM: 1.2,
            PositionChoices.LW: 1.1, PositionChoices.RW: 1.1,
        },
        "target_forward": {
            PositionChoices.ST: 1.9, PositionChoices.LW: 1.2,
            PositionChoices.RW: 1.2, PositionChoices.CAM: 1.15,
        },
        "sweeper_keeper": {
            PositionChoices.CB: 1.25, PositionChoices.CDM: 1.2,
            PositionChoices.ST: 0.7,
        },
    }
    for target, multiplier in role_targets.get(player_role, {}).items():
        index = positions.index(target)
        adjusted[index] *= 1.0 + ((multiplier - 1.0) * influence)

    if tactics is None:
        return adjusted

    directness = getattr(tactics, "passing_directness", "mixed")
    width = getattr(tactics, "attacking_width", "balanced")
    build_up = getattr(tactics, "build_up", "mixed")

    def scale(targets):
        for target, multiplier in targets.items():
            adjusted[positions.index(target)] *= 1.0 + ((multiplier - 1.0) * influence)

    if directness == "short":
        scale({PositionChoices.CM: 1.3, PositionChoices.CAM: 1.2, PositionChoices.CDM: 1.3, PositionChoices.CB: 1.15})
        scale({PositionChoices.ST: 0.75, PositionChoices.LW: 0.85, PositionChoices.RW: 0.85})
    elif directness == "direct":
        scale({PositionChoices.ST: 1.65, PositionChoices.LW: 1.35, PositionChoices.RW: 1.35, PositionChoices.CAM: 1.1})
        scale({PositionChoices.CM: 0.8, PositionChoices.CDM: 0.75})

    if width == "wide":
        scale({PositionChoices.LW: 1.35, PositionChoices.RW: 1.35, PositionChoices.LB: 1.2, PositionChoices.RB: 1.2})
    elif width == "narrow":
        scale({PositionChoices.CM: 1.3, PositionChoices.CAM: 1.3, PositionChoices.CDM: 1.2, PositionChoices.LW: 0.75, PositionChoices.RW: 0.75})

    if passer in (PositionChoices.GK, PositionChoices.CB):
        if build_up == "play_out":
            scale({PositionChoices.CB: 1.5, PositionChoices.CDM: 1.5, PositionChoices.CM: 1.3, PositionChoices.LB: 1.2, PositionChoices.RB: 1.2, PositionChoices.ST: 0.55})
        elif build_up == "long_kick":
            scale({PositionChoices.ST: 1.7, PositionChoices.LW: 1.35, PositionChoices.RW: 1.35, PositionChoices.CM: 0.7, PositionChoices.CDM: 0.65})
    return adjusted


def pass_to(position: PositionChoices, instruction: str = "balanced", strength: float = 1.0, tactics=None, transitions=None, player_role: str = "none"):
    """
    NOTE:
        pass_to(), chooses between a weighted list of positions to pass to
        based on player's position.

    @returns
        - PositionChoices.ST
        - PositionChoices.LW
        - PositionChoices.RW
        - PositionChoices.CM
        - PositionChoices.CAM
        - PositionChoices.CDM
        - PositionChoices.RB
        - PositionChoices.LB
        - PositionChoices.CB
        - PositionChoices.GK
    """
    POSITIONS = [
        PositionChoices.ST,
        PositionChoices.LW,
        PositionChoices.RW,
        PositionChoices.CM,
        PositionChoices.CAM,
        PositionChoices.CDM,
        PositionChoices.RB,
        PositionChoices.LB,
        PositionChoices.CB,
        PositionChoices.GK,
    ]

    if position == PositionChoices.ST:
        WEIGHTS = [20, 20, 20, 10, 10, 5, 5, 5, 3, 2]
        return random.choices(POSITIONS, weights=_apply_in_possession_pass_weights(_apply_pass_instruction(WEIGHTS, instruction, strength), position, tactics, strength, player_role))[0]

    elif position in [PositionChoices.LW, PositionChoices.RW]:
        WEIGHTS = [8, 18, 18, 6, 19, 6, 10, 10, 2, 2]
        return random.choices(POSITIONS, weights=_apply_in_possession_pass_weights(_apply_pass_instruction(WEIGHTS, instruction, strength), position, tactics, strength, player_role))[0]

    elif position in [PositionChoices.CAM, PositionChoices.CM]:
        WEIGHTS = [8, 12, 12, 18, 20, 10, 5, 5, 5, 5]
        return random.choices(POSITIONS, weights=_apply_in_possession_pass_weights(_apply_pass_instruction(WEIGHTS, instruction, strength), position, tactics, strength, player_role))[0]

    elif position == PositionChoices.CDM:
        WEIGHTS = [5, 5, 5, 15, 12, 15, 10, 10, 15, 8]
        return random.choices(POSITIONS, weights=_apply_in_possession_pass_weights(_apply_pass_instruction(WEIGHTS, instruction, strength), position, tactics, strength, player_role))[0]

    elif position == PositionChoices.CB:
        WEIGHTS = [3, 5, 5, 8, 8, 12, 15, 15, 15, 14]
        return random.choices(POSITIONS, weights=_apply_in_possession_pass_weights(_apply_pass_instruction(WEIGHTS, instruction, strength), position, tactics, strength, player_role))[0]

    elif position in [PositionChoices.LB, PositionChoices.RB]:
        WEIGHTS = [4, 17, 17, 13, 13, 14, 5, 5, 13, 3]
        return random.choices(POSITIONS, weights=_apply_in_possession_pass_weights(_apply_pass_instruction(WEIGHTS, instruction, strength), position, tactics, strength, player_role))[0]

    elif position == PositionChoices.GK:
        WEIGHTS = [3, 5, 5, 5, 5, 12, 13, 13, 34, 0]
        if transitions is not None:
            distribution = getattr(transitions, "goalkeeper_distribution", "mixed")
            if distribution == "short":
                WEIGHTS = [1, 3, 3, 16, 10, 20, 15, 15, 17, 0]
            elif distribution == "long":
                WEIGHTS = [24, 18, 18, 3, 5, 4, 8, 8, 19, 0]
        adjusted = _apply_in_possession_pass_weights(
            _apply_pass_instruction(WEIGHTS, instruction, strength),
            position, tactics, strength, player_role
        )
        return random.choices(POSITIONS, weights=adjusted)[0]


def through_to():
    """
    NOTE:
        through_to(), chooses between a weighted list of positions to give
        a through ball to.

    @returns
        - PositionChoices.ST
        - PositionChoices.LW
        - PositionChoices.RW
        - PositionChoices.CM
        - PositionChoices.CAM
        - PositionChoices.CDM
    """
    POSITIONS = [
        PositionChoices.ST,
        PositionChoices.LW,
        PositionChoices.RW,
        PositionChoices.CM,
        PositionChoices.CAM,
        PositionChoices.CDM,
    ]
    WEIGHTS = [28, 24, 24, 10, 14, 5]
    return random.choices(POSITIONS, weights=WEIGHTS)[0]


def _record_shot_xg(timeline: Match, shooter: PlayerMatchStats, creator: PlayerMatchStats = None, chance_type: str = "open_play") -> float:
    """Estimate shot quality from the latest spatial ball location and credit xA to the shot creator."""
    snapshots = getattr(timeline, "spatial_snapshots", []) or []
    snapshot = snapshots[-1] if snapshots else {}
    ball = snapshot.get("ball") or {}

    team_snapshot = next(
        (team for team in snapshot.get("teams", []) if team.get("club") == str(shooter.club)),
        None,
    )
    attacks_right = (
        bool(team_snapshot.get("attacks_right"))
        if team_snapshot is not None and "attacks_right" in team_snapshot
        else (str(shooter.club) == str(timeline.stats.home.name))
    )

    # If a spatial ball point is unavailable, use a conservative central attacking-third estimate.
    x = float(ball.get("x", 82.0))
    y = float(ball.get("y", 50.0))
    if not attacks_right:
        x = 100.0 - x

    x = max(0.0, min(100.0, x))
    y = max(0.0, min(100.0, y))
    goal_distance_x = max(1.0, (100.0 - x) * 1.05)
    lateral_distance = (y - 50.0) * 0.68
    distance = sqrt(goal_distance_x ** 2 + lateral_distance ** 2)
    goal_angle = abs(atan2(7.32 * goal_distance_x,
                           goal_distance_x ** 2 + lateral_distance ** 2 - (3.66 ** 2)))
    goal_angle = min(1.4, goal_angle)

    # A through-ball chance receives a modest contextual bonus; finishing and keeper skill
    # affect the outcome, not the underlying chance-quality estimate.
    context_bonus = 0.45 if chance_type == "through_ball" else 0.0
    log_odds = 1.45 + (0.095 * distance) - (1.35 * goal_angle) - context_bonus
    xg = max(0.01, min(0.95, 1.0 / (1.0 + exp(log_odds))))

    team = timeline.stats.home if str(shooter.club) == str(timeline.stats.home.name) else timeline.stats.away
    shooter.__dict__["xg_stat"] = round(float(getattr(shooter, "xg_stat", 0.0)) + xg, 3)
    team.__dict__["xg"] = round(float(getattr(team, "xg", 0.0)) + xg, 3)

    if creator is not None:
        creator.__dict__["xa_stat"] = round(float(getattr(creator, "xa_stat", 0.0)) + xg, 3)
        team.__dict__["xa"] = round(float(getattr(team, "xa", 0.0)) + xg, 3)

    return round(xg, 3)


def _valid_goal_assist(scorer: PlayerMatchStats, candidate: PlayerMatchStats = None):
    """Return a genuine teammate creator, never the scorer themselves."""
    if candidate is None:
        return None
    scorer_id = str(getattr(scorer, "id", ""))
    candidate_id = str(getattr(candidate, "id", ""))
    if not scorer_id or not candidate_id or scorer_id == candidate_id:
        return None
    if str(getattr(candidate, "club", "")) != str(getattr(scorer, "club", "")):
        return None
    return candidate


def _pending_goal_assist(timeline: Match, scorer: PlayerMatchStats):
    """Credit a corner taker during the same attacking move, or a completed pass."""
    corner_passer_id = timeline.__dict__.get("_pending_corner_assist_player_id")
    corner_club = timeline.__dict__.get("_pending_corner_assist_club")
    if corner_passer_id and str(corner_club) == str(getattr(scorer, "club", "")):
        for side in (timeline.stats.home, timeline.stats.away):
            for group in ("attack", "midfield", "defence", "goalkeeper", "subs"):
                for player in getattr(side.squad, group, []) or []:
                    if str(getattr(player, "id", "")) == str(corner_passer_id):
                        timeline.__dict__.pop("_pending_corner_assist_player_id", None)
                        timeline.__dict__.pop("_pending_corner_assist_club", None)
                        return _valid_goal_assist(scorer, player)
    history = timeline.__dict__.get("_pass_history") or []
    scorer_id = str(getattr(scorer, "id", ""))
    scorer_club = str(getattr(scorer, "club", ""))
    if history:
        # Dribbles do not create pass events, so the receiving pass remains
        # available until the shot or a change of possession consumes it.
        received_pass = next(
            (
                item for item in reversed(history)
                if str(item.get("receiver_id", "")) == scorer_id
                and str(item.get("club", "")) == scorer_club
            ),
            None,
        )
        passer_id = received_pass.get("passer_id") if received_pass else None
    else:
        # Compatibility for matches created before pass history was introduced.
        passer_id = timeline.__dict__.get("_pending_assist_player_id")
    if not passer_id:
        return None

    for side in (timeline.stats.home, timeline.stats.away):
        for group in ("attack", "midfield", "defence", "goalkeeper", "subs"):
            for player in getattr(side.squad, group, []) or []:
                if str(getattr(player, "id", "")) == str(passer_id):
                    return _valid_goal_assist(scorer, player)
    return None


def _build_goal_highlight(
    timeline: Match,
    scorer: PlayerMatchStats,
    assist_by: PlayerMatchStats = None,
    minute: float = 0,
):
    """Capture the scorer's team's recent recorded actions before a goal."""
    actions = []
    scorer_club = str(getattr(scorer, "club", ""))

    for event in reversed(timeline.timeline):
        if getattr(event, "manager_event", None):
            continue
        actor = getattr(event, "player", None)
        if actor is None:
            continue

        actor_club = str(getattr(actor, "club", ""))
        if actor_club != scorer_club:
            break

        commentary = str(getattr(event, "commentary", "") or "")
        if not commentary or "goal" in commentary.lower():
            continue

        actions.append({
            "minute": float(getattr(event, "min", minute) or minute),
            "commentary": commentary,
            "player": {
                "id": str(getattr(actor, "id", "")),
                "full_name": str(getattr(actor, "full_name", "Unknown player")),
                "image": str(getattr(actor, "image", "") or ""),
                "club": actor_club,
                "position": str(getattr(actor, "match_position", "") or getattr(actor, "position", "")),
            },
        })
        if len(actions) >= 7:
            break

    actions.reverse()

    # Spatial snapshots are recorded once per simulated action. Keep the most
    # recent continuous possession sequence so the frontend can replay the
    # actual player and ball positions that led to the goal.
    spatial_snapshots = getattr(timeline, "spatial_snapshots", []) or []
    replay_end_index = len(spatial_snapshots) - 1
    replay_start_index = replay_end_index
    if replay_end_index >= 0:
        lower_bound = max(-1, replay_end_index - 18)
        for index in range(replay_end_index, lower_bound, -1):
            if str(spatial_snapshots[index].get("possession_club") or "") != scorer_club:
                break
            replay_start_index = index
        if replay_start_index == replay_end_index:
            replay_start_index = max(0, replay_end_index - 8)

    def player_payload(player):
        if player is None:
            return None
        return {
            "id": str(getattr(player, "id", "")),
            "full_name": str(getattr(player, "full_name", "Unknown player")),
            "image": str(getattr(player, "image", "") or ""),
            "club": str(getattr(player, "club", "")),
            "position": str(getattr(player, "match_position", "") or getattr(player, "position", "")),
        }

    return {
        "minute": round(float(minute), 1),
        "scorer": player_payload(scorer),
        "assist": player_payload(assist_by),
        "actions": actions,
        "spatial_replay": {
            "start_index": max(0, replay_start_index),
            "end_index": replay_end_index,
        } if replay_end_index >= 0 else None,
    }


def _find_spatial_player(snapshot, player_id):
    """Find a player and their team in one pass through the current snapshot."""
    target_id = str(player_id)
    for team in snapshot.get("teams", []):
        for player in team.get("players", []):
            if str(player.get("id")) == target_id:
                return team, player
    return None, None


def _shot_opportunity_score(timeline: Match, shooter: PlayerMatchStats) -> float:
    """Score how attractive the current player's position is for taking a shot."""
    snapshots = getattr(timeline, "spatial_snapshots", []) or []
    if not snapshots:
        return 0.0

    snapshot = snapshots[-1]
    shooter_id = str(getattr(shooter, "id", ""))
    attacking_team, shooter_position = _find_spatial_player(snapshot, shooter_id)
    if attacking_team is None or shooter_position is None:
        return 0.0

    goal_x = 100.0 if attacking_team.get("attacks_right", True) else 0.0
    dx = abs(goal_x - float(shooter_position.get("x", 50.0)))
    # Pitch coordinates are normalized, but the real pitch is longer than it
    # is wide. Convert lateral distance to the same scale as longitudinal distance.
    lateral_distance = abs(50.0 - float(shooter_position.get("y", 50.0))) * 0.68
    distance_to_goal = sqrt((dx * dx) + (lateral_distance * lateral_distance))

    # Include the edge of the attacking third so wide forwards and advanced
    # midfielders can recognise developing shooting opportunities.
    if distance_to_goal >= 42.0:
        return 0.0
    if distance_to_goal >= 36.0:
        proximity = 0.12
    elif distance_to_goal >= 30.0:
        proximity = 0.28
    elif distance_to_goal >= 24.0:
        proximity = 0.52
    elif distance_to_goal >= 18.0:
        proximity = 0.78
    else:
        proximity = 1.0

    angle_quality = max(0.25, 1.0 - ((lateral_distance / max(1.0, distance_to_goal)) * 0.9))
    return max(0.0, min(1.0, proximity * angle_quality))


def _shot_location_probability(timeline: Match, shooter: PlayerMatchStats) -> float:
    """Estimate whether a shot location can realistically produce a goal."""
    snapshots = getattr(timeline, "spatial_snapshots", []) or []
    if not snapshots:
        # Older/synthetic matches without spatial data retain conservative
        # baseline behaviour rather than being hard-blocked.
        return 0.65

    snapshot = snapshots[-1]
    shooter_id = str(getattr(shooter, "id", ""))
    attacking_team, shooter_position = _find_spatial_player(snapshot, shooter_id)
    if attacking_team is None or shooter_position is None:
        return 0.5

    attacks_right = bool(attacking_team.get("attacks_right", True))
    goal_x = 100.0 if attacks_right else 0.0
    dx = abs(goal_x - float(shooter_position.get("x", 50.0)))
    dy = abs(50.0 - float(shooter_position.get("y", 50.0))) * 0.68
    distance_to_goal = sqrt((dx * dx) + (dy * dy))

    # Beyond roughly 40% of pitch length, goals become vanishingly unlikely.
    # Shots from the shooter's own half are effectively ruled out.
    if distance_to_goal >= 50.0:
        return 0.0
    if distance_to_goal >= 42.0:
        distance_factor = 0.002
    elif distance_to_goal >= 35.0:
        distance_factor = 0.008
    elif distance_to_goal >= 28.0:
        distance_factor = 0.035
    elif distance_to_goal >= 22.0:
        distance_factor = 0.12
    elif distance_to_goal >= 16.0:
        distance_factor = 0.32
    elif distance_to_goal >= 10.0:
        distance_factor = 0.62
    else:
        distance_factor = 0.82

    # Very acute angles reduce the chance further, even at close range.
    angle_ratio = dy / max(1.0, distance_to_goal)
    angle_factor = max(0.12, 1.0 - (angle_ratio * 1.35))
    return max(0.0, min(0.85, distance_factor * angle_factor))


def _shot_block_probability(shooter: PlayerMatchStats, blocker: PlayerMatchStats = None) -> float:
    """Estimate a block from the defender's positioning/tackling versus shooting quality."""
    if blocker is None:
        return 0.035
    defensive_reading = (
        effective_attribute(blocker, "positioning") * 0.55
        + effective_attribute(blocker, "tackling") * 0.45
    )
    shooting_quality = effective_attribute(shooter, "shooting")
    return max(0.025, min(0.18, 0.06 + ((defensive_reading - shooting_quality) * 0.012)))


def _record_spatial_shot(timeline, shooter, minute, outcome, on_target, target_zone=None):
    """Attach a shot's real pitch origin and resolved goal-mouth target to its action snapshot."""
    snapshots = getattr(timeline, "spatial_snapshots", []) or []
    if not snapshots:
        return
    snapshot = snapshots[-1]
    if not isinstance(snapshot, dict):
        return
    player_id = str(getattr(shooter, "id", ""))
    team = next(
        (
            team for team in snapshot.get("teams", [])
            if any(str(player.get("id")) == player_id for player in team.get("players", []))
        ),
        None,
    )
    if team is None:
        return
    player_point = next(
        player for player in team.get("players", [])
        if str(player.get("id")) == player_id
    )
    zone = str(target_zone or "MM").upper()
    # GoalTarget zones are named from the goalkeeper perspective. Mirror the
    # lateral target when the defending goalkeeper faces the opposite direction.
    attacks_right = bool(team.get("attacks_right", True))
    lateral_targets = (
        {"L": 30.0, "M": 50.0, "R": 70.0}
        if attacks_right else {"L": 70.0, "M": 50.0, "R": 30.0}
    )
    goal_y = lateral_targets.get(zone[-1:] if zone else "M", 50.0)
    events = snapshot.setdefault("shot_events", [])
    events.append({
        "player_id": player_id,
        "player_name": getattr(shooter, "full_name", ""),
        "minute": round(float(minute), 1),
        "x": float(player_point.get("x", 50.0)),
        "y": float(player_point.get("y", 50.0)),
        "goal_x": 100.0 if attacks_right else 0.0,
        "goal_y": goal_y,
        "outcome": str(outcome),
        "on_target": bool(on_target),
    })


def _mark_spatial_pass_result(timeline, passer, completed):
    """Store the resolved pass outcome on the snapshot created for this action."""
    snapshots = getattr(timeline, "spatial_snapshots", []) or []
    if not snapshots:
        return
    snapshot = snapshots[-1]
    if not isinstance(snapshot, dict):
        return
    path = snapshot.get("ball_path")
    passer_id = str(getattr(passer, "id", ""))
    if path and str(path.get("passer_id", "")) == passer_id:
        path["completed"] = bool(completed)


def shoot(
    player_a: PlayerMatchStats,
    gk_b: PlayerMatchStats,
    timeline: Match,
    minute: float,
    blocker: PlayerMatchStats = None,
):
    """
    NOTE:
        ...description,
    """
    # update team shots taken.
    if player_a.club == timeline.stats.home.name:
        timeline.stats.home.__dict__.update({"shots": timeline.stats.home.shots + 1})
    else:
        timeline.stats.away.__dict__.update({"shots": timeline.stats.away.shots + 1})

    # update player shots taken.
    player_a.__dict__.update({"shots_stat": player_a.shots_stat + 1})
    _record_shot_xg(timeline, player_a)

    commentary = Commentary(player_a, gk_b)

    # timeline.timeline.append(Timeline.__dict__.update({
    #     "min": round(minute, 1),
    #     "commentary": commentary.shoot_text(),
    #     "player": player_a,
    # }))

    shooting_a = attribute_overall(effective_attribute(player_a, "shooting") - 0.4, effective_attribute(player_a, "shooting"))
    if TraitChoices.GOAL_MACHINE in getattr(player_a, "traits", []):
        shooting_a = min(10.0, shooting_a + 0.15)

    positioning_b = round(random.uniform(gk_b.positioning - 0.4, gk_b.positioning), 1)
    goalkeeping_b = round(random.uniform(gk_b.gk - 0.4, gk_b.gk), 1)

    match_form = MatchForm(player_a=player_a, player_b=gk_b)

    shot_probability = _shot_location_probability(timeline, player_a)
    if TraitChoices.GOAL_MACHINE in getattr(player_a, "traits", []):
        shot_probability = min(0.9, shot_probability + 0.015)

    goal_target = GoalTarget(
        shooting_a,
        attribute_overall(positioning_b, goalkeeping_b),
        shot_probability=shot_probability,
        position=getattr(player_a, "match_position", None),
        block_probability=_shot_block_probability(player_a, blocker),
    )

    shot_outcome = goal_target.resolve()
    _record_spatial_shot(
        timeline, player_a, minute, shot_outcome, goal_target.on_target,
        getattr(goal_target, "target_zone", None),
    )
    if goal_target.on_target:
        player_a.__dict__["shots_on_target_stat"] = int(
            getattr(player_a, "shots_on_target_stat", 0) or 0
        ) + 1
        match_form.shot_on_target()
    else:
        match_form.shot_missed()
    scored = shot_outcome == "goal"
    # A shot consumes the pending pass, whether or not it scores.
    pending_assist = _pending_goal_assist(timeline, player_a) if scored else None
    timeline.__dict__.pop("_pending_assist_player_id", None)
    timeline.__dict__.pop("_pass_history", None)

    if scored:
        match_form.scored()

        # Credit the last successful teammate pass when one directly created the goal.
        assist_by = pending_assist
        if assist_by is not None:
            assist_by.__dict__["assists_stat"] = int(getattr(assist_by, "assists_stat", 0) or 0) + 1

        # update player goals.
        player_a.__dict__.update({"goals_stat": player_a.goals_stat + 1})

        if player_a.club == timeline.stats.home.name:
            if assist_by is not None:
                timeline.stats.home.assists.append(assist_by.full_name)
            score = timeline.scoreboard.home_score + 1
            timeline.scoreboard.__dict__.update({"home_score": score})
            timeline.stats.home.scorers.append(player_a.full_name)

        else:
            score = timeline.scoreboard.away_score + 1
            timeline.scoreboard.__dict__.update({"away_score": score})
            timeline.stats.away.scorers.append(player_a.full_name)
            if assist_by is not None:
                timeline.stats.away.assists.append(assist_by.full_name)

        goal = commentary.goal_text(
            assist_by=assist_by,
            is_assist=assist_by is not None,
        )
        # print(f"\n\n\n{goal} - {round(minute, 1)}Min\n\n\n")

        timeline.timeline.append(
            Timeline(
                **{
                    "min": round(minute, 1),
                    "commentary": goal,
                    "player": player_a,
                    "home_score": timeline.scoreboard.home_score,
                    "away_score": timeline.scoreboard.away_score,
                    "goal_highlight": _build_goal_highlight(
                        timeline, player_a, assist_by=assist_by, minute=minute
                    ),
                }
            )
        )

    elif shot_outcome == "blocked":
        timeline.timeline.append(
            Timeline(
                **{
                    "min": round(minute, 1),
                    "commentary": f"Shot blocked by {blocker.full_name if blocker else 'the defence'}.",
                    "player": blocker or player_a,
                }
            )
        )
    elif shot_outcome == "saved":
        match_form.saved()
        timeline.timeline.append(
            Timeline(
                **{
                    "min": round(minute, 1),
                    "commentary": f"SAVED! from {gk_b.full_name}.",
                    "player": gk_b,
                }
            )
        )
    else:
        timeline.timeline.append(
            Timeline(
                **{
                    "min": round(minute, 1),
                    "commentary": f"{player_a.full_name} fires wide.",
                    "player": player_a,
                }
            )
        )


def through_ball_outcome(
    players_a: PlayerMatchStats,
    def_b: PlayerMatchStats,
    gk_b: PlayerMatchStats,
    timeline: Match,
    position: PositionChoices,
    minute: float,
    through_ball_by: PlayerMatchStats,
    target_player_id: str = None,
):
    player_a = search_by_position(
        players_a, position,
        target_player_id=target_player_id,
        exclude_player_id=getattr(through_ball_by, "id", None),
    )  # The receiver must be a different player from the through-ball creator.
    if player_a is None:
        return False
    assist_by = _valid_goal_assist(player_a, through_ball_by)
    positioning_a = round(
        random.uniform(effective_attribute(player_a, "positioning") - 0.4, effective_attribute(player_a, "positioning")), 1
    )
    speed_a = round(random.uniform(effective_attribute(player_a, "speed") - 0.4, effective_attribute(player_a, "speed")), 1)

    player_b = search_by_position(
        def_b, PositionChoices.CB
    )  # get player_b by position.
    positioning_b = attribute_overall(effective_attribute(player_b, "positioning") - 0.4, effective_attribute(player_b, "positioning"))

    match_form = MatchForm(player_a=player_a, player_b=gk_b)

    commentary = Commentary(player_a, player_b)

    spatial_modifier = spatial_action_modifier(timeline, player_a, player_b, "through")
    if (
        attribute_overall(positioning_a + spatial_modifier, speed_a + spatial_modifier) > positioning_b
    ):  # player_b beaten by player_a.
        if player_a.club == timeline.stats.home.name:  # shots taken
            shots = timeline.stats.home.shots + 1
            timeline.stats.home.__dict__.update({"shots": shots})
        else:
            shots = timeline.stats.away.shots + 1
            timeline.stats.away.__dict__.update({"shots": shots})

        # update player shots taken.
        player_a.__dict__.update({"shots_stat": player_a.shots_stat + 1})
        _record_shot_xg(timeline, player_a, creator=assist_by, chance_type="through_ball")

        # player_b position & gk
        positioning_b = round(
            random.uniform(gk_b.positioning - 0.4, gk_b.positioning), 1
        )
        goalkeeping_b = round(random.uniform(gk_b.gk - 0.4, gk_b.gk), 1)

        # player_a finishing
        finishing_a = attribute_overall(effective_attribute(player_a, "finishing") - 0.4, effective_attribute(player_a, "finishing"))
        if TraitChoices.GOAL_MACHINE in getattr(player_a, "traits", []):
            finishing_a = min(10.0, finishing_a + 0.15)

        minute += 1
        goal_target = GoalTarget(
            finishing_a,
            attribute_overall(positioning_b, goalkeeping_b),
            shot_probability=min(
                0.9,
                _shot_location_probability(timeline, player_a)
                + (0.015 if TraitChoices.GOAL_MACHINE in getattr(player_a, "traits", []) else 0.0),
            ),
            position=getattr(player_a, "match_position", None),
            block_probability=_shot_block_probability(player_a, player_b),
        )
        shot_outcome = goal_target.resolve()
        if goal_target.on_target:
            player_a.__dict__["shots_on_target_stat"] = int(
                getattr(player_a, "shots_on_target_stat", 0) or 0
            ) + 1
            match_form.shot_on_target()
        else:
            match_form.shot_missed()
        scored = shot_outcome == "goal"
        timeline.__dict__.pop("_pending_assist_player_id", None)
        if scored:
            match_form.scored()
            if assist_by is not None:
                match_form.assist(assist_by)
                assist_by.__dict__["assists_stat"] = int(
                    getattr(assist_by, "assists_stat", 0) or 0
                ) + 1

            # update player goals.
            player_a.__dict__.update({"goals_stat": player_a.goals_stat + 1})

            if player_a.club == timeline.stats.home.name:  # scoreboard
                score = timeline.scoreboard.home_score + 1
                timeline.scoreboard.__dict__.update({"home_score": score})
                timeline.stats.home.scorers.append(player_a.full_name)
                if assist_by is not None:
                    timeline.stats.home.assists.append(assist_by.full_name)
            else:
                score = timeline.scoreboard.away_score + 1
                timeline.scoreboard.__dict__.update({"away_score": score})
                timeline.stats.away.scorers.append(player_a.full_name)
                if assist_by is not None:
                    timeline.stats.away.assists.append(assist_by.full_name)

            timeline.timeline.append(
                Timeline(
                    **{
                        "min": round(minute, 1),
                        "commentary": commentary.goal_text(
                            assist_by=assist_by, is_assist=assist_by is not None
                        ),
                        "player": player_a,
                        "home_score": timeline.scoreboard.home_score,
                        "away_score": timeline.scoreboard.away_score,
                        "goal_highlight": _build_goal_highlight(
                            timeline, player_a, assist_by=assist_by, minute=minute
                        ),
                    }
                )
            )
            return True

        elif shot_outcome == "blocked":
            timeline.timeline.append(
                Timeline(
                    **{
                        "min": round(minute, 1),
                        "commentary": f"Shot blocked by {player_b.full_name}.",
                        "player": player_b,
                    }
                )
            )
            return False
        elif shot_outcome == "saved":
            match_form.saved()
            timeline.timeline.append(
                Timeline(
                    **{
                        "min": round(minute, 1),
                        "commentary": f"SAVED! from {gk_b.full_name}.",
                        "player": gk_b,
                    }
                )
            )
            return False
        else:
            timeline.timeline.append(
                Timeline(
                    **{
                        "min": round(minute, 1),
                        "commentary": f"{player_a.full_name} fires wide.",
                        "player": player_a,
                    }
                )
            )
            return False

    else:
        MatchForm(player_a=player_a, player_b=player_b).intercepted()
        timeline.timeline.append(
            Timeline(
                **{
                    "min": round(minute, 1),
                    "commentary": commentary.intercept_text(),
                    "player": player_b,
                }
            )
        )
        return False


def pass_decision(
    player_a: PlayerMatchStats,
    player_b: PlayerMatchStats,
    timeline: Match,
    minute: float,
    team=None,
):
    pass_modifier = spatial_action_modifier(timeline, player_a, player_b, "pass")
    # Vision and manager awareness improve the quality of the decision, but
    # cannot erase a blocked lane or poor execution.
    vision = max(0.0, min(10.0, float(getattr(player_a, "vision", 5.0) or 0.0)))
    awareness_modifier = (vision - 5.0) * 0.07
    manager_awareness = 5.0
    tactics = getattr(team, "tactics", None) if team is not None else None
    if team is not None:
        manager = getattr(team, "manager", {}) or {}
        manager_awareness = (
            manager.get("tactical_awareness", 5.0)
            if isinstance(manager, dict)
            else getattr(manager, "tactical_awareness", 5.0)
        )
        manager_awareness = max(0.0, min(10.0, float(manager_awareness or 0.0)))
        instructions = getattr(tactics, "in_possession", None)
        identity = getattr(tactics, "identity", "balanced")
        directness = getattr(instructions, "passing_directness", "mixed")
        tempo = getattr(instructions, "tempo", "standard")
        build_up = getattr(instructions, "build_up", "mixed")

        # A composed possession identity and a manager who can read the game
        # improve selection. Direct play accepts more risk; short build-up
        # prioritises secure outlets instead of hopeful forward balls.
        awareness_modifier += (manager_awareness - 5.0) * 0.04
        if identity in ("possession", "positional_play"):
            awareness_modifier += 0.12 + ((manager_awareness - 5.0) * 0.015)
        elif identity == "direct_play":
            awareness_modifier -= 0.04
        if directness == "short":
            awareness_modifier += 0.16
        elif directness == "direct":
            awareness_modifier -= 0.12
        if tempo == "slow":
            awareness_modifier += 0.05
        elif tempo == "fast":
            awareness_modifier -= 0.08
        if build_up == "play_out" and getattr(player_a, "match_position", None) in (
            PositionChoices.GK, PositionChoices.CB, PositionChoices.LCB, PositionChoices.RCB
        ):
            awareness_modifier += 0.08
        elif build_up == "long_kick" and getattr(player_a, "match_position", None) in (
            PositionChoices.GK, PositionChoices.CB, PositionChoices.LCB, PositionChoices.RCB
        ):
            awareness_modifier -= 0.08

    if TraitChoices.CREATIVE_MACHINE in getattr(player_a, "traits", []):
        awareness_modifier += 0.25
    pass_modifier += max(-0.4, min(0.8, awareness_modifier))
    pass_a = attribute_overall(
        effective_attribute(player_a, "passing") - 0.4 + pass_modifier,
        effective_attribute(player_a, "passing") + pass_modifier,
    )

    positioning_b = round(
        random.uniform(effective_attribute(player_b, "positioning") - 0.4, effective_attribute(player_b, "positioning")), 1
    )
    intercept_b = round(
        random.uniform(effective_attribute(player_b, "interceptions") - 0.4, effective_attribute(player_b, "interceptions")), 1
    )
    interception_bonus = spatial_interception_modifier(timeline, player_a, player_b)
    positioning_b += interception_bonus
    intercept_b += interception_bonus

    commentary = Commentary(player_a, player_b)

    if player_a.club == timeline.stats.home.name:  # passes
        passes = timeline.stats.home.passes.total + 1
        timeline.stats.home.passes.__dict__.update({"total": passes})
    else:
        passes = timeline.stats.away.passes.total + 1
        timeline.stats.away.passes.__dict__.update({"total": passes})

    match_form = MatchForm(player_a=player_a, player_b=player_b)
    player_a.__dict__.update({"passes_stat": player_a.passes_stat + 1})

    if pass_a > defensive_tactical_score(player_b, positioning_b, intercept_b):  # player_b beaten by a pass from player_a.
        match_form.passed()
        player_a.__dict__.update({"pass_completion": player_a.pass_completion + 1})
        if player_a.club == timeline.stats.home.name:  # passes completion
            pass_completion = timeline.stats.home.passes.completion + 1
            timeline.stats.home.passes.__dict__.update({"completion": pass_completion})
        else:
            pass_completion = timeline.stats.away.passes.completion + 1
            timeline.stats.away.passes.__dict__.update({"completion": pass_completion})

        timeline.__dict__["_spatial_last_action"] = {
            "type": "pass_completed",
            "player_id": str(getattr(player_a, "id", "")),
            "player_name": player_a.full_name,
            "minute": round(float(minute), 1),
        }
        timeline.timeline.append(
            Timeline(
                **{
                    "min": round(minute, 1),
                    "commentary": commentary.pass_text(),
                    "player": player_a,
                }
            )
        )
        _mark_spatial_pass_result(timeline, player_a, True)
        return True

    else:  # player_a pass intercepted by player b.
        match_form.intercepted()
        player_b.__dict__.update({"interceptions_stat": player_b.interceptions_stat + 1})
        timeline.__dict__["_spatial_last_action"] = {
            "type": "pass_intercepted",
            "player_id": str(getattr(player_a, "id", "")),
            "player_name": player_a.full_name,
            "target_player_id": str(getattr(player_b, "id", "")),
            "target_player_name": player_b.full_name,
            "minute": round(float(minute), 1),
        }
        timeline.timeline.append(
            Timeline(
                **{
                    "min": round(minute, 1),
                    "commentary": commentary.intercept_text(),
                    "player": player_b,
                }
            )
        )
        _mark_spatial_pass_result(timeline, player_a, False)
        return False


def crossing_decision(
    player_a: PlayerMatchStats,
    player_b: PlayerMatchStats,
    timeline: Match,
    minute: float,
):
    cross_modifier = spatial_action_modifier(timeline, player_a, player_b, "cross")
    crossing_a = attribute_overall(effective_attribute(player_a, "crossing") - 0.4 + cross_modifier, effective_attribute(player_a, "crossing") + cross_modifier)

    positioning_b = round(
        random.uniform(effective_attribute(player_b, "positioning") - 0.4, effective_attribute(player_b, "positioning")), 1
    )
    intercept_b = round(
        random.uniform(effective_attribute(player_b, "interceptions") - 0.4, effective_attribute(player_b, "interceptions")), 1
    )
    interception_bonus = spatial_interception_modifier(timeline, player_a, player_b)
    positioning_b += interception_bonus
    intercept_b += interception_bonus

    commentary = Commentary(player_a, player_b)

    match_form = MatchForm(player_a, player_b)  # initialize match form

    if player_a.club == timeline.stats.home.name:  # crosses
        crosses = timeline.stats.home.crosses.total + 1
        timeline.stats.home.crosses.__dict__.update({"total": crosses})
    else:
        crosses = timeline.stats.away.crosses.total + 1
        timeline.stats.away.crosses.__dict__.update({"total": crosses})

    if crossing_a > defensive_tactical_score(player_b, positioning_b, intercept_b):  # player_b beaten by cross from player_a
        match_form.key_pass()  # successfully key pass, increase form (player a)
        player_a.__dict__.update({
            "chance_creation": player_a.chance_creation + 1,
            "chance_creation_completion": player_a.chance_creation_completion + 1,
        })
        if player_a.club == timeline.stats.home.name:
            timeline.stats.home.chance_creation.__dict__.update({
                "total": timeline.stats.home.chance_creation.total + 1,
                "completion": timeline.stats.home.chance_creation.completion + 1,
            })
        else:
            timeline.stats.away.chance_creation.__dict__.update({
                "total": timeline.stats.away.chance_creation.total + 1,
                "completion": timeline.stats.away.chance_creation.completion + 1,
            })

        if player_a.club == timeline.stats.home.name:  # crosses completion
            cross_completion = timeline.stats.home.crosses.completion + 1
            timeline.stats.home.crosses.__dict__.update(
                {"completion": cross_completion}
            )
        else:
            cross_completion = timeline.stats.away.crosses.completion + 1
            timeline.stats.away.crosses.__dict__.update(
                {"completion": cross_completion}
            )

        timeline.timeline.append(
            Timeline(
                **{
                    "min": round(minute, 1),
                    "commentary": commentary.cross_text(),
                    "player": player_a,
                }
            )
        )
        _mark_spatial_pass_result(timeline, player_a, True)
        return True

    else:  # player_a cross intercepted by player b.
        match_form.intercepted()  # successfully interception of key pass, increase form (player b)
        player_b.__dict__.update({"interceptions_stat": player_b.interceptions_stat + 1})

        timeline.timeline.append(
            Timeline(
                **{
                    "min": round(minute, 1),
                    "commentary": f"Cross blocked by {player_b.full_name}!",
                    "player": player_b,
                }
            )
        )
        _mark_spatial_pass_result(timeline, player_a, False)
        return False


def through_decision(
    player_a: PlayerMatchStats, player_b: Player, timeline: Match, minute: float
):
    creative_machine = TraitChoices.CREATIVE_MACHINE in getattr(player_a, "traits", [])
    creative_passing_bonus = 0.25 if creative_machine else 0.0
    creative_vision_bonus = 0.45 if creative_machine else 0.0
    pass_a = round(random.uniform(
        effective_attribute(player_a, "passing") - 0.4 + creative_passing_bonus,
        effective_attribute(player_a, "passing") + creative_passing_bonus,
    ), 1)
    vision_a = round(random.uniform(
        effective_attribute(player_a, "vision") - 0.4 + creative_vision_bonus,
        effective_attribute(player_a, "vision") + creative_vision_bonus,
    ), 1)

    positioning_b = round(
        random.uniform(effective_attribute(player_b, "positioning") - 0.4, effective_attribute(player_b, "positioning")), 1
    )
    intercept_b = round(
        random.uniform(effective_attribute(player_b, "interceptions") - 0.4, effective_attribute(player_b, "interceptions")), 1
    )
    interception_bonus = spatial_interception_modifier(timeline, player_a, player_b)
    positioning_b += interception_bonus
    intercept_b += interception_bonus

    commentary = Commentary(player_a, player_b)

    match_form = MatchForm(player_a, player_b)  # initialize match form
    player_a.__dict__.update({"passes_stat": player_a.passes_stat + 1})
    player_a.__dict__.update({
        "progressive_pass_attempts_stat": int(getattr(player_a, "progressive_pass_attempts_stat", 0) or 0) + 1
    })

    if player_a.club == timeline.stats.home.name:  # passes
        chances_created = timeline.stats.home.chance_creation.total + 1
        timeline.stats.home.chance_creation.__dict__.update({"total": chances_created})

        passes = timeline.stats.home.passes.total + 1
        timeline.stats.home.passes.__dict__.update({"total": passes})

    else:
        chances_created = timeline.stats.away.chance_creation.total + 1
        timeline.stats.away.chance_creation.__dict__.update({"total": chances_created})

        passes = timeline.stats.away.passes.total + 1
        timeline.stats.away.passes.__dict__.update({"total": passes})

    through_modifier = spatial_action_modifier(timeline, player_a, player_b, "through")
    if attribute_overall(pass_a + through_modifier, vision_a + through_modifier) > defensive_tactical_score(player_b, positioning_b, intercept_b):  # player_b beaten by through ball
        match_form.key_pass()  # successfully key pass, increase form (player a)
        player_a.__dict__.update({"pass_completion": player_a.pass_completion + 1})
        player_a.__dict__.update({
            "progressive_passes_stat": player_a.progressive_passes_stat + 1,
            "chance_creation": player_a.chance_creation + 1,
            "chance_creation_completion": player_a.chance_creation_completion + 1,
        })

        if player_a.club == timeline.stats.home.name:  # passes
            chances_created_completion = (
                timeline.stats.home.chance_creation.completion + 1
            )
            timeline.stats.home.chance_creation.__dict__.update(
                {"completion": chances_created_completion}
            )

            pass_completion = timeline.stats.home.passes.completion + 1
            timeline.stats.home.passes.__dict__.update({"completion": pass_completion})

        else:
            chances_created_completion = (
                timeline.stats.away.chance_creation.completion + 1
            )
            timeline.stats.away.chance_creation.__dict__.update(
                {"completion": chances_created_completion}
            )

            pass_completion = timeline.stats.away.passes.completion + 1
            timeline.stats.away.passes.__dict__.update({"completion": pass_completion})

        timeline.timeline.append(
            Timeline(
                **{
                    "min": round(minute, 1),
                    "commentary": commentary.through_text(),
                    "player": player_a,
                }
            )
        )
        _mark_spatial_pass_result(timeline, player_a, True)
        return True

    else:
        match_form.intercepted()  # successfully interception of key pass, increase form (player b)
        player_b.__dict__.update({"interceptions_stat": player_b.interceptions_stat + 1})

        timeline.timeline.append(
            Timeline(
                **{
                    "min": round(minute, 1),
                    "commentary": commentary.intercept_text(),
                    "player": player_b,
                }
            )
        )
        _mark_spatial_pass_result(timeline, player_a, False)
        return False


def dribble_decision(
    player_a: PlayerMatchStats, player_b: Player, timeline: Match, minute: float
):
    player_a.__dict__.update(
        {"dribbles_stat": player_a.dribbles_stat+1}
    ) # update dribble stat
    player_a.__dict__.update({
        "progressive_carry_attempts_stat": int(getattr(player_a, "progressive_carry_attempts_stat", 0) or 0) + 1
    })
    dribbling_a = round(random.uniform(effective_attribute(player_a, "dribbling") - 0.4, effective_attribute(player_a, "dribbling")), 1)
    speed_a = round(random.uniform(effective_attribute(player_a, "speed") - 0.4, effective_attribute(player_a, "speed")), 1)

    pressing_bonus = float(getattr(player_b, "manager_pressing_bonus", 0.0))
    tackling_b = attribute_overall(
        max(0.0, effective_attribute(player_b, "tackling") - 0.4 + pressing_bonus),
        max(0.0, effective_attribute(player_b, "tackling") + pressing_bonus),
    )

    commentary = Commentary(player_a, player_b)

    match_form = MatchForm(player_a=player_a, player_b=player_b)
    dribble_modifier = spatial_action_modifier(timeline, player_a, player_b, "dribble")
    if attribute_overall(dribbling_a + dribble_modifier, speed_a + dribble_modifier) > tackling_b:
        player_a.__dict__.update({
            "dribble_completion": player_a.dribble_completion + 1,
            "progressive_carries_stat": player_a.progressive_carries_stat + 1,
        })
        match_form.dribbling()
        timeline.timeline.append(
            Timeline(
                **{
                    "min": round(minute, 1),
                    "commentary": commentary.dribble_text(),
                    "player": player_a,
                }
            )
        )

        # fouled = foul_tackle()
        # if fouled != None:
        #     timeline.timeline.append({
        #         "min": round(minute, 1),
        #         "commentary": f"Foul committed on {player_a.full_name} ({fouled} {'CARD ' if fouled != 'WARNING' else ''}for {player_b.full_name})."
        #     })
        return True

    else:
        player_b.__dict__.update({"tackles_stat": player_b.tackles_stat + 1})
        match_form.tackling()
        timeline.timeline.append(
            Timeline(
                **{
                    "min": round(minute, 1),
                    "commentary": commentary.tackle_text(),
                    "player": player_b,
                }
            )
        )
        return False
