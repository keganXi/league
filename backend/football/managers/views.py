import statistics
from django.conf import settings
from datetime import date, timedelta
from django.shortcuts import render
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.parsers import FormParser, MultiPartParser, JSONParser
from django.db import transaction
from django.utils import timezone
from django.db.models import Avg, Count, Max

from clubs.models import Club, LeagueChoices, SeasonFixture, PreSeasonCup, FootballWorldCalendar
from news.models import News
import re
from managers.models import ManagerCareer, ManagerTacticsDraft, ManagerMonthlyAward, CareerInboxMessage, CareerTransferOffer, CareerTransferListing, CareerLoanListing, CareerLoanOffer, CareerLoanAgreement, AIClubTransferListing, AIClubLoanListing, AIClubLoanMarketRun, AcademyProspect
from players.models import AttributeRating, Player, Position, PlayerForm, PlayerSeasonStats, PlayerAwards, PlayerMatchPerformance, PremierLeagueAwardChoices, PositionChoices, Transfer, TransferStatus, TransferStatusChoices, Shortlist
from game.schema.tactical_schema import TacticalSettings, PlayerTacticalInstructions
from players.style_badges import build_style_badges
from players.scouting import POSITION_GROUPS, _age, _market_valuation, _role_overall
from utilities.utils import season_year
from managers.ai_loan_market import _list_surplus_players
from managers.market_performance import load_market_snapshot
from managers.loan_rules import player_is_on_loan, active_loan_player_ids
from managers.transfer_installments import upfront_transfer_payment, create_permanent_transfer
from clubs.pre_season_cups import ensure_pre_season_cup_draws, activate_pre_season_cup, ensure_english_cup_competitions
from clubs.champions_league import champions_league_standings
from managers.squad_planning import (
    can_release_player, career_formation, formation_requirements,
    manager_formations, player_roles, role_depths, available_squad_players,
    top_two_by_position_ids,
)

from django.db.models import F, Sum, Q, Prefetch
from django.db.models.functions import Round

# models
from managers.models import Manager
from managers.academy import ensure_world_academies, ensure_club_academy, promote_academy_prospect

# serializers
from managers.serializers import ManagersSerializer


# Create your views here.



class ManagersAPI(generics.ListAPIView):
    queryset = Manager.objects.all()
    serializer_class = ManagersSerializer

    def get_queryset(self):
        club_id = self.request.GET.get("club_id", None)
        manager_id = self.request.GET.get("manager_id", None)
        if manager_id is not None:
            queryset = Manager.objects.filter(pk=manager_id)
        elif club_id is not None:
            queryset = Manager.objects.filter(club__pk=club_id)
        else:
            return super().get_queryset()

        return queryset.annotate(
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
    """Return career-start clubs from the existing Championship pool and Bundesliga."""
    candidates = list(Club.objects.filter(
        league__in=(LeagueChoices.CHAMPIONSHIP, LeagueChoices.BUNDESLIGA),
    ).order_by("league", "influence", "name"))
    manager_influence = manager.influence.overall() if manager.influence else 2.5
    values = [float(club.influence or 0) for club in candidates]
    if not values:
        return []
    lowest, highest = min(values), max(values)
    # Preserve the existing 0–10 manager-influence eligibility scale while
    # applying it across the expanded career club pool.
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
                "available_transfer_budget": max(0, int(club.transfer_budget or 0)),
                "board_trust": 25.0,
                "budget_access_percentage": 100.0,
            })
        return Response({
            "manager": {"id": manager.id, "name": manager.full_name, "overall": manager.manager_overall(), "influence": manager.influence.overall()},
            "clubs": results,
            "message": "No clubs currently meet your manager's influence level." if not results else "",
        }, status=status.HTTP_200_OK)



class CareerCupOptionsAPI(APIView):
    """Return each pre-season cup draw and its independently funded prize package."""

    def get(self, request):
        club_id = request.query_params.get("club_id")
        try:
            club = Club.objects.get(pk=club_id)
        except (Club.DoesNotExist, TypeError, ValueError):
            return Response({"message": "Choose a valid club first."}, status=status.HTTP_400_BAD_REQUEST)

        cups = ensure_pre_season_cup_draws(selected_club=club)
        prize_breakdown = [
            {"stage": "Participation", "amount": 500_000},
            {"stage": "Reach quarter-finals", "amount": 1_000_000},
            {"stage": "Reach semi-finals", "amount": 2_000_000},
            {"stage": "Reach final", "amount": 3_000_000},
            {"stage": "Win final", "amount": 5_000_000},
        ]
        return Response({
            "cups": [{
                "id": cup.id,
                "name": cup.name,
                "prize_pool": cup.prize_pool,
                "format": "16 teams · straight knockout · four matches maximum",
                "entrants": [{
                    "id": entrant.id,
                    "name": entrant.name,
                    "league": entrant.league,
                    "image": entrant.image.url if entrant.image else "",
                } for entrant in cup.participants.all().order_by("name")],
                "prize_breakdown": prize_breakdown,
                "selected_club_entered": cup.participants.filter(pk=club.pk).exists(),
            } for cup in cups],
        }, status=status.HTTP_200_OK)


class StartCareerAPI(APIView):
    def post(self, request):
        manager_id = request.data.get("manager_id")
        club_id = request.data.get("club_id")
        cup_ids = request.data.get("cup_ids", [])
        if not isinstance(cup_ids, list):
            return Response({"message": "Cup selections must be a list."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            manager = Manager.objects.get(pk=manager_id)
            club = Club.objects.get(pk=club_id)
        except (Manager.DoesNotExist, Club.DoesNotExist, TypeError, ValueError):
            return Response({"message": "Choose a valid manager and club."}, status=status.HTTP_400_BAD_REQUEST)

        if club not in eligible_clubs_for(manager):
            return Response({"message": "This club is not currently available to your manager."}, status=status.HTTP_403_FORBIDDEN)
        selected_cups = list(PreSeasonCup.objects.filter(
            pk__in=cup_ids, season_start=season_year()["start"], participants=club
        ).distinct())
        if len(selected_cups) != len(set(cup_ids)):
            return Response({"message": "One or more selected cups are unavailable for this club."}, status=status.HTTP_400_BAD_REQUEST)
        if ManagerCareer.objects.filter(manager=manager).exists():
            return Response({"message": "A career has already been started for this manager."}, status=status.HTTP_409_CONFLICT)

        # The selected manager replaces the incumbent so match simulation
        # resolves the newly created career manager for this club.
        with transaction.atomic():
            previous_manager = Manager.objects.filter(club=club).exclude(pk=manager.pk).first()
            Manager.objects.filter(club=club).exclude(pk=manager.pk).update(club=None)
            manager.club = club
            manager.save(update_fields=("club", "slug"))
            career = ManagerCareer.objects.create(manager=manager, club=club)
            from clubs.champions_league import ensure_champions_league
            ensure_champions_league(season_year()["start"], season_year()["end"])
            from managers.financial_fair_play import initialise_financial_season
            initialise_financial_season(season_year()["start"])
            ensure_world_academies()
            ensure_english_cup_competitions()
            for cup in selected_cups:
                activate_pre_season_cup(cup)
            previous_text = (
                f"parted company with {previous_manager.full_name} and appointed {manager.full_name}"
                if previous_manager else f"appointed {manager.full_name} as the new manager"
            )
            News.objects.create(
                title=f"{club.name} appoint {manager.full_name} as manager"[:255],
                content=f"{club.name} have {previous_text}. Simulated appointment announcement.",
                news_type="SACKING",
                season=f"{season_year()['start']}/{season_year()['end']}",
            )
        return Response({
            "career_id": career.id,
            "manager_id": manager.id,
            "manager_name": manager.full_name,
            "club_id": club.id,
            "club_name": club.name,
            "club_image": club.image.url if club.image else "",
            "board_trust": career.board_trust,
            "budget_access_percentage": career.budget_access_percentage,
            "club_transfer_budget": club.transfer_budget,
            "available_transfer_budget": career.available_transfer_budget,
            "objective": club.objective.filter(start=season_year()["start"]).order_by("-real_date").values_list("expectancy", flat=True).first(),
            "entered_cups": [cup.name for cup in selected_cups],
        }, status=status.HTTP_201_CREATED)


class CareerCalendarAPI(APIView):
    """Shared football-world calendar and explicit one-day progression."""

    @staticmethod
    def _season_start_for_date(value):
        return value.year if value.month >= 7 else value.year - 1

    @staticmethod
    def _career(career_id):
        try:
            career = ManagerCareer.objects.select_related("club").get(pk=career_id)
        except (ManagerCareer.DoesNotExist, TypeError, ValueError):
            return None
        return career

    @staticmethod
    def _events_for_month(career, month_start):
        if month_start.month == 12:
            next_month = month_start.replace(year=month_start.year + 1, month=1)
        else:
            next_month = month_start.replace(month=month_start.month + 1)
        season_start = CareerCalendarAPI._season_start_for_date(month_start)
        world_date = FootballWorldCalendar.objects.get_or_create(
            pk=1, defaults={"current_date": date(season_start, 7, 1)}
        )[0].current_date
        fixtures = SeasonFixture.objects.filter(
            start=season_start,
            scheduled_date__gte=month_start,
            scheduled_date__lt=next_month,
        ).select_related("home", "away", "watch_token", "cup").order_by(
            "scheduled_date", "league", "id"
        )
        events = [{
            "id": f"fixture-{fixture.pk}",
            "type": "fixture",
            "date": fixture.scheduled_date.isoformat(),
            "title": f"{fixture.home.name} vs {fixture.away.name}",
            "subtitle": fixture.cup.name if fixture.cup_id else (f"{fixture.league} · {fixture.cup_round}" if fixture.cup_round else f"{fixture.league} · GW {fixture.gw}"),
            "league": career.club.league if fixture.cup_id else fixture.league,
            "is_cup": bool(fixture.cup_id),
            "is_pre_season_cup": fixture.league == LeagueChoices.PRE_SEASON_CUP,
            "cup_round": fixture.cup_round,
            "played": fixture.played,
            "is_career_match": fixture.home_id == career.club_id or fixture.away_id == career.club_id,
            "watch_token": fixture.watch_token.token if fixture.watch_token_id and fixture.watch_token else "",
            "can_prepare": bool(fixture.scheduled_date and fixture.scheduled_date <= world_date),
            "home": fixture.home.name,
            "away": fixture.away.name,
            "home_image": fixture.home.image.url if fixture.home.image else "",
            "away_image": fixture.away.image.url if fixture.away.image else "",
            "home_score": fixture.home_score,
            "away_score": fixture.away_score,
        } for fixture in fixtures]
        from managers.models import AIClubTransferNegotiation, AIClubLoanNegotiation

        transfer_talks = AIClubTransferNegotiation.objects.filter(
            status__in=("pending", "countered"),
            next_action_date__gte=month_start,
            next_action_date__lt=next_month,
        ).select_related("listing__player", "buyer_club", "listing__seller_club")
        for talk in transfer_talks:
            events.append({
                "id": f"ai-transfer-talk-{talk.pk}",
                "type": "negotiation",
                "date": talk.next_action_date.isoformat(),
                "title": f"{talk.listing.player.full_name}: {talk.buyer_club.name} talks",
                "subtitle": f"Transfer negotiation · {talk.listing.seller_club.name}",
                "league": talk.buyer_club.league,
                "played": False,
                "is_career_match": False,
                "watch_token": "",
                "home": "",
                "away": "",
                "home_image": "",
                "away_image": "",
                "home_score": 0,
                "away_score": 0,
            })

        loan_talks = AIClubLoanNegotiation.objects.filter(
            status="pending",
            next_action_date__gte=month_start,
            next_action_date__lt=next_month,
        ).select_related("listing__player", "listing__parent_club", "borrower_club")
        for talk in loan_talks:
            events.append({
                "id": f"ai-loan-talk-{talk.pk}",
                "type": "negotiation",
                "date": talk.next_action_date.isoformat(),
                "title": f"{talk.listing.player.full_name}: loan talks",
                "subtitle": f"{talk.borrower_club.name} · {talk.listing.parent_club.name}",
                "league": talk.borrower_club.league,
                "played": False,
                "is_career_match": False,
                "watch_token": "",
                "home": "",
                "away": "",
                "home_image": "",
                "away_image": "",
                "home_score": 0,
                "away_score": 0,
            })

        completed_transfers = AIClubTransferNegotiation.objects.filter(
            status="completed",
            next_action_date__gte=month_start,
            next_action_date__lt=next_month,
        ).select_related("listing__player", "listing__seller_club", "buyer_club")
        for deal in completed_transfers:
            events.append({
                "id": f"ai-transfer-complete-{deal.pk}",
                "type": "transfer",
                "date": deal.next_action_date.isoformat(),
                "title": f"{deal.listing.player.full_name} joins {deal.buyer_club.name}",
                "subtitle": f"Signed from {deal.listing.seller_club.name}",
                "league": deal.buyer_club.league,
                "played": True,
                "is_career_match": False,
                "watch_token": "",
                "home": "",
                "away": "",
                "home_image": "",
                "away_image": "",
                "home_score": 0,
                "away_score": 0,
            })

        manager_transfer_talks = CareerTransferOffer.objects.filter(
            Q(buyer_club=career.club) | Q(seller_club=career.club),
            next_action_date__gte=month_start,
            next_action_date__lt=next_month,
        ).exclude(status="rejected").select_related("player", "seller_club", "buyer_club")
        for talk in manager_transfer_talks:
            events.append({
                "id": f"manager-transfer-{talk.pk}",
                "type": "transfer" if talk.status == "accepted" else "negotiation",
                "date": talk.next_action_date.isoformat(),
                "title": (
                    f"{talk.player.full_name} transfer completed"
                    if talk.status == "accepted"
                    else f"{talk.player.full_name}: transfer talks"
                ),
                "subtitle": f"{talk.buyer_club.name} · {talk.seller_club.name}",
                "league": career.club.league,
                "played": talk.status == "accepted",
                "is_career_match": False,
                "watch_token": "",
                "home": "",
                "away": "",
                "home_image": "",
                "away_image": "",
                "home_score": 0,
                "away_score": 0,
            })

        manager_loan_talks = CareerLoanOffer.objects.filter(
            listing__career=career,
            next_action_date__gte=month_start,
            next_action_date__lt=next_month,
        ).exclude(status="rejected").select_related(
            "listing__player", "listing__parent_club", "borrower_club"
        )
        for talk in manager_loan_talks:
            events.append({
                "id": f"manager-loan-{talk.pk}",
                "type": "transfer" if talk.status == "accepted" else "negotiation",
                "date": talk.next_action_date.isoformat(),
                "title": (
                    f"{talk.listing.player.full_name} loan completed"
                    if talk.status == "accepted"
                    else f"{talk.listing.player.full_name}: loan talks"
                ),
                "subtitle": f"{talk.borrower_club.name} · {talk.listing.parent_club.name}",
                "league": career.club.league,
                "played": talk.status == "accepted",
                "is_career_match": False,
                "watch_token": "",
                "home": "",
                "away": "",
                "home_image": "",
                "away_image": "",
                "home_score": 0,
                "away_score": 0,
            })

        completed_loans = AIClubLoanNegotiation.objects.filter(
            status="completed",
            next_action_date__gte=month_start,
            next_action_date__lt=next_month,
        ).select_related("listing__player", "listing__parent_club", "borrower_club")
        for deal in completed_loans:
            events.append({
                "id": f"ai-loan-complete-{deal.pk}",
                "type": "transfer",
                "date": deal.next_action_date.isoformat(),
                "title": f"{deal.listing.player.full_name} joins {deal.borrower_club.name} on loan",
                "subtitle": f"Loan from {deal.listing.parent_club.name}",
                "league": deal.borrower_club.league,
                "played": True,
                "is_career_match": False,
                "watch_token": "",
                "home": "",
                "away": "",
                "home_image": "",
                "away_image": "",
                "home_score": 0,
                "away_score": 0,
            })

        window_events = (
            (date(month_start.year, 7, 1), "Summer transfer window opens"),
            (date(month_start.year, 8, 31), "Summer transfer window closes"),
            (date(month_start.year, 1, 1), "January transfer window opens"),
            (date(month_start.year, 1, 31), "January transfer window closes"),
        )
        for event_date, title in window_events:
            if event_date.year == month_start.year and event_date.month == month_start.month:
                events.append({
                    "id": f"window-{event_date.isoformat()}",
                    "type": "deadline",
                    "date": event_date.isoformat(),
                    "title": title,
                    "subtitle": "Transfer window",
                    "league": "",
                    "played": False,
                    "is_career_match": False,
                    "watch_token": "",
                    "home": "",
                    "away": "",
                    "home_image": "",
                    "away_image": "",
                    "home_score": 0,
                    "away_score": 0,
                })
        events.sort(key=lambda event: (event["date"], event["type"], event["title"]))
        return events

    @classmethod
    def _payload(cls, career, month_start=None, world_date=None):
        today = world_date or FootballWorldCalendar.objects.get_or_create(
            pk=1, defaults={"current_date": date(season_year()["start"], 7, 1)}
        )[0].current_date
        month_start = month_start or today.replace(day=1)
        next_fixture = SeasonFixture.objects.filter(
            start=cls._season_start_for_date(today),
            played=False,
        ).filter(Q(home_id=career.club_id) | Q(away_id=career.club_id)).select_related(
            "watch_token"
        ).order_by("scheduled_date", "id").first()
        can_prepare_token = (
            next_fixture.watch_token.token
            if next_fixture and next_fixture.scheduled_date <= today and next_fixture.watch_token_id
            else ""
        )
        events = cls._events_for_month(career, month_start)
        for event in events:
            event["can_prepare"] = bool(
                can_prepare_token and event.get("watch_token") == can_prepare_token
            )
        return {
            "current_date": today.isoformat(),
            "display_month": month_start.strftime("%Y-%m"),
            "season_start": cls._season_start_for_date(today),
            "club": career.club.name,
            "events": events,
            "next_playable_fixture": can_prepare_token,
            "transfer_window_open": today.month in (7, 8, 1),
            "can_advance": not bool(next_fixture and next_fixture.scheduled_date and next_fixture.scheduled_date <= today),
        }

    def get(self, request):
        career = self._career(request.query_params.get("career_id"))
        if career is None:
            return Response({"message": "Career save not found."}, status=status.HTTP_404_NOT_FOUND)
        month_value = request.query_params.get("month")
        world_date = FootballWorldCalendar.objects.get_or_create(
            pk=1, defaults={"current_date": date(season_year()["start"], 7, 1)}
        )[0].current_date
        month_start = world_date.replace(day=1)
        if month_value:
            try:
                year, month = [int(part) for part in month_value.split("-", 1)]
                month_start = date(year, month, 1)
            except (TypeError, ValueError):
                return Response({"message": "Month must use YYYY-MM format."}, status=status.HTTP_400_BAD_REQUEST)
        return Response(self._payload(career, month_start, world_date), status=status.HTTP_200_OK)

    def post(self, request):
        career = self._career(request.data.get("career_id"))
        if career is None:
            return Response({"message": "Career save not found."}, status=status.HTTP_404_NOT_FOUND)
        # Catch up AI fixtures that were scheduled before the current world date.
        # This runs before checking whether the manager is blocked by their own
        # fixture, so opening an already-reached matchday cannot leave Friday's
        # AI results permanently unresolved.
        world_snapshot, _ = FootballWorldCalendar.objects.get_or_create(
            pk=1, defaults={"current_date": date(season_year()["start"], 7, 1)}
        )
        missed_ai_fixtures = SeasonFixture.objects.filter(
            start=self._season_start_for_date(world_snapshot.current_date),
            scheduled_date__lt=world_snapshot.current_date,
            scheduled_date__isnull=False,
            played=False,
            watch_token__isnull=False,
            league__in=(
                LeagueChoices.UCL,
                LeagueChoices.PREMIER_LEAGUE,
                LeagueChoices.CHAMPIONSHIP,
                LeagueChoices.LA_LIGA,
                LeagueChoices.BUNDESLIGA,
            ),
        ).exclude(
            Q(home_id=career.club_id) | Q(away_id=career.club_id)
        ).select_related("watch_token").order_by("scheduled_date", "id")

        missed_dates = list(
            missed_ai_fixtures.values_list("scheduled_date", flat=True).distinct()
        )
        if missed_dates:
            from rest_framework.test import APIRequestFactory
            from clubs.views import PlayMatchAPI

            for missed_date in missed_dates:
                trigger_fixture = missed_ai_fixtures.filter(
                    scheduled_date=missed_date
                ).first()
                if not trigger_fixture or not trigger_fixture.watch_token_id:
                    continue
                internal_request = APIRequestFactory().get(
                    "/api/clubs/play-match/",
                    {
                        "watch_token": trigger_fixture.watch_token.token,
                        "gameweek_only": "true",
                        "scheduled_date_only": "true",
                        "exclude_club_id": career.club_id,
                    },
                )
                # This is an internal calendar operation, not an authenticated API call.
                PlayMatchAPI()._play(internal_request)

        with transaction.atomic():
            career = ManagerCareer.objects.select_related("club").get(pk=career.pk)
            world, _ = FootballWorldCalendar.objects.select_for_update().get_or_create(
                pk=1, defaults={"current_date": date(season_year()["start"], 7, 1)}
            )
            due_match = SeasonFixture.objects.filter(
                start=self._season_start_for_date(world.current_date),
                scheduled_date__lte=world.current_date,
                played=False,
            ).filter(Q(home_id=career.club_id) | Q(away_id=career.club_id)).select_related(
                "home", "away", "watch_token"
            ).order_by("scheduled_date", "id").first()
            if due_match:
                payload = self._payload(career, world_date=world.current_date)
                payload["blocked_by_fixture"] = {
                    "watch_token": due_match.watch_token.token if due_match.watch_token else "",
                    "home": due_match.home.name,
                    "away": due_match.away.name,
                    "date": due_match.scheduled_date.isoformat() if due_match.scheduled_date else "",
                }
                payload["message"] = "Your next fixture must be played before advancing the calendar."
                return Response(payload, status=status.HTTP_409_CONFLICT)
            world.current_date = world.current_date + timedelta(days=1)
            world.save(update_fields=("current_date", "updated_at"))

        # Simulate AI matches on the day they are actually scheduled. The
        # manager-controlled club is excluded so its fixture remains playable.
        daily_ai_fixture = SeasonFixture.objects.filter(
            start=self._season_start_for_date(world.current_date),
            scheduled_date=world.current_date,
            played=False,
            watch_token__isnull=False,
            league__in=(
                LeagueChoices.UCL,
                LeagueChoices.PREMIER_LEAGUE,
                LeagueChoices.CHAMPIONSHIP,
                LeagueChoices.LA_LIGA,
                LeagueChoices.BUNDESLIGA,
            ),
        ).exclude(
            Q(home_id=career.club_id) | Q(away_id=career.club_id)
        ).select_related("watch_token").order_by("id").first()
        if daily_ai_fixture and daily_ai_fixture.watch_token_id:
            from rest_framework.test import APIRequestFactory
            from clubs.views import PlayMatchAPI

            internal_request = APIRequestFactory().get(
                "/api/clubs/play-match/",
                {
                    "watch_token": daily_ai_fixture.watch_token.token,
                    "gameweek_only": "true",
                    "scheduled_date_only": "true",
                    "exclude_club_id": career.club_id,
                },
            )
            PlayMatchAPI.as_view()(internal_request)

        # Only unresolved negotiations due on or before this in-game date are
        # touched. No background worker or recurring polling is required.
        from managers.ai_transfer_market import process_ai_transfer_negotiations
        from managers.ai_loan_market import process_ai_loan_negotiations
        from managers.ai_market_calendar import process_ai_market_day
        transfer_activity = process_ai_transfer_negotiations(world.current_date)
        loan_activity = process_ai_loan_negotiations(world.current_date)
        market_scans = process_ai_market_day(world.current_date)
        from managers.manager_market_calendar import process_manager_market_negotiations
        manager_activity = process_manager_market_negotiations(world.current_date)

        # Player energy recovers once per simulated day, independently of fixtures.
        stamina_ratings = list(
            AttributeRating.objects.filter(
                pk__in=Player.objects.exclude(stamina__isnull=True).values_list("stamina_id", flat=True)
            ).only("id", "rating", "improved")
        )
        for rating in stamina_ratings:
            rating_cap = max(0.0, 10.0 - float(rating.improved or 0.0))
            rating.rating = min(rating_cap, max(0.0, float(rating.rating or 0.0)) + 0.5)
        if stamina_ratings:
            AttributeRating.objects.bulk_update(stamina_ratings, ["rating"])

        from players.monthly_awards import process_monthly_honours_for_date
        monthly_honours = process_monthly_honours_for_date(world.current_date)

        payload = self._payload(career, world_date=world.current_date)
        payload["market_activity"] = {
            "transfers": transfer_activity,
            "loans": loan_activity,
            "manager_negotiations": manager_activity,
            "market_scans": market_scans,
        }
        payload["daily_recovery"] = {"players_recovered": len(stamina_ratings), "stamina_per_day": 0.5}
        payload["monthly_awards"] = monthly_honours
        return Response(payload, status=status.HTTP_200_OK)


class CareerAcademyAPI(APIView):
    """View and promote the club's 44 academy prospects across four age groups."""

    def get(self, request):
        career_id = request.query_params.get("career_id")
        try:
            career = ManagerCareer.objects.select_related("club").get(pk=career_id)
        except (ManagerCareer.DoesNotExist, TypeError, ValueError):
            return Response({"message": "Career not found."}, status=status.HTTP_404_NOT_FOUND)
        prospects = ensure_club_academy(career.club)
        season_start = season_year()["start"]
        portrait_path = f"{settings.STATIC_URL.rstrip('/')}/players/images/pre_gen_faces/pre-gen.png"
        portrait_url = request.build_absolute_uri(portrait_path)
        return Response({
            "club": career.club.name,
            "club_id": career.club_id,
            "age_groups": [15, 16, 17, 18],
            "prospects": [{
                "id": prospect.id,
                "name": prospect.full_name,
                "image": portrait_url,
                "age": season_start - int(prospect.age),
                "birth_year": int(prospect.age),
                "position": prospect.position,
                "overall": prospect.overall,
                "potential": prospect.potential,
                "attributes": prospect.attributes,
                "strong_foot": prospect.strong_foot,
                "height": prospect.height,
                "can_promote": season_start - int(prospect.age) >= 16,
            } for prospect in prospects],
        }, status=status.HTTP_200_OK)

    def post(self, request):
        career_id = request.data.get("career_id")
        prospect_id = request.data.get("prospect_id")
        try:
            career = ManagerCareer.objects.select_related("club").get(pk=career_id)
            player = promote_academy_prospect(career.club, prospect_id)
        except ManagerCareer.DoesNotExist:
            return Response({"message": "Career not found."}, status=status.HTTP_404_NOT_FOUND)
        except AcademyProspect.DoesNotExist:
            return Response({"message": "Academy prospect not found."}, status=status.HTTP_404_NOT_FOUND)
        except (TypeError, ValueError) as error:
            return Response({"message": str(error)}, status=status.HTTP_400_BAD_REQUEST)
        return Response({
            "message": f"{player.full_name} has been promoted. A new {player.position} prospect has joined the academy.",
            "player_id": player.id,
            "player_name": player.full_name,
            "position": player.position,
        }, status=status.HTTP_201_CREATED)


class ManagerMovesAPI(APIView):
    """Return manager changes and monthly award winners for the career world."""

    def get(self, request):
        clubs = {club.name: club for club in Club.objects.all()}
        managers = {manager.full_name: manager for manager in Manager.objects.all()}
        results = []

        move_records = News.objects.filter(
            news_type="SACKING",
            title__icontains=" appoint ",
        ).order_by("-created_at")[:50]

        for event in move_records:
            club_name = event.title.split(" appoint ", 1)[0].strip()
            club = clubs.get(club_name)
            if not club:
                continue

            appointed_name = ""
            previous_name = ""
            permanent_match = re.search(
                r"parted company with (.+?) and appointed (.+?)\.",
                event.content,
                re.IGNORECASE,
            )
            if permanent_match:
                previous_name, appointed_name = permanent_match.groups()
            elif "interim manager" in event.title.lower():
                previous_match = re.search(
                    r"dismissal of (.+?),",
                    event.content,
                    re.IGNORECASE,
                )
                previous_name = previous_match.group(1) if previous_match else ""
                appointed_name = f"Interim Manager - {club_name}"
            else:
                appointed_name = event.title.split(" appoint ", 1)[1].removesuffix(" as manager").strip()

            appointed = managers.get(appointed_name.strip())
            previous = managers.get(previous_name.strip())
            results.append({
                "id": f"move-{event.pk}",
                "type": "manager_move",
                "club": club.name,
                "club_image": club.image.url if club.image else "",
                "league": club.league,
                "appointed_manager": appointed.full_name if appointed else appointed_name,
                "appointed_manager_image": appointed.image.url if appointed and appointed.image else "",
                "previous_manager": previous.full_name if previous else previous_name,
                "previous_manager_image": previous.image.url if previous and previous.image else "",
                "season": event.season,
                "created_at": event.created_at,
            })

        player_award_leagues = {
            PremierLeagueAwardChoices.PTOM: LeagueChoices.PREMIER_LEAGUE,
            PremierLeagueAwardChoices.CHAMPIONSHIP_PTOM: LeagueChoices.CHAMPIONSHIP,
            PremierLeagueAwardChoices.LA_LIGA_PTOM: LeagueChoices.LA_LIGA,
            PremierLeagueAwardChoices.BUNDESLIGA_PTOM: LeagueChoices.BUNDESLIGA,
        }
        player_awards = PlayerAwards.objects.filter(
            title__in=player_award_leagues.keys(),
        ).order_by("-real_date")[:36]
        for award in player_awards:
            player = Player.objects.filter(awards=award).first()
            if not player:
                continue
            snapshot = next(
                (item for item in award.contenders if item.get("player_id") == player.id),
                {},
            )
            club_name = snapshot.get("club") or (player.club.name if player.club else "")
            club = clubs.get(club_name)
            results.append({
                "id": f"player-award-{award.pk}",
                "type": "player_of_month",
                "title": "Player of the Month",
                "month": award.month or "",
                "season": f"{award.start}/{award.end}",
                "created_at": award.real_date,
                "player": player.full_name,
                "player_image": player.image.url if player.image else "",
                "club": club_name,
                "club_image": club.image.url if club and club.image else "",
                "league": player_award_leagues.get(award.title, club.league if club else ""),
                "goals": snapshot.get("goals", 0),
                "assists": snapshot.get("assists", 0),
                "average_rating": snapshot.get("rating"),
            })

        manager_awards = ManagerMonthlyAward.objects.select_related(
            "manager", "club"
        ).order_by("-created_at")[:36]
        for award in manager_awards:
            manager = award.manager
            club = award.club
            results.append({
                "id": f"manager-award-{award.pk}",
                "type": "manager_of_month",
                "title": "Manager of the Month",
                "month": award.month,
                "season": f"{award.start}/{award.end}",
                "created_at": award.created_at,
                "manager": manager.full_name,
                "manager_image": manager.image.url if manager.image else "",
                "club": club.name if club else "",
                "club_image": club.image.url if club and club.image else "",
                "league": award.league,
                "wins": award.wins,
                "draws": award.draws,
                "losses": award.losses,
                "points": award.points,
            })

        available_leagues = list(
            Club.objects.values_list("league", flat=True).distinct().order_by("league")
        )
        selected_league = request.query_params.get("league", "All leagues")
        if selected_league != "All leagues" and selected_league not in available_leagues:
            return Response({"message": "Choose a valid league."}, status=status.HTTP_400_BAD_REQUEST)
        if selected_league != "All leagues":
            results = [item for item in results if item.get("league") == selected_league]

        results.sort(key=lambda item: item["created_at"], reverse=True)
        return Response({
            "events": results[:100],
            "leagues": available_leagues,
            "selected_league": selected_league,
        }, status=status.HTTP_200_OK)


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
            .exclude(league__in=["Friendly", LeagueChoices.PRE_SEASON_CUP, LeagueChoices.UCL])
            .values_list("league", flat=True)
            .distinct()
            .order_by("league")
        )
        if SeasonFixture.objects.filter(start=season_start, league=LeagueChoices.UCL).exists():
            available_leagues.append(LeagueChoices.UCL)
        if club.league not in available_leagues:
            available_leagues.insert(0, club.league)

        selected_league = request.query_params.get("league") or club.league
        if selected_league not in available_leagues:
            return Response({"message": "That league is not available in this season."}, status=status.HTTP_400_BAD_REQUEST)

        if selected_league == LeagueChoices.UCL:
            ucl_rows, _phase_complete = champions_league_standings(season_start)
            table = [
                {
                    **row,
                    "gp": row["played"],
                    "loses": row["losses"],
                    "pts": row["points"],
                }
                for row in ucl_rows
            ]
        else:
            from django.db.models import Count, Case, When, IntegerField, Sum, Value

            standings = {
                league_club.id: {
                    "club_id": league_club.id,
                    "club": league_club.name,
                    "image": league_club.image.url if league_club.image else "",
                    "gp": 0, "wins": 0, "draws": 0, "loses": 0,
                    "gf": 0, "ga": 0, "gd": 0, "pts": 0,
                }
                for league_club in Club.objects.filter(league=selected_league).only("id", "name", "image").order_by("name")
            }

            # Aggregate both sides in SQL instead of loading every played fixture
            # into Python. Two compact grouped result sets cover the whole league.
            played_fixtures = SeasonFixture.objects.filter(
                league=selected_league, start=season_start, played=True, cup__isnull=True
            )
            home_rows = played_fixtures.values("home_id").annotate(
                gp=Count("id"),
                wins=Sum(Case(When(home_score__gt=F("away_score"), then=Value(1)), default=Value(0), output_field=IntegerField())),
                draws=Sum(Case(When(home_score=F("away_score"), then=Value(1)), default=Value(0), output_field=IntegerField())),
                loses=Sum(Case(When(home_score__lt=F("away_score"), then=Value(1)), default=Value(0), output_field=IntegerField())),
                gf=Sum("home_score"), ga=Sum("away_score"),
                pts=Sum(Case(
                    When(home_score__gt=F("away_score"), then=Value(3)),
                    When(home_score=F("away_score"), then=Value(1)),
                    default=Value(0), output_field=IntegerField(),
                )),
            )
            away_rows = played_fixtures.values("away_id").annotate(
                gp=Count("id"),
                wins=Sum(Case(When(away_score__gt=F("home_score"), then=Value(1)), default=Value(0), output_field=IntegerField())),
                draws=Sum(Case(When(away_score=F("home_score"), then=Value(1)), default=Value(0), output_field=IntegerField())),
                loses=Sum(Case(When(away_score__lt=F("home_score"), then=Value(1)), default=Value(0), output_field=IntegerField())),
                gf=Sum("away_score"), ga=Sum("home_score"),
                pts=Sum(Case(
                    When(away_score__gt=F("home_score"), then=Value(3)),
                    When(away_score=F("home_score"), then=Value(1)),
                    default=Value(0), output_field=IntegerField(),
                )),
            )
            for rows, id_key in ((home_rows, "home_id"), (away_rows, "away_id")):
                for aggregate in rows:
                    row = standings.get(aggregate[id_key])
                    if row is None:
                        continue
                    for field in ("gp", "wins", "draws", "loses", "gf", "ga", "pts"):
                        row[field] += aggregate[field] or 0

            from managers.models import ClubFinancialSeason
            previous_sanctions = dict(ClubFinancialSeason.objects.filter(
                club_id__in=standings.keys(), season_start=season_start - 1
            ).values_list("club_id", "points_deduction"))
            table = list(standings.values())
            for row in table:
                deduction = int(previous_sanctions.get(row["club_id"], 0) or 0)
                row["points_deduction"] = deduction
                row["pts"] -= deduction
                row["gd"] = row["gf"] - row["ga"]
            table.sort(key=lambda row: (row["pts"], row["gd"], row["gf"], row["club"]), reverse=True)
            for index, row in enumerate(table, start=1):
                row["position"] = index

        # Domestic cup fixtures share the club's league value, so exclude
        # linked cup competitions explicitly from all league schedule data.
        fixture_fields = (
            "id", "gw", "watch_token__token", "home_id", "home__name", "home__image",
            "away_id", "away__name", "away__image", "home_score", "away_score", "played",
        )
        base_fixtures = SeasonFixture.objects.filter(
            league=selected_league, start=season_start, cup__isnull=True
        ).select_related("home", "away", "watch_token").only(*fixture_fields)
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
        career_recent = SeasonFixture.objects.filter(
            league=club.league,
            start=season_start,
            played=True,
        ).filter(
            Q(home_id=club.id) | Q(away_id=club.id)
        ).select_related("home", "away", "watch_token").only(*fixture_fields).order_by("-gw", "-id")[:5]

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
            .prefetch_related(
                Prefetch(
                    "career_stats",
                    queryset=PlayerSeasonStats.objects.filter(start=season_start),
                    to_attr="current_season_stats",
                ),
                Prefetch(
                    "form",
                    queryset=PlayerForm.objects.filter(start=season_start).order_by("-gw"),
                    to_attr="current_season_form",
                ),
            )
        )
        player_rows = []
        for player in players:
            season_stats = player.current_season_stats
            goals = sum(item.goals for item in season_stats)
            assists = sum(item.assists for item in season_stats)
            appearances = sum(item.apps for item in season_stats)
            current_forms = player.current_season_form[:5]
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

        # Competition-wide match statistics are separate from the league table selector.
        competition_options = [
            {"value": f"league:{name}", "label": name, "kind": "league"}
            for name in available_leagues
        ]
        career_cups = PreSeasonCup.objects.filter(
            season_start=season_start, participants=club, fixtures__isnull=False,
        ).distinct().order_by("name")
        competition_options.extend(
            {"value": f"cup:{cup.pk}", "label": cup.name, "kind": "cup"}
            for cup in career_cups
        )
        selected_competition = request.query_params.get("competition", f"league:{club.league}")
        option_values = {item["value"] for item in competition_options}
        if selected_competition not in option_values:
            selected_competition = f"league:{club.league}"

        if selected_competition.startswith("cup:"):
            competition_id = int(selected_competition.split(":", 1)[1])
            competition_fixtures = SeasonFixture.objects.filter(start=season_start, cup_id=competition_id, played=True)
            competition_name = career_cups.get(pk=competition_id).name
        else:
            competition_league = selected_competition.split(":", 1)[1]
            competition_fixtures = SeasonFixture.objects.filter(
                start=season_start, league=competition_league, cup__isnull=True, played=True,
            )
            competition_name = competition_league

        metric_fields = (
            "goals", "assists", "shots", "shots_on_target", "xg", "xa", "dribbles",
            "dribbles_complete", "progressive_carries", "progressive_passes",
            "interceptions", "tackles", "crosses", "crosses_complete", "passes",
            "passes_complete", "chance_creation", "chance_creation_complete",
            "saves", "minutes_played",
        )
        completed_fixture_ids = list(competition_fixtures.values_list("id", flat=True))
        team_stats, player_stats = {}, {}
        fixture_team_passes = {}
        team_fixture_ids = {}
        performance_rows = PlayerMatchPerformance.objects.filter(
            fixture_id__in=completed_fixture_ids
        ).select_related("player", "club")
        # Stream match records instead of retaining every related model instance
        # in memory while building the competition aggregates.
        for performance in performance_rows.iterator(chunk_size=500):
            team = team_stats.setdefault(performance.club_id, {
                "club_id": performance.club_id, "club": performance.club.name,
                "club_image": performance.club.image.url if performance.club.image else "",
                **{field: 0.0 for field in metric_fields}, "appearances": 0,
            })
            player = player_stats.setdefault(performance.player_id, {
                "player_id": performance.player_id, "name": performance.player.full_name,
                "image": performance.player.image.url if performance.player.image else "",
                "club": performance.club.name,
                "club_image": performance.club.image.url if performance.club.image else "",
                "position": performance.player.position,
                **{field: 0.0 for field in metric_fields}, "appearances": 0,
                "form_rating_total": 0.0, "form_rating_count": 0,
            })
            fixture_passes = fixture_team_passes.setdefault(performance.fixture_id, {})
            fixture_passes[performance.club_id] = fixture_passes.get(performance.club_id, 0) + int(performance.passes or 0)
            team_fixture_ids.setdefault(performance.club_id, set()).add(performance.fixture_id)
            for field in metric_fields:
                value = float(getattr(performance, field) or 0)
                team[field] += value
                player[field] += value
            if performance.appeared:
                team["appearances"] += 1
                player["appearances"] += 1
                if performance.match_rating is not None:
                    player["form_rating_total"] += float(performance.match_rating)
                    player["form_rating_count"] += 1

        def finish_competition_row(row):
            row["pass_accuracy"] = round(row["passes_complete"] / row["passes"] * 100, 1) if row["passes"] else 0.0
            row["cross_accuracy"] = round(row["crosses_complete"] / row["crosses"] * 100, 1) if row["crosses"] else 0.0
            row["dribble_accuracy"] = round(row["dribbles_complete"] / row["dribbles"] * 100, 1) if row["dribbles"] else 0.0
            row["minutes_played"] = round(row["minutes_played"], 1)
            return row

        team_rows = [
            finish_competition_row(row)
            for row in team_stats.values()
        ]
        # Team xG/xA remain averages per completed team match.
        for row in team_rows:
            match_count = len(team_fixture_ids.get(row["club_id"], set()))
            row["xg"] = round(row["xg"] / match_count, 2) if match_count else 0.0
            row["xa"] = round(row["xa"] / match_count, 2) if match_count else 0.0
        player_rows = [
            finish_competition_row(row)
            for row in player_stats.values()
        ]
        # Shot accuracy is shots on target as a percentage of total shots.
        # Defensive contributions are the season total of tackles + interceptions.
        for row in player_rows:
            row["shot_accuracy"] = round(row["shots_on_target"] / row["shots"] * 100, 1) if row["shots"] else 0.0
            row["defensive_contributions"] = row["tackles"] + row["interceptions"]
            row["form_rating"] = (
                round(row["form_rating_total"] / row["form_rating_count"], 2)
                if row["form_rating_count"] else 0.0
            )
        possession_totals = {}
        for fixture_passes in fixture_team_passes.values():
            match_total = sum(fixture_passes.values())
            if not match_total:
                continue
            for club_id, passes in fixture_passes.items():
                entry = possession_totals.setdefault(club_id, [0.0, 0])
                entry[0] += passes / match_total * 100
                entry[1] += 1
        for row in team_rows:
            possession_total = possession_totals.get(row["club_id"], [0.0, 0])
            row["possession"] = round(possession_total[0] / possession_total[1], 1) if possession_total[1] else 0.0
        team_rows.sort(key=lambda row: (row["goals"], row["xg"], row["club"]), reverse=True)
        player_leaderboards, team_leaderboards = {}, {}
        for metric in ("goals", "assists", "shot_accuracy", "pass_accuracy",
                       "chance_creation", "saves", "progressive_passes", "progressive_carries",
                       "defensive_contributions", "dribbles_complete", "form_rating"):
            player_leaderboards[metric] = sorted(
                (
                    row for row in player_rows
                    if row[metric] > 0 and (metric != "form_rating" or row["appearances"] >= 3)
                ),
                key=lambda row: (row[metric], row["appearances"], row["name"]), reverse=True,
            )[:10]
        for metric in ("goals", "xg", "xa", "assists", "possession", "passes", "pass_accuracy", "shots", "chance_creation",
                       "tackles", "interceptions", "saves", "progressive_passes", "progressive_carries"):
            team_leaderboards[metric] = sorted(
                (row for row in team_rows if row[metric] > 0),
                key=lambda row: (row[metric], row["club"]), reverse=True,
            )[:10]
        return Response({
            "league": selected_league,
            "career_league": club.league,
            "available_leagues": available_leagues,
            "club_id": club.id,
            "club_transfer_budget": club.transfer_budget,
            "available_transfer_budget": career.available_transfer_budget,
            "budget_access_percentage": career.budget_access_percentage,
            "table": table,
            "upcoming_fixtures": [serialize_fixture(item) for item in upcoming],
            "career_fixtures": [serialize_fixture(item) for item in career_upcoming],
            "remaining_by_opponent": remaining_by_opponent,
            "recent_results": [serialize_fixture(item) for item in recent],
            "career_recent_results": [serialize_fixture(item) for item in career_recent],
            "leaderboards": {
                "top_scorers": top_scorers,
                "top_assists": top_assists,
                "best_form": best_form,
                "midfield_form": midfield_form,
            },
            "competition_options": competition_options,
            "selected_competition": selected_competition,
            "competition_stats": {
                "name": competition_name,
                "played_fixtures": len(completed_fixture_ids),
                "teams": team_rows,
                "team_leaderboards": team_leaderboards,
                "player_leaderboards": player_leaderboards,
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

    def get(self, request):
        career_id = request.query_params.get("career_id")
        try:
            career = ManagerCareer.objects.select_related("club").get(pk=career_id)
        except (ManagerCareer.DoesNotExist, TypeError, ValueError):
            return Response({"message": "Career save not found."}, status=status.HTTP_404_NOT_FOUND)

        available_leagues = list(
            Club.objects.values_list("league", flat=True)
            .distinct().order_by("league")
        )
        selected_league = request.query_params.get("league") or "All leagues"
        if selected_league != "All leagues" and selected_league not in available_leagues:
            return Response({"message": "Choose a valid league to scout."}, status=status.HTTP_400_BAD_REQUEST)

        # Keep the player/club filtering in one composable queryset. The former
        # raw-SQL -> Python ID list -> id__in ORM round-trip loaded the same player
        # population twice and built a potentially large IN clause.
        club_id = request.query_params.get("club_id", "").strip()
        if club_id:
            try:
                club_id = int(club_id)
            except (TypeError, ValueError):
                return Response({"message": "Choose a valid club."}, status=status.HTTP_400_BAD_REQUEST)

        base_players = Player.objects.filter(club__isnull=False)
        if selected_league != "All leagues":
            base_players = base_players.filter(club__league=selected_league)
        if club_id:
            base_players = base_players.filter(club_id=club_id)

        available_clubs = list(
            base_players.order_by("club__name")
            .values("club_id", "club__name").distinct()
        )
        clubs = [{"id": item["club_id"], "name": item["club__name"]} for item in available_clubs]
        if club_id and not clubs:
            return Response({"message": "That club is not in the selected league."}, status=status.HTTP_400_BAD_REQUEST)

        available_positions = list(
            base_players.order_by().values_list("position", flat=True).distinct().order_by("position")
        )
        players = base_players
        search = str(request.query_params.get("search", "")).strip().casefold()
        if search:
            # icontains keeps player and club-name matching case-insensitive.
            players = players.filter(
                Q(full_name__icontains=search) | Q(club__name__icontains=search)
            )
        position = str(request.query_params.get("position", "")).strip()
        if position:
            if position not in available_positions:
                return Response({"message": "That position is not available for the selected league and club."}, status=status.HTTP_400_BAD_REQUEST)
            players = players.filter(position=position)
        try:
            min_age = int(request.query_params.get("min_age", 16))
            max_age = int(request.query_params.get("max_age", 100))
            min_overall = float(request.query_params.get("min_overall", 0))
        except (TypeError, ValueError):
            return Response({"message": "Age and overall filters must be valid numbers."}, status=status.HTTP_400_BAD_REQUEST)
        if min_age < 0 or max_age > 100 or min_age > max_age or min_overall < 0 or min_overall > 10:
            return Response({"message": "Check your age and minimum overall filters."}, status=status.HTTP_400_BAD_REQUEST)

        # Player.age stores the player's birth year, not their current age.
        # Convert the requested age range into birth-year bounds before querying.
        current_year = season_year()["start"]
        players = players.filter(
            age__gte=current_year - max_age,
            age__lte=current_year - min_age,
        )
        players = players.select_related(
            "club", "gk", "passing", "control", "vision", "positioning", "dribbling",
            "shooting", "finishing", "heading", "interceptions", "tackling", "speed",
            "fitness", "stamina", "crossing", "physicality",
        ).prefetch_related(
            "traits",
            # Keep the prefetch narrow; the serializer only reads these fields.
            # Django 4.0 does not support sliced per-parent prefetch querysets.
            Prefetch(
                "form",
                queryset=PlayerForm.objects.only("id", "player", "form", "gw").order_by("-gw"),
            ),
        ).order_by("full_name")
        managed_club_ids = set(ManagerCareer.objects.values_list("club_id", flat=True))
        active_loan_ids = active_loan_player_ids(players.values_list("id", flat=True))
        rows = []
        for player in players:
            overall = self.player_overall(player)
            if overall < min_overall:
                continue

            position_group = next(
                (group for group, accepted in POSITION_GROUPS.items() if player.position in accepted),
                None,
            )
            valuation_overall = (
                _role_overall(player, position_group) if position_group else overall
            )
            player_age = _age(player, current_year)
            recent_forms = [item.form for item in list(player.form.all())[:5]]
            form_rating = (
                round(sum(recent_forms) / len(recent_forms), 2) if recent_forms else 6.5
            )
            valuation = _market_valuation(valuation_overall, player_age, form_rating)

            rows.append({
                "player_id": player.id,
                "name": player.full_name,
                "image": player.image.url if player.image else "",
                "age": player_age,
                "position": player.position,
                "overall": overall,
                "club_id": player.club_id,
                "club": player.club.name,
                "club_image": player.club.image.url if player.club.image else "",
                "league": player.club.league,
                "value": valuation["market_value"],
                "market_value": valuation["market_value"],
                "value_change_amount": valuation["value_change_amount"],
                "value_change_percent": valuation["value_change_percent"],
                "form_rating": form_rating,
                "transfer_status": player.transfer_status,
                "can_approach_loan": (
                    player.transfer_status == TransferStatusChoices.NOT_FOR_SALE
                    and player.club_id not in managed_club_ids
                    and player.pk not in active_loan_ids
                ),
                "style_badges": build_style_badges(
                    speed=player.speed.overall(),
                    dribbling=player.dribbling.overall(),
                    vision=player.vision.overall(),
                    passing=player.passing.overall(),
                    positioning=player.positioning.overall(),
                    interceptions=player.interceptions.overall(),
                    tackling=player.tackling.overall(),
                    physicality=player.physicality.overall(),
                    position=player.position,
                ),
                "traits": [trait.title for trait in player.traits.all()],
            })
        rows.sort(key=lambda row: (-row["overall"], row["age"], row["name"].casefold()))
        return Response({
            "league": selected_league,
            "selected_club_id": club_id or "",
            "available_leagues": available_leagues,
            "available_clubs": clubs,
            "available_positions": available_positions,
            "total": len(rows),
            "players": rows,
        }, status=status.HTTP_200_OK)



class CareerRecruitmentAPI(APIView):
    """Persistent manager shortlist and incoming permanent transfer negotiations."""


    @staticmethod
    def _send_mail(career, event_key, subject, body, sender="Transfer Desk", category="transfer"):
        return CareerInboxMessage.objects.get_or_create(
            career=career,
            event_key=event_key,
            defaults={"subject": subject, "body": body, "sender": sender, "category": category},
        )[0]

    @staticmethod
    def _career(career_id):
        try:
            return ManagerCareer.objects.select_related("club").get(pk=career_id)
        except (ManagerCareer.DoesNotExist, TypeError, ValueError):
            return None

    @staticmethod
    def _completion_block_reason(career, offer):
        """Explain the same conditions checked when the manager completes a signing."""
        if offer.status != "agreed":
            return ""
        buyer = career.club
        if not career_transfer_window_state(buyer)["is_open"]:
            return "The transfer window is currently closed."
        fee = int(offer.offer_amount or 0)
        upfront = upfront_transfer_payment(fee)
        available_budget = max(0, int(buyer.transfer_budget or 0))
        from managers.financial_fair_play import transfer_commitment_allowed
        financially_allowed, financial_message = transfer_commitment_allowed(
            buyer, season_year()["start"], upfront
        )
        if not financially_allowed:
            return financial_message
        if upfront > available_budget:
            return f"You need {upfront_transfer_payment(fee):,} upfront, but only {available_budget:,} is available in your transfer budget."
        if buyer.player_club.count() >= 40:
            return "Your senior squad already has 40 players. Make room before completing the signing."
        if offer.player.club_id != offer.seller_club_id:
            return "The player is no longer at the selling club."
        if player_is_on_loan(offer.player_id):
            return "The player is currently on loan and cannot be signed from their borrowing club."
        return ""

    @classmethod
    def _payload(cls, career):
        shortlist = Shortlist.objects.filter(club=career.club).first() or Shortlist.objects.create(club=career.club)
        targets = shortlist.players.select_related("club").order_by("full_name")
        rows = [{
            "player_id": player.id,
            "name": player.full_name,
            "image": player.image.url if player.image else "",
            "position": player.position,
            "club": player.club.name if player.club else "Free agent",
            "club_id": player.club_id,
            "age": _age(player, season_year()["start"]),
            "overall": CareerScoutingAPI.player_overall(player),
            "market_value": _market_valuation(
                _role_overall(player, next(
                    (group for group, accepted in POSITION_GROUPS.items() if player.position in accepted),
                    "ST",
                )),
                _age(player, season_year()["start"]), 6.5,
            )["market_value"],
        } for player in targets]
        offers = CareerTransferOffer.objects.filter(
            buyer_club=career.club
        ).select_related("player", "seller_club").order_by("-created_at")
        offer_rows = []
        for offer in offers:
            payment_fee = (
                offer.counter_amount
                if offer.status == "buyer_countered" and offer.counter_amount is not None
                else offer.offer_amount
            )
            upfront_amount = upfront_transfer_payment(payment_fee)
            offer_rows.append({
                "id": offer.id,
                "player_id": offer.player_id,
                "player": offer.player.full_name,
                "image": offer.player.image.url if offer.player.image else "",
                "position": offer.player.position,
                "seller_club": offer.seller_club.name,
                "offer_amount": offer.offer_amount,
                "upfront_amount": upfront_amount,
                "instalment_amount": payment_fee - upfront_amount,
                "instalment_due_season": season_year()["start"] + 1,
                "seller_counter": offer.counter_amount,
                "status": offer.status,
                "completion_block_reason": cls._completion_block_reason(career, offer),
                "negotiation_rounds": offer.negotiation_rounds,
                "next_action_date": offer.next_action_date.isoformat() if offer.next_action_date else None,
                "created_at": offer.created_at,
            })
        return {
            "shortlist": rows,
            "offers": offer_rows,
            "available_transfer_budget": career.available_transfer_budget,
            "club_transfer_budget": career.club.transfer_budget,
        }

    def get(self, request):
        career = self._career(request.query_params.get("career_id"))
        if career is None:
            return Response({"message": "Career save not found."}, status=status.HTTP_404_NOT_FOUND)
        month_value = request.query_params.get("month")
        if month_value:
            try:
                year, month = [int(part) for part in month_value.split("-", 1)]
                month_start = date(year, month, 1)
            except (TypeError, ValueError):
                return Response({"message": "Month must use YYYY-MM format."}, status=status.HTTP_400_BAD_REQUEST)
            return Response(self._payload_for_month(career, month_start), status=status.HTTP_200_OK)
        return Response(self._payload(career), status=status.HTTP_200_OK)

    @classmethod
    def _payload_for_month(cls, career, month_start):
        original_date = career.current_date
        payload = cls._payload(career)
        payload["events"] = cls._events_for_month(career, month_start)
        payload["display_month"] = month_start.strftime("%Y-%m")
        payload["current_date"] = original_date.isoformat()
        return payload

    @staticmethod
    def _events_for_month(career, month_start):
        if month_start.month == 12:
            next_month = month_start.replace(year=month_start.year + 1, month=1)
        else:
            next_month = month_start.replace(month=month_start.month + 1)
        fixtures = SeasonFixture.objects.filter(
            scheduled_date__gte=month_start, scheduled_date__lt=next_month,
        ).select_related("home", "away", "watch_token", "cup").order_by("scheduled_date", "league", "id")
        return [{
            "id": f"fixture-{fixture.pk}", "type": "fixture",
            "date": fixture.scheduled_date.isoformat(),
            "title": f"{fixture.home.name} vs {fixture.away.name}",
            "subtitle": fixture.cup.name if fixture.cup_id else f"{fixture.league} · GW {fixture.gw}",
            "league": fixture.league, "played": fixture.played,
            "is_career_match": fixture.home_id == career.club_id or fixture.away_id == career.club_id,
            "watch_token": fixture.watch_token.token if fixture.watch_token_id and fixture.watch_token else "",
            "home": fixture.home.name, "away": fixture.away.name,
            "home_image": fixture.home.image.url if fixture.home.image else "",
            "away_image": fixture.away.image.url if fixture.away.image else "",
            "home_score": fixture.home_score, "away_score": fixture.away_score,
        } for fixture in fixtures]

    def post(self, request):
        career = self._career(request.data.get("career_id"))
        if career is None:
            return Response({"message": "Career save not found."}, status=status.HTTP_404_NOT_FOUND)
        action = request.data.get("action")
        if action in {"shortlist", "unshortlist"}:
            try:
                player_id = int(request.data.get("player_id"))
            except (TypeError, ValueError):
                return Response({"message": "Choose a valid player."}, status=status.HTTP_400_BAD_REQUEST)
            player = Player.objects.filter(pk=player_id).select_related("club").first()
            if player is None or player.club_id == career.club_id or player.club_id is None:
                return Response({"message": "Choose a player currently contracted to another club."}, status=status.HTTP_404_NOT_FOUND)
            shortlist = Shortlist.objects.filter(club=career.club).first() or Shortlist.objects.create(club=career.club)
            if action == "shortlist":
                shortlist.players.add(player)
                message = f"{player.full_name} added to your shortlist."
            else:
                shortlist.players.remove(player)
                message = f"{player.full_name} removed from your shortlist."
            return Response({"message": message, "data": self._payload(career)}, status=status.HTTP_200_OK)

        if action == "offer":
            try:
                player_id = int(request.data.get("player_id"))
                amount = int(request.data.get("offer_amount"))
            except (TypeError, ValueError):
                return Response({"message": "Enter a valid player and transfer offer."}, status=status.HTTP_400_BAD_REQUEST)
            if amount <= 0:
                return Response({"message": "Your offer must be greater than zero."}, status=status.HTTP_400_BAD_REQUEST)
            window = career_transfer_window_state(career.club)
            if not window["is_open"]:
                return Response({"message": "Formal bids can be submitted during the summer (GW1–4) or January (GW20–22) transfer windows."}, status=status.HTTP_400_BAD_REQUEST)
            with transaction.atomic():
                buyer = Club.objects.select_for_update().get(pk=career.club_id)
                available_budget = max(0, int(buyer.transfer_budget or 0))
                if upfront_transfer_payment(amount) > available_budget:
                    return Response({"message": "The 65% upfront payment exceeds the transfer budget currently made available by your board."}, status=status.HTTP_400_BAD_REQUEST)
                player = Player.objects.select_for_update(of=("self",)).select_related("club").filter(pk=player_id).first()
                if player is None or player.club_id is None or player.club_id == buyer.id:
                    return Response({"message": "That player is not available to sign."}, status=status.HTTP_404_NOT_FOUND)
                if player_is_on_loan(player.pk):
                    return Response({"message": "A player currently on loan cannot be bought from their borrowing club."}, status=status.HTTP_409_CONFLICT)
                if ManagerCareer.objects.filter(club_id=player.club_id).exclude(pk=career.pk).exists():
                    return Response({"message": "That club is managed by another career save; direct negotiations are not available."}, status=status.HTTP_400_BAD_REQUEST)
                if buyer.player_club.count() >= 40:
                    return Response({"message": "Your squad already has 40 players. Make room before signing anyone."}, status=status.HTTP_409_CONFLICT)
                if CareerTransferOffer.objects.filter(
                    player=player, buyer_club=buyer, status__in=("pending", "buyer_countered", "manager_countered", "agreed")
                ).exists():
                    return Response({"message": "You already have an active negotiation for this player."}, status=status.HTTP_409_CONFLICT)

                overall = CareerScoutingAPI.player_overall(player)
                age = _age(player, season_year()["start"])
                group = next((group for group, accepted in POSITION_GROUPS.items() if player.position in accepted), "ST")
                market_value = _market_valuation(_role_overall(player, group), age, 6.5)["market_value"]
                seller_threshold = int(market_value * (1.25 if overall >= 8.0 else 1.15 if overall >= 7.0 else 1.05))
                world = FootballWorldCalendar.objects.filter(pk=1).first()
                action_date = (world.current_date if world else date(season_year()["start"], 7, 1)) + timedelta(days=1)
                offer = CareerTransferOffer.objects.create(
                    player=player,
                    seller_club=player.club,
                    buyer_club=buyer,
                    asking_price=seller_threshold,
                    market_value=market_value,
                    approach_type="manager",
                    offer_amount=amount,
                    status="pending",
                    next_action_date=action_date,
                )

            self._send_mail(
                career, f"transfer-offer-{offer.id}-submitted",
                f"{player.full_name}: transfer bid submitted",
                f"Your £{amount:,} offer for {player.full_name} has been sent to {player.club.name}. "
                f"They are expected to respond on {action_date.isoformat()}.",
            )

            message = (
                f"Your £{amount:,} bid for {player.full_name} has been sent. "
                f"{player.club.name} will respond on {action_date.strftime('%d %b')}."
            )
            return Response({"message": message, "data": self._payload(career)}, status=status.HTTP_200_OK)

        try:
            offer_id = int(request.data.get("offer_id"))
        except (TypeError, ValueError):
            return Response({"message": "Choose a valid negotiation."}, status=status.HTTP_400_BAD_REQUEST)
        with transaction.atomic():
            offer = CareerTransferOffer.objects.select_for_update().select_related("player", "seller_club").filter(
                pk=offer_id, buyer_club=career.club,
                status__in=("buyer_countered", "manager_countered", "agreed"),
            ).first()
            if offer is None:
                return Response({"message": "That negotiation is no longer active."}, status=status.HTTP_404_NOT_FOUND)
            player = Player.objects.select_for_update().get(pk=offer.player_id)
            buyer = Club.objects.select_for_update().get(pk=career.club_id)
            seller = Club.objects.select_for_update().get(pk=offer.seller_club_id)
            if action == "reject":
                offer.status = "rejected"
                offer.resolved_at = timezone.now()
                offer.save(update_fields=("status", "resolved_at"))
                self._send_mail(
                    career, f"transfer-offer-{offer.id}-manager-walkaway",
                    f"Negotiations ended: {offer.player.full_name}",
                    f"You chose not to proceed with {offer.seller_club.name} over {offer.player.full_name}. "
                    f"Your latest bid of £{offer.offer_amount:,} was withdrawn and negotiations are now closed.",
                )
                return Response({"message": "Negotiations ended. A copy has been sent to your inbox.", "data": self._payload(career)}, status=status.HTTP_200_OK)
            if action == "counter":
                try:
                    amount = int(request.data.get("offer_amount"))
                except (TypeError, ValueError):
                    return Response({"message": "Enter a valid counteroffer."}, status=status.HTTP_400_BAD_REQUEST)
                if amount <= 0 or amount <= offer.offer_amount:
                    return Response({"message": "Your revised bid must be higher than your previous offer."}, status=status.HTTP_400_BAD_REQUEST)
                available_budget = max(0, int(buyer.transfer_budget or 0))
                if upfront_transfer_payment(amount) > available_budget:
                    return Response({"message": "The 65% upfront payment exceeds your available transfer budget."}, status=status.HTTP_400_BAD_REQUEST)
                if offer.negotiation_rounds >= 3:
                    return Response({"message": "You have reached the maximum of three negotiation rounds."}, status=status.HTTP_409_CONFLICT)
                world = FootballWorldCalendar.objects.filter(pk=1).first()
                action_date = (world.current_date if world else date(season_year()["start"], 7, 1)) + timedelta(days=1)
                offer.negotiation_rounds += 1
                offer.offer_amount = amount
                offer.counter_amount = amount
                offer.status = "manager_countered"
                offer.next_action_date = action_date
                offer.save(update_fields=("negotiation_rounds", "offer_amount", "counter_amount", "status", "next_action_date"))
                message = f"Your revised £{amount:,} bid has been sent to {offer.seller_club.name}. They will respond on {action_date.strftime('%d %b')}."
                self._send_mail(
                    career, f"transfer-offer-{offer.id}-round-{offer.negotiation_rounds}",
                    f"{offer.player.full_name}: revised bid submitted",
                    message,
                )
                return Response({"message": message, "data": self._payload(career)}, status=status.HTTP_200_OK)
            if action != "accept":
                return Response({"message": "Choose accept, counter or reject."}, status=status.HTTP_400_BAD_REQUEST)
            if offer.status != "agreed" or not career_transfer_window_state(buyer)["is_open"]:
                return Response({"message": "The fee must be agreed and the transfer window open before completing this signing."}, status=status.HTTP_409_CONFLICT)
            fee = offer.offer_amount
            available_budget = max(0, int(buyer.transfer_budget or 0))
            upfront = upfront_transfer_payment(fee)
            from managers.financial_fair_play import transfer_commitment_allowed
            financially_allowed, financial_message = transfer_commitment_allowed(
                buyer, season_year()["start"], upfront
            )
            if not financially_allowed:
                return Response({"message": financial_message}, status=status.HTTP_409_CONFLICT)
            if upfront > available_budget or buyer.player_club.count() >= 40 or player.club_id != seller.id or player_is_on_loan(player.pk):
                return Response({"message": "The deal can no longer be completed: check your available budget, squad size and player availability."}, status=status.HTTP_409_CONFLICT)
            buyer.transfer_budget -= upfront
            seller.transfer_budget += upfront
            buyer.save(update_fields=("transfer_budget",))
            seller.save(update_fields=("transfer_budget",))
            player.club = buyer
            player.transfer_status = TransferStatusChoices.NOT_FOR_SALE
            player.save(update_fields=("club", "transfer_status"))
            create_permanent_transfer(
                player, buyer, seller, fee,
                season_year()["start"], season_year()["end"],
            )
            offer.status = "accepted"
            world = FootballWorldCalendar.objects.filter(pk=1).first()
            offer.next_action_date = world.current_date if world else date(season_year()["start"], 7, 1)
            offer.resolved_at = timezone.now()
            offer.save(update_fields=("status", "next_action_date", "resolved_at"))
            self._send_mail(
                career, f"transfer-offer-{offer.id}-completed",
                f"Welcome to {buyer.name}: {player.full_name} signed",
                f"The transfer of {player.full_name} from {seller.name} has been completed for £{fee:,}. "
                f"£{upfront:,} has been paid upfront, with £{fee - upfront:,} due in the summer {season_year()['start'] + 1} transfer window. "
                "The player is now part of your first-team squad.",
            )
        return Response({
            "message": f"{player.full_name} has signed for {buyer.name}.",
            "data": self._payload(career),
        }, status=status.HTTP_200_OK)


class CareerInboxAPI(APIView):
    """Manager career inbox for transfer responses and shortlisted-player alerts."""

    def get(self, request):
        try:
            career = ManagerCareer.objects.select_related("club").get(pk=request.query_params.get("career_id"))
        except (ManagerCareer.DoesNotExist, TypeError, ValueError):
            return Response({"message": "Career save not found."}, status=status.HTTP_404_NOT_FOUND)

        shortlist = Shortlist.objects.filter(club=career.club).first()
        if shortlist:
            shortlisted_ids = list(shortlist.players.values_list("id", flat=True))
            moved_transfers = Transfer.objects.filter(
                player_id__in=shortlisted_ids,
                start=season_year()["start"],
            ).select_related("player", "club_out", "club_in").order_by("player_id", "-real_date", "-id")
            seen_players = set()
            for transfer in moved_transfers:
                if transfer.player_id in seen_players:
                    continue
                seen_players.add(transfer.player_id)
                if transfer.club_in_id == career.club_id:
                    subject = f"Shortlist update: {transfer.player.full_name} joined your club"
                    body = f"{transfer.player.full_name}, who was on your shortlist, has joined {career.club.name} from {transfer.club_out.name}."
                else:
                    subject = f"Shortlist alert: {transfer.player.full_name} has moved"
                    body = (
                        f"{transfer.player.full_name}, who was on your shortlist, has completed a move "
                        f"from {transfer.club_out.name} to {transfer.club_in.name} for £{int(transfer.cost or 0):,}. "
                        "The player may no longer be available for your recruitment plans."
                    )
                CareerInboxMessage.objects.get_or_create(
                    career=career,
                    event_key=f"shortlisted-player-transfer-{transfer.id}",
                    defaults={"category": "scouting", "sender": "Scouting Network", "subject": subject, "body": body},
                )

        messages = CareerInboxMessage.objects.filter(career=career).order_by("-created_at", "-id")
        return Response({
            "messages": [{
                "id": item.id, "category": item.category, "sender": item.sender,
                "subject": item.subject, "body": item.body,
                "is_read": item.is_read, "created_at": item.created_at,
            } for item in messages[:100]],
            "unread_count": messages.filter(is_read=False).count(),
        }, status=status.HTTP_200_OK)

    def post(self, request):
        try:
            career = ManagerCareer.objects.get(pk=request.data.get("career_id"))
        except (ManagerCareer.DoesNotExist, TypeError, ValueError):
            return Response({"message": "Career save not found."}, status=status.HTTP_404_NOT_FOUND)
        action = request.data.get("action")
        if action == "mark_all_read":
            CareerInboxMessage.objects.filter(career=career, is_read=False).update(is_read=True)
        elif action == "mark_read":
            try:
                message_id = int(request.data.get("message_id"))
            except (TypeError, ValueError):
                return Response({"message": "Choose a valid email."}, status=status.HTTP_400_BAD_REQUEST)
            updated = CareerInboxMessage.objects.filter(career=career, pk=message_id).update(is_read=True)
            if not updated:
                return Response({"message": "Email not found."}, status=status.HTTP_404_NOT_FOUND)
        else:
            return Response({"message": "Choose mark_read or mark_all_read."}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"message": "Inbox updated."}, status=status.HTTP_200_OK)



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
            .filter(start=current_season["start"], played=False)
            .filter(Q(home=career.club) | Q(away=career.club))
            .select_related("home", "away", "watch_token", "cup")
            .order_by("scheduled_date", "id")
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
                "cup_name": fixture.cup.name if fixture.cup_id else "",
                "cup_round": fixture.cup_round,
                "is_pre_season_cup": fixture.league == LeagueChoices.PRE_SEASON_CUP,
                "date": fixture.scheduled_date.isoformat(),
                "can_prepare": fixture.scheduled_date <= FootballWorldCalendar.objects.get_or_create(
                    pk=1, defaults={"current_date": date(current_season["start"], 7, 1)}
                )[0].current_date,
                "start": fixture.start,
                "end": fixture.end,
                "home": fixture.home.name,
                "away": fixture.away.name,
                "home_image": fixture.home.image.url if fixture.home.image else "",
                "away_image": fixture.away.image.url if fixture.away.image else "",
                "is_home": fixture.home_id == career.club_id,
            }
        }, status=status.HTTP_200_OK)




class CareerPlayerSalesAPI(APIView):
    """Manage permanent transfer listings and incoming AI club bids."""

    @staticmethod
    def _career(career_id):
        try:
            return ManagerCareer.objects.select_related("club").get(pk=career_id)
        except (ManagerCareer.DoesNotExist, TypeError, ValueError):
            return None

    @staticmethod
    def _payload(career):
        current_year = season_year()["start"]
        players = Player.objects.filter(club=career.club).select_related(
            "gk", "passing", "control", "vision", "positioning", "dribbling",
            "shooting", "finishing", "heading", "interceptions", "tackling",
            "speed", "fitness", "stamina", "crossing", "physicality", "club",
        ).prefetch_related(
            Prefetch("form", queryset=PlayerForm.objects.order_by("-gw"))
        ).order_by("position", "full_name")
        player_overalls = {
            row["id"]: row.get("overall")
            for row in career.club.player_club.all().overall()
        }
        offers = CareerTransferOffer.objects.filter(seller_club=career.club).select_related("player", "buyer_club").order_by("-created_at")
        offers_by_player = {}
        for offer in offers:
            current_fee = (
                offer.counter_amount
                if offer.status == "manager_countered" and offer.counter_amount is not None
                else offer.buyer_counter_amount
                if offer.status == "buyer_countered" and offer.buyer_counter_amount is not None
                else offer.offer_amount
            )
            upfront_amount = upfront_transfer_payment(current_fee)
            offers_by_player.setdefault(offer.player_id, []).append({
                "id": offer.id,
                "buyer_club": offer.buyer_club.name,
                "buyer_club_id": offer.buyer_club_id,
                "asking_price": offer.asking_price,
                "market_value": offer.market_value,
                "approach_type": offer.approach_type,
                "offer_amount": offer.offer_amount,
                "upfront_amount": upfront_amount,
                "instalment_amount": current_fee - upfront_amount,
                "instalment_due_season": current_year + 1,
                "counter_amount": offer.counter_amount,
                "buyer_counter_amount": offer.buyer_counter_amount,
                "negotiation_rounds": offer.negotiation_rounds,
                "status": offer.status,
                "next_action_date": offer.next_action_date.isoformat() if offer.next_action_date else None,
                "created_at": offer.created_at,
            })
        player_rows = []
        for player in players:
            age = _age(player, current_year)
            recent_forms = [item.form for item in list(player.form.all())[:5]]
            form_rating = sum(recent_forms) / len(recent_forms) if recent_forms else 6.5
            market_value = _market_valuation(
                float(player_overalls.get(player.id) or 0), age, form_rating
            )["market_value"]
            player_rows.append({
                "id": player.id,
                "name": player.full_name,
                "image": player.image.url if player.image else "",
                "position": player.position,
                "age": age,
                "value": market_value,
                "market_value": market_value,
                "transfer_status": player.transfer_status,
                "offers": offers_by_player.get(player.id, []),
            })
        return {
            "club": career.club.name,
            "club_id": career.club_id,
            "transfer_budget": career.available_transfer_budget,
            "players": player_rows,
        }

    def get(self, request):
        career = self._career(request.query_params.get("career_id"))
        if career is None:
            return Response({"message": "Career save not found."}, status=status.HTTP_404_NOT_FOUND)
        from managers.loan_management import process_due_loan_returns_for_career
        process_due_loan_returns_for_career(career)
        return Response(self._payload(career), status=status.HTTP_200_OK)

    def post(self, request):
        career = self._career(request.data.get("career_id"))
        if career is None:
            return Response({"message": "Career save not found."}, status=status.HTTP_404_NOT_FOUND)

        action = request.data.get("action")
        try:
            player_id = int(request.data.get("player_id"))
        except (TypeError, ValueError):
            player_id = None
        if action not in {"list", "delist", "accept", "reject", "counter"}:
            return Response({"message": "Choose a valid transfer action."}, status=status.HTTP_400_BAD_REQUEST)

        if action in {"list", "delist"}:
            player = Player.objects.filter(pk=player_id, club=career.club).first()
            if player is None:
                return Response({"message": "That player is not part of your current squad."}, status=status.HTTP_404_NOT_FOUND)

            if action == "delist":
                player.transfer_status = TransferStatusChoices.NOT_FOR_SALE
                player.save(update_fields=("transfer_status",))
                CareerTransferListing.objects.filter(career=career, player=player, status="active").update(status="withdrawn", updated_at=timezone.now())
                CareerTransferOffer.objects.filter(
                    player=player, seller_club=career.club,
                    status__in=("pending", "buyer_countered", "manager_countered", "agreed"),
                ).update(status="rejected", resolved_at=timezone.now())
                return Response({"message": f"{player.full_name} has been removed from the transfer list.", "data": self._payload(career)}, status=status.HTTP_200_OK)

            if player_is_on_loan(player.pk):
                return Response({"message": "A player currently on loan cannot be listed for permanent sale by their borrowing club."}, status=status.HTTP_409_CONFLICT)
            if player.transfer_status == TransferStatusChoices.LOAN_LISTED:
                return Response({"message": "Remove the player from the loan list before listing them for a permanent sale."}, status=status.HTTP_400_BAD_REQUEST)

            if player.transfer_status != TransferStatusChoices.TRANSFER_LISTED:
                available_squad = list(
                    career.club.player_club.filter(
                        transfer_status=TransferStatusChoices.NOT_FOR_SALE
                    ).prefetch_related("alt_position")
                )
                requirements = formation_requirements(career_formation(career))
                if not can_release_player(available_squad, player, requirements):
                    return Response({
                        "message": "Your squad would fall below the two-player cover required for your current formation in one or more positions."
                    }, status=status.HTTP_400_BAD_REQUEST)

            try:
                asking_price = int(request.data.get("asking_price"))
            except (TypeError, ValueError):
                return Response({"message": "Enter a valid asking price."}, status=status.HTTP_400_BAD_REQUEST)
            if asking_price <= 0:
                return Response({"message": "The asking price must be greater than zero."}, status=status.HTTP_400_BAD_REQUEST)

            window_state = career_transfer_window_state(career.club)
            if not window_state["is_open"]:
                return Response({"message": "Players can only be listed during the summer (GW1–4) or January (GW20–22) transfer windows."}, status=status.HTTP_400_BAD_REQUEST)
            player.transfer_status = TransferStatusChoices.TRANSFER_LISTED
            player.save(update_fields=("transfer_status",))
            CareerTransferListing.objects.filter(
                career=career, player=player, status="active"
            ).update(status="withdrawn", updated_at=timezone.now())
            CareerTransferListing.objects.create(
                career=career,
                player=player,
                seller_club=career.club,
                asking_price=asking_price,
                season_start=season_year()["start"],
                listed_gameweek=window_state["current_gameweek"],
                last_interest_gameweek=0,
                status="active",
            )
            return Response({"message": f"{player.full_name} has been listed for transfer.", "data": self._payload(career)}, status=status.HTTP_200_OK)

        try:
            offer_id = int(request.data.get("offer_id"))
        except (TypeError, ValueError):
            return Response({"message": "Choose a valid offer."}, status=status.HTTP_400_BAD_REQUEST)
        offer = CareerTransferOffer.objects.select_related("player", "buyer_club").filter(
            pk=offer_id, seller_club=career.club,
            status__in=("pending", "buyer_countered", "manager_countered", "agreed"),
        ).first()
        if offer is None:
            return Response({"message": "That offer is no longer available."}, status=status.HTTP_404_NOT_FOUND)

        if action == "reject":
            offer.status = "rejected"
            offer.resolved_at = timezone.now()
            offer.save(update_fields=("status", "resolved_at"))
            return Response({"message": "Offer rejected.", "data": self._payload(career)}, status=status.HTTP_200_OK)

        if action == "counter":
            try:
                counter_amount = int(request.data.get("counter_amount"))
            except (TypeError, ValueError):
                return Response({"message": "Enter a valid counteroffer amount."}, status=status.HTTP_400_BAD_REQUEST)
            if counter_amount <= 0:
                return Response({"message": "Your counteroffer must be greater than zero."}, status=status.HTTP_400_BAD_REQUEST)
            with transaction.atomic():
                offer = CareerTransferOffer.objects.select_for_update().select_related("buyer_club").get(pk=offer.pk)
                buyer = Club.objects.select_for_update().get(pk=offer.buyer_club_id)
                current_amount = (
                    offer.buyer_counter_amount
                    if offer.status == "buyer_countered" and offer.buyer_counter_amount is not None
                    else offer.offer_amount
                )
                if offer.status not in {"pending", "buyer_countered", "agreed"}:
                    return Response({"message": "This offer is no longer open for negotiation."}, status=status.HTTP_409_CONFLICT)
                if counter_amount <= current_amount:
                    return Response({"message": "Your counteroffer must be higher than the club's current offer."}, status=status.HTTP_400_BAD_REQUEST)
                if offer.negotiation_rounds >= 3:
                    return Response({"message": "You have reached the maximum of three negotiation rounds."}, status=status.HTTP_409_CONFLICT)

                world = FootballWorldCalendar.objects.filter(pk=1).first()
                action_date = (world.current_date if world else date(season_year()["start"], 7, 1)) + timedelta(days=1)
                offer.negotiation_rounds += 1
                offer.counter_amount = counter_amount
                offer.buyer_counter_amount = None
                offer.status = "manager_countered"
                offer.next_action_date = action_date
                offer.save(update_fields=(
                    "negotiation_rounds", "counter_amount", "buyer_counter_amount",
                    "status", "next_action_date",
                ))
                message = f"Your £{counter_amount:,} counteroffer has been sent to {buyer.name}. They will respond on {action_date.strftime('%d %b')}."
            return Response({
                "message": message,
                "data": self._payload(career),
            }, status=status.HTTP_200_OK)

        if action == "accept" and not career_transfer_window_state(career.club)["is_open"]:
            return Response({
                "message": "The transfer window is closed. You can negotiate now, but the deal can only be completed during the summer (GW1–4) or January (GW20–22) window."
            }, status=status.HTTP_409_CONFLICT)

        with transaction.atomic():
            offer = CareerTransferOffer.objects.select_for_update().select_related("player", "buyer_club", "seller_club").get(pk=offer.pk)
            player = Player.objects.select_for_update().get(pk=offer.player_id)
            buyer = Club.objects.select_for_update().get(pk=offer.buyer_club_id)
            seller = Club.objects.select_for_update().get(pk=offer.seller_club_id)
            if offer.status not in {"pending", "buyer_countered", "agreed"} or player.club_id != seller.id or player_is_on_loan(player.pk):
                return Response({"message": "This offer can no longer be accepted."}, status=status.HTTP_409_CONFLICT)
            final_fee = (
                offer.buyer_counter_amount
                if offer.status == "buyer_countered" and offer.buyer_counter_amount is not None
                else offer.offer_amount
            )
            from managers.financial_fair_play import transfer_commitment_allowed
            upfront_amount = upfront_transfer_payment(final_fee)
            allowed, reason = transfer_commitment_allowed(
                buyer, season_year()["start"], upfront_amount
            )
            if not allowed:
                return Response({"message": reason}, status=status.HTTP_409_CONFLICT)
            if upfront_amount > buyer.transfer_budget:
                return Response({"message": f"{buyer.name} no longer has enough budget for the 65% upfront payment."}, status=status.HTTP_409_CONFLICT)
            if buyer.player_club.count() >= 40:
                return Response({"message": f"{buyer.name} already has 40 players and cannot sign another player."}, status=status.HTTP_409_CONFLICT)

            upfront = upfront_transfer_payment(final_fee)
            buyer.transfer_budget -= upfront
            seller.transfer_budget += upfront
            buyer.save(update_fields=("transfer_budget",))
            seller.save(update_fields=("transfer_budget",))
            player.club = buyer
            player.transfer_status = TransferStatusChoices.NOT_FOR_SALE
            player.save(update_fields=("club", "transfer_status"))
            # Remove a sold player from saved tactical selections so the next
            # team sheet cannot retain a player who has left the club.
            draft = ManagerTacticsDraft.objects.filter(career=career).first()
            if draft:
                draft.starting_xi = [slot for slot in draft.starting_xi if slot.get("player_id") != player.id]
                draft.substitutes = [player_id for player_id in draft.substitutes if player_id != player.id]
                for slot_data in (draft.slots or {}).values():
                    slot_data["starting_xi"] = [
                        slot for slot in slot_data.get("starting_xi", [])
                        if slot.get("player_id") != player.id
                    ]
                    slot_data["substitutes"] = [
                        player_id for player_id in slot_data.get("substitutes", [])
                        if player_id != player.id
                    ]
                draft.save(update_fields=("starting_xi", "substitutes", "slots", "updated_at"))
            create_permanent_transfer(
                player, buyer, seller, final_fee,
                season_year()["start"], season_year()["end"],
            )
            offer.status = "accepted"
            world = FootballWorldCalendar.objects.filter(pk=1).first()
            offer.next_action_date = world.current_date if world else date(season_year()["start"], 7, 1)
            offer.resolved_at = timezone.now()
            CareerTransferListing.objects.filter(career=career, player=player, status="active").update(status="completed", updated_at=timezone.now())
            offer.save(update_fields=("status", "next_action_date", "resolved_at"))
            CareerTransferOffer.objects.filter(
                player=player, seller_club=seller,
                status__in=("pending", "buyer_countered", "manager_countered", "agreed"),
            ).exclude(pk=offer.pk).update(status="rejected", resolved_at=timezone.now())

        return Response({"message": f"{player.full_name} has been sold to {buyer.name}.", "data": self._payload(career)}, status=status.HTTP_200_OK)


def career_transfer_window_state(club):
    """Use the shared in-game date for transfer-window availability."""
    world = FootballWorldCalendar.objects.filter(pk=1).first()
    current_date = world.current_date if world else date(season_year()["start"], 7, 1)
    season_start = CareerCalendarAPI._season_start_for_date(current_date)
    fixtures = SeasonFixture.objects.filter(start=season_start, league=club.league)
    next_gameweek = fixtures.filter(
        Q(home_id=club.id) | Q(away_id=club.id),
        played=False,
    ).order_by("gw").values_list("gw", flat=True).first()
    if next_gameweek is None:
        latest = fixtures.aggregate(latest=Max("gw"))["latest"] or 0
        next_gameweek = latest + 1

    if (current_date.month == 7) or (current_date.month == 8):
        window = "SUMMER"
    elif current_date.month == 1:
        window = "JANUARY"
    else:
        window = None
    return {
        "current_gameweek": next_gameweek,
        "window": window,
        "is_open": window is not None,
        "label": "Summer" if window == "SUMMER" else "January" if window == "JANUARY" else "Closed",
        "current_date": current_date.isoformat(),
    }

def career_loan_position_group(position):
    if position == "GK":
        return "goalkeeper", {"GK"}
    if position in {"CB", "RCB", "LCB", "RB", "LB", "RWB", "LWB"}:
        return "defence", {"CB", "RCB", "LCB", "RB", "LB", "RWB", "LWB"}
    if position in {"CDM", "RCDM", "LCDM", "CM", "RCM", "LCM", "CAM", "LAM", "RAM"}:
        return "midfield", {"CDM", "RCDM", "LCDM", "CM", "RCM", "LCM", "CAM", "LAM", "RAM"}
    return "attack", {"ST", "LS", "RS", "LW", "RW", "LM", "RM"}


class CareerLoanMarketAPI(APIView):
    """Assistant-coach recommendations, outgoing listings and manager/AI loan approaches."""

    @staticmethod
    def _career(career_id):
        try:
            return ManagerCareer.objects.select_related("club", "manager").get(pk=career_id)
        except (ManagerCareer.DoesNotExist, TypeError, ValueError):
            return None

    @staticmethod
    def _interest_for_player(career, player, player_overall, playing_time):
        interested = []
        clubs = list(
            Club.objects.exclude(pk=career.club_id).filter(
                country=career.club.country
            ).order_by("influence", "name")
        )
        formations = manager_formations(clubs)
        players_by_club, ratings_by_player = load_market_snapshot(clubs)
        for club in clubs:
            squad = players_by_club.get(club.pk, [])
            requirements = formation_requirements(formations[club.pk])
            depths = role_depths(squad, requirements)
            useful_roles = [
                role for role, required in requirements.items()
                if role in player_roles(player) and depths.get(role, 0) < required
            ]
            if not useful_roles:
                continue
            role_averages = []
            for role in useful_roles:
                members = [member for member in squad if role in player_roles(member)]
                ratings = [ratings_by_player.get(member.pk, 0.0) for member in members]
                role_averages.append(sum(ratings) / len(ratings) if ratings else 0.0)
            average_quality = min(role_averages) if role_averages else 0.0
            if player_overall < max(4.5, average_quality - 1.5):
                continue
            shortage = max(
                requirements[role] - depths.get(role, 0) for role in useful_roles
            )
            need_score = (shortage + 1) * 2
            quality_fit = max(0.0, min(3.0, player_overall - average_quality + 1.5))
            development_fit = 1.0 if playing_time == "prospect" and player.age <= 23 else 0.0
            interested.append((need_score + quality_fit + development_fit, club))
        interested.sort(key=lambda item: (-item[0], float(item[1].influence or 0), item[1].name))
        return [club for _, club in interested[:3]]

    @classmethod
    def _payload(cls, career):
        season_start = season_year()["start"]
        window_state = career_transfer_window_state(career.club)
        squad = list(
            career.club.player_club.all().select_related("club").prefetch_related("alt_position").order_by("position", "full_name")
        )
        overall_by_player = {
            row["id"]: float(row.get("overall") or 0)
            for row in career.club.player_club.all().overall()
        }
        player_ids = [player.id for player in squad]
        appearance_rows = PlayerMatchPerformance.objects.filter(
            player_id__in=player_ids, start=season_start, appeared=True
        ).values("player_id").annotate(appearances=Count("id"))
        appearances = {row["player_id"]: row["appearances"] for row in appearance_rows}
        current_gw = max(1, window_state["current_gameweek"] - 1)

        # Recommendations must preserve two-deep cover for every role in the
        # human manager's active formation, including alternate-position cover.
        available_squad = [
            player for player in squad
            if player.transfer_status == TransferStatusChoices.NOT_FOR_SALE
        ]
        requirements = formation_requirements(career_formation(career))
        role_members = {
            role: sorted(
                [member for member in available_squad if role in player_roles(member)],
                key=lambda member: overall_by_player.get(member.id, 0),
                reverse=True,
            )
            for role in requirements
        }
        ranks = {}
        for player in available_squad:
            roles = player_roles(player)
            ranked_roles = [
                (index + 1, role, len(role_members.get(role, [])))
                for role in roles
                for index, member in enumerate(role_members.get(role, []))
                if member.id == player.id
            ]
            if ranked_roles:
                rank, role_name, role_depth = min(ranked_roles, key=lambda item: item[0])
                ranks[player.id] = (rank, role_name, role_depth)

        recommendations = []
        for player in squad:
            if player.transfer_status != TransferStatusChoices.NOT_FOR_SALE:
                continue
            if not can_release_player(available_squad, player, requirements):
                continue
            age = _age(player, season_start)
            rank, group_name, group_depth = ranks.get(player.id, (1, "squad", 0))
            apps = appearances.get(player.id, 0)
            if group_depth < 3:
                continue
            expected_appearances = apps / current_gw
            young_prospect = age <= 23 and rank >= 2 and group_depth >= 3
            low_involvement = current_gw >= 3 and expected_appearances < 0.35 and rank >= 2
            surplus_player = rank >= 3 and group_depth >= 4 and expected_appearances < 0.5
            if not (young_prospect or low_involvement or surplus_player):
                continue
            reasons = []
            if young_prospect:
                reasons.append(f"aged {age} with development potential")
            if rank >= 2:
                reasons.append(f"{rank}{'th' if rank > 3 else 'nd' if rank == 2 else 'rd'} choice in {group_name}")
            if low_involvement:
                reasons.append("limited first-team appearances so far")
            elif surplus_player:
                reasons.append("strong competition for places")
            recommendations.append({
                "player_id": player.id,
                "name": player.full_name,
                "image": player.image.url if player.image else "",
                "position": player.position,
                "age": age,
                "overall": round(overall_by_player.get(player.id, 0), 1),
                "appearances": apps,
                "expected_playing_time": "Low",
                "reason": "Assistant coach assessment: " + "; ".join(reasons) + ".",
            })
        recommendations.sort(
            key=lambda item: (
                item["age"] > 23,
                item["appearances"],
                -item["age"],
                -item["overall"],
            )
        )

        listings = CareerLoanListing.objects.filter(
            career=career
        ).select_related("player", "parent_club").prefetch_related(
            "offers__borrower_club"
        ).order_by("-created_at")
        listing_rows = []
        incoming_offers = []
        active_loans = []
        for listing in listings:
            offers = []
            for offer in listing.offers.all():
                offer_row = {
                    "id": offer.id,
                    "borrower_club": offer.borrower_club.name,
                    "parent_club": listing.parent_club.name,
                    "status": offer.status,
                    "duration_gameweeks": offer.duration_gameweeks,
                    "playing_time": offer.playing_time,
                    "wage_contribution_percent": offer.wage_contribution_percent,
                    "recall_terms": offer.recall_terms,
                    "negotiation_rounds": offer.negotiation_rounds,
                    "loan_fee": offer.loan_fee,
                    "approach_type": listing.approach_type,
                    "next_action_date": offer.next_action_date.isoformat() if offer.next_action_date else None,
                    "created_at": offer.created_at,
                }
                offers.append(offer_row)
                if offer.status in {"pending", "buyer_countered", "agreed", "manager_countered"}:
                    incoming_offers.append({
                        **offer_row,
                        "listing_id": listing.id,
                        "player_id": listing.player_id,
                        "player_name": listing.player.full_name,
                        "duration_gameweeks": offer.duration_gameweeks,
                        "playing_time": offer.playing_time,
                        "wage_contribution_percent": offer.wage_contribution_percent,
                        "recall_terms": offer.recall_terms,
                        "negotiation_rounds": offer.negotiation_rounds,
                        "loan_fee": offer.loan_fee,
                        "approach_type": listing.approach_type,
                    })
            row = {
                "id": listing.id,
                "player_id": listing.player_id,
                "player_name": listing.player.full_name,
                "image": listing.player.image.url if listing.player.image else "",
                "position": listing.player.position,
                "duration_gameweeks": listing.duration_gameweeks,
                "playing_time": listing.playing_time,
                "wage_contribution_percent": listing.wage_contribution_percent,
                "recall_terms": listing.recall_terms,
                "status": listing.status,
                "offers": offers,
            }
            if listing.status != "approached":
                listing_rows.append(row)
            if listing.status == "loaned":
                agreement = getattr(listing, "agreement", None)
                if agreement:
                    active_loans.append({
                        **row,
                        "borrower_club": agreement.borrower_club.name,
                        "start_gameweek": agreement.start_gameweek,
                        "end_gameweek": agreement.end_gameweek,
                        "agreement_status": agreement.status,
                        "loan_fee": agreement.loan_fee,
                        "can_recall": (
                            agreement.recall_terms == "immediate"
                            or (agreement.recall_terms == "window" and window_state["is_open"])
                        ),
                    })

        return {
            "club": career.club.name,
            "club_id": career.club_id,
            "window": window_state,
            "recommendations": recommendations,
            "listings": listing_rows,
            "incoming_offers": incoming_offers,
            "active_loans": active_loans,
        }

    def get(self, request):
        career = self._career(request.query_params.get("career_id"))
        if career is None:
            return Response({"message": "Career save not found."}, status=status.HTTP_404_NOT_FOUND)
        return Response(self._payload(career), status=status.HTTP_200_OK)

    def post(self, request):
        career = self._career(request.data.get("career_id"))
        if career is None:
            return Response({"message": "Career save not found."}, status=status.HTTP_404_NOT_FOUND)
        from managers.loan_management import process_due_loan_returns_for_career
        process_due_loan_returns_for_career(career)
        action = request.data.get("action")
        window = career_transfer_window_state(career.club)
        if action in {"offer", "approach", "accept"} and not window["is_open"]:
            return Response({
                "message": f"The transfer window is closed (current gameweek: {window['current_gameweek']}).",
            }, status=status.HTTP_400_BAD_REQUEST)

        if action == "recall":
            try:
                listing_id = int(request.data.get("listing_id"))
            except (TypeError, ValueError):
                return Response({"message": "Choose a valid active loan."}, status=status.HTTP_400_BAD_REQUEST)

            from managers.loan_management import recall_career_loan

            agreement = CareerLoanAgreement.objects.select_related(
                "listing", "player", "parent_club", "borrower_club"
            ).filter(
                listing__pk=listing_id,
                listing__career=career,
                listing__status="loaned",
                status="active",
            ).first()
            if agreement is None:
                return Response({"message": "That player is not currently out on loan."}, status=status.HTTP_404_NOT_FOUND)
            if agreement.recall_terms == "none":
                return Response({"message": "This loan agreement does not include a recall clause."}, status=status.HTTP_400_BAD_REQUEST)
            if agreement.recall_terms == "window" and not window["is_open"]:
                return Response({"message": "This player can only be recalled during a transfer window."}, status=status.HTTP_400_BAD_REQUEST)

            if not recall_career_loan(agreement):
                return Response({"message": "This loan has already ended or been recalled."}, status=status.HTTP_409_CONFLICT)
            return Response({
                "message": f"{agreement.player.full_name} has returned from {agreement.borrower_club.name}.",
                "data": self._payload(career),
            }, status=status.HTTP_200_OK)

        if action == "approach":
            try:
                ai_listing_id = int(request.data.get("ai_listing_id")) if request.data.get("ai_listing_id") not in (None, "") else None
                target_player_id = int(request.data.get("player_id")) if request.data.get("player_id") not in (None, "") else None
                duration = int(request.data.get("duration_gameweeks"))
                wage_percent = int(request.data.get("wage_contribution_percent"))
            except (TypeError, ValueError):
                return Response({"message": "Choose a valid player or loan listing, duration and wage contribution."}, status=status.HTTP_400_BAD_REQUEST)
            if bool(ai_listing_id) == bool(target_player_id):
                return Response({"message": "Choose either a listed player or an unlisted player to approach."}, status=status.HTTP_400_BAD_REQUEST)
            playing_time = request.data.get("playing_time")
            recall_terms = request.data.get("recall_terms")
            if duration not in {4, 8, 12, 38} or not 0 <= wage_percent <= 100:
                return Response({"message": "Choose a supported duration and wage contribution between 0% and 100%."}, status=status.HTTP_400_BAD_REQUEST)
            if playing_time not in dict(CareerLoanListing.PLAYING_TIME_CHOICES):
                return Response({"message": "Choose a valid playing-time expectation."}, status=status.HTTP_400_BAD_REQUEST)
            if recall_terms not in dict(CareerLoanListing.RECALL_CHOICES):
                return Response({"message": "Choose valid recall conditions."}, status=status.HTTP_400_BAD_REQUEST)

            from managers.loan_finance import calculate_loan_fee

            with transaction.atomic():
                ai_listing = None
                if ai_listing_id:
                    # Listed players retain the existing direct-approach flow.
                    ai_listing = AIClubLoanListing.objects.select_for_update().select_related(
                        "player", "parent_club"
                    ).filter(
                        pk=ai_listing_id, season_start=season_year()["start"], status="listed",
                    ).first()
                    if ai_listing is None:
                        return Response({"message": "That player is no longer available for loan."}, status=status.HTTP_404_NOT_FOUND)
                    parent_club = ai_listing.parent_club
                    player_id = ai_listing.player_id
                else:
                    # Unlisted targets are evaluated against their club's real
                    # formation depth and exact-position top-two protection.
                    player_stub = Player.objects.select_related("club").filter(
                        pk=target_player_id,
                        club__isnull=False,
                    ).first()
                    if player_stub is None:
                        return Response({"message": "That player is no longer available to approach."}, status=status.HTTP_404_NOT_FOUND)
                    parent_club = player_stub.club
                    player_id = player_stub.pk

                if ManagerCareer.objects.filter(club_id=parent_club.pk).exists():
                    return Response({"message": "You can only approach players at AI-controlled clubs."}, status=status.HTTP_400_BAD_REQUEST)

                parent_club = Club.objects.select_for_update().get(pk=parent_club.pk)
                player = Player.objects.select_for_update().get(pk=player_id)
                if player.club_id != parent_club.pk:
                    return Response({"message": "That player is no longer at this club."}, status=status.HTTP_409_CONFLICT)
                if player_is_on_loan(player.pk):
                    return Response({"message": "A player currently out on loan cannot be approached."}, status=status.HTTP_409_CONFLICT)
                expected_status = (
                    TransferStatusChoices.LOAN_LISTED if ai_listing
                    else TransferStatusChoices.NOT_FOR_SALE
                )
                if player.transfer_status != expected_status:
                    return Response({"message": "That player is no longer available for this loan approach."}, status=status.HTTP_409_CONFLICT)

                if ai_listing is None:
                    parent_squad = list(
                        parent_club.player_club.all().prefetch_related("alt_position")
                    )
                    available_parent_squad = available_squad_players(parent_squad)
                    _, parent_ratings = load_market_snapshot([parent_club])
                    ratings = parent_ratings
                    protected_ids = top_two_by_position_ids(available_parent_squad, ratings)
                    if player.pk in protected_ids:
                        return Response({
                            "message": "The club considers this player one of its top two options in his exact position and will not loan him out."
                        }, status=status.HTTP_409_CONFLICT)
                    requirements = formation_requirements(
                        manager_formations([parent_club])[parent_club.pk]
                    )
                    if not can_release_player(available_parent_squad, player, requirements):
                        return Response({
                            "message": "The club cannot release this player without falling below its required formation depth."
                        }, status=status.HTTP_409_CONFLICT)
                if CareerLoanListing.objects.filter(career=career, player=player, status__in=("approached", "listed", "loaned")).exists():
                    return Response({"message": "You already have an active loan negotiation or agreement for this player."}, status=status.HTTP_409_CONFLICT)
                if CareerLoanOffer.objects.filter(listing__player=player, borrower_club=career.club, status__in=("pending", "buyer_countered", "manager_countered", "agreed")).exists():
                    return Response({"message": "You already have an active loan offer for this player."}, status=status.HTTP_409_CONFLICT)

                overall = CareerScoutingAPI.player_overall(player)
                loan_fee = calculate_loan_fee(player, duration, playing_time, overall=overall)
                available_budget = int(career.available_transfer_budget or 0)
                if loan_fee > available_budget:
                    return Response({"message": "The proposed loan fee exceeds the transfer budget made available by your board."}, status=status.HTTP_400_BAD_REQUEST)

                listing = CareerLoanListing.objects.create(
                    career=career, player=player, parent_club=parent_club,
                    season_start=season_year()["start"], listed_gameweek=window["current_gameweek"],
                    duration_gameweeks=duration, playing_time=playing_time,
                    wage_contribution_percent=wage_percent, recall_terms=recall_terms,
                    approach_type="manager", status="approached",
                )
                if ai_listing is not None:
                    ai_listing.status = "negotiating"
                    ai_listing.save(update_fields=("status", "updated_at"))
                else:
                    # Reserve an unlisted target while the manager confirms the
                    # agreed proposal so another market process cannot list/sell him.
                    player.transfer_status = TransferStatusChoices.LOAN_LISTED
                    player.save(update_fields=("transfer_status",))
                world = FootballWorldCalendar.objects.filter(pk=1).first()
                response_date = (world.current_date if world else date(season_year()["start"], 7, 1)) + timedelta(days=2)
                offer = CareerLoanOffer.objects.create(
                    listing=listing, borrower_club=career.club, duration_gameweeks=duration,
                    playing_time=playing_time, wage_contribution_percent=wage_percent,
                    recall_terms=recall_terms, loan_fee=loan_fee, status="pending",
                    next_action_date=response_date,
                )

            CareerInboxMessage.objects.get_or_create(
                career=career, event_key=f"manager-loan-offer-{offer.id}-submitted",
                defaults={
                    "category": "transfer", "sender": "Transfer Desk",
                    "subject": f"{player.full_name}: loan proposal submitted",
                    "body": (
                        f"Your loan proposal for {player.full_name} has been sent to {parent_club.name}. "
                        f"They are expected to respond on {response_date.isoformat()}."
                    ),
                },
            )
            return Response({
                "message": f"Your loan proposal for {player.full_name} has been sent to {parent_club.name}. They will respond on {response_date.strftime('%d %b')}.",
                "data": self._payload(career),
            }, status=status.HTTP_200_OK)

        if action == "offer":
            try:
                player_id = int(request.data.get("player_id"))
                duration = int(request.data.get("duration_gameweeks"))
                wage_percent = int(request.data.get("wage_contribution_percent"))
            except (TypeError, ValueError):
                return Response({"message": "Choose a valid player, loan duration and wage contribution."}, status=status.HTTP_400_BAD_REQUEST)
            playing_time = request.data.get("playing_time")
            recall_terms = request.data.get("recall_terms")
            if duration not in {4, 8, 12, 38} or not 0 <= wage_percent <= 100:
                return Response({"message": "Choose a supported loan duration and a wage contribution between 0% and 100%."}, status=status.HTTP_400_BAD_REQUEST)
            if playing_time not in dict(CareerLoanListing.PLAYING_TIME_CHOICES):
                return Response({"message": "Choose a valid playing-time expectation."}, status=status.HTTP_400_BAD_REQUEST)
            if recall_terms not in dict(CareerLoanListing.RECALL_CHOICES):
                return Response({"message": "Choose valid recall conditions."}, status=status.HTTP_400_BAD_REQUEST)
            player = Player.objects.filter(pk=player_id, club=career.club).first()
            if player is None:
                return Response({"message": "That player is not part of your current squad."}, status=status.HTTP_404_NOT_FOUND)
            if player.transfer_status == TransferStatusChoices.TRANSFER_LISTED:
                return Response({"message": "Remove the player from the permanent transfer list first."}, status=status.HTTP_400_BAD_REQUEST)

            available_squad = list(
                career.club.player_club.filter(
                    transfer_status=TransferStatusChoices.NOT_FOR_SALE
                ).prefetch_related("alt_position")
            )
            requirements = formation_requirements(career_formation(career))
            if not can_release_player(available_squad, player, requirements):
                return Response({
                    "message": "Your squad would fall below the two-player cover required for your current formation in one or more positions."
                }, status=status.HTTP_400_BAD_REQUEST)

            if CareerLoanListing.objects.filter(career=career, player=player, status__in=("listed", "loaned")).exists():
                return Response({"message": "This player already has an active loan listing."}, status=status.HTTP_409_CONFLICT)

            listing = CareerLoanListing.objects.create(
                career=career,
                player=player,
                parent_club=career.club,
                season_start=season_year()["start"],
                listed_gameweek=window["current_gameweek"],
                duration_gameweeks=duration,
                playing_time=playing_time,
                wage_contribution_percent=wage_percent,
                recall_terms=recall_terms,
            )
            player.transfer_status = TransferStatusChoices.LOAN_LISTED
            player.save(update_fields=("transfer_status",))
            return Response({
                "message": f"{player.full_name} has been listed for loan. Clubs will assess the opportunity as gameweeks progress; interest is not guaranteed.",
                "data": self._payload(career),
            }, status=status.HTTP_200_OK)

        if action == "withdraw":
            try:
                listing_id = int(request.data.get("listing_id"))
            except (TypeError, ValueError):
                return Response({"message": "Choose a valid loan listing."}, status=status.HTTP_400_BAD_REQUEST)
            listing = CareerLoanListing.objects.filter(
                pk=listing_id, career=career, status="listed"
            ).select_related("player").first()
            if listing is None:
                return Response({"message": "That loan listing is no longer available."}, status=status.HTTP_404_NOT_FOUND)
            listing.status = "withdrawn"
            listing.save(update_fields=("status", "updated_at"))
            listing.player.transfer_status = TransferStatusChoices.NOT_FOR_SALE
            listing.player.save(update_fields=("transfer_status",))
            listing.offers.filter(status__in=("pending", "buyer_countered", "manager_countered", "agreed")).update(status="rejected", resolved_at=timezone.now())
            return Response({"message": "Player removed from the loan list.", "data": self._payload(career)}, status=status.HTTP_200_OK)

        try:
            offer_id = int(request.data.get("offer_id"))
        except (TypeError, ValueError):
            return Response({"message": "Choose a valid loan offer."}, status=status.HTTP_400_BAD_REQUEST)
        offer = CareerLoanOffer.objects.select_related(
            "listing__player", "listing__career", "listing__parent_club", "borrower_club"
        ).filter(
            pk=offer_id, listing__career=career,
            status__in=("pending", "buyer_countered", "agreed", "manager_countered"),
        ).first()
        if offer is None:
            return Response({"message": "That loan offer is no longer available."}, status=status.HTTP_404_NOT_FOUND)

        if action == "reject":
            offer.status = "rejected"
            offer.resolved_at = timezone.now()
            offer.save(update_fields=("status", "resolved_at"))
            if offer.listing.approach_type == "manager":
                offer.listing.status = "withdrawn"
                offer.listing.save(update_fields=("status", "updated_at"))
                reserved_listing = AIClubLoanListing.objects.filter(
                    player_id=offer.listing.player_id,
                    parent_club_id=offer.listing.parent_club_id,
                    season_start=season_year()["start"],
                    status="negotiating",
                )
                if reserved_listing.exists():
                    reserved_listing.update(status="listed", updated_at=timezone.now())
                else:
                    Player.objects.filter(
                        pk=offer.listing.player_id,
                        club_id=offer.listing.parent_club_id,
                        transfer_status=TransferStatusChoices.LOAN_LISTED,
                    ).update(transfer_status=TransferStatusChoices.NOT_FOR_SALE)
            return Response({"message": "Loan offer rejected.", "data": self._payload(career)}, status=status.HTTP_200_OK)

        if action == "counter":
            try:
                duration = int(request.data.get("duration_gameweeks"))
                wage_percent = int(request.data.get("wage_contribution_percent"))
                loan_fee = int(request.data.get("loan_fee", offer.loan_fee))
            except (TypeError, ValueError):
                return Response({"message": "Enter valid loan duration and wage contribution terms."}, status=status.HTTP_400_BAD_REQUEST)
            playing_time = request.data.get("playing_time")
            recall_terms = request.data.get("recall_terms")
            if duration not in {4, 8, 12, 38} or not 0 <= wage_percent <= 100 or loan_fee < 0:
                return Response({"message": "Choose a supported duration, valid wage contribution and non-negative loan fee."}, status=status.HTTP_400_BAD_REQUEST)
            if playing_time not in dict(CareerLoanListing.PLAYING_TIME_CHOICES):
                return Response({"message": "Choose a valid playing-time expectation."}, status=status.HTTP_400_BAD_REQUEST)
            if recall_terms not in dict(CareerLoanListing.RECALL_CHOICES):
                return Response({"message": "Choose valid recall conditions."}, status=status.HTTP_400_BAD_REQUEST)

            with transaction.atomic():
                offer = CareerLoanOffer.objects.select_for_update().get(pk=offer.pk)
                if offer.status not in {"pending", "buyer_countered"}:
                    return Response({"message": "This loan offer can no longer be negotiated."}, status=status.HTTP_409_CONFLICT)
                if offer.negotiation_rounds >= 3:
                    return Response({"message": "You have reached the maximum of three loan negotiation rounds."}, status=status.HTTP_409_CONFLICT)
                world = FootballWorldCalendar.objects.filter(pk=1).first()
                response_date = (world.current_date if world else date(season_year()["start"], 7, 1)) + timedelta(days=1)
                offer.duration_gameweeks = duration
                offer.playing_time = playing_time
                offer.wage_contribution_percent = wage_percent
                offer.recall_terms = recall_terms
                offer.loan_fee = loan_fee
                offer.negotiation_rounds += 1
                offer.status = (
                    "pending" if offer.borrower_club_id == career.club_id
                    else "manager_countered"
                )
                offer.next_action_date = response_date
                offer.save(update_fields=(
                    "duration_gameweeks", "playing_time", "wage_contribution_percent",
                    "recall_terms", "loan_fee", "negotiation_rounds", "status",
                    "next_action_date",
                ))
            message = f"Your revised loan terms have been sent to {offer.borrower_club.name}. They will respond on {response_date.strftime('%d %b')}."
            return Response({"message": message, "data": self._payload(career)}, status=status.HTTP_200_OK)

        if action != "accept":
            return Response({"message": "Choose a valid loan action."}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            offer = CareerLoanOffer.objects.select_for_update().select_related(
                "listing__player", "listing__parent_club", "borrower_club"
            ).get(pk=offer.pk)
            listing = CareerLoanListing.objects.select_for_update().select_related("player", "parent_club").get(pk=offer.listing_id)
            if (
                listing.approach_type != "manager"
                and offer.borrower_club_id != career.club_id
                and offer.status == "manager_countered"
            ):
                return Response({
                    "message": "Your counteroffer is awaiting the borrowing club's calendar response.",
                }, status=status.HTTP_409_CONFLICT)
            if (
                listing.approach_type == "manager"
                and offer.borrower_club_id == career.club_id
                and offer.status not in {"agreed", "buyer_countered"}
            ):
                return Response({
                    "message": "Your loan proposal is still with the club. Wait for its calendar response before confirming.",
                }, status=status.HTTP_409_CONFLICT)
            player = Player.objects.select_for_update().get(pk=listing.player_id)
            if offer.status not in {"pending", "buyer_countered", "agreed"} or listing.status not in {"listed", "approached"} or player.club_id != listing.parent_club_id:
                return Response({"message": "This loan offer can no longer be accepted."}, status=status.HTTP_409_CONFLICT)
            borrower = Club.objects.select_for_update().get(pk=offer.borrower_club_id)
            parent_club = Club.objects.select_for_update().get(pk=listing.parent_club_id)
            agreed_fee = max(0, int(offer.loan_fee or 0))
            from managers.financial_fair_play import transfer_commitment_allowed
            financially_allowed, financial_message = transfer_commitment_allowed(
                borrower, season_year()["start"], agreed_fee
            )
            if not financially_allowed:
                return Response({"message": financial_message}, status=status.HTTP_409_CONFLICT)
            if agreed_fee > max(0, int(borrower.transfer_budget or 0)):
                return Response({
                    "message": "The borrowing club can no longer afford the agreed loan fee."
                }, status=status.HTTP_409_CONFLICT)
            _, parent_positions = career_loan_position_group(player.position)
            if listing.parent_club.player_club.filter(position__in=parent_positions).count() <= 2:
                return Response({
                    "message": "Your squad must retain at least two players in this positional group before approving the loan."
                }, status=status.HTTP_409_CONFLICT)
            if borrower.player_club.count() >= 40:
                return Response({
                    "message": f"{borrower.name} already has 40 players and cannot take another loanee."
                }, status=status.HTTP_409_CONFLICT)
            current_gw = window["current_gameweek"]
            max_gameweek = SeasonFixture.objects.filter(
                start=season_year()["start"], league=career.club.league
            ).aggregate(max_gw=Max("gw"))["max_gw"] or current_gw
            end_gw = min(current_gw + offer.duration_gameweeks - 1, max_gameweek)
            agreement = CareerLoanAgreement.objects.create(
                listing=listing,
                offer=offer,
                player=player,
                parent_club=listing.parent_club,
                borrower_club=borrower,
                season_start=season_year()["start"],
                start_gameweek=current_gw,
                end_gameweek=end_gw,
                playing_time=offer.playing_time,
                wage_contribution_percent=offer.wage_contribution_percent,
                recall_terms=offer.recall_terms,
                loan_fee=agreed_fee,
            )
            from managers.loan_management import _remove_player_from_parent_tactics
            _remove_player_from_parent_tactics(career, player.id)

            player.club = borrower
            player.transfer_status = TransferStatusChoices.NOT_FOR_SALE
            player.save(update_fields=("club", "transfer_status"))
            borrower.transfer_budget -= agreed_fee
            parent_club.transfer_budget += agreed_fee
            from managers.financial_fair_play import record_transfer_commitment
            record_transfer_commitment(
                borrower, parent_club, agreed_fee, season_year()["start"], agreed_fee
            )
            borrower.save(update_fields=("transfer_budget",))
            parent_club.save(update_fields=("transfer_budget",))
            Transfer.objects.create(
                player=player,
                club_in=borrower,
                club_out=listing.parent_club,
                cost=agreed_fee,
                status=TransferStatus.LOAN,
                start=season_year()["start"],
                end=season_year()["end"],
            )
            listing.status = "loaned"
            listing.save(update_fields=("status", "updated_at"))
            if listing.approach_type == "manager":
                AIClubLoanListing.objects.filter(
                    player=player, parent_club=listing.parent_club,
                    season_start=season_year()["start"], status="negotiating",
                ).update(
                    borrower_club=borrower, start_gameweek=current_gw, end_gameweek=end_gw,
                    duration_gameweeks=offer.duration_gameweeks, playing_time=offer.playing_time,
                    wage_contribution_percent=offer.wage_contribution_percent,
                    recall_terms=offer.recall_terms, loan_fee=agreed_fee, status="active",
                )
            offer.status = "accepted"
            world = FootballWorldCalendar.objects.filter(pk=1).first()
            offer.next_action_date = world.current_date if world else date(season_year()["start"], 7, 1)
            offer.resolved_at = timezone.now()
            offer.save(update_fields=("status", "next_action_date", "resolved_at"))
            listing.offers.filter(status__in=("pending", "buyer_countered", "manager_countered", "agreed")).exclude(pk=offer.pk).update(
                status="rejected", resolved_at=timezone.now()
            )
        return Response({
            "message": f"{player.full_name} has joined {offer.borrower_club.name} on loan.",
            "data": self._payload(career),
        }, status=status.HTTP_200_OK)


career_loan_market_api = CareerLoanMarketAPI.as_view()


career_player_sales_api = CareerPlayerSalesAPI.as_view()




ACADEMY_POSITION_PROFILES = {
    "GK": {"gk": 1.0},
    "CB": {"heading": 0.20, "interceptions": 0.20, "tackling": 0.20, "positioning": 0.20, "physicality": 0.20},
    "FB": {"speed": 0.20, "stamina": 0.20, "crossing": 0.20, "tackling": 0.20, "positioning": 0.20},
    "DM": {"interceptions": 0.20, "tackling": 0.20, "passing": 0.20, "positioning": 0.20, "stamina": 0.20},
    "CM": {"passing": 0.25, "control": 0.20, "vision": 0.20, "stamina": 0.20, "dribbling": 0.15},
    "AM": {"vision": 0.25, "control": 0.20, "passing": 0.20, "dribbling": 0.20, "shooting": 0.15},
    "WIDE": {"speed": 0.25, "dribbling": 0.25, "crossing": 0.20, "finishing": 0.15, "control": 0.15},
    "ST": {"shooting": 0.25, "finishing": 0.25, "positioning": 0.20, "heading": 0.15, "speed": 0.15},
}

ACADEMY_POSITION_CODES = {
    "GK": ["GK"],
    "CB": ["CB", "RCB", "LCB"],
    "FB": ["RB", "LB", "RWB", "LWB"],
    "DM": ["CDM", "RCDM", "LCDM"],
    "CM": ["CM", "RCM", "LCM"],
    "AM": ["CAM", "RAM", "LAM"],
    "WIDE": ["RW", "LW", "RM", "LM"],
    "ST": ["ST", "RS", "LS"],
}


def _position_family_codes(position):
    """Return every deployed role that belongs to a canonical position."""
    return next(
        (codes for codes in ACADEMY_POSITION_CODES.values() if position in codes),
        [position],
    )


def _position_family_appearances(position_counts, target_position):
    """Count appearances across sided variants of the same canonical role."""
    return sum(
        int(position_counts.get(code, 0))
        for code in _position_family_codes(target_position)
    )


def _academy_position_suggestions(player, attributes, position_counts, current_overall):
    """Rank canonical positions using the player's current attribute profile."""
    preferred = {
        "Right": {"FB": "RB", "CM": "CM", "AM": "CAM", "WIDE": "RW", "ST": "ST"},
        "Left": {"FB": "LB", "CM": "CM", "AM": "CAM", "WIDE": "LW", "ST": "ST"},
    }.get(player.strong_foot, {})
    canonical = {
        "GK": "GK", "CB": "CB", "DM": "CDM", "CM": "CM",
        "AM": "CAM", "ST": "ST",
    }
    current_family = next(
        (family for family, codes in ACADEMY_POSITION_CODES.items() if player.position in codes),
        None,
    )
    current_alternates = set(player.alt_position.values_list("title", flat=True))
    current_alternates.add(player.position)
    suggestions = []
    for family, weights in ACADEMY_POSITION_PROFILES.items():
        codes = ACADEMY_POSITION_CODES[family]
        if family == current_family:
            continue
        # Existing alternate positions remain eligible for a primary-position
        # change once the player has completed the same 12-game retraining path.
        # Present the umbrella/base position for roles with sided variants:
        # ST rather than LS/RS, CDM rather than RCDM/LCDM, etc.
        target = canonical.get(family)
        if family in ("FB", "WIDE"):
            existing = next((code for code in codes if code in current_alternates), None)
            target = existing if existing in ("RB", "LB", "RW", "LW") else preferred.get(family, codes[0])
        score = sum(float(attributes.get(name, 0.0) or 0.0) * weight for name, weight in weights.items())
        if score < 5.0:
            continue
        appearances = _position_family_appearances(position_counts, target)
        projected_role = next(
            (role for role, role_codes in POSITION_GROUPS.items() if target in role_codes),
            None,
        )
        projected_overall = (
            round(_role_overall(player, projected_role), 1)
            if projected_role else None
        )
        # Only recommend retraining when the player's projected rating in the
        # new role is at least as strong as their current primary-position OVR.
        if projected_overall is None or projected_overall < current_overall:
            continue
        suggestions.append({
            "position": target,
            "score": round(score, 1),
            "projected_overall": projected_overall,
            "appearances": appearances,
            "required_appearances": 12,
            "eligible": appearances >= 12,
        })
    return sorted(suggestions, key=lambda item: (-item["score"], item["position"]))[:3]


def _career_season_start():
    """Resolve the active season from the simulated football-world calendar."""
    world_date = FootballWorldCalendar.objects.filter(pk=1).values_list(
        "current_date", flat=True
    ).first()
    if world_date:
        return world_date.year if world_date.month >= 7 else world_date.year - 1
    return season_year()["start"]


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
        season_start = _career_season_start()
        players = (
            career.club.player_club.all()
            .select_related(*attribute_names)
            .prefetch_related(
                "traits",
                "alt_position",
                "career_stats",
                Prefetch(
                    "match_performances",
                    queryset=PlayerMatchPerformance.objects.filter(
                        start=season_start,
                        appeared=True,
                    ).order_by("-gw", "-id"),
                    to_attr="current_season_performances",
                ),
            )
            .order_by("position", "full_name")
        )
        position_training = {}
        player_ids = [player.id for player in players]
        for row in PlayerMatchPerformance.objects.filter(
            player_id__in=player_ids,
            start=season_start,
            match_position__gt="",
        ).values("player_id", "match_position").annotate(total=Count("id")):
            position_training.setdefault(row["player_id"], {})[row["match_position"]] = row["total"]
        squad = []
        for player in players:
            baseline_attributes = {}
            attributes = {}
            # Use the same completed, current-season match ratings as season
            # development. PlayerForm is legacy history and may be absent or stale.
            recent_performances = player.current_season_performances[:5]
            recent_ratings = [item.match_rating for item in recent_performances]
            form_modifier = player._form_attribute_impact(recent_ratings)
            for name in attribute_names:
                rating = getattr(player, name, None)
                baseline = round(float(rating.overall()), 2) if rating else 0.0
                baseline_attributes[name] = baseline
                # Goalkeeping remains unaffected, matching the existing form model.
                effective = baseline
                if name != "gk":
                    effective = min(10.0, max(0.0, baseline + form_modifier))
                attributes[name] = round(effective, 2)
            form_rating = (
                round(sum(recent_ratings) / len(recent_ratings), 2)
                if recent_ratings else 6.8
            )
            player_age = _age(player, season_start)
            current_season_stats = next(
                (item for item in player.career_stats.all() if item.start == season_start),
                None,
            )
            season_stats = {
                "appearances": current_season_stats.apps if current_season_stats else 0,
                "goals": current_season_stats.goals if current_season_stats else 0,
                "assists": current_season_stats.assists if current_season_stats else 0,
                "shots": current_season_stats.shots if current_season_stats else 0,
                "tackles": current_season_stats.tackles if current_season_stats else 0,
                "interceptions": current_season_stats.interceptions if current_season_stats else 0,
                "passes_complete": current_season_stats.passes_complete if current_season_stats else 0,
                "chance_creation": current_season_stats.chance_creation if current_season_stats else 0,
            }
            valuation = _market_valuation(
                float(player_overalls.get(player.id) or 0), player_age, form_rating
            )
            squad.append({
                "id": player.id,
                "name": player.full_name,
                "image": player.image.url if player.image else "",
                "age": player_age,
                "market_value": valuation["market_value"],
                "position": player.position,
                "overall": round(float(player_overalls.get(player.id) or 0), 1),
                "squad_status": player.squad_status,
                "morale": player.morale,
                "strong_foot": player.strong_foot,
                "height": player.height,
                "fitness": attributes["fitness"],
                "form_rating": form_rating,
                "attributes": attributes,
                "baseline_attributes": baseline_attributes,
                "traits": list(player.traits.values_list("title", flat=True)),
                "alternate_positions": list(player.alt_position.values_list("title", flat=True)),
                "position_change_suggestions": (
                    _academy_position_suggestions(
                        player, baseline_attributes, position_training.get(player.id, {}),
                        round(float(player_overalls.get(player.id) or 0), 1),
                    ) if player_age <= 21 else []
                ),
                "season_stats": season_stats,
            })
        return Response({
            "career_id": career.id,
            "club_name": career.club.name,
            "players": squad,
        }, status=status.HTTP_200_OK)

    def post(self, request):
        career_id = request.data.get("career_id")
        player_id = request.data.get("player_id")
        target_position = str(request.data.get("position", "")).upper().strip()
        try:
            career = ManagerCareer.objects.select_related("club").get(pk=career_id)
        except (ManagerCareer.DoesNotExist, TypeError, ValueError):
            return Response({"message": "Career save not found."}, status=status.HTTP_404_NOT_FOUND)
        if target_position not in PositionChoices.values:
            return Response({"message": "Choose a valid playing position."}, status=status.HTTP_400_BAD_REQUEST)
        season_start = _career_season_start()
        try:
            with transaction.atomic():
                player = Player.objects.select_for_update().get(pk=player_id, club=career.club)
                player_age = _age(player, season_start)
                if player_age > 21:
                    return Response({"message": "Position retraining is available to players aged 21 or younger."}, status=status.HTTP_400_BAD_REQUEST)
                if target_position == player.position:
                    return Response({"message": "This is already the player's primary position."}, status=status.HTTP_400_BAD_REQUEST)
                current_overall = Player.objects.filter(pk=player.pk).overall().values_list("overall", flat=True).first()
                projected_role = next(
                    (role for role, role_codes in POSITION_GROUPS.items() if target_position in role_codes),
                    None,
                )
                projected_overall = (
                    round(_role_overall(player, projected_role), 1)
                    if projected_role else None
                )
                if current_overall is None or projected_overall is None or projected_overall < float(current_overall):
                    return Response({
                        "message": "The player's projected overall in that position must be at least their current overall."
                    }, status=status.HTTP_400_BAD_REQUEST)
                training_positions = _position_family_codes(target_position)
                appearances = PlayerMatchPerformance.objects.filter(
                    player=player,
                    start=season_start,
                    match_position__in=training_positions,
                ).count()
                if appearances < 12:
                    return Response({
                        "message": f"{player.full_name} needs 12 appearances at {target_position} this season ({appearances}/12)."
                    }, status=status.HTTP_400_BAD_REQUEST)
                previous_position, _ = Position.objects.get_or_create(title=player.position)
                player.alt_position.add(previous_position)
                target_alt = Position.objects.filter(title=target_position).first()
                if target_alt:
                    player.alt_position.remove(target_alt)
                player.position = target_position
                player.save(update_fields=["position"])
        except Player.DoesNotExist:
            return Response({"message": "Player not found in this club's squad."}, status=status.HTTP_404_NOT_FOUND)
        return Response({
            "message": f"{player.full_name}'s primary position is now {target_position}. {previous_position.title} has been retained as an alternate position.",
            "player_id": player.id,
            "position": player.position,
            "alternate_positions": list(player.alt_position.values_list("title", flat=True)),
        }, status=status.HTTP_200_OK)


class CareerTacticsDraftAPI(APIView):
    """Read and persist two independent, pre-match tactical plans."""
    FORMATIONS = {"4-3-3", "4-2-3-1", "4-4-2", "3-5-2", "3-4-3", "4-2-2-2", "4-1-2-1-2", "3-2-4-1"}
    SLOT_KEYS = {"A", "B"}

    def _career(self, career_id):
        try:
            return ManagerCareer.objects.select_related("club").get(pk=career_id)
        except (ManagerCareer.DoesNotExist, TypeError, ValueError):
            return None

    @staticmethod
    def _draft_payload(draft):
        slots = draft.slots or {}
        if not slots:
            slots = {"A": {"formation": draft.formation, "starting_xi": draft.starting_xi, "substitutes": draft.substitutes, "tactics": draft.tactics}}
        active = draft.active_slot if draft.active_slot in {"A", "B"} else "A"
        active_data = slots.get(active) or slots.get("A") or {}
        return {"slot_key": active, "slots": slots, "formation": active_data.get("formation", draft.formation), "starting_xi": active_data.get("starting_xi", draft.starting_xi), "substitutes": active_data.get("substitutes", draft.substitutes), "tactics": active_data.get("tactics", draft.tactics), "updated_at": draft.updated_at}

    def get(self, request):
        career = self._career(request.query_params.get("career_id"))
        if career is None:
            return Response({"message": "Career save not found."}, status=status.HTTP_404_NOT_FOUND)
        draft, _ = ManagerTacticsDraft.objects.get_or_create(career=career)
        return Response(self._draft_payload(draft), status=status.HTTP_200_OK)

    def put(self, request):
        career = self._career(request.data.get("career_id"))
        if career is None:
            return Response({"message": "Career save not found."}, status=status.HTTP_404_NOT_FOUND)
        slot_key = request.data.get("slot_key", "A")
        if slot_key not in self.SLOT_KEYS:
            return Response({"message": "Choose tactical slot A or B."}, status=status.HTTP_400_BAD_REQUEST)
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
        valid_positions = set(PositionChoices.values)
        if any(not isinstance(item, dict) or not isinstance(item.get("key"), str) or not isinstance(item.get("position"), str) or item.get("position") not in valid_positions or not isinstance(item.get("role", "none"), str) for item in starting_xi):
            return Response({"message": "One or more starting positions or player roles are invalid."}, status=status.HTTP_400_BAD_REQUEST)
        role_aliases = {"Standard role": "none", "Balanced": "none", "Ball-playing defender": "ball_playing_defender", "No-nonsense defender": "no_nonsense_centre_back", "Deep-lying playmaker": "deep_lying_playmaker", "Box-to-box midfielder": "box_to_box_midfielder", "Inside forward": "inside_forward", "Target forward": "target_forward", "Sweeper keeper": "sweeper_keeper", "Attacking fullback": "attacking_fullback", "Underlapping fullback": "underlapping_fullback", "Inverted fullback": "inverted_fullback", "Defensive fullback": "defensive_fullback", "Defend": "no_nonsense_centre_back", "Stay Back": "defensive_fullback", "Wing Back": "attacking_fullback", "Ball Playing": "ball_playing_defender", "Holding": "inverted_fullback", "Deep Lying Playmaker": "deep_lying_playmaker", "Box to Box": "box_to_box_midfielder", "Advanced Playmaker": "deep_lying_playmaker", "Wide Playmaker": "deep_lying_playmaker", "Inside Forward": "inside_forward", "Winger": "none", "Pressing Forward": "none", "Poacher": "none", "Sweeper Keeper": "sweeper_keeper"}
        try:
            for item in starting_xi:
                instruction = {"role": role_aliases.get(item.get("role", "none"), item.get("role", "none"))}
                instruction.update(item.get("instructions", {}) or {})
                PlayerTacticalInstructions.model_validate(instruction)
        except Exception as error:
            return Response({"message": f"One or more player instructions are invalid: {error}"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            starter_ids = [int(item["player_id"]) for item in starting_xi if item.get("player_id") is not None]
            bench_ids = [int(item) for item in substitutes]
        except (TypeError, ValueError, KeyError):
            return Response({"message": "One or more player selections are invalid."}, status=status.HTTP_400_BAD_REQUEST)
        all_ids = starter_ids + bench_ids
        if len(all_ids) != len(set(all_ids)):
            return Response({"message": "A player can only appear once in your team and substitutes."}, status=status.HTTP_400_BAD_REQUEST)

        # A transfer or loan may have invalidated selections in either saved
        # tactical slot since the workspace was last opened. Repair both slots
        # against the current club registration before accepting this save.
        valid_ids = set(
            career.club.player_club.values_list("id", flat=True)
        )
        if valid_ids != set(all_ids):
            starting_xi = [
                item for item in starting_xi
                if item.get("player_id") is None or int(item["player_id"]) in valid_ids
            ]
            substitutes = [
                player_id for player_id in substitutes if int(player_id) in valid_ids
            ]
            starter_ids = [
                int(item["player_id"]) for item in starting_xi
                if item.get("player_id") is not None
            ]
            bench_ids = [int(player_id) for player_id in substitutes]
            all_ids = starter_ids + bench_ids
        if any(key in tactics for key in ("mentality", "build_up", "defensive_line", "pressing")):
            legacy = tactics
            tactics = TacticalSettings().model_dump()
            tactics["identity"] = {"Very Defensive": "park_the_bus", "Defensive": "park_the_bus", "Balanced": "balanced", "Positive": "possession", "Attacking": "gegenpress"}.get(legacy.get("mentality", "Balanced"), "balanced")
            tactics["in_possession"]["build_up"] = {"Direct": "long_kick", "Mixed": "mixed", "Short Passing": "play_out"}.get(legacy.get("build_up", "Mixed"), "mixed")
            tactics["in_possession"]["passing_directness"] = {"Direct": "direct", "Mixed": "mixed", "Short Passing": "short"}.get(legacy.get("build_up", "Mixed"), "mixed")
            tactics["out_of_possession"]["defensive_line"] = {"Deep": "deep", "Standard": "standard", "High": "high"}.get(legacy.get("defensive_line", "Standard"), "standard")
            tactics["out_of_possession"]["pressing_intensity"] = {"Low": "low", "Medium": "standard", "High": "high"}.get(legacy.get("pressing", "Medium"), "standard")
        set_pieces = tactics.get("set_pieces", {}) if isinstance(tactics, dict) else {}
        if not isinstance(set_pieces, dict):
            return Response({"message": "Set-piece instructions must be an object."}, status=status.HTTP_400_BAD_REQUEST)
        corner_taker_id = set_pieces.get("corner_taker_id")
        if corner_taker_id not in (None, ""):
            try:
                corner_taker_id = int(corner_taker_id)
            except (TypeError, ValueError):
                return Response({"message": "Choose a valid corner taker from your squad."}, status=status.HTTP_400_BAD_REQUEST)
            if corner_taker_id not in all_ids:
                # A player may have been sold or removed from the saved matchday
                # squad since the last edit. Fall back to automatic selection.
                corner_taker_id = None
        try:
            tactical_settings = {key: value for key, value in tactics.items() if key != "set_pieces"}
            clean_tactics = TacticalSettings.model_validate(tactical_settings).model_dump()
            clean_tactics["set_pieces"] = {"corner_taker_id": corner_taker_id}
        except Exception as error:
            return Response({"message": f"One or more tactical instructions are invalid: {error}"}, status=status.HTTP_400_BAD_REQUEST)
        draft, _ = ManagerTacticsDraft.objects.get_or_create(career=career)
        slots = draft.slots or {}
        for saved_key, saved_slot in list(slots.items()):
            if not isinstance(saved_slot, dict):
                continue
            saved_xi = saved_slot.get("starting_xi", [])
            saved_subs = saved_slot.get("substitutes", [])
            if isinstance(saved_xi, list):
                saved_slot["starting_xi"] = [
                    item for item in saved_xi
                    if not isinstance(item, dict)
                    or item.get("player_id") is None
                    or str(item.get("player_id")).isdigit()
                    and int(item["player_id"]) in valid_ids
                ]
            if isinstance(saved_subs, list):
                saved_slot["substitutes"] = [
                    player_id for player_id in saved_subs
                    if str(player_id).isdigit() and int(player_id) in valid_ids
                ]
        slots[slot_key] = {"formation": formation, "starting_xi": starting_xi, "substitutes": bench_ids, "tactics": clean_tactics}
        draft.slots = slots
        draft.active_slot = slot_key
        draft.formation = formation
        draft.starting_xi = starting_xi
        draft.substitutes = bench_ids
        draft.tactics = clean_tactics
        draft.save()
        return Response(self._draft_payload(draft), status=status.HTTP_200_OK)



class CareerLoanListingBackfillAPI(APIView):
    """Explicitly backfill AI loan listings from the latest completed window round."""

    def post(self, request):
        career_id = request.data.get("career_id")
        selected_league = request.data.get("league")
        try:
            career = ManagerCareer.objects.select_related("club").get(pk=career_id)
        except (ManagerCareer.DoesNotExist, TypeError, ValueError):
            return Response({"message": "Career save not found."}, status=status.HTTP_404_NOT_FOUND)

        selected_league = selected_league or career.club.league
        season_start = season_year()["start"]
        if not Club.objects.filter(league=selected_league).exists():
            return Response({"message": "League not found."}, status=status.HTTP_404_NOT_FOUND)

        completed_gameweek = None
        for gameweek in (22, 21, 20, 4, 3, 2, 1):
            fixtures = SeasonFixture.objects.filter(
                start=season_start,
                league=selected_league,
                gw=gameweek,
            )
            if fixtures.exists() and not fixtures.filter(played=False).exists():
                completed_gameweek = gameweek
                break

        if completed_gameweek is None:
            return Response({
                "message": "No completed transfer-window gameweek was found for this league and season."
            }, status=status.HTTP_409_CONFLICT)

        managed_ids = ManagerCareer.objects.values_list("club_id", flat=True)
        clubs = list(
            Club.objects.filter(league=selected_league)
            .exclude(pk__in=managed_ids)
            .order_by("name")
        )
        listed = _list_surplus_players(clubs, season_start, completed_gameweek)
        return Response({
            "listed": listed,
            "league": selected_league,
            "season_start": season_start,
            "source_gameweek": completed_gameweek,
            "message": (
                f"Created {listed} AI loan listing(s) using completed GW{completed_gameweek}."
                if listed else
                f"No additional AI loan prospects met the squad-depth rules in GW{completed_gameweek}."
            ),
        }, status=status.HTTP_200_OK)


class CareerTransferHubAPI(APIView):
    """League-wide completed transfer activity and club spending for the current season."""

    def get(self, request):
        career_id = request.query_params.get("career_id")
        try:
            career = ManagerCareer.objects.select_related("club").get(pk=career_id)
        except (ManagerCareer.DoesNotExist, TypeError, ValueError):
            return Response({"message": "Career save not found."}, status=status.HTTP_404_NOT_FOUND)

        managed_club_ids = set(ManagerCareer.objects.values_list("club_id", flat=True))
        season_start = season_year()["start"]
        available_leagues = list(
            SeasonFixture.objects.filter(start=season_start)
            .exclude(league__in=["Friendly", LeagueChoices.PRE_SEASON_CUP, LeagueChoices.UCL])
            .values_list("league", flat=True)
            .distinct()
            .order_by("league")
        )
        if career.club.league not in available_leagues:
            available_leagues.insert(0, career.club.league)
        selected_league = request.query_params.get("league") or career.club.league
        if selected_league not in available_leagues:
            return Response({"message": "That league is not available in this season."}, status=status.HTTP_400_BAD_REQUEST)

        league_clubs = list(Club.objects.filter(league=selected_league).order_by("name"))
        club_rows = {
            club.id: {
                "club_id": club.id,
                "club": club.name,
                "image": club.image.url if club.image else "",
                "incoming_count": 0,
                "outgoing_count": 0,
                "transfer_spend": 0,
                "transfer_income": 0,
            }
            for club in league_clubs
        }

        transfers = list(
            Transfer.objects.filter(start=season_start)
            .filter(Q(club_in__league=selected_league) | Q(club_out__league=selected_league))
            .select_related("player", "club_in", "club_out")
            .order_by("-real_date", "-id")
        )
        available_players = []
        active_listings = AIClubTransferListing.objects.filter(
            status="active", season_start=season_start,
            seller_club__league=selected_league,
        ).select_related("player", "seller_club").order_by("asking_price", "seller_club__name")
        for listing in active_listings:
            available_players.append({
                "id": listing.id,
                "player": listing.player.full_name,
                "player_image": listing.player.image.url if listing.player.image else "",
                "position": listing.player.position,
                "age": _age(listing.player, season_start),
                "club": listing.seller_club.name,
                "club_id": listing.seller_club_id,
                "club_image": listing.seller_club.image.url if listing.seller_club.image else "",
                "asking_price": int(listing.asking_price),
                "listed_gameweek": listing.listed_gameweek,
            })

        loan_rows = []
        loan_listings = AIClubLoanListing.objects.filter(
            season_start=season_start,
            parent_club__league=selected_league,
        ).filter(
            Q(status__in=("listed", "active", "completed"))
        ).select_related("player", "parent_club", "borrower_club").order_by("-listed_gameweek", "parent_club__name")
        for listing in loan_listings:
            loan_rows.append({
                "id": listing.id,
                "player": listing.player.full_name,
                "player_image": listing.player.image.url if listing.player.image else "",
                "position": listing.player.position,
                "age": _age(listing.player, season_start),
                "parent_club": listing.parent_club.name,
                "parent_club_id": listing.parent_club_id,
                "borrower_club": listing.borrower_club.name if listing.borrower_club else "",
                "status": listing.status,
                "playing_time": listing.playing_time,
                "loan_fee": listing.loan_fee,
                "duration_gameweeks": listing.duration_gameweeks,
                "wage_contribution_percent": listing.wage_contribution_percent,
                "recall_terms": listing.recall_terms,
                "listed_gameweek": listing.listed_gameweek,
                "start_gameweek": listing.start_gameweek,
                "end_gameweek": listing.end_gameweek,
            })

        loan_status_counts = {
            row["status"]: row["total"]
            for row in AIClubLoanListing.objects.filter(
                season_start=season_start,
                parent_club__league=selected_league,
            ).values("status").annotate(total=Count("id"))
        }
        loan_market_gameweeks = list(
            AIClubLoanMarketRun.objects.filter(
                season_start=season_start,
                league=selected_league,
            ).order_by("gameweek").values_list("gameweek", flat=True)
        )
        ai_club_count = Club.objects.filter(league=selected_league).exclude(
            pk__in=managed_club_ids
        ).count()

        transfer_rows = []
        for transfer in transfers:
            if transfer.club_in_id in club_rows:
                club_rows[transfer.club_in_id]["incoming_count"] += 1
                club_rows[transfer.club_in_id]["transfer_spend"] += int(transfer.cost or 0)
            if transfer.club_out_id in club_rows:
                club_rows[transfer.club_out_id]["outgoing_count"] += 1
                club_rows[transfer.club_out_id]["transfer_income"] += int(transfer.cost or 0)
            transfer_rows.append({
                "id": transfer.id,
                "player": transfer.player.full_name,
                "player_image": transfer.player.image.url if transfer.player.image else "",
                "position": transfer.player.position,
                "from_club": transfer.club_out.name,
                "from_club_id": transfer.club_out_id,
                "from_club_image": transfer.club_out.image.url if transfer.club_out.image else "",
                "to_club": transfer.club_in.name,
                "to_club_id": transfer.club_in_id,
                "to_club_image": transfer.club_in.image.url if transfer.club_in.image else "",
                "fee": int(transfer.cost or 0),
                "upfront_paid": int(transfer.upfront_paid or 0),
                "outstanding_amount": int(transfer.outstanding_amount or 0),
                "instalment_due_season": transfer.instalment_due_season,
                "instalment_paid_at": transfer.instalment_paid_at,
                "type": transfer.status,
                "date": transfer.real_date,
            })

        clubs = list(club_rows.values())
        for row in clubs:
            row["net_spend"] = row["transfer_spend"] - row["transfer_income"]
        clubs.sort(key=lambda row: (-row["transfer_spend"], row["club"].casefold()))

        total_spend = sum(row["transfer_spend"] for row in clubs)
        total_income = sum(row["transfer_income"] for row in clubs)
        from managers.financial_fair_play import (
            EXCEPTION_BUFFER, GROSS_SPEND_MULTIPLIER, NET_SPEND_MULTIPLIER,
            financial_record,
        )
        financial = financial_record(career.club, season_start)
        baseline = max(1, int(financial.baseline_budget))
        gross_allowance = int(baseline * GROSS_SPEND_MULTIPLIER)
        net_allowance = int(baseline * NET_SPEND_MULTIPLIER)
        return Response({
            "season_start": season_start,
            "league": selected_league,
            "available_leagues": available_leagues,
            "summary": {
                "total_spend": total_spend,
                "total_income": total_income,
                "net_spend": total_spend - total_income,
                "completed_transfers": len(transfer_rows),
            },
            "financial_rules": {
                "baseline_budget": baseline,
                "transfer_spend": int(financial.transfer_spend),
                "transfer_income": int(financial.transfer_income),
                "net_spend": int(financial.transfer_spend) - int(financial.transfer_income),
                "gross_allowance": gross_allowance,
                "net_allowance": net_allowance,
                "gross_hard_limit": int(gross_allowance * (1 + EXCEPTION_BUFFER)),
                "net_hard_limit": int(net_allowance * (1 + EXCEPTION_BUFFER)),
                "points_deduction_next_season": int(financial.points_deduction),
                "assessed": financial.assessed,
            },
            "clubs": clubs,
            "transfers": transfer_rows,
            "available_players": available_players,
            "loans": loan_rows,
            "loan_diagnostics": {
                "ai_clubs": ai_club_count,
                "listed": loan_status_counts.get("listed", 0),
                "active": loan_status_counts.get("active", 0),
                "completed": loan_status_counts.get("completed", 0),
                "withdrawn": loan_status_counts.get("withdrawn", 0),
                "processed_gameweeks": loan_market_gameweeks,
            },
        }, status=status.HTTP_200_OK)
