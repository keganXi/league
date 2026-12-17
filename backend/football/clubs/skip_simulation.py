from rest_framework import status
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory
from rest_framework.views import APIView

from clubs.models import LeagueChoices, SeasonFixture
from clubs.views import fixture_lineup_api, play_match_api
from utilities.utils import season_year


class SkipSimulationAPI(APIView):
    """
    Simulate one complete gameweek per request, reusing the normal match
    pipeline so player form, stamina, appearances, stats and scouting updates
    are applied exactly as they are during a regular match.
    """

    def post(self, request, format=None):
        whole_season = bool(request.data.get("whole_season", False))
        try:
            requested_gw = int(request.data.get("through_gw", 0))
        except (TypeError, ValueError):
            return Response(
                {"message": "through_gw must be a valid gameweek number."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        season = season_year()
        season_fixtures = SeasonFixture.objects.filter(
            start=season["start"],
            end=season["end"],
        ).exclude(league=LeagueChoices.FRIENDLY)

        gameweeks = list(
            season_fixtures.values_list("gw", flat=True).distinct().order_by("gw")
        )
        if not gameweeks:
            return Response(
                {"completed": True, "rounds_completed": 0, "total_rounds": 0},
                status=status.HTTP_200_OK,
            )

        target_gw = max(gameweeks) if whole_season else requested_gw
        if target_gw < 1:
            return Response(
                {"message": "Choose a gameweek greater than zero."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        target_rounds = [gw for gw in gameweeks if gw <= target_gw]
        pending = season_fixtures.filter(played=False, gw__lte=target_gw).order_by(
            "gw", "id"
        )
        fixture = pending.first()

        if fixture is None:
            return Response(
                {
                    "completed": True,
                    "through_gw": target_gw,
                    "total_rounds": len(target_rounds),
                },
                status=status.HTTP_200_OK,
            )

        # The existing play endpoint simulates every remaining fixture in the
        # selected gameweek, then the selected fixture itself. Calling its
        # normal lineup + play pipeline avoids a second, divergent sim engine.
        factory = APIRequestFactory()
        token = fixture.watch_token.token
        lineup_request = factory.get(
            "/clubs/fixtures/lineup/", {"watch_token": token}
        )
        lineup_response = fixture_lineup_api(lineup_request)
        if lineup_response.status_code != status.HTTP_200_OK:
            return Response(
                {
                    "message": "Could not prepare the next gameweek.",
                    "detail": getattr(lineup_response, "data", None),
                },
                status=lineup_response.status_code,
            )

        play_request = factory.post(
            "/clubs/fixtures/play/",
            {"pre_match": lineup_response.data, "watch_token": token},
            format="json",
        )
        play_response = play_match_api(play_request)
        if play_response.status_code != status.HTTP_200_OK:
            return Response(
                {
                    "message": "The gameweek simulation failed.",
                    "detail": getattr(play_response, "data", None),
                    "gameweek": fixture.gw,
                },
                status=play_response.status_code,
            )

        return Response(
            {
                "completed": False,
                "simulated_gw": fixture.gw,
                "through_gw": target_gw,
                "total_rounds": len(target_rounds),
            },
            status=status.HTTP_200_OK,
        )


skip_simulation_api = SkipSimulationAPI.as_view()
