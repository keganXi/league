from types import SimpleNamespace

from django.test import SimpleTestCase

from players.scouting import _fee, _potential_proxy, _role_overall


class Rating:
    def __init__(self, value):
        self.value = value

    def overall(self):
        return self.value


def player_with(**attributes):
    defaults = {
        "gk": 5, "passing": 5, "control": 5, "vision": 5,
        "positioning": 5, "dribbling": 5, "shooting": 5,
        "finishing": 5, "heading": 5, "interceptions": 5,
        "tackling": 5, "speed": 5, "fitness": 5, "stamina": 5,
        "crossing": 5, "physicality": 5,
    }
    defaults.update(attributes)
    return SimpleNamespace(**{key: Rating(value) for key, value in defaults.items()})


class ScoutingScoringTests(SimpleTestCase):
    def test_striker_fit_prioritises_finishing_over_passing(self):
        finisher = player_with(finishing=9, shooting=8, positioning=8)
        passer = player_with(finishing=5, shooting=5, positioning=5, passing=10)

        self.assertGreater(
            _role_overall(finisher, "ST"),
            _role_overall(passer, "ST"),
        )

    def test_back_three_manager_values_wingback_attributes(self):
        player = player_with(
            stamina=9, speed=9, crossing=9, dribbling=8,
            positioning=5, tackling=5, passing=5,
        )
        back_three = SimpleNamespace(formation=343)
        back_four = SimpleNamespace(formation=433)

        self.assertGreater(
            _role_overall(player, "RB", back_three),
            _role_overall(player, "RB", back_four),
        )

    def test_young_player_receives_larger_development_projection(self):
        manager = SimpleNamespace(player_development=Rating(8))
        young = SimpleNamespace(age=2006)
        veteran = SimpleNamespace(age=1994)

        self.assertGreater(
            _potential_proxy(young, 7.0, manager, 2026),
            _potential_proxy(veteran, 7.0, manager, 2026),
        )

    def test_form_changes_estimated_transfer_fee(self):
        player = SimpleNamespace(value=50_000_000, transfer_status="Transfer Listed")

        self.assertGreater(_fee(player, 9.0), _fee(player, 6.5))
        self.assertLess(_fee(player, 5.5), _fee(player, 6.5))

    def test_not_for_sale_status_adds_existing_twenty_million_premium(self):
        player = SimpleNamespace(value=50_000_000, transfer_status="Not For Sale")

        self.assertEqual(_fee(player, 6.5), 70_000_000)
