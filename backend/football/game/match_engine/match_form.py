from dataclasses import dataclass
from turtle import position

# schema
from game.schema.match_schema import PlayerMatchStats

# models
from players.models import PositionChoices


@dataclass
class MatchForm:
    player_a: PlayerMatchStats
    player_b: PlayerMatchStats

    @staticmethod
    def _set_form(player: PlayerMatchStats, value: float):
        """Keep the live match form rating within its 10.0 ceiling."""
        player.__dict__["form_stat"] = min(10.0, round(float(value), 1))

    @classmethod
    def _adjust_form(cls, player: PlayerMatchStats, change: float):
        cls._set_form(player, player.form_stat + change)

    def passed(cls):
        # Increase form
        if cls.player_a.position in [
            PositionChoices.CB,
            PositionChoices.RB,
            PositionChoices.LB,
            PositionChoices.CDM,
            PositionChoices.CM,
            PositionChoices.CAM,
            PositionChoices.RW,
            PositionChoices.LW,
            PositionChoices.ST,
        ]:
            cls._adjust_form(cls.player_a, +0.1)

        if cls.player_b.position in [
            PositionChoices.CB,
            PositionChoices.RB,
            PositionChoices.LB,
            PositionChoices.CDM,
            PositionChoices.CM,
            PositionChoices.RW,
            PositionChoices.LW,
            PositionChoices.CAM,
        ]:
            cls._adjust_form(cls.player_b, -0.1)

    def key_pass(cls):
        if cls.player_a.position in [
            PositionChoices.CM,
            PositionChoices.CAM,
            PositionChoices.LW,
            PositionChoices.RW,
            PositionChoices.ST,
            PositionChoices.LB,
            PositionChoices.RB,
        ]:
            cls._adjust_form(cls.player_a, +0.3)

        else:
            cls._adjust_form(cls.player_a, +0.1)

        cls._set_form(cls.player_b, cls.player_a.form_stat - 0.1)

    def intercepted(cls):
        # Increase form
        if cls.player_b.position in [
            PositionChoices.CB,
            PositionChoices.RB,
            PositionChoices.LB,
            PositionChoices.CDM,
            PositionChoices.CM,
        ]:
            cls._adjust_form(cls.player_b, +0.1)

        # Decrease form
        if cls.player_a.position in [
            PositionChoices.CDM,
            PositionChoices.LB,
            PositionChoices.RB,
        ]:
            cls._adjust_form(cls.player_a, -0.1)

    def dribbling(cls):
        # Increase form
        if cls.player_a.position in [
            PositionChoices.LW,
            PositionChoices.RW,
            PositionChoices.RM,
            PositionChoices.LM,
            PositionChoices.ST,
        ]:
            cls._adjust_form(cls.player_a, +0.4)

        elif cls.player_a.position in [PositionChoices.CAM, PositionChoices.CM]:
            cls._adjust_form(cls.player_a, +0.2)

        elif cls.player_a.position in [
            PositionChoices.CDM,
            PositionChoices.RB,
            PositionChoices.LB,
        ]:
            cls._adjust_form(cls.player_a, +0.1)

        # Decrease form
        if cls.player_b.position in [
            PositionChoices.CDM,
            PositionChoices.CB,
            PositionChoices.LB,
            PositionChoices.RB,
        ]:
            cls._adjust_form(cls.player_b, -0.1)

    def tackling(cls):
        # Increase form
        if cls.player_b.position in [
            PositionChoices.LW,
            PositionChoices.RW,
            PositionChoices.RM,
            PositionChoices.LM,
            PositionChoices.ST,
            PositionChoices.CAM,
        ]:
            cls._adjust_form(cls.player_b, +0.1)

        elif cls.player_b.position in [
            PositionChoices.CB,
            PositionChoices.RB,
            PositionChoices.LB,
            PositionChoices.CM,
            PositionChoices.CDM,
        ]:
            cls._adjust_form(cls.player_b, +0.2)

        # Decrease form
        if cls.player_a.position in [
            PositionChoices.CDM,
            PositionChoices.CB,
            PositionChoices.LB,
            PositionChoices.RB,
        ]:
            cls._adjust_form(cls.player_a, -0.1)

    def scored(cls):
        # Increase form
        cls._set_form(cls.player_a, 9.0)

        # Decrease form
        cls._adjust_form(cls.player_b, -0.2)

    def saved(cls):
        # Increase form
        cls._adjust_form(cls.player_b, +0.1)

        # Decrease form
        cls._adjust_form(cls.player_a, -0.1)

    def assist(cls, assist: PlayerMatchStats):
        MatchForm._adjust_form(assist, 0.7)
