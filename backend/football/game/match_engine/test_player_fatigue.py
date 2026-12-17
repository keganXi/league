import unittest
from types import SimpleNamespace

from game.match_engine.player_utils import (
    PlayerAttributes,
    action_intensity,
    effective_attribute,
    fatigue_penalty,
)


class PlayerFatigueTests(unittest.TestCase):
    def make_player(self, stamina=10.0, fitness=5.0, pressing=0.0):
        return SimpleNamespace(
            stamina=stamina,
            fitness=fitness,
            passing=8.0,
            shooting=8.0,
            speed=8.0,
            manager_pressing_bonus=pressing,
        )

    def test_action_intensity_distinguishes_more_demanding_actions(self):
        self.assertGreater(action_intensity("DRIBBLE"), action_intensity("PASS"))
        self.assertGreater(action_intensity("CROSSING"), action_intensity("PASS"))

    def test_healthy_players_keep_full_attributes(self):
        self.assertEqual(fatigue_penalty(10.0), 0.0)
        self.assertEqual(effective_attribute(self.make_player(), "passing"), 8.0)

    def test_fatigue_penalty_is_gradual_and_reserved_for_low_stamina(self):
        self.assertLess(fatigue_penalty(5.0), 0.1)
        self.assertGreater(fatigue_penalty(3.0), fatigue_penalty(5.0))
        self.assertEqual(fatigue_penalty(0.0), 2.5)

    def test_effective_attribute_does_not_mutate_base_attribute(self):
        player = self.make_player(stamina=2.0)
        adjusted = effective_attribute(player, "shooting")
        self.assertLess(adjusted, 8.0)
        self.assertEqual(player.shooting, 8.0)

    def test_stamina_loss_scales_with_elapsed_simulated_time(self):
        short = self.make_player()
        long = self.make_player()
        PlayerAttributes(short).match_stamina(minute=20.0, activity=0.0)
        PlayerAttributes(long).match_stamina(minute=40.0, activity=0.0)
        short_loss = 10.0 - short.stamina
        long_loss = 10.0 - long.stamina
        self.assertAlmostEqual(long_loss, short_loss * 2.0, places=2)

    def test_fitness_reduces_stamina_consumption(self):
        fit = self.make_player(fitness=10.0)
        less_fit = self.make_player(fitness=2.0)
        PlayerAttributes(fit).match_stamina(minute=30.0, activity=0.0)
        PlayerAttributes(less_fit).match_stamina(minute=30.0, activity=0.0)
        self.assertGreater(fit.stamina, less_fit.stamina)

    def test_pressing_adds_a_controlled_stamina_cost(self):
        standard = self.make_player(pressing=0.0)
        pressing = self.make_player(pressing=0.8)
        PlayerAttributes(standard).match_stamina(minute=30.0)
        PlayerAttributes(pressing).match_stamina(minute=30.0)
        self.assertLess(pressing.stamina, standard.stamina)
        self.assertGreater(pressing.stamina, standard.stamina - 0.5)

    def test_subsequent_updates_only_charge_new_elapsed_time(self):
        player = self.make_player()
        attributes = PlayerAttributes(player)
        attributes.match_stamina(minute=20.0, activity=0.0)
        first_stamina = player.stamina
        attributes.match_stamina(minute=30.0, activity=0.0)
        self.assertAlmostEqual(first_stamina - player.stamina, 0.25, places=2)


if __name__ == "__main__":
    unittest.main()
