import statistics
from django.shortcuts import render
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.parsers import FormParser, MultiPartParser, JSONParser
from django.db import transaction
from django.db.models import Avg

from clubs.models import Club, LeagueChoices
from managers.models import ManagerCareer
from players.models import AttributeRating
from utilities.utils import season_year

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
                recruitment_overall=Round(F("recruitment__rating") + F("recruitment__improved"), 1),
                influence_overall=Round(F("influence__rating") + F("influence__improved"), 1)
            ).annotate(
                overall=Round(
                    (F("man_management_overall") + F("game_management_overall") + F("player_development_overall") +
                    F("recruitment_overall") + F("tactical_awareness_overall") + F("influence_overall")) / 6, 1)
            )
        return super().get_queryset()
        

managers = ManagersAPI.as_view()




class CreateManagerAPI(APIView):
    parser_classes = (MultiPartParser, FormParser, JSONParser)

    def post(self, request):
        name = str(request.data.get("name", "")).strip()
        try:
            age = int(request.data.get("age"))
        except (TypeError, ValueError):
            return Response({"message": "Enter a valid manager age."}, status=status.HTTP_400_BAD_REQUEST)
        if not name or len(name) > 100 or age < 16 or age > 100:
            return Response({"message": "Enter a manager name and an age between 16 and 100."}, status=status.HTTP_400_BAD_REQUEST)

        ratings = [AttributeRating.objects.create(rating=3.0, improved=0.0) for _ in range(5)]
        manager = Manager.objects.create(
            full_name=name,
            age=age,
            image=request.FILES.get("image"),
            man_management=ratings[0],
            game_management=ratings[1],
            player_development=ratings[2],
            tactical_awareness=ratings[3],
            recruitment=ratings[4],
            influence=AttributeRating.objects.create(rating=2.5, improved=0.0),
        )
        return Response({
            "id": manager.id,
            "name": manager.full_name,
            "age": manager.age,
            "image": manager.image.url if manager.image else "",
            "overall": manager.manager_overall(),
            "attributes": {
                "man_management": manager.man_management.overall(),
                "game_management": manager.game_management.overall(),
                "player_development": manager.player_development.overall(),
                "tactical_awareness": manager.tactical_awareness.overall(),
                "recruitment": manager.recruitment.overall(),
                "influence": manager.influence.overall(),
            },
        }, status=status.HTTP_201_CREATED)


def eligible_clubs_for(manager):
    """Only clubs in the English Championship or supported English tiers are offered."""
    candidates = list(Club.objects.filter(
        country="England",
        league=LeagueChoices.CHAMPIONSHIP,
    ).order_by("influence", "name"))
    manager_influence = manager.influence.overall() if manager.influence else 2.5
    values = [float(club.influence or 0) for club in candidates]
    if not values:
        return []
    lowest, highest = min(values), max(values)
    # Treat manager influence as a 0–10 reputation score and compare it
    # against the range of club influence in the current English pool.
    threshold = lowest + ((highest - lowest) * max(0.0, min(10.0, manager_influence)) / 10)
    return [club for club in candidates if float(club.influence or 0) <= threshold]


class CareerClubOptionsAPI(APIView):
    def get(self, request):
        manager_id = request.query_params.get("manager_id")
        try:
            manager = Manager.objects.get(pk=manager_id)
        except (Manager.DoesNotExist, TypeError, ValueError):
            return Response({"message": "Manager not found."}, status=status.HTTP_404_NOT_FOUND)

        clubs = eligible_clubs_for(manager)
        results = []
        for club in clubs:
            squad = club.player_club.all().overall()
            squad_summary = squad.aggregate(quality=Avg("overall"))
            objective = club.objective.filter(start=season_year()["start"]).order_by("-real_date").first()
            results.append({
                "id": club.id,
                "name": club.name,
                "league": club.league,
                "image": club.image.url if club.image else "",
                "influence": round(float(club.influence or 0), 1),
                "squad_quality": round(float(squad_summary["quality"] or 0), 1),
                "squad_size": squad.count(),
                "objective": objective.expectancy if objective else None,
                "transfer_budget": club.transfer_budget,
                "available_transfer_budget": int(club.transfer_budget * 0.25),
                "board_trust": 25.0,
                "budget_access_percentage": 25.0,
            })
        return Response({
            "manager": {"id": manager.id, "name": manager.full_name, "overall": manager.manager_overall(), "influence": manager.influence.overall()},
            "clubs": results,
            "message": "No clubs currently meet your manager's influence level." if not results else "",
        }, status=status.HTTP_200_OK)


class StartCareerAPI(APIView):
    def post(self, request):
        manager_id = request.data.get("manager_id")
        club_id = request.data.get("club_id")
        try:
            manager = Manager.objects.get(pk=manager_id)
            club = Club.objects.get(pk=club_id)
        except (Manager.DoesNotExist, Club.DoesNotExist, TypeError, ValueError):
            return Response({"message": "Choose a valid manager and club."}, status=status.HTTP_400_BAD_REQUEST)

        if club not in eligible_clubs_for(manager):
            return Response({"message": "This club is not currently available to your manager."}, status=status.HTTP_403_FORBIDDEN)
        if ManagerCareer.objects.filter(manager=manager).exists():
            return Response({"message": "A career has already been started for this manager."}, status=status.HTTP_409_CONFLICT)

        # The selected manager replaces the incumbent so match simulation
        # resolves the newly created career manager for this club.
        with transaction.atomic():
            Manager.objects.filter(club=club).exclude(pk=manager.pk).update(club=None)
            manager.club = club
            manager.save(update_fields=("club", "slug"))
            career = ManagerCareer.objects.create(manager=manager, club=club)
        return Response({
            "career_id": career.id,
            "manager_id": manager.id,
            "manager_name": manager.full_name,
            "club_id": club.id,
            "club_name": club.name,
            "board_trust": career.board_trust,
            "budget_access_percentage": career.budget_access_percentage,
            "club_transfer_budget": club.transfer_budget,
            "available_transfer_budget": career.available_transfer_budget,
            "objective": club.objective.filter(start=season_year()["start"]).order_by("-real_date").values_list("expectancy", flat=True).first(),
        }, status=status.HTTP_201_CREATED)
