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

    def _stamina(cls, players: List[PlayerMatchStats]):
        completed = {
            name
            for change in cls.squad.sub_changes
            for name in (change.on, change.off)
        }
        available_pitch = [
            player for player in players if player.full_name not in completed
        ]
        available_bench = [
            player for player in cls.squad.subs if player.full_name not in completed
        ]
        if not available_pitch or not available_bench:
            return

        manager = getattr(cls.squad, "manager", {}) or {}
        game_management = float(manager.get("game_management", 5.0))
        tactical_awareness = float(manager.get("tactical_awareness", 5.0))
        influence = float(manager.get("influence", 5.0))

        # Better game managers recognise fatigue earlier; influence modestly
        # increases the likelihood of acting on that information.
        fatigue_threshold = 2.5 + (game_management * 0.08) + (influence * 0.04)
        fatigued = [
            player for player in available_pitch
            if player.stamina < fatigue_threshold
        ]
        if not fatigued:
            return

        player_off = min(fatigued, key=lambda player: player.stamina)
        compatible_bench = [
            player for player in available_bench
            if (
                player.position == player_off.position
                or player.position in player_off.alt_position
                or player_off.position in player.alt_position
            )
        ]
        if not compatible_bench:
            return

        # Tactical awareness favours a like-for-like positional replacement;
        # form and remaining stamina help select the best available option.
        def replacement_score(player):
            exact_position = player.position == player_off.position
            positional_bonus = tactical_awareness * (0.15 if exact_position else 0.05)
            return player.form_stat + (player.stamina * 0.25) + positional_bonus

        player_on = max(compatible_bench, key=replacement_score)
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

        manager_name = manager.get("full_name", "The manager")
        club_name = manager.get("club", "their side")
        reason = (
            f"{manager_name} replaces {player_off.full_name} with "
            f"{player_on.full_name}. The change addresses fatigue while "
            f"bringing on a better-suited available option for {club_name}."
        )
        cls.match.timeline.append(
            Timeline(
                commentary=f"Sub: {player_on.full_name} on | {player_off.full_name} off",
                min=minute,
                manager_event={
                    "manager_name": manager_name,
                    "manager_image": manager.get("image", ""),
                    "club": club_name,
                    "title": "Manager makes a change",
                    "description": reason,
                },
            )
        )

    def rest(cls):
        if cls._limit_check():
            return
        sub_position = random.choices(
            [cls.squad.defence, cls.squad.midfield, cls.squad.attack],
            weights=[20, 35, 45],
        )[0]
        cls._stamina(sub_position)

    def review_lineup_midfielders(cls):
        return [*cls.squad.midfield]

    def review_lineup_defenders(cls):
        return [*cls.squad.defence]
