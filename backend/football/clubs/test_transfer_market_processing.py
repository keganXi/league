from unittest.mock import Mock, patch

from django.test import SimpleTestCase

from clubs.views import (
    _process_completed_market_round,
    _process_completed_preseason_market_round,
)


class CompletedMarketRoundTests(SimpleTestCase):
    @patch("clubs.views.process_due_transfer_instalments")
    @patch("clubs.views.process_career_transfer_market_interest")
    @patch("clubs.views.process_career_loan_market_interest")
    @patch("clubs.views.process_ai_loan_market")
    @patch("clubs.views.process_ai_transfer_market")
    def test_runs_all_transfer_and_loan_processors(
        self,
        ai_transfer,
        ai_loan,
        career_loan_interest,
        career_transfer_interest,
        instalments,
    ):
        _process_completed_market_round(2026, "Premier League", 3)

        for processor in (
            ai_transfer,
            ai_loan,
            career_loan_interest,
            career_transfer_interest,
        ):
            processor.assert_called_once_with(2026, "Premier League", 3)
        instalments.assert_not_called()

    @patch("clubs.views.process_due_transfer_instalments")
    @patch("clubs.views.process_career_transfer_market_interest")
    @patch("clubs.views.process_career_loan_market_interest")
    @patch("clubs.views.process_ai_loan_market")
    @patch("clubs.views.process_ai_transfer_market")
    def test_processes_due_instalments_at_summer_window(
        self,
        ai_transfer,
        ai_loan,
        career_loan_interest,
        career_transfer_interest,
        instalments,
    ):
        _process_completed_market_round(2027, "Premier League", 1)

        instalments.assert_called_once_with(2027)

    @patch("clubs.views.process_career_transfer_market_interest")
    @patch("clubs.views.process_career_loan_market_interest")
    @patch("clubs.views.process_ai_loan_market")
    @patch("clubs.views.process_ai_transfer_market", side_effect=RuntimeError("market unavailable"))
    def test_one_processor_failure_does_not_skip_other_markets(
        self,
        ai_transfer,
        ai_loan,
        career_loan_interest,
        career_transfer_interest,
    ):
        _process_completed_market_round(2026, "Premier League", 3)

        ai_transfer.assert_called_once()
        ai_loan.assert_called_once_with(2026, "Premier League", 3)
        career_loan_interest.assert_called_once_with(2026, "Premier League", 3)
        career_transfer_interest.assert_called_once_with(2026, "Premier League", 3)


class CompletedPreSeasonMarketRoundTests(SimpleTestCase):
    @patch("clubs.views.process_career_transfer_market_interest")
    @patch("clubs.views.process_career_loan_market_interest")
    @patch("clubs.views.process_ai_loan_market")
    @patch("clubs.views.process_ai_transfer_market")
    @patch("clubs.views.Club.objects.exclude")
    @patch("clubs.views.SeasonFixture.objects.filter")
    def test_runs_all_playable_leagues_after_all_cup_fixtures_finish(
        self,
        fixture_filter,
        club_exclude,
        ai_transfer,
        ai_loan,
        career_loan,
        career_transfer,
    ):
        cup_fixtures = Mock()
        cup_fixtures.exists.return_value = True
        cup_fixtures.filter.return_value.exists.return_value = False
        fixture_filter.return_value = cup_fixtures
        club_exclude.return_value.values_list.return_value.distinct.return_value = [
            "Premier League", "La Liga"
        ]

        _process_completed_preseason_market_round(2026, 2)

        for processor in (ai_transfer, ai_loan, career_loan, career_transfer):
            self.assertEqual(processor.call_count, 2)
            processor.assert_any_call(
                2026, "Premier League", 2, allow_preseason=True
            )
            processor.assert_any_call(
                2026, "La Liga", 2, allow_preseason=True
            )

    @patch("clubs.views.process_career_transfer_market_interest")
    @patch("clubs.views.process_career_loan_market_interest")
    @patch("clubs.views.process_ai_loan_market")
    @patch("clubs.views.process_ai_transfer_market")
    @patch("clubs.views.Club.objects.exclude")
    @patch("clubs.views.SeasonFixture.objects.filter")
    def test_waits_until_every_active_cup_fixture_in_round_is_played(
        self,
        fixture_filter,
        club_exclude,
        ai_transfer,
        ai_loan,
        career_loan,
        career_transfer,
    ):
        cup_fixtures = Mock()
        cup_fixtures.exists.return_value = True
        cup_fixtures.filter.return_value.exists.return_value = True
        fixture_filter.return_value = cup_fixtures

        _process_completed_preseason_market_round(2026, 1)

        club_exclude.assert_not_called()
        for processor in (ai_transfer, ai_loan, career_loan, career_transfer):
            processor.assert_not_called()
