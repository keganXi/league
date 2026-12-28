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
import managers.views as managers_view
from managers.champions_league_api import CareerChampionsLeagueAPI


urlpatterns = [
    path("", view=managers_view.managers, name="managers"),
    path("create/", view=managers_view.CreateManagerAPI.as_view(), name="create-manager"),
    path("career/clubs/", view=managers_view.CareerClubOptionsAPI.as_view(), name="career-club-options"),
    path("career/cups/", view=managers_view.CareerCupOptionsAPI.as_view(), name="career-cup-options"),
    path("career/start/", view=managers_view.StartCareerAPI.as_view(), name="start-manager-career"),
    path("career/manager-moves/", view=managers_view.ManagerMovesAPI.as_view(), name="manager-career-moves"),
    path("career/saves/", view=managers_view.CareerSavesAPI.as_view(), name="manager-career-saves"),
    path("career/saves/<int:career_id>/", view=managers_view.CareerSavesAPI.as_view(), name="delete-manager-career-save"),
    path("career/squad/", view=managers_view.CareerSquadAPI.as_view(), name="manager-career-squad"),
    path("career/academy/", view=managers_view.CareerAcademyAPI.as_view(), name="manager-career-academy"),
    path("career/player-sales/", view=managers_view.career_player_sales_api, name="manager-career-player-sales"),
    path("career/loans/", view=managers_view.career_loan_market_api, name="manager-career-loans"),
    path("career/dashboard-data/", view=managers_view.CareerDashboardDataAPI.as_view(), name="manager-career-dashboard-data"),
    path("career/calendar/", view=managers_view.CareerCalendarAPI.as_view(), name="manager-career-calendar"),
    path("career/champions-league/", view=CareerChampionsLeagueAPI.as_view(), name="manager-career-champions-league"),
    path("career/transfer-hub/", view=managers_view.CareerTransferHubAPI.as_view(), name="manager-career-transfer-hub"),
    path("career/transfer-hub/backfill-loans/", view=managers_view.CareerLoanListingBackfillAPI.as_view(), name="manager-career-loan-listing-backfill"),
    path("career/scouting/", view=managers_view.CareerScoutingAPI.as_view(), name="manager-career-scouting"),
    path("career/recruitment/", view=managers_view.CareerRecruitmentAPI.as_view(), name="manager-career-recruitment"),
    path("career/inbox/", view=managers_view.CareerInboxAPI.as_view(), name="manager-career-inbox"),
    path("career/next-fixture/", view=managers_view.CareerNextFixtureAPI.as_view(), name="manager-career-next-fixture"),
    path("career/tactics/", view=managers_view.CareerTacticsDraftAPI.as_view(), name="manager-career-tactics"),
]
