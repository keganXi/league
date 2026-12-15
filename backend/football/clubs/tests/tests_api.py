import json
from django.urls import reverse
from django.test import TestCase
from rest_framework.test import APITestCase

# models
from clubs.models import LeagueChoices, SeasonFixture 

# tests
from players.tests.tests_models import PlayerTestCase


# Create your tests here.



class FixturesTestCase(PlayerTestCase, APITestCase):


    def setUp(self, *args, **kwargs):
        super(FixturesTestCase, self).setUp(*args, **kwargs)
        url = reverse("create-all-fixtures-api")
        self.res = self.client.get(url) # create's all fixture
        self.wt = SeasonFixture.objects.first().watch_token.token

    def test_create_all_fixtures_api_successful(self):
        self.assertEqual(self.res.status_code, 201)


    def test_season_fixtures_created(self):
        fixture_qs = SeasonFixture.objects.all()
        self.assertEqual(fixture_qs.count(), 380) # check if season fixtures exists (380 = 10 x 38)


    def test_all_fixtures(self):
        url = reverse("all-fixtures-api")
        res = self.client.get(url)
        self.assertEqual(res.status_code, 200)


    def test_fixture_lineup_and_play_api(self): # get fixture lineup and play match (pre match data)
        url = reverse("fixture-lineup-api")
        res = self.client.get(url, data={"watch_token": self.wt})
        pre_match_data = json.dumps(res.json())
        self.assertEqual(res.status_code, 200)
        url = reverse("play-match-api")
        res = self.client.get(url, data={"watch_token": self.wt, "pre_match": pre_match_data})
        self.assertEqual(res.status_code, 200)
        qs = SeasonFixture.objects.filter(played=True, watch_token__expired=True).count()
        self.assertEqual(qs, 10)

        
