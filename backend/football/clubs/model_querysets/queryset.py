from django.db import models
from django.db.models import F, Q, When, Case, Sum, Value


# Create model querysets below.


class SeasonFixtureQuerySet(models.QuerySet):


    def get_fixture(self, watch_token: str):
        """
        NOTE:
            check if watch_token exists.

        @return
            - SeasonFixture instance or None
        """
        if self.filter(watch_token__token=watch_token, watch_token__expired=False).exists():
            return self.filter(watch_token__token=watch_token).annotate(
                        home_image=F("home__image"),
                        away_image=F("away__image")
                    )[0]

        return None


    def gw_fixtures(self, league=None):
        fixtures = self.exclude(league="Friendly").filter(
            played=False,
            watch_token__expired=False,
        )

        if league:
            fixtures = fixtures.filter(league=league)

        return fixtures.annotate(
            home_image=F("home__image"),
            away_image=F("away__image"),
        ).order_by("gw")[:10]
