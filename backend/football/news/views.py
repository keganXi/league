from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework import generics, status
from rest_framework.response import Response

# serializers
from news.serializers import NewsSerializer

# models
from news.models import News

# Create your views here.


class NewsAPI(APIView):
    model_class = News
    serializer_class = NewsSerializer

    def get(self, request, format=None):
        qs = self.model_class.objects.all().order_by("-created_at")
        serializer = self.serializer_class(qs, many=True)
        return Response(data=serializer.data, status=status.HTTP_200_OK)

news_api = NewsAPI.as_view()
