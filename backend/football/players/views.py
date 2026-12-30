from django.db.models import Avg, Case, F, When, Q, Prefetch, Sum
from django.db.models.functions import Round
from django.shortcuts import render
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from clubs.models import Club, LeagueChoices, SeasonFixture
from news.models import News

# models
from players.models import Player, PlayerAwards, PlayerMatchPerformance, PositionChoices, PremierLeagueAwardChoices, Shortlist, ShortlistRecommendation, Transfer, TransferStatus, PlayerForm

# serializers
from players.serializers import (
    PlayerSerializer,
    PlayerTableSerializer,
    ShortlistSerializer,
)
from utilities.utils import season_year
from players.monthly_awards import maybe_award_monthly_honours

# Create your views here.


class AllPlayersAPI(generics.ListAPIView):
    queryset = Player.objects.all()
    serializer_class = PlayerSerializer


all_players_api = AllPlayersAPI.as_view()


class PlayersTransfersAPI(APIView):
    def get(self, request, format=None):
        min, max = 18, 29  # squad
        all_clubs = Club.objects.all()
        for club in all_clubs:
            # club.player_club
            pass
        # for testing
        players = Player.objects.filter(club=None)
        serializer = PlayerSerializer(players, many=True)
        return Response(data=serializer.data, status=status.HTTP_200_OK)


player_transfers_api = PlayersTransfersAPI.as_view()


class PotmAwardsAPI(APIView):
    def get(self, request, *args, **kwargs):
        gw = kwargs["gw"]
        POTM_MONTHS = {
            4: "August",
            8: "September",
            12: "October",
            16: "November",
            20: "December",
            24: "January",
            28: "February",
            32: "March",
            36: "April",
        }
        if int(gw) not in list(POTM_MONTHS.keys()):
            return Response(
                data={"detail": "POTM cannot be awarded yet."},
                status=status.HTTP_400_BAD_REQUEST)

        season = season_year()
        maybe_award_monthly_honours(LeagueChoices.PREMIER_LEAGUE, season["start"], season["end"], int(gw))
        saved_award = PlayerAwards.objects.filter(
            title=PremierLeagueAwardChoices.PTOM,
            start=season["start"], end=season["end"], gameweek=int(gw),
        ).first()
        if saved_award:
            winner = Player.objects.filter(awards=saved_award).first()
            return Response(PlayerSerializer(winner).data, status=status.HTTP_200_OK)
        return Response(
            {"detail": "The four-gameweek period is not fully completed or has no eligible players."},
            status=status.HTTP_400_BAD_REQUEST,
        )

        last_4 = list(
            PlayerForm.objects
            .order_by("-gw")
            .values_list("gw", flat=True)
            .distinct()[:4]
        )

        players = (
            Player.objects
            .exclude(form__form=None)
            .filter(club__league=LeagueChoices.PREMIER_LEAGUE, form__gw__in=last_4)
            .annotate(
                potm_form=Avg(
                    "form__form",
                    filter=Q(form__gw__in=last_4)
                )
            )
            .order_by("-potm_form")
        )
        candidates = list(players[:4])
        potm = candidates[0] if candidates else None
        if potm is None:
            return Response(
                data={"detail": "No eligible Premier League players found for this award."},
                status=status.HTTP_404_NOT_FOUND,
            )

        season = season_year() # get currrent season e.g. 2026/2027
        contender_snapshot = [
            {
                "player_id": candidate.id,
                "name": candidate.full_name,
                "club": candidate.club.name if candidate.club else "Free Agent",
                "position": candidate.position,
                "form_rating": round(float(candidate.potm_form or 0), 2),
            }
            for candidate in candidates
        ]
        award = PlayerAwards.objects.create(
            title=PremierLeagueAwardChoices.PTOM,
            start=season["start"],
            end=season["end"],
            month=POTM_MONTHS[int(gw)],
            gameweek=int(gw),
            contenders=contender_snapshot,
            assessment_gameweeks=last_4,
        )
        potm.awards.add(award)

        # news
        title=f"Premier League POTM for {POTM_MONTHS[int(gw)]} {season['start']}/{season['end']}"
        runners_up = ", ".join(candidate.full_name for candidate in candidates[1:])
        content=f"{potm.club} {potm.position} {potm} has won the {POTM_MONTHS[int(gw)]} Premier League Player of the Month award. {runners_up + ' were also among the leading contenders.' if runners_up else 'The winner stood clear of the field.'}"
        news = News.objects.create(
            title=title,
            content=content,
            news_type="AWARDS",
            season=f"{season['start']}/{season['end']}",
        )
        news.save()
        serializer = PlayerSerializer(potm)
        return Response(data=serializer.data, status=status.HTTP_200_OK)

potm_awards_api = PotmAwardsAPI.as_view()


class BalondorAPI(APIView):
    def get(self, request, format=None):

        return Response(data="", status=status.HTTP_200_OK)

balondor_api = BalondorAPI.as_view()


class ShortlistAPI(APIView):
    def get(self, request, format=None):
        queryset = Shortlist.objects.select_related("club").prefetch_related("players")
        league = request.query_params.get("league")
        club_id = request.query_params.get("club_id")
        window = request.query_params.get("window")
        season_start = request.query_params.get("season_start", season_year()["start"])
        if league:
            queryset = queryset.filter(club__league=league)
        if club_id:
            queryset = queryset.filter(club_id=club_id)
        recommendations = ShortlistRecommendation.objects.select_related(
            "player", "player__club", "player__gk", "player__passing",
            "player__control", "player__vision", "player__positioning",
            "player__dribbling", "player__shooting", "player__finishing",
            "player__heading", "player__interceptions", "player__tackling",
            "player__speed", "player__fitness", "player__stamina",
            "player__crossing", "player__physicality",
        ).prefetch_related(
            "player__traits", "player__alt_position",
            Prefetch("player__form", queryset=PlayerForm.objects.order_by("-gw")),
            "player__awards", "player__career_stats",
        )
        recommendations = recommendations.filter(season_start=season_start)
        if window:
            recommendations = recommendations.filter(window=window.upper())
        queryset = queryset.prefetch_related(
            Prefetch("recommendations", queryset=recommendations)
        )
        serializer = ShortlistSerializer(queryset, many=True)
        return Response(data=serializer.data, status=status.HTTP_200_OK)


shortlist = ShortlistAPI.as_view()


class PlayerUpdateAPI(APIView):
    queryset = Player.objects.all()
    serializer_class = PlayerSerializer

    def get(self, request, format=None):
        if SeasonFixture.objects.filter(
            played=True, gw__gte=38, start=season_year()["start"]
        ).exists():
            qs = self.queryset.annotate(
                form_rating=Round(
                    Avg(
                        "match_performances__match_rating",
                        filter=Q(
                            match_performances__start=season_year()["start"],
                            match_performances__appeared=True,
                        ),
                    ),
                    2,
                )
            )

            for item in qs:
                if item.form_rating != None:
                    rating = item.form_rating
                    if rating < 6.8:
                        pass

                    elif rating < 7.3:
                        if item.dob() < 21:
                            item.average_season()

                    elif rating < 7.7:
                        item.good_season()

                    elif rating < 8.2:
                        item.very_good_season()

                    elif rating < 8.7:
                        item.excellent_season()

                    else:
                        item.world_class_season()

            qs = (
                Player.career_stats.through.objects.filter(
                    player__club__league__in=[
                        LeagueChoices.PREMIER_LEAGUE,
                        LeagueChoices.CHAMPIONSHIP,
                    ],
                    playerseasonstats__start=season_year()["start"],
                )
                .exclude(playerseasonstats__goals=0)
                .annotate(goals=F("playerseasonstats__goals"))
                .order_by("-goals")
            )

            for item in qs:
                finishing = item.player.finishing.overall()
                shooting = item.player.shooting.overall()
                WORLD_CLASS, ELITE, VERY_GOOD, GOOD, AVERAGE = 0.5, 0.4, 0.3, 0.2, 0.1
                if item.player.club.league == LeagueChoices.CHAMPIONSHIP:
                    WORLD_CLASS, ELITE, VERY_GOOD, GOOD, AVERAGE = (
                        0.3,
                        0.2,
                        0.2,
                        0.1,
                        0.1,
                    )

                if item.goals >= 25:
                    item.player.update_goalscorers(WORLD_CLASS)

                elif item.goals >= 20 and finishing < 8.8 and shooting < 8.8:
                    item.player.update_goalscorers(ELITE)

                elif item.goals >= 15 and finishing < 8.6 and shooting < 8.6:
                    item.player.update_goalscorers(VERY_GOOD)

                elif item.goals >= 10 and finishing < 8.4 and shooting < 8.4:
                    item.player.update_goalscorers(GOOD)

                elif item.goals >= 5 and finishing < 8.2 and shooting < 8.2:
                    item.player.update_goalscorers(AVERAGE)

            return Response({"detail": "Updated players"}, status=status.HTTP_200_OK)

        return Response(
            {"detail": "Season not yet finished"}, status=status.HTTP_400_BAD_REQUEST
        )


player_update_api = PlayerUpdateAPI.as_view()


class PlayerTableAPI(generics.ListAPIView):
    serializer_class = PlayerTableSerializer

    def get_queryset(self):
        league_slug = self.kwargs["league"]
        cup_name = self.request.query_params.get("cup")
        if cup_name:
            competition_filter = Q(
                match_performances__fixture__start=season_year()["start"],
                match_performances__fixture__cup__name=cup_name,
                match_performances__appeared=True,
            )
        else:
            league_name = Club.objects.filter(slug=league_slug).values_list("league", flat=True).first()
            if not league_name:
                return Player.objects.none()
            competition_filter = Q(
                match_performances__fixture__start=season_year()["start"],
                match_performances__fixture__league=league_name,
                match_performances__fixture__cup__isnull=True,
                match_performances__club__slug=league_slug,
                match_performances__appeared=True,
            )
        players = Player.objects.filter(competition_filter).values(
            "full_name", "image",
            club=F("match_performances__club__name"),
        ).annotate(
            goals=Sum("match_performances__goals"),
            assists=Sum("match_performances__assists"),
            shots=Sum("match_performances__shots"),
            shots_on_target=Sum("match_performances__shots_on_target"),
            xg=Sum("match_performances__xg"),
            xa=Sum("match_performances__xa"),
            dribbles=Sum("match_performances__dribbles"),
            dribbles_complete=Sum("match_performances__dribbles_complete"),
            tackles=Sum("match_performances__tackles"),
            interceptions=Sum("match_performances__interceptions"),
            passes=Sum("match_performances__passes"),
            passes_complete=Sum("match_performances__passes_complete"),
            crosses=Sum("match_performances__crosses"),
            crosses_complete=Sum("match_performances__crosses_complete"),
            chance_creation=Sum("match_performances__chance_creation"),
            chance_creation_complete=Sum("match_performances__chance_creation_complete"),
            minutes_played=Sum("match_performances__minutes_played"),
            saves=Sum("match_performances__saves"),
            progressive_carries=Sum("match_performances__progressive_carries"),
            progressive_passes=Sum("match_performances__progressive_passes"),
            progressive_carry_attempts=Sum("match_performances__progressive_carry_attempts"),
            progressive_pass_attempts=Sum("match_performances__progressive_pass_attempts"),
            form_rating=Avg("match_performances__match_rating"),
        )
        option = self.kwargs["option"]

        if option in ("scorers", "assists"):
            field = "goals" if option == "scorers" else "assists"
            return (
                players.exclude(**{field + "__lte": 0})
                .order_by("-" + field, "full_name")
            )

        if option == "shot-conversion":
            return (
                players.filter(shots__gt=20)
                .annotate(shot_conversion=Round(100.0 * F("goals") / F("shots"), 3))
                .order_by("-shots", "full_name")
            )

        if option == "dribble-success-rate":
            return (
                players.filter(dribbles__gt=5)
                .order_by("-dribbles", "full_name")[:20]
            )

        if option == "tackles":
            return players.filter(tackles__gt=0).order_by("-tackles", "full_name")[:20]

        if option == "chance-creation":
            return players.filter(chance_creation__gt=0).order_by("-chance_creation", "full_name")[:20]

        if option == "highest-xga":
            return (
                players.annotate(xg_xa=F("xg") + F("xa"))
                .filter(xg_xa__gt=0)
                .order_by("-xg_xa", "full_name")[:20]
            )

        if option == "defensive-contributions":
            return (
                players.annotate(defensive_contributions=F("tackles") + F("interceptions"))
                .filter(defensive_contributions__gt=0)
                .order_by("-defensive_contributions", "full_name")[:20]
            )

        if option == "progressive-pass-success-rate":
            return (
                players.filter(progressive_pass_attempts__gt=0)
                .annotate(progressive_pass_success_rate=Round(
                    100.0 * F("progressive_passes") / F("progressive_pass_attempts"), 2
                ))
                .order_by("-progressive_pass_success_rate", "-progressive_passes", "full_name")[:20]
            )

        if option == "progressive-carry-success-rate":
            return (
                players.filter(progressive_carry_attempts__gt=0)
                .annotate(progressive_carry_success_rate=Round(
                    100.0 * F("progressive_carries") / F("progressive_carry_attempts"), 2
                ))
                .order_by("-progressive_carry_success_rate", "-progressive_carries", "full_name")[:20]
            )

        if option in ("form", "midfield-form"):
            queryset = Player.objects.filter(competition_filter)
            if option == "midfield-form":
                queryset = queryset.filter(position__in=[
                    PositionChoices.CM, PositionChoices.CDM, PositionChoices.CAM,
                ])
            return (
                queryset.values("full_name", "image", club=F("match_performances__club__name"))
                .annotate(form_rating=Avg("match_performances__match_rating"))
                .order_by("-form_rating", "full_name")[:20]
            )

        return Player.objects.none()

player_table_api = PlayerTableAPI.as_view()
