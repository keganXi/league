
import random
from game.schema.match_schema import PlayerMatchStats


class Commentary:


    def __init__(self, player_a: PlayerMatchStats, player_b: PlayerMatchStats):
        self.player_a = player_a 
        self.player_b = player_b


    def dribble_text(self):
        options = [
            f"{self.player_a.full_name} get's away from {self.player_b.full_name}",
            f"Quick feet from {self.player_a.full_name}",
            f"{self.player_b.full_name} fails to get the ball from {self.player_a.full_name}",
            f"{self.player_a.full_name} dribbles past {self.player_b.full_name}"
        ]
        random.shuffle(options)
        return options[0]


    def shoot_text(self):
        options = [
            f"{self.player_a.full_name} get's the shot away!",
            f"Wonderful strike from {self.player_a.full_name}"
        ]
        random.shuffle(options)
        return options[0]


    def tackle_text(self):
        options = [
            f"{self.player_a.full_name} gets dispossessed by {self.player_b.full_name}",
            f"Great tackle from {self.player_b.full_name}!",
            f"Top class from {self.player_b.full_name}!",
        ] 
        random.shuffle(options)
        return options[0]
    

    def pass_text(self):
        options = [
            f"{self.player_b.full_name} fails to intercept the pass from {self.player_a.full_name}",
            f"Nice pass from {self.player_a.full_name}",
        ] 
        random.shuffle(options)
        return options[0]


    def cross_text(self):
        options = [
            f"{self.player_a.full_name} get's the cross in the box....",
            f"EARLY CROSS FROM {self.player_a.full_name.upper()}",
            f"THE CUT BACK FROM {self.player_a.full_name.upper()}"
        ] 
        random.shuffle(options)
        return options[0] 


    def through_text(self):
        options = [
            f"SENSATIONAL BALL FROM {self.player_a.full_name.upper()}!",
            f"{self.player_a.full_name} get's the ball through...",
            f"NOW THAT'S JUST EXQUISITE FROM {self.player_a.full_name.upper()}!"
        ]  
        random.shuffle(options)
        return options[0]


    def intercept_text(self):
        options = [
            f"Good interception from {self.player_b.full_name}",
            f"{self.player_b.full_name} beats him to it",
        ]  
        random.shuffle(options)
        return options[0]


    def goal_text(self, assist_by: PlayerMatchStats=None, is_assist=False):
        if is_assist is True:
            options = [
                f"{self.player_a.full_name.upper()} get's on the end of it.... GOAL!!!",
                f"GOAL!!! Great Assist from {assist_by.full_name} and better finish from {self.player_a.full_name}",
            ]  
            random.shuffle(options)
            return options[0]
            
        options = [
            f"GOAL!!! {self.player_a.full_name.upper()}",
            f"GOAL!!! {self.player_a.full_name} tucks it in beautifuly",
        ]
        random.shuffle(options)
        return options[0]
    