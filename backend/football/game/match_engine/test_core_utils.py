import unittest
from types import SimpleNamespace

from game.match_engine.core_utils import find_position, search_by_position


class SafePositionLookupTests(unittest.TestCase):
    def test_find_position_returns_empty_list_for_missing_position(self):
        self.assertEqual(find_position(None), [])

    def test_receiver_lookup_falls_back_when_requested_position_is_missing(self):
        player = SimpleNamespace(
            id="player-1",
            full_name="Available Player",
            match_position=None,
        )
        self.assertIs(search_by_position([player], None), player)


if __name__ == "__main__":
    unittest.main()
