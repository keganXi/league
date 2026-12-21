"""News API routes."""

from django.urls import path

import news.views as news_views

urlpatterns = [
    path("all/", view=news_views.news_api, name="news-api"),
    path("league-analysis/", view=news_views.league_analysis_api, name="league-analysis-api"),
]
