from dataclasses import dataclass
from logging import log
import random
from time import sleep
from typing import Dict, List

# models
from players.models import PositionChoices

# schema
from game.schema.match_schema import (
    Match, PlayerMatchStats, Squad, SubChanges, Timeline
)



@dataclass
class Sub:
    squad: Squad
    match: Match
    min: float


    def _limit_check(cls):
        """
            NOTE: check if maximum subs has been reached
        """
        if len(cls.squad.sub_changes) >= 5:
            return True
        else:
            return False


    def _stamina(cls, players: List[PlayerMatchStats]):
        SUBS_COMPLETED = []
        for item in cls.squad.sub_changes:
            SUBS_COMPLETED.append(item.on)
            SUBS_COMPLETED.append(item.off)

        AVAILABLE_PITCH: List[PlayerMatchStats] = []
        for item in players: # iterate through on pitch players & exclude any that were in involved in a substition.
            if item.full_name not in SUBS_COMPLETED:
                AVAILABLE_PITCH.append(item)

        if len(AVAILABLE_PITCH) == 0:
            return

        AVAILABLE_BENCH: List[PlayerMatchStats] = []
        for item in cls.squad.subs: # list of players that are available for substition.
            if item.full_name not in SUBS_COMPLETED:
                AVAILABLE_BENCH.append(item)

        if len(AVAILABLE_BENCH) == 0:
            return

        FROM_PITCH: List[PlayerMatchStats] = []
        for item in AVAILABLE_PITCH: # list of players that are fatigued
            if item.stamina < 3.0:
                FROM_PITCH.append(item)

        if len(FROM_PITCH) == 0:
            return

        FROM_BENCH: List[PlayerMatchStats] = []
        for item in AVAILABLE_BENCH:
            if item.position == FROM_PITCH[0].position:
                FROM_BENCH.append(item)


        player_off = FROM_PITCH[0]
        player_on = next((item for item in FROM_BENCH if item.position == player_off.position), None)
        if player_on is None:
            player_on = next((item for item in FROM_BENCH if item.position in player_off.alt_position), None)
            if player_on is None:
                player_on = next((item for item in FROM_BENCH if player_off.position in item.alt_position), None)
                if player_on is None:
                    return

        # make substition.
        off_idx = next(idx for idx, item in enumerate(players) if item.full_name == player_off.full_name)
        player_on.__dict__.update({"match_position": players[off_idx].match_position})
        players[off_idx] = player_on

        off_idx = next(idx for idx, item in enumerate(cls.squad.subs) if item.full_name == player_on.full_name)
        cls.squad.subs[off_idx] = player_off

        cls.squad.sub_changes.append(SubChanges(**{
            "on": player_on.full_name,
            "off": player_off.full_name,
            "minute": round(cls.min,1 )
        }))
        cls.match.timeline.append(Timeline(**{
            "commentary": f"Sub:\t{player_on.full_name} on | {player_off.full_name} off",
            "min": round(cls.min, 1)
        }))



    def rest(cls):
        sub_position = random.choices(
            [cls.squad.defence, cls.squad.midfield, cls.squad.attack],
            weights=[20, 35, 45])[0]
        if not cls._limit_check():
            cls._stamina(sub_position)


    def review_lineup_midfielders(cls):
        list_of_midfielders = [*cls.squad.midfield]


    def review_lineup_defenders(cls):
        list_of_defenders = [*cls.squad.defence]
