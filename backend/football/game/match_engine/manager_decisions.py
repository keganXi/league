from game.schema.match_schema import Match, Squad, Timeline


class ManagerDecisionEngine:
    """Reviews match state and applies manager instructions to a squad."""

    REVIEW_INTERVAL = 10.0

    @staticmethod
    def _score_difference(squad, match):
        manager = getattr(squad, "manager", {}) or {}
        club = str(manager.get("club", ""))
        if club == str(match.stats.home.name):
            return match.scoreboard.home_score - match.scoreboard.away_score
        if club == str(match.stats.away.name):
            return match.scoreboard.away_score - match.scoreboard.home_score
        return 0

    @classmethod
    def review(cls, squad: Squad, opponent: Squad, match: Match, minute: float):
        manager = getattr(squad, "manager", {}) or {}
        if not manager:
            return
        last_review = float(squad.__dict__.get("_manager_last_review_minute", 0.0))
        if minute < 35 or minute - last_review < cls.REVIEW_INTERVAL:
            return

        squad.__dict__["_manager_last_review_minute"] = minute
        awareness = max(0.0, min(10.0, float(manager.get("tactical_awareness", 5.0))))
        game_management = max(0.0, min(10.0, float(manager.get("game_management", 5.0))))
        score_difference = cls._score_difference(squad, match)
        attacking_minute = 62.0 - (game_management * 0.8)
        protecting_minute = 76.0 - (game_management * 0.6)

        if score_difference < 0 and minute >= attacking_minute:
            instruction, title = "attacking", "Pushing for a goal"
            description = (
                f"{manager.get('full_name', 'The manager')} asks the team to take "
                "more attacking risks and look for quicker routes into the final third."
            )
        elif score_difference > 0 and minute >= protecting_minute:
            instruction, title = "protect_lead", "Protecting the lead"
            description = (
                f"{manager.get('full_name', 'The manager')} asks the team to keep "
                "the ball more carefully and reduce unnecessary attacking risks."
            )
        elif minute >= 55 and awareness >= 4.0:
            instruction, title = "creative", "Looking for more creativity"
            description = (
                f"{manager.get('full_name', 'The manager')} asks the team to be more "
                "ambitious with forward passing and look for runners between the lines."
            )
        else:
            instruction, title, description = "balanced", "", ""

        current = squad.__dict__.get("tactical_instruction", "balanced")
        if instruction == current:
            return
        squad.__dict__["tactical_instruction"] = instruction
        if not title:
            return

        match.timeline.append(
            Timeline(
                min=round(minute, 1),
                commentary=description,
                manager_event={
                    "manager_name": manager.get("full_name", "The manager"),
                    "manager_image": manager.get("image", ""),
                    "club": manager.get("club", ""),
                    "reason_type": "tactical",
                    "event_type": "TACTICAL_INSTRUCTION",
                    "instruction": instruction,
                    "title": title,
                    "description": description,
                },
            )
        )
