from types import SimpleNamespace

from django.test import SimpleTestCase

from utilities.utils import season_year

from players.scouting import MAX_SHORTLIST_SIZE, _consolidate_recommendations, _estimated_upfront, _fee, _is_unattached, _market_valuation, _player_overall, _potential_proxy, _realistic_target, _role_overall, _valuation_adjustments, base_market_value, estimated_potential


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
    def test_shortlist_has_eleven_player_limit(self):
        recommendations = [
            SimpleNamespace(
                player_id=index,
                target_position="ST",
                priority="HIGH",
                fit_score=float(index),
                estimated_fee=10_000_000,
            )
            for index in range(12)
        ]

        selected = _consolidate_recommendations(recommendations)

        self.assertEqual(MAX_SHORTLIST_SIZE, 11)
        self.assertEqual(len(selected), 11)
        self.assertNotIn(0, {item.player_id for item in selected})

    def test_multi_position_player_occupies_one_slot_and_keeps_best_priority(self):
        striker = SimpleNamespace(
            player_id=1, target_position="ST", priority="MEDIUM",
            fit_score=82.0, estimated_fee=40_000_000,
        )
        winger = SimpleNamespace(
            player_id=1, target_position="LW", priority="CRITICAL",
            fit_score=79.0, estimated_fee=40_000_000,
        )

        selected = _consolidate_recommendations([striker, winger])

        self.assertEqual(len(selected), 1)
        self.assertEqual(selected[0].target_position, "ST / LW")
        self.assertEqual(selected[0].priority, "CRITICAL")
        self.assertEqual(selected[0].fit_score, 82.0)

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

    def test_upfront_instalment_is_65_percent_of_market_value(self):
        market_value = 100_000_000
        self.assertEqual(_estimated_upfront(market_value), 65_000_000)
        self.assertEqual(_estimated_upfront(0), 0)

    def test_market_valuation_matches_base_plus_adjustment_and_percentage(self):
        valuation = _market_valuation(8.5, 26, 8.4)
        base = base_market_value(8.5, 26)

        self.assertEqual(valuation["market_value"], int(base * 1.5))
        self.assertEqual(valuation["value_change_amount"], valuation["market_value"] - base)
        self.assertEqual(valuation["value_change_percent"], 50.0)

    def test_market_valuation_clamps_combined_adjustments(self):
        valuation = _market_valuation(9.0, 26, 9.0)
        base = base_market_value(9.0, 26)
        self.assertEqual(valuation["market_value"], int(base * 1.5))
        self.assertEqual(valuation["value_change_percent"], 50.0)

    def test_form_tiers_add_expected_valuation_premiums(self):
        expected = ((7.2, .06), (7.6, .12), (8.0, .18), (8.4, .25))
        for form, premium in expected:
            with self.subTest(form=form):
                self.assertEqual(_valuation_adjustments(form, 6.5)[0], premium)

    def test_base_market_value_uses_ability_age_and_estimated_potential(self):
        young = base_market_value(7.0, 18)
        older = base_market_value(7.0, 27)
        self.assertGreater(young, older)
        self.assertGreater(estimated_potential(7.0, 18), 7.0)
        self.assertEqual(estimated_potential(7.0, 27), 7.0)

    def test_prime_age_players_receive_stronger_market_baseline(self):
        age_24 = base_market_value(7.0, 24)
        age_28 = base_market_value(7.0, 28)
        age_29 = base_market_value(7.0, 29)

        self.assertEqual(age_24, age_28)
        self.assertGreater(age_24, age_29)
        self.assertAlmostEqual(age_28 / age_29, 1.12 / 0.85, places=2)

    def test_same_age_and_overall_produce_same_baseline_independent_of_stored_value(self):
        expensive_record = SimpleNamespace(age=season_year()["start"] - 25, value=90_000_000, transfer_status="Transfer Listed")
        cheap_record = SimpleNamespace(age=season_year()["start"] - 25, value=100_000, transfer_status="Transfer Listed")
        self.assertEqual(_fee(expensive_record, 6.5, 8.0), _fee(cheap_record, 6.5, 8.0))
        self.assertNotEqual(base_market_value(8.0, 25), 0)
        self.assertGreater(base_market_value(6.0, 25), base_market_value(5.0, 25))
        self.assertGreater(base_market_value(5.0, 25), base_market_value(4.0, 25))
        self.assertGreater(base_market_value(8.0, 25), 30_000_000)
        self.assertGreater(base_market_value(9.0, 25), 90_000_000)

    def test_overall_and_form_premiums_are_added_to_derived_base_value(self):
        player = SimpleNamespace(age=season_year()["start"] - 26, value=50_000_000, transfer_status="Transfer Listed")
        base = base_market_value(8.5, 26)

        # 8.4 form (+25%) and 8.5 overall (+25%) yield a 50% total uplift.
        self.assertEqual(_fee(player, 8.4, 8.5), int(base * 1.5))
        self.assertEqual(_fee(player, 6.5, 6.5), base_market_value(6.5, 26))
        self.assertLess(_fee(player, 5.5, 6.5), _fee(player, 6.5, 6.5))

    def test_primary_position_overall_uses_preloaded_role_rating(self):
        player = SimpleNamespace(position="ST")
        self.assertEqual(_player_overall(player, {"ST": 8.1, "LW": 7.4}), 8.1)

    def test_elite_unavailable_player_at_influential_club_is_not_realistic_for_small_club(self):
        seller = SimpleNamespace(influence=9.5)
        buyer = SimpleNamespace(influence=4.5)
        player = SimpleNamespace(
            club=seller,
            transfer_status="Not For Sale",
        )
        profile = {"player": player, "ratings": {"ST": 9.2}, "fee": 80_000_000}

        self.assertFalse(_realistic_target(profile, buyer, 7.0, 20_000_000, "ST"))

    def test_free_agent_status_does_not_make_contracted_player_unattached(self):
        seller = SimpleNamespace(influence=9.5)
        buyer = SimpleNamespace(influence=4.5)
        contracted_player = SimpleNamespace(
            club=seller,
            club_id=123,
            transfer_status="Free Agent",
        )
        free_agent = SimpleNamespace(
            club=None,
            club_id=None,
            transfer_status="Free Agent",
        )

        self.assertFalse(_is_unattached(contracted_player))
        self.assertTrue(_is_unattached(free_agent))
        profile = {"player": contracted_player, "ratings": {"ST": 9.2}, "fee": 10_000_000}
        self.assertFalse(_realistic_target(profile, buyer, 7.0, 20_000_000, "ST"))

    def test_listed_player_can_be_considered_despite_selling_club_influence(self):
        seller = SimpleNamespace(influence=9.5)
        buyer = SimpleNamespace(influence=4.5)
        player = SimpleNamespace(
            club=seller,
            transfer_status="Transfer Listed",
        )
        profile = {"player": player, "ratings": {"ST": 9.2}, "fee": 10_000_000}

        self.assertTrue(_realistic_target(profile, buyer, 7.0, 20_000_000, "ST"))

    def test_listed_player_still_respects_buyers_affordability_ceiling(self):
        seller = SimpleNamespace(influence=9.5)
        buyer = SimpleNamespace(influence=4.5)
        player = SimpleNamespace(
            club=seller,
            transfer_status="Transfer Listed",
        )
        profile = {"player": player, "ratings": {"ST": 8.0}, "fee": 100_000_000}

        self.assertFalse(_realistic_target(profile, buyer, 7.0, 20_000_000, "ST"))

    def test_not_for_sale_status_adds_existing_twenty_million_premium(self):
        player = SimpleNamespace(age=season_year()["start"] - 26, value=50_000_000, transfer_status="Not For Sale")
        expected_base = base_market_value(5.0, 26)

        self.assertEqual(_fee(player, 6.5), expected_base + 20_000_000)
