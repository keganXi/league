from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from news.league_analysis import build_league_analysis
from news.models import News
from news.serializers import NewsSerializer


class NewsAPI(APIView):
    model_class = News
    serializer_class = NewsSerializer

    def get(self, request, format=None):
        qs = self.model_class.objects.all().order_by("-created_at")
        serializer = self.serializer_class(qs, many=True)
        return Response(data=serializer.data, status=status.HTTP_200_OK)


class LeagueAnalysisAPI(APIView):
    def get(self, request, format=None):
        return Response(build_league_analysis(), status=status.HTTP_200_OK)


news_api = NewsAPI.as_view()
league_analysis_api = LeagueAnalysisAPI.as_view()
