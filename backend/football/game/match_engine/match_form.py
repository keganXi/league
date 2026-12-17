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
            cls.player_a.__dict__.update(
                {"form_stat": round(cls.player_a.form_stat + 0.1, 1)}
            )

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
            cls.player_b.__dict__.update(
                {"form_stat": round(cls.player_b.form_stat - 0.1, 1)}
            )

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
            cls.player_a.__dict__.update(
                {"form_stat": round(cls.player_a.form_stat + 0.3, 1)}
            )

        else:
            cls.player_a.__dict__.update(
                {"form_stat": round(cls.player_a.form_stat + 0.1, 1)}
            )

        cls.player_b.__dict__.update(
            {"form_stat": round(cls.player_a.form_stat - 0.1, 1)}
        )

    def intercepted(cls):
        # Increase form
        if cls.player_b.position in [
            PositionChoices.CB,
            PositionChoices.RB,
            PositionChoices.LB,
            PositionChoices.CDM,
            PositionChoices.CM,
        ]:
            cls.player_b.__dict__.update(
                {"form_stat": round(cls.player_b.form_stat + 0.1, 1)}
            )

        # Decrease form
        if cls.player_a.position in [
            PositionChoices.CDM,
            PositionChoices.LB,
            PositionChoices.RB,
        ]:
            cls.player_a.__dict__.update(
                {"form_stat": round(cls.player_a.form_stat - 0.1, 1)}
            )

    def dribbling(cls):
        # Increase form
        if cls.player_a.position in [
            PositionChoices.LW,
            PositionChoices.RW,
            PositionChoices.RM,
            PositionChoices.LM,
            PositionChoices.ST,
        ]:
            cls.player_a.__dict__.update(
                {"form_stat": round(cls.player_a.form_stat + 0.4, 1)}
            )

        elif cls.player_a.position in [PositionChoices.CAM, PositionChoices.CM]:
            cls.player_a.__dict__.update(
                {"form_stat": round(cls.player_a.form_stat + 0.2, 1)}
            )

        elif cls.player_a.position in [
            PositionChoices.CDM,
            PositionChoices.RB,
            PositionChoices.LB,
        ]:
            cls.player_a.__dict__.update(
                {"form_stat": round(cls.player_a.form_stat + 0.1, 1)}
            )

        # Decrease form
        if cls.player_b.position in [
            PositionChoices.CDM,
            PositionChoices.CB,
            PositionChoices.LB,
            PositionChoices.RB,
        ]:
            cls.player_b.__dict__.update(
                {"form_stat": round(cls.player_b.form_stat - 0.1, 1)}
            )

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
            cls.player_b.__dict__.update(
                {"form_stat": round(cls.player_b.form_stat + 0.1, 1)}
            )

        elif cls.player_b.position in [
            PositionChoices.CB,
            PositionChoices.RB,
            PositionChoices.LB,
            PositionChoices.CM,
            PositionChoices.CDM,
        ]:
            cls.player_b.__dict__.update(
                {"form_stat": round(cls.player_b.form_stat + 0.2, 1)}
            )

        # Decrease form
        if cls.player_a.position in [
            PositionChoices.CDM,
            PositionChoices.CB,
            PositionChoices.LB,
            PositionChoices.RB,
        ]:
            cls.player_a.__dict__.update(
                {"form_stat": round(cls.player_a.form_stat - 0.1, 1)}
            )

    def scored(cls):
        # Increase form
        cls.player_a.__dict__.update({"form_stat": 9.0})

        # Decrease form
        cls.player_b.__dict__.update(
            {"form_stat": round(cls.player_b.form_stat - 0.2, 1)}
        )

    def saved(cls):
        # Increase form
        cls.player_b.__dict__.update(
            {"form_stat": round(cls.player_b.form_stat + 0.1, 1)}
        )

        # Decrease form
        cls.player_a.__dict__.update(
            {"form_stat": round(cls.player_a.form_stat - 0.1, 1)}
        )

    def assist(cls, assist: PlayerMatchStats):
        assist.__dict__.update({"form_stat": round(assist.form_stat + 0.7, 1)})
