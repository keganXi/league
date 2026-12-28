from collections import Counter
from types import SimpleNamespace

from django.test import SimpleTestCase

from clubs.champions_league import (
    LEAGUE_PHASE_FIXTURE_COUNT,
    LEAGUE_PHASE_MATCHES_PER_CLUB,
    _build_rounds,
    _orient_rounds,
)


class ChampionsLeagueScheduleTests(SimpleTestCase):
    def test_fifteen_clubs_receive_eight_unique_opponents(self):
        clubs = [SimpleNamespace(pk=club_id) for club_id in range(1, 16)]
        rounds = _build_rounds(clubs, 2026)

        self.assertEqual(len(rounds), 9)
        self.assertEqual([len(matchday) for matchday in rounds], [7, 7, 7, 7, 7, 7, 7, 7, 4])
        self.assertEqual(sum(len(matchday) for matchday in rounds), LEAGUE_PHASE_FIXTURE_COUNT)

        appearances = Counter()
        opponents = {club.pk: set() for club in clubs}
        for matchday in rounds:
            matchday_clubs = set()
            for home, away in matchday:
                self.assertNotIn(home.pk, matchday_clubs)
                self.assertNotIn(away.pk, matchday_clubs)
                matchday_clubs.update((home.pk, away.pk))
                appearances[home.pk] += 1
                appearances[away.pk] += 1
                opponents[home.pk].add(away.pk)
                opponents[away.pk].add(home.pk)

        for club in clubs:
            self.assertEqual(appearances[club.pk], LEAGUE_PHASE_MATCHES_PER_CLUB)
            self.assertEqual(len(opponents[club.pk]), LEAGUE_PHASE_MATCHES_PER_CLUB)

    def test_every_club_has_four_home_and_four_away_matches(self):
        clubs = [SimpleNamespace(pk=club_id) for club_id in range(1, 16)]
        rounds = _build_rounds(clubs, 2026)
        oriented_rounds = _orient_rounds(rounds)
        home_counts = Counter()
        away_counts = Counter()

        for matchday in oriented_rounds:
            for home_id, away_id in matchday:
                home_counts[home_id] += 1
                away_counts[away_id] += 1

        for club in clubs:
            self.assertEqual(home_counts[club.pk], 4)
            self.assertEqual(away_counts[club.pk], 4)
