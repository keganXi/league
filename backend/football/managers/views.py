import statistics
from django.shortcuts import render
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from django.db.models import F, Sum, Q
from django.db.models.functions import Round

# models
from managers.models import Manager

# serializers
from managers.serializers import ManagersSerializer


# Create your views here.



class ManagersAPI(generics.ListAPIView):
    queryset = Manager.objects.all()
    serializer_class = ManagersSerializer

    def get_queryset(self):
        club_id = self.request.GET.get("club_id", None)
        manager_id = self.request.GET.get("manager_id", None)
        if club_id != None or manager_id != None:
            return Manager.objects.filter(Q(pk=manager_id) | Q(club__pk=club_id)).annotate(
                man_management_overall=Round(F("man_management__rating") + F("man_management__improved"), 1),
                game_management_overall=Round(F("game_management__rating") + F("game_management__improved"), 1),
                player_development_overall=Round(F("player_development__rating") + F("player_development__improved"), 1),
                tactical_awareness_overall=Round(F("tactical_awareness__rating") + F("tactical_awareness__improved"), 1),
                recruitment_overall=Round(F("recruitment__rating") + F("recruitment__improved"), 1)
            ).annotate(
                overall=Round(
                    (F("man_management_overall") + F("game_management_overall") + F("player_development_overall") +
                    F("recruitment_overall") + F("tactical_awareness_overall")) / 5, 1)
            )
        return super().get_queryset()
        

managers = ManagersAPI.as_view()

