from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from clubs.champions_league import (
    champions_league_standings,
    ensure_champions_league,
)
from clubs.models import LeagueChoices, SeasonFixture
from managers.models import ManagerCareer
from utilities.utils import season_year


class CareerChampionsLeagueAPI(APIView):
    """Return the shared Champions League table and fixtures for a career dashboard."""

    def get(self, request):
        try:
            career = ManagerCareer.objects.select_related("club").get(
                pk=request.query_params.get("career_id")
            )
        except (ManagerCareer.DoesNotExist, TypeError, ValueError):
            return Response(
                {"message": "Career save not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        season = season_year()
        try:
            ensure_champions_league(season["start"], season["end"])
        except (ValueError, RuntimeError) as error:
            return Response(
                {"message": str(error)},
                status=status.HTTP_409_CONFLICT,
            )

        latest_ucl_fixture = SeasonFixture.objects.filter(
            league=LeagueChoices.UCL
        ).order_by("-end").first()
        if latest_ucl_fixture is None:
            return Response(
                {"message": "Champions League fixtures have not been generated."},
                status=status.HTTP_404_NOT_FOUND,
            )
        season_start = latest_ucl_fixture.start
        season_end = latest_ucl_fixture.end
        standings, phase_complete = champions_league_standings(season_start)
        fixtures = SeasonFixture.objects.filter(
            start=season_start,
            league=LeagueChoices.UCL,
        ).select_related("home", "away", "watch_token").order_by(
            "scheduled_date", "gw", "id"
        )
        fixture_rows = [{
            "id": fixture.pk,
            "date": fixture.scheduled_date.isoformat() if fixture.scheduled_date else "",
            "gameweek": fixture.gw,
            "stage": fixture.cup_round or "League Phase",
            "home": fixture.home.name,
            "away": fixture.away.name,
            "home_image": fixture.home.image.url if fixture.home.image else "",
            "away_image": fixture.away.image.url if fixture.away.image else "",
            "home_score": fixture.home_score,
            "away_score": fixture.away_score,
            "played": fixture.played,
            "watch_token": fixture.watch_token.token if fixture.watch_token_id and fixture.watch_token else "",
            "is_career_match": career.club_id in (fixture.home_id, fixture.away_id),
        } for fixture in fixtures]

        current_club_position = next(
            (
                row["position"]
                for row in standings
                if row["club_id"] == career.club_id
            ),
            None,
        )
        knockout_fixtures = [row for row in fixture_rows if row["stage"] != "League Phase"]
        current_stage = (
            knockout_fixtures[-1]["stage"]
            if knockout_fixtures
            else "Knockout rounds pending" if phase_complete
            else "League Phase"
        )
        return Response({
            "competition": LeagueChoices.UCL,
            "season_start": season_start,
            "season_end": season_end,
            "current_stage": current_stage,
            "league_phase_complete": phase_complete,
            "career_club_position": current_club_position,
            "standings": standings,
            "fixtures": fixture_rows,
        }, status=status.HTTP_200_OK)
