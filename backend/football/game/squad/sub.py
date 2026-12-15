from dataclasses import dataclass
import random
from typing import List

# schema
from game.schema.match_schema import Match, PlayerMatchStats, Squad, SubChanges, Timeline


@dataclass
class Sub:
    squad: Squad
    match: Match
    min: float

    def _limit_check(cls):
        """Check whether the team has reached the five-substitution limit."""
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
        player_on.__dict__.update({"match_position": players[off_idx].match_position})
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
        cls.match.timeline.append(
            Timeline(
                commentary=f"Sub: {player_on.full_name} on | {player_off.full_name} off",
                min=minute,
                manager_event={
                    "manager_name": manager_name,
                    "manager_image": manager.get("image", ""),
                    "club": club_name,
                    "reason_type": reason_type,
                    "title": (
                        "Tactical substitution"
                        if reason_type == "tactical"
                        else "Fitness substitution"
                    ),
                    "description": description,
                },
            )
        )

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

        player_on = max(
            compatible_bench,
            key=lambda player: player.form_stat + (player.stamina * 0.25),
        )
        manager_name = manager.get("full_name", "The manager")
        description = (
            f"{manager_name} takes off {player_off.full_name} because their "
            f"stamina has dropped to {player_off.stamina:.1f}. "
            f"{player_on.full_name} comes on to replace them."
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
                improvement = player_on.form_stat - player_off.form_stat
                if improvement >= (1.5 - min(tactical_awareness, 10.0) * 0.08):
                    candidates.append((improvement, player_off, player_on))

        if not candidates:
            return

        improvement, player_off, player_on = max(candidates, key=lambda item: item[0])
        cls.squad.__dict__["tactical_sub_used"] = True
        manager_name = manager.get("full_name", "The manager")
        description = (
            f"{manager_name} makes a tactical change, replacing "
            f"{player_off.full_name} with {player_on.full_name}. "
            f"The substitute's current form rating ({player_on.form_stat:.1f}) "
            f"is stronger than {player_off.full_name}'s ({player_off.form_stat:.1f}), "
            f"giving {manager.get('club', 'the team')} a fresh option without "
            f"waiting for fatigue to become a factor."
        )
        cls._make_substitution(
            players, player_off, player_on, "tactical", description
        )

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

    def review_lineup_midfielders(cls):
        return [*cls.squad.midfield]

    def review_lineup_defenders(cls):
        return [*cls.squad.defence]
