"""football URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import path

# views
import clubs.views as club_views
from clubs.skip_simulation import skip_simulation_api


urlpatterns = [
    path("", view=club_views.clubs_api, name="clubs-api"),
    path("form/<slug:id>/", view=club_views.club_form_api, name="club-form-api"),
    path("table/", view=club_views.league_table_api, name="league-table-api"),
    path("promotion/", view=club_views.promotion_api, name="promotion-api"),
    path("fixtures/gw/", view=club_views.gw_fixtures_api, name="gw-fixtures-api"),
    path("fixtures/", view=club_views.get_fixture_api, name="get-fixture-api"),
    path("fixtures/lineup/", view=club_views.fixture_lineup_api, name="fixture-lineup-api"),
    path("fixtures/create/", view=club_views.create_fixture_api, name="create-fixture-api"),
    path("fixtures/all/", view=club_views.all_fixtures_api, name="all-fixtures-api"),
    path("fixtures/create/all/", view=club_views.create_all_fixtures_api, name="create-all-fixtures-api"),
    path("fixtures/play/", view=club_views.play_match_api, name="play-match-api"),
    path("fixtures/skip/", view=skip_simulation_api, name="skip-simulation-api"),
]
