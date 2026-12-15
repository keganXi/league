from dataclasses import dataclass

# schema
from game.schema.match_schema import PlayerMatchStats, PlayerAction



@dataclass
class PlayerAttributes:
    player: PlayerMatchStats


    def _decrease_attribute(cls):
        decrease_by=0
        if (cls.player.stamina > 5.0) and (cls.player.stamina < 6.0):
            decrease_by=0.1

        elif (cls.player.stamina > 4.0) and (cls.player.stamina < 5.0):
            decrease_by=0.2

        elif (cls.player.stamina > 2.0) and (cls.player.stamina < 4.0):
            decrease_by=0.25
        
        elif cls.player.stamina < 2.0:
            decrease_by=0.4

        cls.player.__dict__.update({
            "positioning": cls.player.positioning-decrease_by,
            "passing": cls.player.passing-decrease_by,
            "dribbling": cls.player.dribbling-decrease_by,
            "speed": cls.player.speed-decrease_by,
            "shooting": cls.player.shooting-decrease_by,
            "tackling": cls.player.tackling-decrease_by,
            "interceptions": cls.player.interceptions-decrease_by,
            "vision": cls.player.vision-decrease_by,
            "physicality": cls.player.physicality-decrease_by,
            "finishing": cls.player.finishing-decrease_by,
        })


    def match_stamina(cls):
        """
            NOTE:
                reduce player stamina.
        """
        subtract = (cls.player.stamina / cls.player.fitness) / 2.7 # the lower the less stamina
        cls.player.__dict__.update({"stamina": round(cls.player.stamina-subtract, 1)})
        cls._decrease_attribute() # player fatigue

        