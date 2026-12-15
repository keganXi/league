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
import players.views as player_views

urlpatterns = [
    path("", view=player_views.all_players_api, name="all-players-api"),
    path(
        "table/<slug:option>/<slug:league>/",
        view=player_views.player_table_api,
        name="player-table-api",
    ),
    path("update/", view=player_views.player_update_api, name="players-update"),
    path("transfers/", view=player_views.player_transfers_api, name="player-transfers"),
    path(
        "shortlist/",
        view=player_views.shortlist,
        name="player-shortlist",
    ),
    path(
        "awards/potm/<int:gw>/",
        view=player_views.potm_awards_api,
        name="potm-awards-api",
    ),
    path(
        "awards/balondor/",
        view=player_views.balondor_api,
        name="balondor-api",
    ),
]
