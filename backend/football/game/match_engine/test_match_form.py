import unittest
from types import SimpleNamespace

from game.match_engine.match_form import MatchForm


def player(position, rating=6.8):
    return SimpleNamespace(position=position, match_position=position, form_stat=rating)


class MatchFormRatingTests(unittest.TestCase):
    def test_rating_is_capped_at_ten_and_floored_at_zero(self):
        target = player("CB", 9.95)
        MatchForm._adjust_form(target, 1.0)
        self.assertEqual(target.form_stat, 10.0)
        MatchForm._adjust_form(target, -20.0)
        self.assertEqual(target.form_stat, 0.0)

    def test_centre_back_gets_more_credit_for_tackles_than_striker(self):
        centre_back, striker = player("CB"), player("ST")
        MatchForm.reward_tackle(centre_back)
        MatchForm.reward_tackle(striker)
        self.assertGreater(centre_back.form_stat, striker.form_stat)

    def test_centre_back_gets_more_credit_for_interceptions_than_winger(self):
        centre_back, winger = player("CB"), player("LW")
        MatchForm.reward_interception(centre_back)
        MatchForm.reward_interception(winger)
        self.assertGreater(centre_back.form_stat, winger.form_stat)

    def test_repeated_tackles_have_diminishing_returns(self):
        centre_back = player("CB")
        rewards = []
        for _ in range(8):
            before = centre_back.form_stat
            MatchForm.reward_tackle(centre_back)
            rewards.append(centre_back.form_stat - before)
        self.assertAlmostEqual(rewards[0], 0.045)
        self.assertAlmostEqual(rewards[3], 0.023)
        self.assertAlmostEqual(rewards[6], 0.009)

    def test_repeated_interceptions_have_diminishing_returns(self):
        centre_back = player("CB")
        rewards = []
        for _ in range(8):
            before = centre_back.form_stat
            MatchForm.reward_interception(centre_back)
            rewards.append(centre_back.form_stat - before)
        self.assertAlmostEqual(rewards[0], 0.05)
        self.assertAlmostEqual(rewards[3], 0.025)
        self.assertAlmostEqual(rewards[6], 0.01)

    def test_successful_passes_do_not_overinflate_form(self):
        centre_back = player("CB")
        form = MatchForm(centre_back, player("ST"))
        for _ in range(50):
            form.passed()
        self.assertGreater(centre_back.form_stat, 6.8)
        self.assertLess(centre_back.form_stat, 7.3)

    def test_beaten_defender_loses_form_when_attacker_completes_dribble(self):
        attacker, centre_back = player("ST"), player("CB")
        MatchForm(attacker, centre_back).dribbling()
        self.assertLess(centre_back.form_stat, 6.8)
        self.assertAlmostEqual(centre_back.form_stat, 6.775)
        self.assertGreater(attacker.form_stat, 6.8)

    def test_goal_rewards_scorer_without_setting_an_artificial_nine(self):
        striker, goalkeeper = player("ST"), player("GK")
        MatchForm(striker, goalkeeper).scored()
        self.assertAlmostEqual(striker.form_stat, 7.318, places=3)
        self.assertAlmostEqual(goalkeeper.form_stat, 6.68, places=3)


    def test_positive_form_gains_are_boosted_for_non_centre_backs_only(self):
        striker, centre_back = player("ST"), player("CB")
        MatchForm(striker, player("GK")).scored()
        MatchForm(centre_back, player("GK")).scored()
        self.assertAlmostEqual(striker.form_stat, 7.318, places=3)
        self.assertAlmostEqual(centre_back.form_stat, 7.25, places=3)

    def test_assist_is_rewarded_but_not_overweighted(self):
        creator = player("CAM")
        MatchForm(player("ST"), player("GK")).assist(creator)
        self.assertAlmostEqual(creator.form_stat, 7.122, places=3)

    def test_shots_on_target_and_saves_reward_the_correct_roles(self):
        striker, goalkeeper = player("ST"), player("GK")
        form = MatchForm(striker, goalkeeper)
        form.shot_on_target()
        form.saved()
        self.assertGreater(striker.form_stat, 6.8)
        self.assertGreater(goalkeeper.form_stat, 6.8)


if __name__ == "__main__":
    unittest.main()
