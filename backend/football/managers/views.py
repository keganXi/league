import logging
import statistics
from django.shortcuts import render
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.parsers import FormParser, MultiPartParser, JSONParser
from django.db import connection, transaction
from django.db.models import Avg

from clubs.models import Club, LeagueChoices, SeasonFixture
from managers.models import ManagerCareer, ManagerTacticsDraft
from players.models import AttributeRating, Player
from utilities.utils import season_year

from django.db.models import F, Sum, Q
from django.db.models.functions import Round

logger = logging.getLogger(__name__)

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


class CareerSavesAPI(APIView):
    """List saved manager careers so a player can leave and resume later."""
    def get(self, request):
        careers = ManagerCareer.objects.select_related("manager", "club").order_by("-created_at")
        results = []
        for career in careers:
            manager = career.manager
            results.append({
                "career_id": career.id,
                "manager_id": manager.id,
                "manager_name": manager.full_name,
                "manager_age": manager.age,
                "manager_image": manager.image.url if manager.image else "",
                "manager_overall": manager.manager_overall(),
                "club_id": career.club_id,
                "club_name": career.club.name,
                "club_image": career.club.image.url if career.club.image else "",
                "league": career.club.league,
                "board_trust": career.board_trust,
                "budget_access_percentage": career.budget_access_percentage,
                "club_transfer_budget": career.club.transfer_budget,
                "available_transfer_budget": career.available_transfer_budget,
                "objective": career.club.objective.filter(start=season_year()["start"]).order_by("-real_date").values_list("expectancy", flat=True).first(),
                "created_at": career.created_at,
            })
        return Response({"careers": results}, status=status.HTTP_200_OK)

    def delete(self, request, career_id):
        try:
            career = ManagerCareer.objects.select_related("manager").get(pk=career_id)
        except (ManagerCareer.DoesNotExist, TypeError, ValueError):
            return Response({"message": "Career save not found."}, status=status.HTTP_404_NOT_FOUND)

        # Remove the career and its created manager profile together so the manager
        # is not left attached to the club or blocked from starting a new career.
        manager = career.manager
        with transaction.atomic():
            career.delete()
            manager.delete()
        return Response({"message": "Career save deleted."}, status=status.HTTP_200_OK)




class CareerDashboardDataAPI(APIView):
    """Return league tables, schedules and player leaderboards for a season league."""
    MIDFIELD_POSITIONS = {
        "CM", "RCM", "LCM", "CDM", "LCDM", "RCDM",
        "CAM", "LAM", "RAM",
    }

    def get(self, request):
        career_id = request.query_params.get("career_id")
        try:
            career = ManagerCareer.objects.select_related("club").get(pk=career_id)
        except (ManagerCareer.DoesNotExist, TypeError, ValueError):
            return Response({"message": "Career save not found."}, status=status.HTTP_404_NOT_FOUND)

        club = career.club
        season_start = season_year()["start"]
        available_leagues = list(
            SeasonFixture.objects.filter(start=season_start)
            .exclude(league="Friendly")
            .values_list("league", flat=True)
            .distinct()
            .order_by("league")
        )
        if club.league not in available_leagues:
            available_leagues.insert(0, club.league)

        selected_league = request.query_params.get("league") or club.league
        if selected_league not in available_leagues:
            return Response({"message": "That league is not available in this season."}, status=status.HTTP_400_BAD_REQUEST)

        played_fixtures = SeasonFixture.objects.filter(
            league=selected_league, start=season_start, played=True
        ).select_related("home", "away")

        standings = {}
        for league_club in Club.objects.filter(league=selected_league).order_by("name"):
            standings[league_club.id] = {
                "club_id": league_club.id,
                "club": league_club.name,
                "image": league_club.image.url if league_club.image else "",
                "gp": 0, "wins": 0, "draws": 0, "loses": 0,
                "gf": 0, "ga": 0, "gd": 0, "pts": 0,
            }

        for fixture in played_fixtures:
            home = standings.get(fixture.home_id)
            away = standings.get(fixture.away_id)
            if home is None or away is None:
                continue
            home["gp"] += 1
            away["gp"] += 1
            home["gf"] += fixture.home_score
            home["ga"] += fixture.away_score
            away["gf"] += fixture.away_score
            away["ga"] += fixture.home_score
            if fixture.home_score > fixture.away_score:
                home["wins"] += 1
                away["loses"] += 1
                home["pts"] += 3
            elif fixture.home_score < fixture.away_score:
                away["wins"] += 1
                home["loses"] += 1
                away["pts"] += 3
            else:
                home["draws"] += 1
                away["draws"] += 1
                home["pts"] += 1
                away["pts"] += 1

        table = list(standings.values())
        for row in table:
            row["gd"] = row["gf"] - row["ga"]
        table.sort(key=lambda row: (row["pts"], row["gd"], row["gf"], row["club"]), reverse=True)
        for index, row in enumerate(table, start=1):
            row["position"] = index

        base_fixtures = SeasonFixture.objects.filter(
            league=selected_league, start=season_start
        ).select_related("home", "away", "watch_token")
        upcoming = list(base_fixtures.filter(played=False).order_by("gw", "id"))
        career_upcoming = [
            fixture for fixture in upcoming
            if selected_league == club.league and (fixture.home_id == club.id or fixture.away_id == club.id)
        ]
        opponent_counts = {}
        for fixture in career_upcoming:
            opponent = fixture.away if fixture.home_id == club.id else fixture.home
            entry = opponent_counts.setdefault(opponent.id, {
                "club_id": opponent.id,
                "club": opponent.name,
                "fixtures_remaining": 0,
            })
            entry["fixtures_remaining"] += 1
        remaining_by_opponent = sorted(
            opponent_counts.values(), key=lambda item: item["club"].casefold()
        )
        recent = base_fixtures.filter(played=True).order_by("-gw", "-id")[:5]

        def serialize_fixture(fixture):
            return {
                "id": fixture.id,
                "watch_token": fixture.watch_token.token if fixture.watch_token else "",
                "gw": fixture.gw,
                "home": fixture.home.name,
                "away": fixture.away.name,
                "home_image": fixture.home.image.url if fixture.home.image else "",
                "away_image": fixture.away.image.url if fixture.away.image else "",
                "home_score": fixture.home_score,
                "away_score": fixture.away_score,
                "played": fixture.played,
                "is_career_club_home": selected_league == club.league and fixture.home_id == club.id,
                "is_career_club_away": selected_league == club.league and fixture.away_id == club.id,
            }

        players = (
            Player.objects.filter(club__league=selected_league)
            .select_related("club")
            .prefetch_related("career_stats", "form")
            .order_by("full_name")
        )
        player_rows = []
        for player in players:
            season_stats = [
                item for item in player.career_stats.all()
                if item.start == season_start
            ]
            goals = sum(item.goals for item in season_stats)
            assists = sum(item.assists for item in season_stats)
            appearances = sum(item.apps for item in season_stats)
            current_forms = sorted(
                (item for item in player.form.all() if item.start == season_start),
                key=lambda item: item.gw,
                reverse=True,
            )[:5]
            form_rating = (
                round(sum(item.form for item in current_forms) / len(current_forms), 2)
                if current_forms else None
            )
            player_rows.append({
                "player_id": player.id,
                "name": player.full_name,
                "image": player.image.url if player.image else "",
                "club": player.club.name,
                "club_image": player.club.image.url if player.club.image else "",
                "position": player.position,
                "goals": goals,
                "assists": assists,
                "appearances": appearances,
                "form_rating": form_rating,
            })

        top_scorers = sorted(
            (row for row in player_rows if row["goals"] > 0),
            key=lambda row: (row["goals"], row["assists"], row["name"]),
            reverse=True,
        )[:10]
        top_assists = sorted(
            (row for row in player_rows if row["assists"] > 0),
            key=lambda row: (row["assists"], row["goals"], row["name"]),
            reverse=True,
        )[:10]
        best_form = sorted(
            (row for row in player_rows if row["form_rating"] is not None),
            key=lambda row: (row["form_rating"], row["appearances"], row["name"]),
            reverse=True,
        )[:10]
        midfield_form = sorted(
            (
                row for row in player_rows
                if row["form_rating"] is not None and row["position"] in self.MIDFIELD_POSITIONS
            ),
            key=lambda row: (row["form_rating"], row["appearances"], row["name"]),
            reverse=True,
        )[:10]

        return Response({
            "league": selected_league,
            "career_league": club.league,
            "available_leagues": available_leagues,
            "club_id": club.id,
            "table": table,
            "upcoming_fixtures": [serialize_fixture(item) for item in upcoming],
            "career_fixtures": [serialize_fixture(item) for item in career_upcoming],
            "remaining_by_opponent": remaining_by_opponent,
            "recent_results": [serialize_fixture(item) for item in recent],
            "leaderboards": {
                "top_scorers": top_scorers,
                "top_assists": top_assists,
                "best_form": best_form,
                "midfield_form": midfield_form,
            },
        }, status=status.HTTP_200_OK)


class CareerScoutingAPI(APIView):
    """Filter the player database for the manager recruitment centre."""

    POSITION_ALIASES = {
        "LS": "ST", "RS": "ST",
        "RCM": "CM", "LCM": "CM",
        "LAM": "CAM", "RAM": "CAM",
        "RCDM": "CDM", "LCDM": "CDM",
        "RCB": "CB", "LCB": "CB",
        "RWB": "RB", "LWB": "LB",
    }
    OVERALL_WEIGHTS = {
        "CB": (("positioning", "tackling", "interceptions", "physicality"), 4),
        "RB": (("positioning", "tackling", "interceptions", "crossing", "passing", "speed"), 6),
        "LB": (("positioning", "tackling", "interceptions", "crossing", "passing", "speed"), 6),
        "LW": (("positioning", "shooting", "dribbling", "crossing", "passing", "speed"), 6),
        "RW": (("positioning", "shooting", "dribbling", "crossing", "passing", "speed"), 6),
        "LM": (("positioning", "shooting", "dribbling", "crossing", "passing", "speed"), 6),
        "RM": (("positioning", "shooting", "dribbling", "crossing", "passing", "speed"), 6),
        "CDM": (("positioning", "interceptions", "physicality", "passing"), 4),
        "CM": (("positioning", "vision", "passing"), 3),
        "CAM": (("positioning", "vision", "passing"), 3),
        "ST": (("positioning", "finishing", "shooting"), 3),
        "GK": (("positioning", "gk"), 2),
    }

    @classmethod
    def player_overall(cls, player):
        position = cls.POSITION_ALIASES.get(player.position, player.position)
        definition = cls.OVERALL_WEIGHTS.get(position)
        if not definition:
            return 0.0
        fields, divisor = definition
        scores = []
        for field in fields:
            attribute = getattr(player, field, None)
            # Nullable attribute relations should contribute zero, not invalidate
            # the entire player's rating.
            scores.append(
                float(attribute.rating) + float(attribute.improved)
                if attribute is not None else 0.0
            )
        return round(sum(scores) / divisor, 1)

    @staticmethod
    def _debug_model_fields(instance):
        if instance is None:
            return None
        data = {}
        for field in instance._meta.concrete_fields:
            value = getattr(instance, field.attname, None)
            if hasattr(value, "name"):
                value = value.name
            elif hasattr(value, "isoformat"):
                value = value.isoformat()
            elif value is not None and not isinstance(value, (str, int, float, bool)):
                value = str(value)
            data[field.attname] = value
        return data

    @classmethod
    def _debug_players_payload(cls, label, queryset):
        """Return SQL and complete model-field snapshots for the matched players."""
        attribute_names = (
            "gk", "passing", "control", "vision", "positioning", "dribbling",
            "shooting", "finishing", "heading", "interceptions", "tackling",
            "speed", "fitness", "stamina", "crossing", "physicality",
        )
        rows = queryset.select_related("club", *attribute_names).prefetch_related("traits")
        captured_sql = []
        players = []

        def record_sql(execute, sql, params, many, context):
            captured_sql.append(sql)
            return execute(sql, params, many, context)

        # Capture the main player SELECT and the separate prefetch query for
        # traits, rather than presenting queryset.query as if it were every SQL
        # statement executed for this payload.
        with connection.execute_wrapper(record_sql):
            for player in rows:
                players.append({
                    "player_model": cls._debug_model_fields(player),
                    "club_model": cls._debug_model_fields(player.club),
                    "attribute_rating_models": {
                        name: cls._debug_model_fields(getattr(player, name, None))
                        for name in attribute_names
                    },
                    "trait_models": [
                        {"id": trait.id, "title": trait.title}
                        for trait in player.traits.all()
                    ],
                })
        sql = "\n\n".join(captured_sql) or str(rows.query)
        print(f"\\n========== SCOUTING DEBUG: {label} ==========", flush=True)
        print("SQL:", sql, flush=True)
        print("PLAYER COUNT:", len(players), flush=True)
        print("PLAYER MODEL DATA:", players, flush=True)
        print(f"========== END SCOUTING DEBUG: {label} ==========\\n", flush=True)
        return {"sql": sql, "count": len(players), "players": players}

    def get(self, request):
        print("\\n========== SCOUTING REQUEST RECEIVED ==========", flush=True)
        print("QUERY PARAMS:", dict(request.query_params), flush=True)
        career_id = request.query_params.get("career_id")
        try:
            career = ManagerCareer.objects.select_related("club").get(pk=career_id)
            print("CAREER MODEL:", {
                field.attname: getattr(career, field.attname, None)
                for field in career._meta.concrete_fields
            }, flush=True)
            if career.club:
                print("CAREER CLUB MODEL:", {
                    field.attname: getattr(career.club, field.attname, None)
                    for field in career.club._meta.concrete_fields
                }, flush=True)
        except (ManagerCareer.DoesNotExist, TypeError, ValueError):
            print("CAREER LOOKUP FAILED:", career_id, flush=True)
            return Response({"message": "Career save not found."}, status=status.HTTP_404_NOT_FOUND)

        available_leagues = list(
            Club.objects.exclude(league="Friendly")
            .values_list("league", flat=True).distinct().order_by("league")
        )
        selected_league = request.query_params.get("league") or "All leagues"
        if selected_league != "All leagues" and selected_league not in available_leagues:
            return Response({"message": "Choose a valid league to scout."}, status=status.HTTP_400_BAD_REQUEST)

        base_players = Player.objects.filter(club__isnull=False).exclude(club__league="Friendly")
        if selected_league != "All leagues":
            base_players = base_players.filter(club__league=selected_league)

        available_clubs = list(
            base_players.order_by("club__name").values("club_id", "club__name").distinct()
        )
        clubs = [{"id": item["club_id"], "name": item["club__name"]} for item in available_clubs]
        print("AVAILABLE LEAGUE MODEL VALUES:", available_leagues, flush=True)
        print("AVAILABLE CLUB QUERY SQL:", base_players.order_by("club__name").values("club_id", "club__name").distinct().query, flush=True)
        print("AVAILABLE CLUB ROWS:", list(base_players.order_by("club__name").values("club_id", "club__name").distinct()), flush=True)
        club_ids = base_players.values_list("club_id", flat=True).distinct()
        for club in Club.objects.filter(id__in=club_ids).order_by("name"):
            print("CLUB MODEL:", {
                field.attname: getattr(club, field.attname, None)
                for field in club._meta.concrete_fields
            }, flush=True)

        club_id = request.query_params.get("club_id", "").strip()
        if club_id:
            try:
                club_id = int(club_id)
            except (TypeError, ValueError):
                return Response({"message": "Choose a valid club."}, status=status.HTTP_400_BAD_REQUEST)
            if not any(item["id"] == club_id for item in clubs):
                return Response({"message": "That club is not in the selected league."}, status=status.HTTP_400_BAD_REQUEST)
            base_players = base_players.filter(club_id=club_id)

        base_debug = self._debug_players_payload("BASE PLAYERS AFTER LEAGUE/CLUB FILTER", base_players)

        available_positions = list(
            base_players.order_by().values_list("position", flat=True).distinct().order_by("position")
        )
        counts = {
            "in_league": Player.objects.filter(
                club__isnull=False
            ).exclude(club__league="Friendly").count()
            if selected_league == "All leagues" else
            Player.objects.filter(club__league=selected_league).count(),
            "after_club": base_players.count(),
        }

        players = base_players
        search = str(request.query_params.get("search", "")).strip().casefold()
        if search:
            # icontains keeps player and club-name matching case-insensitive.
            players = players.filter(
                Q(full_name__icontains=search) | Q(club__name__icontains=search)
            )
        counts["after_search"] = players.count()

        position = str(request.query_params.get("position", "")).strip()
        if position:
            if position not in available_positions:
                return Response({"message": "That position is not available for the selected league and club."}, status=status.HTTP_400_BAD_REQUEST)
            players = players.filter(position=position)
        counts["after_position"] = players.count()

        try:
            min_age = int(request.query_params.get("min_age", 16))
            max_age = int(request.query_params.get("max_age", 100))
            min_overall = float(request.query_params.get("min_overall", 0))
        except (TypeError, ValueError):
            return Response({"message": "Age and overall filters must be valid numbers."}, status=status.HTTP_400_BAD_REQUEST)
        if min_age < 0 or max_age > 100 or min_age > max_age or min_overall < 0 or min_overall > 10:
            return Response({"message": "Check your age and minimum overall filters."}, status=status.HTTP_400_BAD_REQUEST)

        players = players.filter(age__gte=min_age, age__lte=max_age)
        counts["after_age"] = players.count()

        players = players.select_related(
            "club", "gk", "passing", "control", "vision", "positioning", "dribbling",
            "shooting", "finishing", "heading", "interceptions", "tackling", "speed",
            "fitness", "stamina", "crossing", "physicality",
        ).prefetch_related("traits").order_by("full_name")
        # Evaluate the candidate queryset once, then build the final debug
        # payload from exactly the IDs that survive the overall threshold.
        rows = []
        final_player_ids = []
        for player in players:
            overall = self.player_overall(player)
            if overall < min_overall:
                continue
            final_player_ids.append(player.id)
            rows.append({
                "player_id": player.id,
                "name": player.full_name,
                "image": player.image.url if player.image else "",
                "age": player.age,
                "position": player.position,
                "overall": overall,
                "club_id": player.club_id,
                "club": player.club.name,
                "club_image": player.club.image.url if player.club.image else "",
                "league": player.club.league,
                "value": player.value,
                "transfer_status": player.transfer_status,
                "traits": [trait.title for trait in player.traits.all()],
            })
        counts["after_overall"] = len(rows)
        final_players = players.filter(id__in=final_player_ids).order_by("full_name")
        final_debug = self._debug_players_payload(
            "FINAL PLAYERS AFTER ALL FILTERS INCLUDING OVERALL",
            final_players,
        )
        rows.sort(key=lambda row: (-row["overall"], row["age"], row["name"].casefold()))
        logger.info(
            "Career scouting search: league=%s club_id=%s position=%s search=%r returned=%s players",
            selected_league,
            club_id or None,
            position or None,
            search,
            len(rows),
        )
        logger.info("Career scouting players returned: %s", rows)
        return Response({
            "league": selected_league,
            "selected_club_id": club_id or "",
            "available_leagues": available_leagues,
            "available_clubs": clubs,
            "available_positions": available_positions,
            "total": len(rows),
            "counts": counts,
            "players": rows,
            "debug": {
                "base_query": {"sql": base_debug["sql"], "count": base_debug["count"]},
                "base_players": base_debug["players"],
                "final_query": {"sql": final_debug["sql"], "count": final_debug["count"]},
                "players": final_debug["players"],
            },
        }, status=status.HTTP_200_OK)



class CareerNextFixtureAPI(APIView):
    """Return the next unplayed league fixture for this manager's career club."""
    def get(self, request):
        career_id = request.query_params.get("career_id")
        try:
            career = ManagerCareer.objects.select_related("club").get(pk=career_id)
        except (ManagerCareer.DoesNotExist, TypeError, ValueError):
            return Response({"message": "Career save not found."}, status=status.HTTP_404_NOT_FOUND)

        current_season = season_year()
        fixture = (
            SeasonFixture.objects
            .filter(
                league=career.club.league,
                start=current_season["start"],
                played=False,
            )
            .filter(Q(home=career.club) | Q(away=career.club))
            .select_related("home", "away", "watch_token")
            .order_by("gw", "id")
            .first()
        )
        if fixture is None:
            return Response({"fixture": None}, status=status.HTTP_200_OK)

        return Response({
            "fixture": {
                "id": fixture.id,
                "watch_token": fixture.watch_token.token,
                "gw": fixture.gw,
                "league": fixture.league,
                "start": fixture.start,
                "end": fixture.end,
                "home": fixture.home.name,
                "away": fixture.away.name,
                "home_image": fixture.home.image.url if fixture.home.image else "",
                "away_image": fixture.away.image.url if fixture.away.image else "",
                "is_home": fixture.home_id == career.club_id,
            }
        }, status=status.HTTP_200_OK)


class CareerSquadAPI(APIView):
    """Return the selected career club's current squad and player attributes."""
    def get(self, request):
        career_id = request.query_params.get("career_id")
        try:
            career = ManagerCareer.objects.select_related("club").get(pk=career_id)
        except (ManagerCareer.DoesNotExist, TypeError, ValueError):
            return Response({"message": "Career save not found."}, status=status.HTTP_404_NOT_FOUND)

        attribute_names = (
            "gk", "passing", "control", "vision", "positioning", "dribbling",
            "shooting", "finishing", "heading", "interceptions", "tackling",
            "speed", "fitness", "stamina", "crossing", "physicality",
        )
        # PlayerQuerySet.overall() ends with values(), so it returns dictionaries.
        # Keep model instances for related fields and build a separate overall lookup.
        player_overalls = {
            row["id"]: row.get("overall")
            for row in career.club.player_club.all().overall()
        }
        players = (
            career.club.player_club.all()
            .select_related(*attribute_names)
            .prefetch_related("traits", "alt_position")
            .order_by("position", "full_name")
        )
        squad = []
        for player in players:
            attributes = {}
            for name in attribute_names:
                rating = getattr(player, name, None)
                attributes[name] = round(float(rating.overall()), 1) if rating else 0.0
            squad.append({
                "id": player.id,
                "name": player.full_name,
                "image": player.image.url if player.image else "",
                "age": player.age,
                "position": player.position,
                "overall": round(float(player_overalls.get(player.id) or 0), 1),
                "squad_status": player.squad_status,
                "morale": player.morale,
                "strong_foot": player.strong_foot,
                "height": player.height,
                "fitness": attributes["fitness"],
                "attributes": attributes,
                "traits": list(player.traits.values_list("title", flat=True)),
                "alternate_positions": list(player.alt_position.values_list("title", flat=True)),
            })
        return Response({
            "career_id": career.id,
            "club_name": career.club.name,
            "players": squad,
        }, status=status.HTTP_200_OK)


class CareerTacticsDraftAPI(APIView):
    """Read and persist the editable tactical draft for a manager career."""
    FORMATIONS = {"4-3-3", "4-2-3-1", "4-4-2", "3-5-2", "3-4-3"}
    TACTIC_OPTIONS = {
        "mentality": {"Very Defensive", "Defensive", "Balanced", "Positive", "Attacking"},
        "build_up": {"Direct", "Mixed", "Short Passing"},
        "defensive_line": {"Deep", "Standard", "High"},
        "pressing": {"Low", "Medium", "High"},
    }

    def _career(self, career_id):
        try:
            return ManagerCareer.objects.select_related("club").get(pk=career_id)
        except (ManagerCareer.DoesNotExist, TypeError, ValueError):
            return None

    def get(self, request):
        career = self._career(request.query_params.get("career_id"))
        if career is None:
            return Response({"message": "Career save not found."}, status=status.HTTP_404_NOT_FOUND)
        draft, _ = ManagerTacticsDraft.objects.get_or_create(career=career)
        return Response({
            "formation": draft.formation,
            "starting_xi": draft.starting_xi,
            "substitutes": draft.substitutes,
            "tactics": draft.tactics,
            "updated_at": draft.updated_at,
        }, status=status.HTTP_200_OK)

    def put(self, request):
        career = self._career(request.data.get("career_id"))
        if career is None:
            return Response({"message": "Career save not found."}, status=status.HTTP_404_NOT_FOUND)

        formation = request.data.get("formation", "4-3-3")
        starting_xi = request.data.get("starting_xi", [])
        substitutes = request.data.get("substitutes", [])
        tactics = request.data.get("tactics", {})

        if not isinstance(formation, str) or formation not in self.FORMATIONS:
            return Response({"message": "Choose a supported formation."}, status=status.HTTP_400_BAD_REQUEST)
        if not isinstance(starting_xi, list) or len(starting_xi) > 11:
            return Response({"message": "Your starting XI can contain up to 11 players."}, status=status.HTTP_400_BAD_REQUEST)
        if not isinstance(substitutes, list) or len(substitutes) > 7:
            return Response({"message": "Your substitutes list can contain up to 7 players."}, status=status.HTTP_400_BAD_REQUEST)
        if not isinstance(tactics, dict):
            return Response({"message": "Tactical instructions must be an object."}, status=status.HTTP_400_BAD_REQUEST)

        if any(not isinstance(item, dict) or not isinstance(item.get("key"), str) or not isinstance(item.get("role", "Balanced"), str) for item in starting_xi):
            return Response({"message": "One or more starting positions are invalid."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            starter_ids = [int(item["player_id"]) for item in starting_xi if item.get("player_id") is not None]
            bench_ids = [int(item) for item in substitutes]
        except (TypeError, ValueError, KeyError):
            return Response({"message": "One or more player selections are invalid."}, status=status.HTTP_400_BAD_REQUEST)

        all_ids = starter_ids + bench_ids
        if len(all_ids) != len(set(all_ids)):
            return Response({"message": "A player can only appear once in your team and substitutes."}, status=status.HTTP_400_BAD_REQUEST)

        valid_ids = set(career.club.player_club.filter(id__in=all_ids).values_list("id", flat=True))
        if valid_ids != set(all_ids):
            return Response({"message": "Select players from your current club squad only."}, status=status.HTTP_400_BAD_REQUEST)

        clean_tactics = {}
        for key, allowed in self.TACTIC_OPTIONS.items():
            value = tactics.get(key, "Balanced" if key == "mentality" else ("Mixed" if key == "build_up" else ("Standard" if key == "defensive_line" else "Medium")))
            if not isinstance(value, str) or value not in allowed:
                return Response({"message": "One or more tactical instructions are invalid."}, status=status.HTTP_400_BAD_REQUEST)
            clean_tactics[key] = value

        draft, _ = ManagerTacticsDraft.objects.get_or_create(career=career)
        draft.formation = formation
        draft.starting_xi = starting_xi
        draft.substitutes = bench_ids
        draft.tactics = clean_tactics
        draft.save()
        return Response({
            "message": "Tactical draft saved.",
            "formation": draft.formation,
            "starting_xi": draft.starting_xi,
            "substitutes": draft.substitutes,
            "tactics": draft.tactics,
            "updated_at": draft.updated_at,
        }, status=status.HTTP_200_OK)
