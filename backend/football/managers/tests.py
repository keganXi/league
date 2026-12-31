from django.test import SimpleTestCase
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from managers.views import ManagersAPI

from managers.loan_finance import calculate_loan_fee

from managers.squad_planning import (
    available_squad_players, can_release_player, formation_requirements,
    role_depths, top_two_by_position_ids,
)


class _AlternatePositions:
    def __init__(self, titles=()):
        self.positions = [type("PositionValue", (), {"title": title})() for title in titles]

    def all(self):
        return self.positions


class _Player:
    def __init__(self, pk, position, alternatives=(), transfer_status="Not For Sale"):
        self.pk = pk
        self.position = position
        self.alt_position = _AlternatePositions(alternatives)
        self.transfer_status = transfer_status


class FormationSquadPlanningTests(SimpleTestCase):
    def test_433_requires_four_centre_backs_for_two_deep_cover(self):
        requirements = formation_requirements(433)
        self.assertEqual(requirements["centre_back"], 4)
        self.assertEqual(requirements["full_back"], 4)
        self.assertEqual(requirements["central_midfield"], 6)

    def test_4231_and_352_have_formation_specific_depth(self):
        self.assertEqual(formation_requirements("4-2-3-1")["defensive_midfield"], 4)
        self.assertEqual(formation_requirements(352)["centre_back"], 6)
        self.assertEqual(formation_requirements(352)["striker"], 4)

    def test_players_listed_in_either_market_are_excluded_from_available_depth(self):
        players = [
            _Player(1, "CM"),
            _Player(2, "CM", transfer_status="Transfer Listed"),
            _Player(3, "CM", transfer_status="Loan Listed"),
        ]
        self.assertEqual(
            [player.pk for player in available_squad_players(players)],
            [1],
        )

    def test_fourth_centre_back_is_protected_but_fifth_is_surplus(self):
        requirements = {"centre_back": 4}
        four = [_Player(i, "CB") for i in range(4)]
        five = [_Player(i, "CB") for i in range(5)]
        self.assertFalse(can_release_player(four, four[-1], requirements))
        self.assertTrue(can_release_player(five, five[-1], requirements))

    def test_433_protects_all_six_central_midfielders(self):
        requirements = formation_requirements(433)
        six = [_Player(i, "CM") for i in range(6)]
        seven = [_Player(i, "CM") for i in range(7)]
        self.assertFalse(can_release_player(six, six[-1], requirements))
        self.assertTrue(can_release_player(seven, seven[-1], requirements))

    def test_top_two_highest_rated_players_are_protected_in_each_exact_position(self):
        players = [_Player(i, "CM") for i in range(1, 5)]
        protected = top_two_by_position_ids(
            players,
            {1: 6.1, 2: 7.8, 3: 7.2, 4: 6.5},
        )
        self.assertEqual(protected, {2, 3})

    def test_alternative_positions_do_not_count_towards_primary_position_top_two(self):
        players = [
            _Player(1, "CB", ("CM",)),
            _Player(2, "CM"),
            _Player(3, "CM"),
        ]
        protected = top_two_by_position_ids(players, {1: 8.0, 2: 7.5, 3: 6.0})
        self.assertEqual(protected, {1, 2, 3})

    def test_second_best_st_is_protected_even_when_ls_and_rs_rate_higher(self):
        players = [
            _Player(1, "ST"),
            _Player(2, "ST"),
            _Player(3, "LS"),
            _Player(4, "RS"),
        ]
        protected = top_two_by_position_ids(
            players,
            {1: 86, 2: 82, 3: 90, 4: 88},
        )
        self.assertIn(1, protected)
        self.assertIn(2, protected)
        self.assertNotIn(3, protected)
        self.assertNotIn(4, protected)

    def test_alternate_position_counts_without_double_counting_a_player(self):
        requirements = {"centre_back": 1, "striker": 1}
        versatile = _Player(1, "CB", ("ST",))
        striker = _Player(2, "ST")
        self.assertEqual(
            role_depths([versatile, striker], requirements),
            {"centre_back": 1, "striker": 1},
        )



class LoanFeeCalculationTests(SimpleTestCase):
    @patch("managers.loan_finance._market_valuation", return_value={"market_value": 1_000_000})
    @patch("managers.loan_finance._age", return_value=25)
    def test_fee_uses_duration_and_playing_time_multipliers(self, _age, _valuation):
        fee = calculate_loan_fee(
            player=object(),
            duration_gameweeks=12,
            playing_time="regular",
            overall=7.0,
        )
        self.assertEqual(fee, 57_500)

    @patch("managers.loan_finance._market_valuation", return_value={"market_value": 1_000_000})
    @patch("managers.loan_finance._age", return_value=25)
    def test_prospect_short_loan_is_cheaper_than_full_season_important_role(self, _age, _valuation):
        short_fee = calculate_loan_fee(
            player=object(),
            duration_gameweeks=4,
            playing_time="prospect",
            overall=6.0,
        )
        season_fee = calculate_loan_fee(
            player=object(),
            duration_gameweeks=38,
            playing_time="important",
            overall=6.0,
        )
        self.assertLess(short_fee, season_fee)


class ManagerHonoursLookupTests(SimpleTestCase):
    def test_manager_id_filter_does_not_include_unassigned_managers(self):
        queryset = MagicMock()
        queryset.annotate.return_value = queryset
        view = ManagersAPI()
        view.request = SimpleNamespace(GET={"manager_id": "123"})

        with patch("managers.views.Manager.objects.filter", return_value=queryset) as manager_filter:
            result = view.get_queryset()

        self.assertIs(result, queryset)
        manager_filter.assert_called_once_with(pk="123")

    def test_club_id_filter_is_used_when_no_manager_id_is_supplied(self):
        queryset = MagicMock()
        queryset.annotate.return_value = queryset
        view = ManagersAPI()
        view.request = SimpleNamespace(GET={"club_id": "45"})

        with patch("managers.views.Manager.objects.filter", return_value=queryset) as manager_filter:
            result = view.get_queryset()

        self.assertIs(result, queryset)
        manager_filter.assert_called_once_with(club__pk="45")
