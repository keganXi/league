import random
from typing import List

# models
from players.models import PositionChoices

from game.match_engine.core_utils import (
    crossing_decision,
    dribble_decision,
    pass_decision,
    pass_to,
    player_decision,
    search_by_position,
    shoot,
    _shot_opportunity_score, _record_shot_xg, _pending_goal_assist, _build_goal_highlight,
    through_ball_outcome,
    through_decision,
    through_to,
)
from game.match_engine.player_utils import PlayerAttributes, action_intensity, effective_attribute
from game.match_engine.manager_decisions import ManagerDecisionEngine
from game.match_engine.simulation import _EngineTransition, _run_engine_steps
from game.match_engine.match_form import MatchForm
from game.match_engine.spatial import (
    build_spatial_snapshot, spatial_receiver_role, consume_spatial_receiver_id,
    spatial_carry_opportunity,
    select_spatial_defender,
)
from game.match_engine.spatial_loop import SpatialMatchLoop


_SPATIAL_MATCH_LOOP = SpatialMatchLoop(tick_seconds=0.1)

# schema
from game.schema.match_schema import Match, PlayerMatchStats, Squad, Timeline
from game.squad.sub import Sub


def _spatial_opponent(squad, fallback_options, attacker, timeline,
                      preferred_position=None, include_goalkeeper=False):
    """Prefer the defender actually closest and best placed on the pitch."""
    selected = select_spatial_defender(
        squad, attacker, timeline, fallback_options=fallback_options,
        preferred_position=preferred_position,
        include_goalkeeper=include_goalkeeper,
    )
    return selected or search_by_position(fallback_options, preferred_position)



def _player_tactical_role(squad, player):
    """Resolve a player's configured specialist role without requiring it on the player model."""
    instructions = getattr(getattr(squad, "tactics", None), "player_instructions", {}) or {}
    individual = instructions.get(str(getattr(player, "id", "")), {})
    if isinstance(individual, dict):
        return individual.get("role", "none")
    return getattr(individual, "role", "none")


class MatchEngine:
    home_or_away: bool = True # True indicates that the home team has the ball
    team_a: Squad
    team_b: Squad
    ball_to: PositionChoices
    minute: float = round(0.0, 1)
    fulltime: int = 92
    timeline: Match
    through_ball: bool = False
    through_ball_by: PlayerMatchStats
    positions: list
    position_weights: list  # 10 weights (=100).
    decision: str
    # TEAM A
    att_a: list[PlayerMatchStats]
    mid_a: list[PlayerMatchStats]
    def_a: list[PlayerMatchStats]
    gk_a: PlayerMatchStats
    player_a: PlayerMatchStats
    # TEAM B
    att_b: list[PlayerMatchStats]
    mid_b: list[PlayerMatchStats]
    def_b: list[PlayerMatchStats]
    gk_b: PlayerMatchStats
    player_b: PlayerMatchStats

    def __init__(self, team_a: Squad, team_b: Squad, timeline: Match = {}):
        self.team_a = team_a
        self.team_b = team_b
        self.timeline = timeline
        self.positions = [
            PositionChoices.ST, PositionChoices.LW, PositionChoices.RW,
            PositionChoices.CM, PositionChoices.CAM, PositionChoices.CDM,
            PositionChoices.RB, PositionChoices.LB, PositionChoices.CB, PositionChoices.GK]
        self.position_weights = [2, 5, 5, 11, 10, 12, 15, 15, 16, 9]  # 10 weights (=100).

    def _resolve_shot(self):
        # Shot resolution owns the outcome; do not discard half of attempts here.
        shoot(self.player_a, self.gk_b, self.timeline, self.minute, blocker=self.player_b)
        self._change_possession()


    def _action(self, ball_to_a: list[PositionChoices], ball_to_b: list[PositionChoices]):
        if self.decision == "SHOOT":
            if self.ball_to == PositionChoices.ST:
                shoot(self.player_a, self.gk_b, self.timeline, self.minute, blocker=self.player_b)
                self._change_possession()
                return

            self._resolve_shot()

        elif self.decision == "PASS":
            outcome = pass_decision(self.player_a, self.player_b, self.timeline, self.minute)
            if outcome:
                self.ball_to = pass_to(
                    random.choice(ball_to_a)
                )
            self.ball_to = random.choice(ball_to_b)
            self._change_possession()

        elif self.decision == "THROUGH":
            self.player_b = _spatial_opponent(self.team_b, self.def_b, self.player_a, self.timeline, PositionChoices.CB)
            outcome = through_decision(self.player_a, self.player_b, self.timeline, self.minute)
            if outcome:
                self.ball_to = through_to()
                self.through_ball = True
                self.through_ball_by = self.player_a
                return
            self.ball_to = random.choice(ball_to_b)
            self._change_possession()

        elif self.decision == "DRIBBLE":
            outcome = dribble_decision(self.player_a, self.player_b, self.timeline, self.minute)
            if  outcome:
                self.ball_to = random.choice(ball_to_a)
                return
            self.ball_to = random.choice(ball_to_b)
            self._change_possession()

        elif self.decision == "CROSSING":
            outcome = crossing_decision(self.player_a, self.player_b, self.timeline, self.minute)
            if outcome:
                self.ball_to = through_to()
                self.through_ball = True
                self.through_ball_by = self.player_a
                return
            self.ball_to = random.choice(ball_to_b)
            self._change_possession()

    def _change_possession(self):
        self.team_b, self.team_a = self.team_a, self.team_b
        self.att_a = self.team_a.attack
        self.mid_a = self.team_a.midfield
        self.def_a = self.team_a.defence
        self.gk_a = self.team_a.goalkeeper[0]
        # TEAM B
        self.att_b = self.team_b.attack
        self.mid_b = self.team_b.midfield
        self.def_b = self.team_b.defence
        self.gk_b = self.team_b.goalkeeper[0]

    def _through_ball_check(self, players_a):
        if self.through_ball:  # if through true check positioning.
            outcome = through_ball_outcome(
                players_a, self.def_b, self.gk_b, self.timeline, self.ball_to, self.minute, self.through_ball_by
            )
            if not outcome: # ball was intercepted
                # team swap
                self._change_possession()

    def _player_action(self, options_a, options_b, position_b):
        self.player_a = search_by_position(options_a, self.ball_to)  # get player_a by position.
        self.player_b = _spatial_opponent(self.team_b, options_b, self.player_a, self.timeline, position_b)
        self.decision = player_decision(player_a.match_position, player_a.traits, dribbling_attribute=effective_attribute(player_a, "dribbling"), passing_attribute=effective_attribute(player_a, "passing"), speed_attribute=effective_attribute(player_a, "speed"), vision_attribute=effective_attribute(player_a, "vision"))
        # reduce stamina
        PlayerAttributes(self.player_a).match_stamina(minute=self.minute, activity=action_intensity(self.decision))

    def _in_possession(self):
        if self.ball_to == PositionChoices.ST:
            self._through_ball_check(self.att_a)
            if self.through_ball: # if True then ignore below.
                return

            self._player_action(self.att_a, self.def_b, PositionChoices.CB)
            self._action(
                [PositionChoices.LW, PositionChoices.RW],
                [PositionChoices.CB, PositionChoices.LB, PositionChoices.RB]
            )

        elif self.ball_to in [PositionChoices.LW, PositionChoices.RW]:
            self._through_ball_check(self.att_a)
            if not self.through_ball:
                return
            player_b_position = (
                PositionChoices.RB
                if self.ball_to == PositionChoices.LW
                else PositionChoices.LB
            )
            self._player_action(self.att_a, self.def_b, player_b_position)
            self._action(
                [PositionChoices.LW, PositionChoices.RW, PositionChoices.ST, PositionChoices.CAM],
                [player_b_position]
            )

        elif self.ball_to in [PositionChoices.CAM, PositionChoices.CM, PositionChoices.LCM, PositionChoices.RCM]:
            self._through_ball_check(self.mid_a)
            if not self.through_ball:
                return
            player_b_position = search_by_position(
                self.mid_b, PositionChoices.CDM
            )  # get player_b by position.
            self._player_action(self.mid_a, self.def_b, player_b_position)
            self._action(
                [PositionChoices.ST, self.ball_to, PositionChoices.LW, PositionChoices.RW],
                [PositionChoices.CDM, PositionChoices.CB, PositionChoices.LCM,  PositionChoices.RCM, PositionChoices.CM]
            )

        elif self.ball_to == PositionChoices.CDM:
            self._through_ball_check(self.mid_a)
            if not self.through_ball:
                return
            self._player_action(self.mid_a, self.mid_b, self.ball_to)
            self._action(
                [PositionChoices.ST, PositionChoices.CAM, PositionChoices.LW, PositionChoices.RW],
                [self.ball_to, PositionChoices.CB]
            )

        elif self.ball_to == PositionChoices.CB:
            self._player_action(self.def_a, self.att_b, PositionChoices.ST)
            self._action(
                [PositionChoices.CDM, self.ball_to],
                [PositionChoices.CDM]
            )

        elif self.ball_to in [PositionChoices.RB, PositionChoices.LB]:
            player_b_position = (
                PositionChoices.RW
                if self.ball_to == PositionChoices.LB
                else PositionChoices.LW
            )
            self._player_action(self.def_a, self.att_b, player_b_position)

            player_a = search_by_position(self.def_a, self.ball_to)

            if self.through_ball and player_a.match_position in [
                PositionChoices.LWB,
                PositionChoices.RWB,
            ]:  # if through true check if LWB/RWB positioning.:  # if through true check positioning.
                outcome = through_ball_outcome(
                    self.def_a, self.def_b, self.gk_b, self.timeline, self.ball_to, self.minute, self.through_ball_by
                )
                if not outcome: # ball was intercepted
                    # team swap
                    self.team_b, self.team_a = self.team_a, self.team_b
                    self._change_possession()


            self._action(
                [PositionChoices.CDM, self.ball_to],
                [PositionChoices.CDM]
            )

        elif self.ball_to == PositionChoices.GK:
            self._player_action(self.gk_a, self.att_b, PositionChoices.ST)

        else:  # self.ball_to is empty.
            self.ball_to = random.choices(self.positions, weights=self.position_weights)[0]
            self._in_possession()

    def play(self):
        while self.minute <= self.fulltime:
            # IN-GAME STATE
            self.minute += 0.1

            if self.minute == 45: # HALFTIME
                self._change_possession()

            if self.minute > 45: # SUBS
                Sub(self.team_a, self.timeline, self.minute).rest()
                Sub(self.team_b, self.timeline, self.minute).rest()

            self._in_possession()
            self.minute += 0.1








def _passing_scan_delay(squad, player):
    """Simulated time spent scanning options before releasing a pass."""
    vision = max(0.0, min(10.0, float(getattr(player, "vision", 5.0) or 0.0)))
    manager = getattr(squad, "manager", {}) or {}
    awareness = manager.get("tactical_awareness", 5.0) if isinstance(manager, dict) else getattr(manager, "tactical_awareness", 5.0)
    awareness = max(0.0, min(10.0, float(awareness or 0.0)))
    tactics = getattr(squad, "tactics", None)
    tempo = getattr(getattr(tactics, "in_possession", None), "tempo", "standard")
    delay = 0.075 + ((5.0 - vision) * 0.009) - (awareness * 0.0025)
    if tempo == "slow": delay += 0.025
    elif tempo == "fast": delay -= 0.025
    return round(max(0.025, min(0.13, delay)), 2)

def _match_engine_step(
    team_a: Squad,
    team_b: Squad,
    ball_to: PositionChoices = {},
    minute: float = 0.0,
    timeline: Match = {},
    through_ball: bool = False,
    through_ball_by: PlayerMatchStats = {},
    target_player_id: str = None,
    pass_from_player_id: str = None,
    pass_type: str = None,
):

    ############################ TEAM LINEUP ###########################

    # TEAM A
    att_a = team_a.attack
    mid_a = team_a.midfield
    def_a = team_a.defence
    gk_a = team_a.goalkeeper[0]

    # TEAM B
    att_b = team_b.attack
    mid_b = team_b.midfield
    def_b = team_b.defence
    gk_b = team_b.goalkeeper[0]

    ####################################################################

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
    ]  # 10 positions.

    POSITION_WEIGHTS = [2, 5, 5, 11, 10, 12, 15, 15, 16, 9]  # 10 weights (=100).

    THROUGH_BALL = through_ball

    FULL_TIME = 92
    MINUTE = round(minute, 1)
    BALL_TO = ball_to
    TIMELINE = timeline
    TARGET_PLAYER_ID = target_player_id
    PASS_FROM_PLAYER_ID = pass_from_player_id
    PASS_PATH_FROM_PLAYER_ID = pass_from_player_id
    PASS_TYPE = pass_type
    PASS_INTERCEPTION = None

    # Stop only at the beginning of a new engine action. An in-flight action
    # (pass, shot, tackle, etc.) is always resolved before pausing.
    simulation_limit = getattr(TIMELINE, "simulation_limit", None)
    if (
        simulation_limit is not None
        and MINUTE > float(simulation_limit)
        and MINUTE < FULL_TIME
    ):
        TIMELINE.engine_state = {
            "minute": MINUTE,
            "team_a_is_home": team_a is TIMELINE.stats.home.squad,
            "ball_to": getattr(BALL_TO, "value", BALL_TO),
            "through_ball": bool(THROUGH_BALL),
            "through_ball_by_id": str(getattr(through_ball_by, "id", "")) or None,
            "target_player_id": str(TARGET_PLAYER_ID) if TARGET_PLAYER_ID else None,
            "pass_from_player_id": str(PASS_FROM_PLAYER_ID) if PASS_FROM_PLAYER_ID else None,
            "pass_type": PASS_TYPE,
        }
        # Pydantic serializes declared fields, not the engine's private
        # per-team/per-match working context. Preserve that context explicitly
        # so manager review cadence, assist attribution and ball-carrier state
        # survive the JSON round trip between chunks.
        for current_squad in (TIMELINE.stats.home.squad, TIMELINE.stats.away.squad):
            current_squad.runtime_context = {
                key: value
                for key, value in current_squad.__dict__.items()
                if key.startswith("_manager_")
                or key in ("tactical_instruction", "tactical_strength", "human_manager_controlled")
            }
        TIMELINE.engine_context = {
            key: value
            for key, value in TIMELINE.__dict__.items()
            if key.startswith("_spatial_") or key in ("_pending_assist_player_id", "_pass_history")
        }
        TIMELINE.simulation_minute = MINUTE
        return TIMELINE

    spatial_pass_was_resolved = bool(PASS_FROM_PLAYER_ID and TARGET_PLAYER_ID)
    if spatial_pass_was_resolved:
        intercepted_pass_from_id = PASS_FROM_PLAYER_ID
        intercepted_pass_type = PASS_TYPE
        from game.match_engine.spatial_ball import resolve_spatial_pass_flight
        PASS_INTERCEPTION = resolve_spatial_pass_flight(
            TIMELINE, PASS_FROM_PLAYER_ID, TARGET_PLAYER_ID,
            pass_type=PASS_TYPE or "pass",
        )
        if PASS_INTERCEPTION:
            team_a, team_b = team_b, team_a
            att_a, att_b = team_a.attack, team_b.attack
            mid_a, mid_b = team_a.midfield, team_b.midfield
            def_a, def_b = team_a.defence, team_b.defence
            gk_a, gk_b = team_a.goalkeeper[0], team_b.goalkeeper[0]
            BALL_TO = getattr(
                PositionChoices, PASS_INTERCEPTION["position"], PositionChoices.CB
            )
            TARGET_PLAYER_ID = PASS_INTERCEPTION["id"]
            PASS_FROM_PLAYER_ID = None
            PASS_TYPE = None
            THROUGH_BALL = False
            interceptor = next(
                (
                    player
                    for group in ("goalkeeper", "defence", "midfield", "attack")
                    for player in getattr(team_a, group, [])
                    if str(getattr(player, "id", "")) == str(PASS_INTERCEPTION["id"])
                ),
                None,
            )
            if interceptor:
                interceptor.__dict__["interceptions_stat"] = (
                    int(getattr(interceptor, "interceptions_stat", 0) or 0) + 1
                )
                passer = _find_match_player(TIMELINE, intercepted_pass_from_id)
                if passer is not None:
                    MatchForm(player_a=passer, player_b=interceptor).intercepted()
                    if intercepted_pass_type == "cross":
                        passer.__dict__["cross_completion"] = max(
                            0, int(getattr(passer, "cross_completion", 0) or 0) - 1
                        )
                        passer.__dict__["chance_creation_completion"] = max(
                            0, int(getattr(passer, "chance_creation_completion", 0) or 0) - 1
                        )
                        passing_stats = (
                            TIMELINE.stats.home
                            if passer.club == TIMELINE.stats.home.name
                            else TIMELINE.stats.away
                        )
                        passing_stats.crosses.__dict__["completion"] = max(
                            0, int(passing_stats.crosses.completion or 0) - 1
                        )
                        passing_stats.chance_creation.__dict__["completion"] = max(
                            0, int(passing_stats.chance_creation.completion or 0) - 1
                        )
                    else:
                        passer.__dict__["pass_completion"] = max(
                            0, int(getattr(passer, "pass_completion", 0) or 0) - 1
                        )
                        passing_stats = (
                            TIMELINE.stats.home
                            if passer.club == TIMELINE.stats.home.name
                            else TIMELINE.stats.away
                        )
                        passing_stats.passes.__dict__["completion"] = max(
                            0, int(passing_stats.passes.completion or 0) - 1
                        )
                        if intercepted_pass_type == "through":
                            passer.__dict__["chance_creation_completion"] = max(
                                0, int(getattr(passer, "chance_creation_completion", 0) or 0) - 1
                            )
                            passing_stats.chance_creation.__dict__["completion"] = max(
                                0, int(passing_stats.chance_creation.completion or 0) - 1
                            )
                TIMELINE.__dict__["_spatial_last_action"] = {
                    "type": "pass_intercepted",
                    "player_id": str(interceptor.id),
                    "player_name": interceptor.full_name,
                    "target_player_id": str(interceptor.id),
                    "target_player_name": interceptor.full_name,
                    "minute": round(float(MINUTE), 1),
                }
                TIMELINE.timeline.append(
                    Timeline(
                        min=MINUTE,
                        commentary=(
                            f"{interceptor.full_name} reads the pass and intercepts it."
                        ),
                        player=interceptor,
                    )
                )

    # Resolve one live carrier duel between compatibility-engine actions.
    # Pass flights already run their own interception/reception phase.
    if not spatial_pass_was_resolved:
        from game.match_engine.spatial_simulation import resolve_spatial_carrier_duel
        duel_events = resolve_spatial_carrier_duel(TIMELINE)
        tackle_event = next(
            (event for event in duel_events if event.get("type") == "tackle_won"),
            None,
        )
        if tackle_event:
            tackler = _find_match_player(TIMELINE, tackle_event.get("player_id"))
            if tackler is not None:
                team_a_player_ids = {
                    str(getattr(player, "id", ""))
                    for group in ("goalkeeper", "defence", "midfield", "attack")
                    for player in getattr(team_a, group, [])
                }
                if str(tackler.id) not in team_a_player_ids:
                    team_a, team_b = team_b, team_a
                    att_a, att_b = team_a.attack, team_b.attack
                    mid_a, mid_b = team_a.midfield, team_b.midfield
                    def_a, def_b = team_a.defence, team_b.defence
                    gk_a, gk_b = team_a.goalkeeper[0], team_b.goalkeeper[0]
                tackler_role = getattr(tackler, "match_position", "CB")
                tackler_role = str(getattr(tackler_role, "value", tackler_role))
                BALL_TO = getattr(
                    PositionChoices, tackler_role, PositionChoices.CB
                )
                TARGET_PLAYER_ID = str(tackler.id)
                PASS_FROM_PLAYER_ID = None
                PASS_TYPE = None
                THROUGH_BALL = False
                TIMELINE.__dict__["_spatial_ball_carrier_id"] = str(tackler.id)
                TIMELINE.__dict__.pop("_pending_assist_player_id", None)
                TIMELINE.__dict__.pop("_pass_history", None)
                tackler.__dict__["tackles_stat"] = (
                    int(getattr(tackler, "tackles_stat", 0) or 0) + 1
                )
                MatchForm.reward_tackle(tackler)
                dispossessed = _find_match_player(
                    TIMELINE, tackle_event.get("dispossessed_player_id")
                )
                dispossessed_name = (
                    dispossessed.full_name if dispossessed is not None
                    else "the opponent"
                )
                TIMELINE.timeline.append(
                    Timeline(
                        min=MINUTE,
                        commentary=(
                            f"{tackler.full_name} wins the tackle against "
                            f"{dispossessed_name}."
                        ),
                        player=tackler,
                    )
                )

    # Capture both starting XIs before the first simulated action. Match stats
    # contain the final post-substitution squad, so the tactical board must
    # have a true kickoff snapshot to rewind to.
    for squad in (team_a, team_b):
        ManagerDecisionEngine.prepare(squad)
        if not squad.__dict__.get("_manager_kickoff_snapshot_recorded"):
            manager = getattr(squad, "manager", {}) or {}
            ManagerDecisionEngine._record_tactical_snapshot(
                TIMELINE, squad, manager, 0.0
            )
            squad.__dict__["_manager_kickoff_snapshot_recorded"] = True

    # Capture the current pitch state before resolving this action. Receiver
    # identity and the recorded spatial path now feed pass resolution.
    previous_spatial_snapshot = (
        getattr(TIMELINE, "spatial_state", None)
        or (TIMELINE.spatial_snapshots[-1] if TIMELINE.spatial_snapshots else None)
    )
    current_possession_club = None
    manager = getattr(team_a, "manager", {}) or {}
    current_possession_club = (
        manager.get("club") if isinstance(manager, dict)
        else getattr(manager, "club", None)
    )
    if not current_possession_club:
        for group in ("goalkeeper", "defence", "midfield", "attack"):
            players = getattr(team_a, group, [])
            if players:
                current_possession_club = getattr(players[0], "club", None)
                if current_possession_club:
                    break
    POSSESSION_JUST_WON = bool(
        previous_spatial_snapshot
        and previous_spatial_snapshot.get("possession_club")
        and previous_spatial_snapshot.get("possession_club") != str(current_possession_club or "")
    )
    # Keep the most recent completed pass available for a possible assist.
    # A change of possession invalidates it; a successful pass refreshes it.
    if POSSESSION_JUST_WON:
        TIMELINE.__dict__.pop("_pending_assist_player_id", None)
        TIMELINE.__dict__.pop("_pass_history", None)
        TIMELINE.__dict__.pop("_pending_corner_assist_player_id", None)
        TIMELINE.__dict__.pop("_pending_corner_assist_club", None)
        TIMELINE.__dict__.pop("_spatial_ball_carrier_id", None)
    elif PASS_FROM_PLAYER_ID and TARGET_PLAYER_ID and not PASS_INTERCEPTION:
        passer = _find_match_player(TIMELINE, PASS_FROM_PLAYER_ID)
        receiver = _find_match_player(TIMELINE, TARGET_PLAYER_ID)
        if passer is not None and receiver is not None and passer.club == receiver.club:
            history = list(TIMELINE.__dict__.get("_pass_history", []))
            history.append({
                "passer_id": str(passer.id),
                "receiver_id": str(receiver.id),
                "club": str(passer.club),
                "minute": round(MINUTE, 1),
                "pass_type": str(PASS_TYPE or "pass"),
            })
            TIMELINE.__dict__["_pass_history"] = history[-8:]
            TIMELINE.__dict__["_pending_assist_player_id"] = str(passer.id)

    # The receiver becomes the carrier after a completed pass. On an
    # interception, possession and the carrier transfer to the interceptor.
    if PASS_INTERCEPTION:
        TIMELINE.__dict__["_spatial_ball_carrier_id"] = str(TARGET_PLAYER_ID)
    elif TARGET_PLAYER_ID:
        TIMELINE.__dict__["_spatial_ball_carrier_id"] = str(TARGET_PLAYER_ID)

    TIMELINE.spatial_snapshots.append(
        build_spatial_snapshot(
            TIMELINE, team_a, team_b, BALL_TO, MINUTE, THROUGH_BALL,
            previous_snapshot=previous_spatial_snapshot,
            pass_from_player_id=PASS_PATH_FROM_PLAYER_ID,
            target_player_id=TARGET_PLAYER_ID,
            ball_carrier_id=TIMELINE.__dict__.get("_spatial_ball_carrier_id"),
            pass_type=pass_type,
            interception=PASS_INTERCEPTION,
        )
    )

    # Bridge the action engine into the shared fixed-tick movement phase.
    # All 22 players now move from one common pre-tick snapshot before the
    # next legacy action is selected. Action selection is migrated separately.
    spatial_tick, spatial_events = _SPATIAL_MATCH_LOOP.tick_match(
        TIMELINE,
        team_a,
        team_b,
        BALL_TO,
        MINUTE,
        through_ball=THROUGH_BALL,
        ball_carrier_id=TIMELINE.__dict__.get("_spatial_ball_carrier_id"),
        pass_from_player_id=PASS_PATH_FROM_PLAYER_ID,
        target_player_id=TARGET_PLAYER_ID,
        pass_type=PASS_TYPE,
        interception=PASS_INTERCEPTION,
        # After kickoff, the snapshot just recorded above was built from the
        # same previous spatial state that tick_match will read. Reuse it.
        proposed_snapshot=(
            TIMELINE.spatial_snapshots[-1]
            if previous_spatial_snapshot is not None and pass_type == PASS_TYPE
            else None
        ),
    )
    if spatial_tick:
        TIMELINE.spatial_snapshots.append(spatial_tick)
        TIMELINE.__dict__["_spatial_last_tick_events"] = spatial_events

        # A tick can change possession before the next action decision. Keep
        # the compatibility adapter's team orientation and carrier in sync.
        for event in spatial_events:
            if event.get("type") == "ball_recovery" and event.get("action") == "pass":
                passer = _find_match_player(TIMELINE, event.get("passer_id"))
                receiver = _find_match_player(TIMELINE, event.get("intended_receiver_id"))
                if (
                    passer is not None and receiver is not None
                    and str(receiver.id) == str(event.get("player_id"))
                    and passer.club == receiver.club
                ):
                    passing_stats = (
                        TIMELINE.stats.home
                        if passer.club == TIMELINE.stats.home.name
                        else TIMELINE.stats.away
                    )
                    passing_stats.passes.__dict__["total"] = int(
                        passing_stats.passes.total or 0
                    ) + 1
                    passing_stats.passes.__dict__["completion"] = int(
                        passing_stats.passes.completion or 0
                    ) + 1
                    passer.__dict__["passes_stat"] = int(
                        getattr(passer, "passes_stat", 0) or 0
                    ) + 1
                    passer.__dict__["pass_completion"] = int(
                        getattr(passer, "pass_completion", 0) or 0
                    ) + 1
                    spatial_pass_form = MatchForm(passer, receiver)
                    if event.get("pass_type") in ("through", "cross"):
                        spatial_pass_form.key_pass()
                    else:
                        spatial_pass_form.passed()
                    history = list(TIMELINE.__dict__.get("_pass_history", []))
                    history.append({
                        "passer_id": str(passer.id),
                        "receiver_id": str(receiver.id),
                        "club": str(passer.club),
                        "minute": round(MINUTE, 1),
                        "pass_type": str(event.get("pass_type") or "pass"),
                    })
                    TIMELINE.__dict__["_pass_history"] = history[-8:]
                    TIMELINE.__dict__["_pending_assist_player_id"] = str(passer.id)
            if event.get("type") not in (
                "tackle_won", "ball_recovery", "ball_interception"
            ):
                continue
            winner = _find_match_player(TIMELINE, event.get("player_id"))
            if winner is None:
                continue
            if (
                TIMELINE.__dict__.get("_pending_corner_assist_player_id")
                and str(TIMELINE.__dict__.get("_pending_corner_assist_club")) != str(winner.club)
            ):
                TIMELINE.__dict__.pop("_pending_corner_assist_player_id", None)
                TIMELINE.__dict__.pop("_pending_corner_assist_club", None)
            winning_squad = (
                TIMELINE.stats.home.squad
                if winner.club == TIMELINE.stats.home.name
                else TIMELINE.stats.away.squad
            )
            other_squad = (
                TIMELINE.stats.away.squad
                if winning_squad is TIMELINE.stats.home.squad
                else TIMELINE.stats.home.squad
            )
            team_a, team_b = winning_squad, other_squad
            att_a, att_b = team_a.attack, team_b.attack
            mid_a, mid_b = team_a.midfield, team_b.midfield
            def_a, def_b = team_a.defence, team_b.defence
            gk_a, gk_b = team_a.goalkeeper[0], team_b.goalkeeper[0]
            TIMELINE.__dict__["_spatial_ball_carrier_id"] = str(winner.id)
            TARGET_PLAYER_ID = str(winner.id)
            BALL_TO = getattr(
                PositionChoices,
                str(getattr(winner.match_position, "value", winner.match_position)),
                PositionChoices.CB,
            )
            if event["type"] == "tackle_won":
                winner.__dict__["tackles_stat"] = (
                    int(getattr(winner, "tackles_stat", 0) or 0) + 1
                )
                MatchForm.reward_tackle(winner)
            elif event["type"] == "ball_interception":
                winner.__dict__["interceptions_stat"] = (
                    int(getattr(winner, "interceptions_stat", 0) or 0) + 1
                )
                MatchForm.reward_interception(winner)
            else:
                MatchForm.reward_recovery(winner)
            TIMELINE.timeline.append(Timeline(
                min=MINUTE,
                commentary=(
                    f"{winner.full_name} wins the ball."
                    if event["type"] == "ball_recovery"
                    else f"{winner.full_name} intercepts the ball."
                    if event["type"] == "ball_interception"
                    else f"{winner.full_name} wins the tackle."
                ),
                player=winner,
            ))

    # Goal-line restarts are recorded independently from shots so a cross,
    # clearance, or goalkeeper parry can award a corner as well.
    for event in spatial_events if spatial_tick else []:
        event_type = event.get("type")
        if event_type in ("corner_delivery", "throw_in_delivery", "goal_kick_delivery"):
            taker = _find_match_player(TIMELINE, event.get("passer_id"))
            if taker is not None:
                if event_type == "corner_delivery":
                    opponent_recovered = any(
                        item.get("type") in ("tackle_won", "ball_recovery", "ball_interception")
                        and str(item.get("club")) != str(event.get("club"))
                        for item in (spatial_events if spatial_tick else [])
                    )
                    if not opponent_recovered:
                        TIMELINE.__dict__["_pending_corner_assist_player_id"] = str(taker.id)
                        TIMELINE.__dict__["_pending_corner_assist_club"] = str(taker.club)
                    commentary = f"{taker.full_name} delivers the corner."
                elif event_type == "goal_kick_delivery":
                    commentary = f"{taker.full_name} takes the goal kick."
                else:
                    commentary = f"{taker.full_name} takes the throw-in."
                TIMELINE.timeline.append(Timeline(
                    min=round(MINUTE, 1),
                    commentary=commentary,
                    player=taker,
                ))
            continue
        if event_type not in ("corner_awarded", "goal_kick_awarded", "throw_in_awarded"):
            continue
        awarded_club = event.get("club")
        awarded_side = (
            TIMELINE.stats.home
            if str(TIMELINE.stats.home.name) == str(awarded_club)
            else TIMELINE.stats.away
        )
        defending_side = (
            TIMELINE.stats.away
            if awarded_side is TIMELINE.stats.home
            else TIMELINE.stats.home
        )
        if event_type in ("corner_awarded", "goal_kick_awarded", "throw_in_awarded"):
            team_a = awarded_side.squad
            team_b = defending_side.squad
            att_a, att_b = team_a.attack, team_b.attack
            mid_a, mid_b = team_a.midfield, team_b.midfield
            def_a, def_b = team_a.defence, team_b.defence
            gk_a, gk_b = team_a.goalkeeper[0], team_b.goalkeeper[0]
            TIMELINE.__dict__.pop("_spatial_ball_carrier_id", None)
            TARGET_PLAYER_ID = None
            PASS_FROM_PLAYER_ID = None
            PASS_PATH_FROM_PLAYER_ID = None
            PASS_TYPE = None
        if event_type in ("goal_kick_awarded", "throw_in_awarded"):
            TIMELINE.__dict__.pop("_pending_corner_assist_player_id", None)
            TIMELINE.__dict__.pop("_pending_corner_assist_club", None)
        if event_type == "corner_awarded":
            TIMELINE.__dict__.pop("_pending_corner_assist_player_id", None)
            TIMELINE.__dict__.pop("_pending_corner_assist_club", None)
            awarded_side.__dict__["corners"] = int(
                getattr(awarded_side, "corners", 0) or 0
            ) + 1
            defending_side.__dict__["corners_against"] = int(
                getattr(defending_side, "corners_against", 0) or 0
            ) + 1
            TIMELINE.timeline.append(Timeline(
                min=round(MINUTE, 1),
                commentary=(
                    f"Corner to {awarded_club}, from the "
                    f"{event.get('side', 'near')} side."
                ),
            ))
        elif event_type == "goal_kick_awarded":
            TIMELINE.timeline.append(Timeline(
                min=round(MINUTE, 1),
                commentary=f"Goal kick to {awarded_club}.",
            ))
        else:
            TIMELINE.timeline.append(Timeline(
                min=round(MINUTE, 1),
                commentary=f"Throw-in to {awarded_club}.",
            ))
        TIMELINE.__dict__.pop("_pending_assist_player_id", None)
        TIMELINE.__dict__.pop("_pass_history", None)

    # Convert spatial shot events into the same scoreboard, player and
    # match-stat updates used by the compatibility shot resolver.
    for event in spatial_events if spatial_tick else []:
        event_type = event.get("type")
        if event_type not in ("goal", "shot_saved", "shot_wide"):
            continue
        shooter = _find_match_player(TIMELINE, event.get("shooter_id"))
        keeper = _find_match_player(TIMELINE, event.get("player_id"))
        if shooter is not None:
            side = (
                TIMELINE.stats.home
                if shooter.club == TIMELINE.stats.home.name
                else TIMELINE.stats.away
            )
            side.__dict__["shots"] = int(side.shots or 0) + 1
            shooter.__dict__["shots_stat"] = int(
                getattr(shooter, "shots_stat", 0) or 0
            ) + 1
            snapshots = getattr(TIMELINE, "spatial_snapshots", []) or []
            latest_ball = snapshots[-1].get("ball") if snapshots else None
            if latest_ball is not None and event.get("shot_origin"):
                previous_point = (latest_ball.get("x"), latest_ball.get("y"))
                latest_ball["x"], latest_ball["y"] = event["shot_origin"]
                _record_shot_xg(TIMELINE, shooter)
                latest_ball["x"], latest_ball["y"] = previous_point
            else:
                _record_shot_xg(TIMELINE, shooter)
        if event_type in ("goal", "shot_saved") and shooter is not None:
            shooter.__dict__["shots_on_target_stat"] = int(
                getattr(shooter, "shots_on_target_stat", 0) or 0
            ) + 1
        if event_type == "shot_saved":
            if keeper is not None:
                keeper.__dict__["saves_stat"] = int(
                    getattr(keeper, "saves_stat", 0) or 0
                ) + 1
            TIMELINE.timeline.append(Timeline(
                min=round(MINUTE, 1),
                commentary=f"SAVED! {keeper.full_name if keeper else 'The goalkeeper'} keeps out the spatial shot.",
                player=keeper or shooter,
            ))
            TIMELINE.__dict__.pop("_pending_assist_player_id", None)
            TIMELINE.__dict__.pop("_pass_history", None)
            TIMELINE.__dict__.pop("_pending_corner_assist_player_id", None)
            TIMELINE.__dict__.pop("_pending_corner_assist_club", None)
        elif event_type == "shot_wide":
            TIMELINE.timeline.append(Timeline(
                min=round(MINUTE, 1),
                commentary=f"{shooter.full_name if shooter else 'The attacker'} fires wide.",
                player=shooter,
            ))
            TIMELINE.__dict__.pop("_pending_assist_player_id", None)
            TIMELINE.__dict__.pop("_pass_history", None)
            TIMELINE.__dict__.pop("_pending_corner_assist_player_id", None)
            TIMELINE.__dict__.pop("_pending_corner_assist_club", None)
        elif event_type == "goal" and shooter is not None:
            assist_by = _pending_goal_assist(TIMELINE, shooter)
            shooter.__dict__["goals_stat"] = int(
                getattr(shooter, "goals_stat", 0) or 0
            ) + 1
            if assist_by is not None:
                assist_by.__dict__["assists_stat"] = int(
                    getattr(assist_by, "assists_stat", 0) or 0
                ) + 1
            if shooter.club == TIMELINE.stats.home.name:
                TIMELINE.scoreboard.__dict__["home_score"] = (
                    int(TIMELINE.scoreboard.home_score or 0) + 1
                )
                TIMELINE.stats.home.scorers.append(shooter.full_name)
                if assist_by is not None:
                    TIMELINE.stats.home.assists.append(assist_by.full_name)
            else:
                TIMELINE.scoreboard.__dict__["away_score"] = (
                    int(TIMELINE.scoreboard.away_score or 0) + 1
                )
                TIMELINE.stats.away.scorers.append(shooter.full_name)
                if assist_by is not None:
                    TIMELINE.stats.away.assists.append(assist_by.full_name)
            TIMELINE.timeline.append(Timeline(
                min=round(MINUTE, 1),
                commentary=(
                    f"GOAL! {shooter.full_name} scores"
                    + (f", assisted by {assist_by.full_name}." if assist_by else ".")
                ),
                player=shooter,
                home_score=TIMELINE.scoreboard.home_score,
                away_score=TIMELINE.scoreboard.away_score,
                goal_highlight=_build_goal_highlight(
                    TIMELINE, shooter, assist_by=assist_by, minute=MINUTE
                ),
            ))
            TIMELINE.__dict__.pop("_pending_assist_player_id", None)
            TIMELINE.__dict__.pop("_pass_history", None)

    MINUTE += 0.1

    if MINUTE == 45:  # half time.
        return _EngineTransition(team_b, team_a, minute=MINUTE, timeline=TIMELINE)

    ManagerDecisionEngine.review(team_a, team_b, TIMELINE, MINUTE)
    ManagerDecisionEngine.review(team_b, team_a, TIMELINE, MINUTE)

    if MINUTE > 45:
        if not getattr(team_a, "human_manager_controlled", False):
            Sub(team_a, timeline, MINUTE).rest()
        if not getattr(team_b, "human_manager_controlled", False):
            Sub(team_b, timeline, MINUTE).rest()

    if minute < FULL_TIME:
        if BALL_TO == PositionChoices.ST:
            if THROUGH_BALL:  # if through true check if striker positioning.
                outcome = through_ball_outcome(
                    att_a, def_b, gk_b, TIMELINE, BALL_TO, MINUTE, through_ball_by,
                    target_player_id=TARGET_PLAYER_ID,
                )
                if outcome:
                    return _EngineTransition(
                        team_b, team_a, minute=MINUTE, timeline=TIMELINE
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=BALL_TO,
                        timeline=TIMELINE,
                    )

            player_a = search_by_position(att_a, BALL_TO, target_player_id=TARGET_PLAYER_ID)  # get player_a by position.
            player_b = _spatial_opponent(team_b, def_b, player_a, TIMELINE, PositionChoices.CB)  # get player_b by position.
            # position = player_a.match_position if player_a.match_position else BALL_TO
            decision = player_decision(player_a.match_position, player_a.traits, getattr(team_a, "tactical_instruction", "balanced"), getattr(team_a, "tactical_strength", 1.0), getattr(getattr(team_a, "tactics", None), "in_possession", None), getattr(getattr(team_a, "tactics", None), "transitions", None), POSSESSION_JUST_WON, player_role=_player_tactical_role(team_a, player_a), shot_opportunity=_shot_opportunity_score(TIMELINE, player_a), carry_opportunity=spatial_carry_opportunity(TIMELINE, player_a), shooting_attribute=effective_attribute(player_a, "shooting"), dribbling_attribute=effective_attribute(player_a, "dribbling"), passing_attribute=effective_attribute(player_a, "passing"), speed_attribute=effective_attribute(player_a, "speed"), vision_attribute=effective_attribute(player_a, "vision"))
            TIMELINE.__dict__["_spatial_last_action"] = {
                "type": str(decision).lower(),
                "player_id": str(getattr(player_a, "id", "")),
                "player_name": player_a.full_name,
                "minute": round(float(MINUTE), 1),
            }
            MINUTE += 0.1

            # reduce stamina
            PlayerAttributes(player_a).match_stamina(minute=MINUTE, activity=action_intensity(decision))

            if decision == "SHOOT":
                shoot(player_a, gk_b, TIMELINE, MINUTE, blocker=player_b)
                return _EngineTransition(
                    team_b, team_a, minute=MINUTE, timeline=TIMELINE
                )
            elif decision == "PASS":
                MINUTE += _passing_scan_delay(team_a, player_a)
                outcome = pass_decision(player_a, player_b, TIMELINE, MINUTE, team_a)
                if outcome:
                    return _EngineTransition(
                        team_a,
                        team_b,
                        minute=MINUTE,
                        ball_to=spatial_receiver_role(team_a, player_a, pass_to(random.choice([PositionChoices.LW, PositionChoices.RW]), getattr(team_a, "tactical_instruction", "balanced"), getattr(team_a, "tactical_strength", 1.0), getattr(getattr(team_a, "tactics", None), "in_possession", None), getattr(getattr(team_a, "tactics", None), "transitions", None), player_role=_player_tactical_role(team_a, player_a)), TIMELINE),
                        target_player_id=consume_spatial_receiver_id(TIMELINE),
                        pass_from_player_id=str(player_a.id),
                        pass_type="pass",
                        timeline=TIMELINE,
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=PositionChoices.RB,
                        timeline=TIMELINE,
                    )

            elif decision == "THROUGH":
                player_b = _spatial_opponent(team_b, def_b, player_a, TIMELINE, PositionChoices.CB)
                outcome = through_decision(player_a, player_b, TIMELINE, MINUTE)
                if outcome:
                    return _EngineTransition(
                        team_a,
                        team_b,
                        minute=MINUTE,
                        ball_to=spatial_receiver_role(team_a, player_a, through_to(), TIMELINE, through_ball=True),
                        target_player_id=consume_spatial_receiver_id(TIMELINE),
                        pass_from_player_id=str(player_a.id),
                        pass_type="through",
                        timeline=TIMELINE,
                        through_ball=True,
                        through_ball_by=player_a,
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=BALL_TO,
                        timeline=TIMELINE,
                    )

            elif decision == "DRIBBLE":
                outcome = dribble_decision(player_a, player_b, TIMELINE, MINUTE)
                if outcome:
                    return _EngineTransition(
                        team_a,
                        team_b,
                        minute=MINUTE,
                        ball_to=BALL_TO,
                        timeline=TIMELINE,
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=PositionChoices.CB,
                        timeline=TIMELINE,
                    )

            elif decision == "CROSSING":
                outcome = crossing_decision(player_a, player_b, TIMELINE, MINUTE)
                if outcome:
                    return _EngineTransition(
                        team_a,
                        team_b,
                        minute=MINUTE,
                        ball_to=spatial_receiver_role(team_a, player_a, through_to(), TIMELINE, through_ball=True),
                        target_player_id=consume_spatial_receiver_id(TIMELINE),
                        pass_from_player_id=str(player_a.id),
                        pass_type="cross",
                        timeline=TIMELINE,
                        through_ball=True,
                        through_ball_by=player_a,
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=PositionChoices.CB,
                        timeline=TIMELINE,
                    )

        elif BALL_TO in [PositionChoices.LW, PositionChoices.RW]:
            if THROUGH_BALL:  # if through true check if LW/RW positioning.
                outcome = through_ball_outcome(
                    att_a, def_b, gk_b, TIMELINE, BALL_TO, MINUTE, through_ball_by,
                    target_player_id=TARGET_PLAYER_ID,
                )
                if outcome:
                    return _EngineTransition(
                        team_b, team_a, minute=MINUTE, timeline=TIMELINE
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=BALL_TO,
                        timeline=TIMELINE,
                    )

            player_b_position = (
                PositionChoices.RB
                if BALL_TO == PositionChoices.LW
                else PositionChoices.LB
            )
            player_a = search_by_position(att_a, BALL_TO, target_player_id=TARGET_PLAYER_ID)  # get player_a by position.
            player_b = _spatial_opponent(team_b, def_b, player_a, TIMELINE, player_b_position)  # get player_b by position.
            decision = player_decision(player_a.match_position, player_a.traits, getattr(team_a, "tactical_instruction", "balanced"), getattr(team_a, "tactical_strength", 1.0), getattr(getattr(team_a, "tactics", None), "in_possession", None), getattr(getattr(team_a, "tactics", None), "transitions", None), POSSESSION_JUST_WON, player_role=_player_tactical_role(team_a, player_a), shot_opportunity=_shot_opportunity_score(TIMELINE, player_a), carry_opportunity=spatial_carry_opportunity(TIMELINE, player_a), shooting_attribute=effective_attribute(player_a, "shooting"), dribbling_attribute=effective_attribute(player_a, "dribbling"), passing_attribute=effective_attribute(player_a, "passing"), speed_attribute=effective_attribute(player_a, "speed"), vision_attribute=effective_attribute(player_a, "vision"))
            TIMELINE.__dict__["_spatial_last_action"] = {
                "type": str(decision).lower(),
                "player_id": str(getattr(player_a, "id", "")),
                "player_name": player_a.full_name,
                "minute": round(float(MINUTE), 1),
            }
            MINUTE += 0.1

            # reduce stamina
            PlayerAttributes(player_a).match_stamina(minute=MINUTE, activity=action_intensity(decision))

            if decision == "SHOOT":
                shoot(player_a, gk_b, TIMELINE, MINUTE, blocker=player_b)
                return _EngineTransition(
                    team_b, team_a, minute=MINUTE, timeline=TIMELINE
                )
            elif decision == "PASS":
                MINUTE += _passing_scan_delay(team_a, player_a)
                outcome = pass_decision(player_a, player_b, TIMELINE, MINUTE, team_a)
                if outcome:
                    return _EngineTransition(
                        team_a,
                        team_b,
                        minute=MINUTE,
                        ball_to=spatial_receiver_role(team_a, player_a, pass_to(BALL_TO, getattr(team_a, "tactical_instruction", "balanced"), getattr(team_a, "tactical_strength", 1.0), getattr(getattr(team_a, "tactics", None), "in_possession", None), getattr(getattr(team_a, "tactics", None), "transitions", None), player_role=_player_tactical_role(team_a, player_a)), TIMELINE),
                        target_player_id=consume_spatial_receiver_id(TIMELINE),
                        pass_from_player_id=str(player_a.id),
                        pass_type="pass",
                        timeline=TIMELINE,
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=player_b_position,
                        timeline=TIMELINE,
                    )

            elif decision == "THROUGH":
                player_b = _spatial_opponent(team_b, def_b, player_a, TIMELINE, PositionChoices.CB)
                outcome = through_decision(player_a, player_b, TIMELINE, MINUTE)
                if outcome:
                    return _EngineTransition(
                        team_a,
                        team_b,
                        minute=MINUTE,
                        ball_to=spatial_receiver_role(team_a, player_a, through_to(), TIMELINE, through_ball=True),
                        target_player_id=consume_spatial_receiver_id(TIMELINE),
                        pass_from_player_id=str(player_a.id),
                        pass_type="through",
                        timeline=TIMELINE,
                        through_ball=True,
                        through_ball_by=player_a,
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=BALL_TO,
                        timeline=TIMELINE,
                    )

            elif decision == "DRIBBLE":
                outcome = dribble_decision(player_a, player_b, TIMELINE, MINUTE)
                if outcome:
                    return _EngineTransition(
                        team_a,
                        team_b,
                        minute=MINUTE,
                        ball_to=BALL_TO,
                        timeline=TIMELINE,
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=player_b_position,
                        timeline=TIMELINE,
                    )

            elif decision == "CROSSING":
                outcome = crossing_decision(player_a, player_b, TIMELINE, MINUTE)
                if outcome:
                    return _EngineTransition(
                        team_a,
                        team_b,
                        minute=MINUTE,
                        ball_to=spatial_receiver_role(team_a, player_a, through_to(), TIMELINE, through_ball=True),
                        target_player_id=consume_spatial_receiver_id(TIMELINE),
                        pass_from_player_id=str(player_a.id),
                        pass_type="cross",
                        timeline=TIMELINE,
                        through_ball=True,
                        through_ball_by=player_a,
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=player_b_position,
                        timeline=TIMELINE,
                    )

        elif BALL_TO in [
            PositionChoices.CAM,
            PositionChoices.CM,
            PositionChoices.LCM,
            PositionChoices.RCM,
        ]:
            if THROUGH_BALL:  # if through true check if CAM/CM positioning.
                outcome = through_ball_outcome(
                    mid_a, def_b, gk_b, TIMELINE, BALL_TO, MINUTE, through_ball_by,
                    target_player_id=TARGET_PLAYER_ID,
                )
                if outcome:
                    return _EngineTransition(
                        team_b, team_a, minute=MINUTE, timeline=TIMELINE
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=BALL_TO,
                        timeline=TIMELINE,
                    )

            player_a = search_by_position([*mid_a, *att_a], BALL_TO, target_player_id=TARGET_PLAYER_ID)  # get player_a by position.
            player_b = _spatial_opponent(team_b, mid_b, player_a, TIMELINE, PositionChoices.CDM)  # get player_b by position.
            decision = player_decision(player_a.match_position, player_a.traits, getattr(team_a, "tactical_instruction", "balanced"), getattr(team_a, "tactical_strength", 1.0), getattr(getattr(team_a, "tactics", None), "in_possession", None), getattr(getattr(team_a, "tactics", None), "transitions", None), POSSESSION_JUST_WON, player_role=_player_tactical_role(team_a, player_a), shot_opportunity=_shot_opportunity_score(TIMELINE, player_a), carry_opportunity=spatial_carry_opportunity(TIMELINE, player_a), shooting_attribute=effective_attribute(player_a, "shooting"), dribbling_attribute=effective_attribute(player_a, "dribbling"), passing_attribute=effective_attribute(player_a, "passing"), speed_attribute=effective_attribute(player_a, "speed"), vision_attribute=effective_attribute(player_a, "vision"))
            TIMELINE.__dict__["_spatial_last_action"] = {
                "type": str(decision).lower(),
                "player_id": str(getattr(player_a, "id", "")),
                "player_name": player_a.full_name,
                "minute": round(float(MINUTE), 1),
            }
            MINUTE += 0.1

            # reduce stamina
            PlayerAttributes(player_a).match_stamina(minute=MINUTE, activity=action_intensity(decision))

            if decision == "SHOOT":
                shoot(player_a, gk_b, TIMELINE, MINUTE, blocker=player_b)
                return _EngineTransition(
                    team_b, team_a, minute=MINUTE, timeline=TIMELINE
                )
            elif decision == "PASS":
                MINUTE += _passing_scan_delay(team_a, player_a)
                outcome = pass_decision(player_a, player_b, TIMELINE, MINUTE, team_a)
                if outcome:
                    return _EngineTransition(
                        team_a,
                        team_b,
                        minute=MINUTE,
                        ball_to=spatial_receiver_role(team_a, player_a, pass_to(BALL_TO, getattr(team_a, "tactical_instruction", "balanced"), getattr(team_a, "tactical_strength", 1.0), getattr(getattr(team_a, "tactics", None), "in_possession", None), getattr(getattr(team_a, "tactics", None), "transitions", None), player_role=_player_tactical_role(team_a, player_a)), TIMELINE),
                        target_player_id=consume_spatial_receiver_id(TIMELINE),
                        pass_from_player_id=str(player_a.id),
                        pass_type="pass",
                        timeline=TIMELINE,
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=BALL_TO,
                        timeline=TIMELINE,
                    )

            elif decision == "THROUGH":
                player_b = _spatial_opponent(team_b, def_b, player_a, TIMELINE, PositionChoices.CB)
                outcome = through_decision(player_a, player_b, TIMELINE, MINUTE)
                if outcome:
                    return _EngineTransition(
                        team_a,
                        team_b,
                        minute=MINUTE,
                        ball_to=spatial_receiver_role(team_a, player_a, through_to(), TIMELINE, through_ball=True),
                        target_player_id=consume_spatial_receiver_id(TIMELINE),
                        pass_from_player_id=str(player_a.id),
                        pass_type="through",
                        timeline=TIMELINE,
                        through_ball=True,
                        through_ball_by=player_a,
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=BALL_TO,
                        timeline=TIMELINE,
                    )

            elif decision == "DRIBBLE":
                outcome = dribble_decision(player_a, player_b, TIMELINE, MINUTE)
                if outcome:
                    return _EngineTransition(
                        team_a,
                        team_b,
                        minute=MINUTE,
                        ball_to=PositionChoices.ST,
                        timeline=TIMELINE,
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=PositionChoices.CDM,
                        timeline=TIMELINE,
                    )

            elif decision == "CROSSING":
                outcome = crossing_decision(player_a, player_b, TIMELINE, MINUTE)
                if outcome:
                    return _EngineTransition(
                        team_a,
                        team_b,
                        minute=MINUTE,
                        ball_to=spatial_receiver_role(team_a, player_a, through_to(), TIMELINE, through_ball=True),
                        target_player_id=consume_spatial_receiver_id(TIMELINE),
                        pass_from_player_id=str(player_a.id),
                        pass_type="cross",
                        timeline=TIMELINE,
                        through_ball=True,
                        through_ball_by=player_a,
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=PositionChoices.CB,
                        timeline=TIMELINE,
                    )

        elif BALL_TO == PositionChoices.CDM:
            if THROUGH_BALL:  # if through true check if CAM/CM positioning.
                outcome = through_ball_outcome(
                    mid_a, def_b, gk_b, TIMELINE, BALL_TO, MINUTE, through_ball_by,
                    target_player_id=TARGET_PLAYER_ID,
                )
                if outcome:
                    return _EngineTransition(
                        team_b, team_a, minute=MINUTE, timeline=TIMELINE
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=BALL_TO,
                        timeline=TIMELINE,
                    )

            player_a = search_by_position([*mid_a, *att_a], BALL_TO, target_player_id=TARGET_PLAYER_ID)  # get player_a by position.
            player_b = _spatial_opponent(team_b, mid_b, player_a, TIMELINE, BALL_TO) # get player_b by position.
            decision = player_decision(player_a.match_position, player_a.traits, getattr(team_a, "tactical_instruction", "balanced"), getattr(team_a, "tactical_strength", 1.0), getattr(getattr(team_a, "tactics", None), "in_possession", None), getattr(getattr(team_a, "tactics", None), "transitions", None), POSSESSION_JUST_WON, player_role=_player_tactical_role(team_a, player_a), shot_opportunity=_shot_opportunity_score(TIMELINE, player_a), carry_opportunity=spatial_carry_opportunity(TIMELINE, player_a), shooting_attribute=effective_attribute(player_a, "shooting"), dribbling_attribute=effective_attribute(player_a, "dribbling"), passing_attribute=effective_attribute(player_a, "passing"), speed_attribute=effective_attribute(player_a, "speed"), vision_attribute=effective_attribute(player_a, "vision"))
            TIMELINE.__dict__["_spatial_last_action"] = {
                "type": str(decision).lower(),
                "player_id": str(getattr(player_a, "id", "")),
                "player_name": player_a.full_name,
                "minute": round(float(MINUTE), 1),
            }
            MINUTE += 0.1

            # reduce stamina
            PlayerAttributes(player_a).match_stamina(minute=MINUTE, activity=action_intensity(decision))

            if decision == "SHOOT":
                shoot(player_a, gk_b, TIMELINE, MINUTE, blocker=player_b)
                return _EngineTransition(
                    team_b, team_a, minute=MINUTE, timeline=TIMELINE
                )
            elif decision == "PASS":
                MINUTE += _passing_scan_delay(team_a, player_a)
                outcome = pass_decision(player_a, player_b, TIMELINE, MINUTE, team_a)
                if outcome:
                    return _EngineTransition(
                        team_a,
                        team_b,
                        minute=MINUTE,
                        ball_to=spatial_receiver_role(team_a, player_a, pass_to(BALL_TO, getattr(team_a, "tactical_instruction", "balanced"), getattr(team_a, "tactical_strength", 1.0), getattr(getattr(team_a, "tactics", None), "in_possession", None), getattr(getattr(team_a, "tactics", None), "transitions", None), player_role=_player_tactical_role(team_a, player_a)), TIMELINE),
                        target_player_id=consume_spatial_receiver_id(TIMELINE),
                        pass_from_player_id=str(player_a.id),
                        pass_type="pass",
                        timeline=TIMELINE,
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=BALL_TO,
                        timeline=TIMELINE,
                    )

            elif decision == "THROUGH":
                outcome = through_decision(player_a, player_b, TIMELINE, MINUTE)
                if outcome:
                    return _EngineTransition(
                        team_a,
                        team_b,
                        minute=MINUTE,
                        ball_to=spatial_receiver_role(team_a, player_a, through_to(), TIMELINE, through_ball=True),
                        target_player_id=consume_spatial_receiver_id(TIMELINE),
                        pass_from_player_id=str(player_a.id),
                        pass_type="through",
                        timeline=TIMELINE,
                        through_ball=True,
                        through_ball_by=player_a,
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=BALL_TO,
                        timeline=TIMELINE,
                    )

            elif decision == "DRIBBLE":
                outcome = dribble_decision(player_a, player_b, TIMELINE, MINUTE)
                if outcome:
                    return _EngineTransition(
                        team_a,
                        team_b,
                        minute=MINUTE,
                        ball_to=PositionChoices.CAM,
                        timeline=TIMELINE,
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=BALL_TO,
                        timeline=TIMELINE,
                    )

            elif decision == "CROSSING":
                outcome = crossing_decision(player_a, player_b, TIMELINE, MINUTE)
                if outcome:
                    return _EngineTransition(
                        team_a,
                        team_b,
                        minute=MINUTE,
                        ball_to=spatial_receiver_role(team_a, player_a, through_to(), TIMELINE, through_ball=True),
                        target_player_id=consume_spatial_receiver_id(TIMELINE),
                        pass_from_player_id=str(player_a.id),
                        pass_type="cross",
                        timeline=TIMELINE,
                        through_ball=True,
                        through_ball_by=player_a,
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=PositionChoices.CB,
                        timeline=TIMELINE,
                    )

        elif BALL_TO == PositionChoices.CB:
            player_a = search_by_position(def_a, BALL_TO, target_player_id=TARGET_PLAYER_ID)  # get player_a by position.
            player_b = _spatial_opponent(team_b, att_b, player_a, TIMELINE, PositionChoices.ST)  # get player_b by position.
            decision = player_decision(player_a.match_position, player_a.traits, getattr(team_a, "tactical_instruction", "balanced"), getattr(team_a, "tactical_strength", 1.0), getattr(getattr(team_a, "tactics", None), "in_possession", None), getattr(getattr(team_a, "tactics", None), "transitions", None), POSSESSION_JUST_WON, player_role=_player_tactical_role(team_a, player_a), shot_opportunity=_shot_opportunity_score(TIMELINE, player_a), carry_opportunity=spatial_carry_opportunity(TIMELINE, player_a), shooting_attribute=effective_attribute(player_a, "shooting"), dribbling_attribute=effective_attribute(player_a, "dribbling"), passing_attribute=effective_attribute(player_a, "passing"), speed_attribute=effective_attribute(player_a, "speed"), vision_attribute=effective_attribute(player_a, "vision"))
            TIMELINE.__dict__["_spatial_last_action"] = {
                "type": str(decision).lower(),
                "player_id": str(getattr(player_a, "id", "")),
                "player_name": player_a.full_name,
                "minute": round(float(MINUTE), 1),
            }
            MINUTE += 0.1

            # reduce stamina
            PlayerAttributes(player_a).match_stamina(minute=MINUTE, activity=action_intensity(decision))

            if decision == "SHOOT":
                shoot(player_a, gk_b, TIMELINE, MINUTE, blocker=player_b)
                return _EngineTransition(
                    team_b, team_a, minute=MINUTE, timeline=TIMELINE
                )
            elif decision == "PASS":
                MINUTE += _passing_scan_delay(team_a, player_a)
                outcome = pass_decision(player_a, player_b, TIMELINE, MINUTE, team_a)
                if outcome:
                    return _EngineTransition(
                        team_a,
                        team_b,
                        minute=MINUTE,
                        ball_to=spatial_receiver_role(team_a, player_a, pass_to(BALL_TO, getattr(team_a, "tactical_instruction", "balanced"), getattr(team_a, "tactical_strength", 1.0), getattr(getattr(team_a, "tactics", None), "in_possession", None), getattr(getattr(team_a, "tactics", None), "transitions", None), player_role=_player_tactical_role(team_a, player_a)), TIMELINE),
                        target_player_id=consume_spatial_receiver_id(TIMELINE),
                        pass_from_player_id=str(player_a.id),
                        pass_type="pass",
                        timeline=TIMELINE,
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=PositionChoices.ST,
                        timeline=TIMELINE,
                    )

            elif decision == "THROUGH":
                player_b = _spatial_opponent(team_b, def_b, player_a, TIMELINE, BALL_TO)
                outcome = through_decision(player_a, player_b, TIMELINE, MINUTE)
                if outcome:
                    return _EngineTransition(
                        team_a,
                        team_b,
                        minute=MINUTE,
                        ball_to=spatial_receiver_role(team_a, player_a, through_to(), TIMELINE, through_ball=True),
                        target_player_id=consume_spatial_receiver_id(TIMELINE),
                        pass_from_player_id=str(player_a.id),
                        pass_type="through",
                        timeline=TIMELINE,
                        through_ball=True,
                        through_ball_by=player_a,
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=BALL_TO,
                        timeline=TIMELINE,
                    )

            elif decision == "DRIBBLE":
                outcome = dribble_decision(player_a, player_b, TIMELINE, MINUTE)
                if outcome:
                    return _EngineTransition(
                        team_a,
                        team_b,
                        minute=MINUTE,
                        ball_to=PositionChoices.CDM,
                        timeline=TIMELINE,
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=PositionChoices.ST,
                        timeline=TIMELINE,
                    )

            elif decision == "CROSSING":
                outcome = crossing_decision(player_a, player_b, TIMELINE, MINUTE)
                if outcome:
                    return _EngineTransition(
                        team_a,
                        team_b,
                        minute=MINUTE,
                        ball_to=spatial_receiver_role(team_a, player_a, through_to(), TIMELINE, through_ball=True),
                        target_player_id=consume_spatial_receiver_id(TIMELINE),
                        pass_from_player_id=str(player_a.id),
                        pass_type="cross",
                        timeline=TIMELINE,
                        through_ball=True,
                        through_ball_by=player_a,
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=PositionChoices.CB,
                        timeline=TIMELINE,
                    )

        elif BALL_TO in [PositionChoices.LB, PositionChoices.RB]:
            player_b_position = (
                PositionChoices.RW
                if BALL_TO == PositionChoices.LB
                else PositionChoices.LW
            )
            player_a = search_by_position(def_a, BALL_TO, target_player_id=TARGET_PLAYER_ID)  # get player_a by position.
            player_b = _spatial_opponent(team_b, att_b, player_a, TIMELINE, player_b_position)  # get player_b by position.
            decision = player_decision(player_a.match_position, player_a.traits, getattr(team_a, "tactical_instruction", "balanced"), getattr(team_a, "tactical_strength", 1.0), getattr(getattr(team_a, "tactics", None), "in_possession", None), getattr(getattr(team_a, "tactics", None), "transitions", None), POSSESSION_JUST_WON, player_role=_player_tactical_role(team_a, player_a), shot_opportunity=_shot_opportunity_score(TIMELINE, player_a), carry_opportunity=spatial_carry_opportunity(TIMELINE, player_a), shooting_attribute=effective_attribute(player_a, "shooting"), dribbling_attribute=effective_attribute(player_a, "dribbling"), passing_attribute=effective_attribute(player_a, "passing"), speed_attribute=effective_attribute(player_a, "speed"), vision_attribute=effective_attribute(player_a, "vision"))
            TIMELINE.__dict__["_spatial_last_action"] = {
                "type": str(decision).lower(),
                "player_id": str(getattr(player_a, "id", "")),
                "player_name": player_a.full_name,
                "minute": round(float(MINUTE), 1),
            }

            if THROUGH_BALL and player_a.match_position in [
                PositionChoices.LWB,
                PositionChoices.RWB,
            ]:  # if through true check if LWB/RWB positioning.
                outcome = through_ball_outcome(
                    def_a, def_b, gk_b, TIMELINE, BALL_TO, MINUTE, through_ball_by,
                    target_player_id=TARGET_PLAYER_ID,
                )
                if outcome:
                    return _EngineTransition(
                        team_b, team_a, minute=MINUTE, timeline=TIMELINE
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=BALL_TO,
                        timeline=TIMELINE,
                    )

            MINUTE += 0.1

            # reduce stamina
            PlayerAttributes(player_a).match_stamina(minute=MINUTE, activity=action_intensity(decision))

            if decision == "SHOOT":
                shoot(player_a, gk_b, TIMELINE, MINUTE, blocker=player_b)
                return _EngineTransition(
                    team_b, team_a, minute=MINUTE, timeline=TIMELINE
                )
            elif decision == "PASS":
                MINUTE += _passing_scan_delay(team_a, player_a)
                outcome = pass_decision(player_a, player_b, TIMELINE, MINUTE, team_a)
                if outcome:
                    return _EngineTransition(
                        team_a,
                        team_b,
                        minute=MINUTE,
                        ball_to=spatial_receiver_role(team_a, player_a, pass_to(BALL_TO, getattr(team_a, "tactical_instruction", "balanced"), getattr(team_a, "tactical_strength", 1.0), getattr(getattr(team_a, "tactics", None), "in_possession", None), getattr(getattr(team_a, "tactics", None), "transitions", None), player_role=_player_tactical_role(team_a, player_a)), TIMELINE),
                        target_player_id=consume_spatial_receiver_id(TIMELINE),
                        pass_from_player_id=str(player_a.id),
                        pass_type="pass",
                        timeline=TIMELINE,
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=player_b_position,
                        timeline=TIMELINE,
                    )

            elif decision == "THROUGH":
                player_b = _spatial_opponent(team_b, def_b, player_a, TIMELINE, PositionChoices.CB)
                outcome = through_decision(player_a, player_b, TIMELINE, MINUTE)
                if outcome:
                    return _EngineTransition(
                        team_a,
                        team_b,
                        minute=MINUTE,
                        ball_to=spatial_receiver_role(team_a, player_a, through_to(), TIMELINE, through_ball=True),
                        target_player_id=consume_spatial_receiver_id(TIMELINE),
                        pass_from_player_id=str(player_a.id),
                        pass_type="through",
                        timeline=TIMELINE,
                        through_ball=True,
                        through_ball_by=player_a,
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=player_b_position,
                        timeline=TIMELINE,
                    )

            elif decision == "DRIBBLE":
                outcome = dribble_decision(player_a, player_b, TIMELINE, MINUTE)
                if outcome:
                    return _EngineTransition(
                        team_a,
                        team_b,
                        minute=MINUTE,
                        ball_to=BALL_TO,
                        timeline=TIMELINE,
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=player_b_position,
                        timeline=TIMELINE,
                    )

            elif decision == "CROSSING":
                outcome = crossing_decision(player_a, player_b, TIMELINE, MINUTE)
                if outcome:
                    return _EngineTransition(
                        team_a,
                        team_b,
                        minute=MINUTE,
                        ball_to=spatial_receiver_role(team_a, player_a, through_to(), TIMELINE, through_ball=True),
                        target_player_id=consume_spatial_receiver_id(TIMELINE),
                        pass_from_player_id=str(player_a.id),
                        pass_type="cross",
                        timeline=TIMELINE,
                        through_ball=True,
                        through_ball_by=player_a,
                    )
                else:
                    return _EngineTransition(
                        team_b,
                        team_a,
                        minute=MINUTE,
                        ball_to=player_b_position,
                        timeline=TIMELINE,
                    )

        elif BALL_TO == PositionChoices.GK:
            player_a = gk_a  # get player_a by position.
            player_b = _spatial_opponent(team_b, att_b, player_a, TIMELINE, PositionChoices.ST)  # get player_b by position.
            decision = player_decision(BALL_TO, player_a.traits, getattr(team_a, "tactical_instruction", "balanced"), getattr(team_a, "tactical_strength", 1.0), getattr(getattr(team_a, "tactics", None), "in_possession", None), getattr(getattr(team_a, "tactics", None), "transitions", None), POSSESSION_JUST_WON, player_role=_player_tactical_role(team_a, player_a), shot_opportunity=_shot_opportunity_score(TIMELINE, player_a), carry_opportunity=spatial_carry_opportunity(TIMELINE, player_a), shooting_attribute=effective_attribute(player_a, "shooting"), dribbling_attribute=effective_attribute(player_a, "dribbling"), passing_attribute=effective_attribute(player_a, "passing"), speed_attribute=effective_attribute(player_a, "speed"), vision_attribute=effective_attribute(player_a, "vision"))
            TIMELINE.__dict__["_spatial_last_action"] = {
                "type": str(decision).lower(),
                "player_id": str(getattr(player_a, "id", "")),
                "player_name": player_a.full_name,
                "minute": round(float(MINUTE), 1),
            }
            MINUTE += 0.1

            # reduce stamina
            PlayerAttributes(player_a).match_stamina(minute=MINUTE, activity=action_intensity(decision))

            MINUTE += _passing_scan_delay(team_a, player_a)
            outcome = pass_decision(player_a, player_b, TIMELINE, MINUTE, team_a)
            if outcome:
                return _EngineTransition(
                    team_a,
                    team_b,
                    minute=MINUTE,
                    ball_to=spatial_receiver_role(team_a, player_a, pass_to(BALL_TO, getattr(team_a, "tactical_instruction", "balanced"), getattr(team_a, "tactical_strength", 1.0), getattr(getattr(team_a, "tactics", None), "in_possession", None), getattr(getattr(team_a, "tactics", None), "transitions", None), player_role=_player_tactical_role(team_a, player_a)), TIMELINE),
                        target_player_id=consume_spatial_receiver_id(TIMELINE),
                        pass_from_player_id=str(player_a.id),
                        pass_type="pass",
                    timeline=TIMELINE,
                )
            else:
                return _EngineTransition(
                    team_b,
                    team_a,
                    minute=MINUTE,
                    ball_to=PositionChoices.ST,
                    timeline=TIMELINE,
                )

        else:  # BALL_TO empty.
            BALL_TO = random.choices(POSITIONS, weights=POSITION_WEIGHTS)[0]
            return _EngineTransition(
                team_a, team_b, minute=MINUTE, ball_to=BALL_TO, timeline=TIMELINE
            )

    return TIMELINE


def match_engine(
    team_a: Squad,
    team_b: Squad,
    ball_to: PositionChoices = {},
    minute: float = 0.0,
    timeline: Match = {},
    through_ball: bool = False,
    through_ball_by: PlayerMatchStats = {},
    target_player_id: str = None,
    pass_from_player_id: str = None,
    pass_type: str = None,
):
    """Run match actions iteratively, without growing the Python call stack."""
    return _run_engine_steps(
        _match_engine_step,
        team_a,
        team_b,
        ball_to=ball_to,
        minute=minute,
        timeline=timeline,
        through_ball=through_ball,
        through_ball_by=through_ball_by,
        target_player_id=target_player_id,
        pass_from_player_id=pass_from_player_id,
        pass_type=pass_type,
    )

def _find_match_player(match, player_id):
    if not player_id:
        return None
    for stats in (match.stats.home, match.stats.away):
        for group in ("goalkeeper", "defence", "midfield", "attack", "subs"):
            for player in getattr(stats.squad, group, []):
                if str(getattr(player, "id", "")) == str(player_id):
                    return player
    return None


def advance_match_engine(match: Match, stop_at_minute: float):
    """Advance to a safe action boundary, preserving state for the next request."""
    state = getattr(match, "engine_state", None) or {}
    if state:
        home_has_possession = bool(state.get("team_a_is_home", True))
        team_a = match.stats.home.squad if home_has_possession else match.stats.away.squad
        team_b = match.stats.away.squad if home_has_possession else match.stats.home.squad
        ball_to = getattr(PositionChoices, str(state.get("ball_to") or ""), {})
        through_ball_by = _find_match_player(match, state.get("through_ball_by_id"))
        minute = float(state.get("minute", match.simulation_minute or 0.0))
        through_ball = bool(state.get("through_ball", False))
        target_player_id = state.get("target_player_id")
        pass_from_player_id = state.get("pass_from_player_id")
        pass_type = state.get("pass_type")
    else:
        team_a, team_b = match.stats.home.squad, match.stats.away.squad
        ball_to, through_ball_by = {}, None
        minute = float(getattr(match, "simulation_minute", 0.0) or 0.0)
        through_ball = False
        target_player_id = pass_from_player_id = pass_type = None

    # Restore runtime state that is intentionally kept outside the public
    # match schema during ordinary simulation.
    for current_squad in (match.stats.home.squad, match.stats.away.squad):
        for key, value in (current_squad.runtime_context or {}).items():
            current_squad.__dict__[key] = value
    for key, value in (match.engine_context or {}).items():
        match.__dict__[key] = value

    match.engine_state = None
    match.simulation_limit = float(stop_at_minute)
    result = match_engine(
        team_a, team_b, ball_to=ball_to, minute=minute, timeline=match,
        through_ball=through_ball, through_ball_by=through_ball_by,
        target_player_id=target_player_id,
        pass_from_player_id=pass_from_player_id, pass_type=pass_type,
    )
    result.simulation_limit = None
    result.simulation_status = "paused" if result.engine_state else "completed"
    if not result.engine_state:
        result.simulation_minute = max(
            float(getattr(result, "simulation_minute", 0.0) or 0.0), 92.0
        )
    return result

