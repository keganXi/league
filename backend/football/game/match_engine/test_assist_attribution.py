import unittest
from types import SimpleNamespace

from game.match_engine.core_utils import (
    _pending_goal_assist,
    _valid_goal_assist,
    search_by_position,
)
from game.schema.player_schema import PositionChoices


def player(player_id, club="Home FC", name=None, position=PositionChoices.ST):
    return SimpleNamespace(
        id=str(player_id),
        club=club,
        full_name=name or f"Player {player_id}",
        match_position=position,
    )


class GoalAssistAttributionTests(unittest.TestCase):
    def test_valid_teammate_is_accepted(self):
        scorer = player("10")
        assister = player("11")

        self.assertIs(_valid_goal_assist(scorer, assister), assister)

    def test_scorer_cannot_assist_themselves(self):
        scorer = player("10")
        duplicate_scorer = player("10")

        self.assertIsNone(_valid_goal_assist(scorer, duplicate_scorer))

    def test_opponent_cannot_be_credited_with_assist(self):
        scorer = player("10", club="Home FC")
        opponent = player("11", club="Away FC")

        self.assertIsNone(_valid_goal_assist(scorer, opponent))

    def test_missing_player_ids_are_not_credited(self):
        scorer = SimpleNamespace(club="Home FC")
        assister = SimpleNamespace(club="Home FC")

        self.assertIsNone(_valid_goal_assist(scorer, assister))

    def test_pending_assist_resolves_to_teammate(self):
        scorer = player("10")
        assister = player("11")
        side = SimpleNamespace(
            squad=SimpleNamespace(
                attack=[scorer, assister],
                midfield=[],
                defence=[],
                goalkeeper=[],
                subs=[],
            )
        )
        match = SimpleNamespace(stats=SimpleNamespace(home=side, away=side))
        match.__dict__["_pending_assist_player_id"] = "11"

        self.assertIs(_pending_goal_assist(match, scorer), assister)

    def test_pending_assist_rejects_scorer_id(self):
        scorer = player("10")
        side = SimpleNamespace(
            squad=SimpleNamespace(
                attack=[scorer],
                midfield=[],
                defence=[],
                goalkeeper=[],
                subs=[],
            )
        )
        match = SimpleNamespace(stats=SimpleNamespace(home=side, away=side))
        match.__dict__["_pending_assist_player_id"] = "10"

        self.assertIsNone(_pending_goal_assist(match, scorer))

    def test_targeted_through_ball_receiver_cannot_be_creator(self):
        creator = player("10")
        receiver = player("11")

        selected = search_by_position(
            [creator, receiver],
            PositionChoices.ST,
            target_player_id="10",
            exclude_player_id="10",
        )

        self.assertIs(selected, receiver)

    def test_creator_is_not_reintroduced_when_no_receiver_exists(self):
        creator = player("10")

        selected = search_by_position(
            [creator],
            PositionChoices.ST,
            target_player_id="10",
            exclude_player_id="10",
        )

        self.assertIsNone(selected)


if __name__ == "__main__":
    unittest.main()
