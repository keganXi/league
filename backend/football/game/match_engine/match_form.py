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
            PositionChoices.LCB,
            PositionChoices.RCB,
            PositionChoices.RB,
            PositionChoices.LB,
            PositionChoices.CDM,
            PositionChoices.RCDM,
            PositionChoices.LCDM,
            PositionChoices.CM,
            PositionChoices.LCM,
            PositionChoices.RCM,
            PositionChoices.CAM,
            PositionChoices.RAM,
            PositionChoices.LAM,
            PositionChoices.RW,
            PositionChoices.LW,
            PositionChoices.LM,
            PositionChoices.RM,
            PositionChoices.ST,
            PositionChoices.LS,
            PositionChoices.RS,
            PositionChoices.LWB,
            PositionChoices.RWB,
        ]:
            cls._adjust_form(cls.player_a, +0.05)

        if cls.player_b.position in [
            PositionChoices.CB,
            PositionChoices.RCB,
            PositionChoices.LCB,
            PositionChoices.RB,
            PositionChoices.LB,
            PositionChoices.CDM,
            PositionChoices.RCDM,
            PositionChoices.LCDM,
            PositionChoices.CM,
            PositionChoices.LCM,
            PositionChoices.RCM,
            PositionChoices.RW,
            PositionChoices.LW,
            PositionChoices.CAM,
            PositionChoices.RAM,
            PositionChoices.LAM,
        ]:
            cls._adjust_form(cls.player_b, -0.05)

    def key_pass(cls):
        if cls.player_a.position in [
            PositionChoices.CM,
            PositionChoices.LAM,
            PositionChoices.LS,
            PositionChoices.RS,
            PositionChoices.RAM,
            PositionChoices.CAM,
            PositionChoices.LCM,
            PositionChoices.RCM,
            PositionChoices.LM,
            PositionChoices.RM,
            PositionChoices.LW,
            PositionChoices.RW,
            PositionChoices.ST,
            PositionChoices.LWB,
            PositionChoices.RWB,
        ]:
            cls._adjust_form(cls.player_a, +0.2)
        else:
            cls._adjust_form(cls.player_a, +0.1)

        cls._set_form(cls.player_b, cls.player_a.form_stat - 0.2)

    def intercepted(cls):
        # Increase form
        if cls.player_b.position in [
            PositionChoices.CB,
            PositionChoices.RCB,
            PositionChoices.LCB,
            PositionChoices.RB,
            PositionChoices.LB,
            PositionChoices.LWB,
            PositionChoices.RWB,
            PositionChoices.CDM,
            PositionChoices.CM,
            PositionChoices.LCM,
            PositionChoices.RCM,
            PositionChoices.RCDM,
            PositionChoices.LCDM,
        ]:
            cls._adjust_form(cls.player_b, +0.1)

        # Decrease form
        if cls.player_a.position in [
            PositionChoices.CDM,
            PositionChoices.RCDM,
            PositionChoices.LCDM,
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
            PositionChoices.LS,
            PositionChoices.RS,
        ]:
            cls._adjust_form(cls.player_a, +0.4)

        elif cls.player_a.position in [
            PositionChoices.CAM,
            PositionChoices.RAM,
            PositionChoices.LAM,
            PositionChoices.CM,
            PositionChoices.RCM,
            PositionChoices.LCM,
            PositionChoices.RWB,
            PositionChoices.LWB,
            ]:
            cls._adjust_form(cls.player_a, +0.2)

        elif cls.player_a.position in [
            PositionChoices.CDM,
            PositionChoices.RCDM,
            PositionChoices.LCDM,
            PositionChoices.RB,
            PositionChoices.LB,
        ]:
            cls._adjust_form(cls.player_a, +0.1)

        # Decrease form
        if cls.player_b.position in [
            PositionChoices.CDM,
            PositionChoices.RCDM,
            PositionChoices.LCDM,
            PositionChoices.CB,
            PositionChoices.LCB,
            PositionChoices.RCB,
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
            PositionChoices.LS,
            PositionChoices.RS,
            PositionChoices.CAM,
            PositionChoices.RAM,
            PositionChoices.LAM,
            PositionChoices.RWB,
            PositionChoices.LWB,
        ]:
            cls._adjust_form(cls.player_b, +0.05)

        elif cls.player_b.position in [
            PositionChoices.RB,
            PositionChoices.LB,
            PositionChoices.CM,
            PositionChoices.LCM,
            PositionChoices.RCM,
            PositionChoices.CDM,
            PositionChoices.RCDM,
            PositionChoices.LCDM,
        ]:
            cls._adjust_form(cls.player_b, +0.1)
        elif cls.player_b.position in [
            PositionChoices.CB,
            PositionChoices.LCB,
            PositionChoices.RCB,
        ]:
            cls._adjust_form(cls.player_b, +0.2)

        # Decrease form
        if cls.player_a.position in [
            PositionChoices.CDM,
            PositionChoices.RCDM,
            PositionChoices.LCDM,
            PositionChoices.CB,
            PositionChoices.LCB,
            PositionChoices.RCB,
            PositionChoices.LB,
            PositionChoices.RB,
        ]:
            cls._adjust_form(cls.player_a, -0.05)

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
