from unittest.mock import patch

from django.test import SimpleTestCase

from clubs.views import _process_completed_market_round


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
