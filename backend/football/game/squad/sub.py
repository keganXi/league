from dataclasses import dataclass
import random
from typing import List

# schema
from game.schema.match_schema import Match, PlayerMatchStats, Squad, SubChanges, Timeline
from game.match_engine.manager_decisions import ManagerDecisionEngine
from game.match_engine.player_utils import apply_match_position, effective_attribute


@dataclass
class Sub:
    squad: Squad
    match: Match
    min: float

    def _limit_check(cls):
        """Apply the five-sub limit except in pre-season cup matches."""
        manager = getattr(cls.squad, "manager", {}) or {}
        if manager.get("unlimited_substitutions"):
            return False
        return len(cls.squad.sub_changes) >= 5

    def _available_players(cls, players):
        completed = {
            name
            for change in cls.squad.sub_changes
            for name in (change.on, change.off)
        }
        on_pitch = [player for player in players if player.full_name not in completed]
        on_bench = [
            player for player in cls.squad.subs if player.full_name not in completed
        ]
        return on_pitch, on_bench

    def _compatible_replacements(cls, player_off, available_bench):
        return [
            player for player in available_bench
            if (
                player.position == player_off.position
                or player.position in player_off.alt_position
                or player_off.position in player.alt_position
            )
        ]

    def _make_substitution(cls, players, player_off, player_on, reason_type, description):
        off_idx = next(
            idx for idx, item in enumerate(players)
            if item.full_name == player_off.full_name
        )
        player_on.__dict__.update({
            "fatigue_last_minute": round(cls.min, 1),
            "manager_pressing_bonus": getattr(players[off_idx], "manager_pressing_bonus", 0.0),
            "manager_line_risk": getattr(players[off_idx], "manager_line_risk", 0.0),
            "manager_base_group": getattr(players[off_idx], "manager_base_group", None),
            "manager_base_position": getattr(players[off_idx], "manager_base_position", players[off_idx].match_position),
        })
        apply_match_position(player_on, players[off_idx].match_position)
        players[off_idx] = player_on

        bench_idx = next(
            idx for idx, item in enumerate(cls.squad.subs)
            if item.full_name == player_on.full_name
        )
        cls.squad.subs[bench_idx] = player_off

        minute = round(cls.min, 1)
        cls.squad.sub_changes.append(
            SubChanges(on=player_on.full_name, off=player_off.full_name, minute=minute)
        )

        manager = getattr(cls.squad, "manager", {}) or {}
        manager_name = manager.get("full_name", "The manager")
        club_name = manager.get("club", "their side")
        tactical_snapshot = ManagerDecisionEngine._record_tactical_snapshot(
            cls.match, cls.squad, manager, minute
        )
        cls.match.timeline.append(
            Timeline(
                commentary=f"Sub: {player_on.full_name} on | {player_off.full_name} off",
                min=minute,
                manager_event={
                    "manager_name": manager_name,
                    "manager_image": manager.get("image", ""),
                    "club": club_name,
                    "reason_type": reason_type,
                    "event_type": "SUBSTITUTION",
                    "player_on": player_on.full_name,
                    "player_off": player_off.full_name,
                    "tactical_snapshot": tactical_snapshot,
                    "title": (
                        "Tactical substitution"
                        if reason_type == "tactical"
                        else "Fitness substitution"
                    ),
                    "description": description,
                },
            )
        )

    def _role_attribute_score(cls, player, role):
        role = str(getattr(role, "value", role)).upper()
        role_groups = {
            "ST": ("shooting", "finishing", "positioning"),
            "WIDE": ("speed", "dribbling", "crossing", "passing"),
            "CAM": ("vision", "passing", "positioning", "dribbling"),
            "CM": ("passing", "vision", "positioning", "interceptions"),
            "CDM": ("interceptions", "tackling", "positioning", "passing"),
            "CB": ("tackling", "interceptions", "positioning", "physicality"),
            "FULLBACK": ("tackling", "crossing", "speed", "positioning", "interceptions"),
            "GK": ("gk", "positioning"),
        }
        if role in ("ST", "RS", "LS"):
            attributes = role_groups["ST"]
        elif role in ("LW", "RW", "LM", "RM", "LWB", "RWB"):
            attributes = role_groups["WIDE"]
        elif role in ("CAM", "LAM", "RAM"):
            attributes = role_groups["CAM"]
        elif role in ("CM", "LCM", "RCM"):
            attributes = role_groups["CM"]
        elif role in ("CDM", "RCDM", "LCDM"):
            attributes = role_groups["CDM"]
        elif role in ("CB", "LCB", "RCB"):
            attributes = role_groups["CB"]
        elif role in ("LB", "RB"):
            attributes = role_groups["FULLBACK"]
        else:
            attributes = role_groups["GK"] if role == "GK" else role_groups["CM"]
        return sum(effective_attribute(player, attribute, position=role) for attribute in attributes) / len(attributes)

    def _replacement_score(cls, player, role, manager=None, match_importance=0.5):
        role_fit = cls._role_attribute_score(player, role)
        form = float(getattr(player, "form_stat", 6.5))
        stamina = float(getattr(player, "stamina", 5.0))
        development = max(0.0, min(10.0, float((manager or {}).get("player_development", 5.0))))
        importance = max(0.0, min(1.0, float(match_importance)))
        # age is the current age; player_age stores the birth year.
        age = int(getattr(player, "age", 99) or 99)
        youth_factor = 1.0 if age <= 18 else 0.8 if age <= 20 else 0.5 if age <= 22 else 0.0
        development_bonus = (development / 10.0) * (0.35 + (0.65 * (1.0 - importance))) * youth_factor * 1.1
        return (role_fit * 0.65) + (form * 0.25) + (stamina * 0.10) + development_bonus

    def _stamina(cls, players: List[PlayerMatchStats]):
        available_pitch, available_bench = cls._available_players(players)
        if not available_pitch or not available_bench:
            return

        manager = getattr(cls.squad, "manager", {}) or {}
        game_management = float(manager.get("game_management", 5.0))
        influence = float(manager.get("influence", 5.0))
        fatigue_threshold = 2.5 + (game_management * 0.08) + (influence * 0.04)

        fatigued = [
            player for player in available_pitch
            if player.stamina < fatigue_threshold
        ]
        if not fatigued:
            return

        player_off = min(fatigued, key=lambda player: player.stamina)
        compatible_bench = cls._compatible_replacements(player_off, available_bench)
        if not compatible_bench:
            return

        match_importance = float(manager.get("fixture_importance", 0.5))
        player_on = max(
            compatible_bench,
            key=lambda player: cls._replacement_score(
                player, player_off.match_position, manager, match_importance
            ),
        )
        manager_name = manager.get("full_name", "The manager")
        description = (
            f"{manager_name} takes off {player_off.full_name} because their "
            f"stamina has dropped to {player_off.stamina:.1f}. "
            f"{player_on.full_name} comes on to replace them."
        )
        if int(getattr(player_on, "age", 99) or 99) <= 22 and float(manager.get("player_development", 5.0)) >= 6.0:
            description += (
                f" The manager also sees this as a useful opportunity to give "
                f"the {player_on.age}-year-old prospect valuable minutes."
            )
        cls._make_substitution(
            players, player_off, player_on, "fatigue", description
        )

    def _tactical(cls, players: List[PlayerMatchStats]):
        # Tactical changes are considered later in the match and are driven
        # by performance, not by low stamina.
        if cls.min < 60 or getattr(cls.squad, "tactical_sub_used", False):
            return

        available_pitch, available_bench = cls._available_players(players)
        if not available_pitch or not available_bench:
            return

        manager = getattr(cls.squad, "manager", {}) or {}
        tactical_awareness = float(manager.get("tactical_awareness", 5.0))
        influence = float(manager.get("influence", 5.0))
        if tactical_awareness < 5.0:
            return

        candidates = []
        for player_off in available_pitch:
            # A tactical replacement must not be a fatigue substitution.
            if player_off.stamina < 2.5:
                continue
            replacements = cls._compatible_replacements(player_off, available_bench)
            for player_on in replacements:
                match_importance = float(manager.get("fixture_importance", 0.5))
                improvement = (
                    cls._replacement_score(
                        player_on, player_off.match_position, manager, match_importance
                    )
                    - cls._replacement_score(
                        player_off, player_off.match_position, manager, match_importance
                    )
                )
                minimum_improvement = 0.35 - (min(tactical_awareness, 10.0) * 0.025)
                if improvement >= minimum_improvement:
                    candidates.append((improvement, player_off, player_on))

        if not candidates:
            return

        improvement, player_off, player_on = max(candidates, key=lambda item: item[0])
        cls.squad.__dict__["tactical_sub_used"] = True
        manager_name = manager.get("full_name", "The manager")
        description = (
            f"{manager_name} makes a tactical change, replacing "
            f"{player_off.full_name} with {player_on.full_name}. "
            f"{player_on.full_name} offers a better attribute fit for the "
            f"{player_off.match_position} role (role score "
            f"{cls._role_attribute_score(player_on, player_off.match_position):.1f} "
            f"versus {cls._role_attribute_score(player_off, player_off.match_position):.1f}), "
            f"with form and fitness also considered. This gives "
            f"{manager.get('club', 'the team')} a stronger option for the role."
        )
        if int(getattr(player_on, "age", 99) or 99) <= 22 and float(manager.get("player_development", 5.0)) >= 6.0 and match_importance < 0.85:
            description += (
                f" The manager is also using the opportunity to give the "
                f"{player_on.age}-year-old prospect valuable first-team minutes."
            )
        cls._make_substitution(
            players, player_off, player_on, "tactical", description
        )

    def _development(cls, players: List[PlayerMatchStats]):
        """Use suitable league-game windows to give prospects meaningful minutes."""
        if cls.min < 62 or cls.min > 82 or getattr(cls.squad, "development_sub_used", False):
            return
        manager = getattr(cls.squad, "manager", {}) or {}
        development = float(manager.get("player_development", 5.0))
        if development < 6.0:
            return

        available_pitch, available_bench = cls._available_players(players)
        if not available_pitch or not available_bench:
            return
        match_importance = float(manager.get("fixture_importance", 0.5))
        candidates = []
        for player_off in available_pitch:
            for player_on in cls._compatible_replacements(player_off, available_bench):
                age = int(getattr(player_on, "age", 99) or 99)
                if age > 22:
                    continue
                improvement = (
                    cls._replacement_score(player_on, player_off.match_position, manager, match_importance)
                    - cls._replacement_score(player_off, player_off.match_position, manager, match_importance)
                )
                # Stakes raise the bar, but don't automatically rule prospects out.
                minimum_improvement = -0.65 + (match_importance * 0.45) - ((development - 6.0) * 0.04)
                if improvement >= minimum_improvement:
                    youth_value = (23 - age) * 0.08
                    candidates.append((improvement + youth_value, player_off, player_on, age))

        if not candidates:
            return
        _, player_off, player_on, age = max(candidates, key=lambda item: item[0])
        cls.squad.__dict__["development_sub_used"] = True
        description = (
            f"{manager.get('full_name', 'The manager')} gives {age}-year-old "
            f"{player_on.full_name} a first-team opportunity, replacing "
            f"{player_off.full_name}. The manager considers the prospect's "
            "readiness, positional fit and development needs alongside the match situation."
        )
        cls._make_substitution(players, player_off, player_on, "development", description)

    def rest(cls):
        if cls._limit_check():
            return
        sub_position = random.choices(
            [cls.squad.defence, cls.squad.midfield, cls.squad.attack],
            weights=[20, 35, 45],
        )[0]
        substitutions_before = len(cls.squad.sub_changes)
        cls._stamina(sub_position)
        if len(cls.squad.sub_changes) == substitutions_before:
            cls._tactical(sub_position)
        if len(cls.squad.sub_changes) == substitutions_before:
            cls._development(sub_position)

    def review_lineup_midfielders(cls):
        return [*cls.squad.midfield]

    def review_lineup_defenders(cls):
        return [*cls.squad.defence]
