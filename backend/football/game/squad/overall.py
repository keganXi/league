import statistics

# schema
from game.schema.player_schema import Player 

# models
from players.models import PositionChoices


def overall(**kwargs: Player) -> float:
    position = kwargs["position"]
    if position in [PositionChoices.CB]:
        return round(statistics.mean([
            kwargs["tackling"], kwargs["positioning"],
            kwargs["interceptions"], kwargs["physicality"]
        ]), 1)
    elif position in [PositionChoices.RB, PositionChoices.LB]:
        return round(statistics.mean([
            kwargs["tackling"], kwargs["positioning"], kwargs["crossing"],
            kwargs["interceptions"], kwargs["passing"],
            kwargs["speed"]
        ]), 1)
    elif position in [PositionChoices.CDM]:
        return round(statistics.mean([
            kwargs["positioning"], kwargs["interceptions"], kwargs["passing"],
            kwargs["physicality"]
        ]), 1)
    elif position in [PositionChoices.CM, PositionChoices.CAM]:
        return round(statistics.mean([
            kwargs["positioning"],
            kwargs["passing"], kwargs["vision"]
        ]), 1)
    elif position in [PositionChoices.GK]:
        return round(statistics.mean([
            kwargs["gk"], kwargs["positioning"]
        ]), 1)
    elif position in [PositionChoices.LM, PositionChoices.RM, PositionChoices.LW, PositionChoices.RW]:
        return round(statistics.mean([
            kwargs["positioning"], kwargs["shooting"], kwargs["speed"],
            kwargs["dribbling"], kwargs["passing"], kwargs["crossing"]
        ]), 1)
    elif position in [PositionChoices.ST]:
        return round(statistics.mean([
            kwargs["shooting"], kwargs["positioning"], kwargs["finishing"]
        ]), 1)