import unittest
from types import SimpleNamespace

from game.match_engine.match_form import MatchForm


class MatchFormCapTests(unittest.TestCase):
    def test_positive_form_change_is_capped_at_ten(self):
        player = SimpleNamespace(form_stat=9.8)

        MatchForm._adjust_form(player, 0.7)

        self.assertEqual(player.form_stat, 10.0)

    def test_form_at_ten_stays_at_ten_after_another_positive_change(self):
        player = SimpleNamespace(form_stat=10.0)

        MatchForm._adjust_form(player, 0.4)

        self.assertEqual(player.form_stat, 10.0)

    def test_negative_form_change_still_reduces_form(self):
        player = SimpleNamespace(form_stat=9.8)

        MatchForm._adjust_form(player, -0.2)

        self.assertEqual(player.form_stat, 9.6)


if __name__ == "__main__":
    unittest.main()
