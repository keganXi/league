import json
import logging
import os
import time
from datetime import date

from django.db.models import Avg, Case, F, IntegerField, Q, Value, When, Count
from django.db.models.functions import Round
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

# models
from clubs.models import Club, LeagueChoices, SeasonFixture, WatchToken, FootballWorldCalendar
from clubs.trophies import award_league_title_if_complete
from clubs.champions_league import advance_champions_league
from clubs.pre_season_cups import advance_pre_season_cup
from clubs.live_match_cache import get_live_match, set_live_match, clear_live_match
from players.monthly_awards import record_monthly_fixture
from managers.models import ManagerCareer, ManagerTacticsDraft
from managers.job_security import process_completed_fixture
from managers.ai_transfer_market import process_ai_transfer_market
from managers.ai_loan_market import process_ai_loan_market
from managers.loan_management import process_career_loan_market_interest
from managers.career_transfer_market import process_career_transfer_market_interest
from managers.transfer_installments import process_due_transfer_instalments

# serializers
from clubs.serializers import (
    ClubSerializer,
    LeagueTableSerializer,
    SeasonFixtureSerializer,
)
from game.fixtures.fixtures import CreateFixtures
from game.match_engine.core import advance_match_engine, match_engine
from game.match_engine.manager_decisions import ManagerDecisionEngine
from game.schema.match_schema import Match, PlayerMatchStats, SubChanges, Timeline
from game.squad.pre_match import pre_match
from game.schema.tactical_schema import TacticalSettings
from game.squad.squad import _fits_role

# game
from game.squad.squad import squad
from players.models import Player, PlayerMatchPerformance, PositionChoices, PremierLeagueAwardChoices, ScoutingRun, TransferStatusChoices
from players.serializers import PlayerSerializer
from players.style_badges import build_style_badges
from players.scouting import (
    POSITION_GROUPS,
    PROFILES,
    _market_valuation,
    build_market_index,
    run_scouting,
)

# utils.
from utilities.utils import season_year, start_season_year, watch_token

# Create your views here.

logger = logging.getLogger(__name__)


def _build_player_match_stats(player):
    """Normalize alternate-position data before constructing match schemas."""
    player_data = player.as_dict()
    alt_positions = player_data.get("alt_position")

    valid_positions = {choice.value for choice in PositionChoices}
    if alt_positions is None or alt_positions == "":
        normalized_positions = []
    elif isinstance(alt_positions, str):
        normalized_positions = [alt_positions] if alt_positions in valid_positions else []
    else:
        normalized_positions = list(alt_positions)
        # Some legacy values were serialized as a character list (e.g. ["L", "B"]).
        # Reassemble only when the joined value is a valid position code.
        if normalized_positions and all(
            isinstance(value, str) and len(value) == 1
            for value in normalized_positions
        ):
            joined_position = "".join(normalized_positions)
            if joined_position in valid_positions:
                normalized_positions = [joined_position]
        normalized_positions = [
            value.value if hasattr(value, "value") else value
            for value in normalized_positions
            if (value.value if hasattr(value, "value") else value) in valid_positions
        ]

    player_data["alt_position"] = normalized_positions
    return PlayerMatchStats(**player_data, strict=False)


def career_fixture_availability_error(career, fixture):
    """Prevent a career manager from preparing a future or out-of-order fixture."""
    current_season = season_year()
    next_fixture = (
        SeasonFixture.objects.filter(start=current_season["start"], played=False)
        .filter(Q(home_id=career.club_id) | Q(away_id=career.club_id))
        .order_by("scheduled_date", "id")
        .first()
    )
    if next_fixture is None or next_fixture.pk != fixture.pk:
        return "You must play your club's next scheduled fixture before preparing another match."
    world = FootballWorldCalendar.objects.get_or_create(
        pk=1, defaults={"current_date": date(current_season["start"], 7, 1)}
    )[0]
    if fixture.scheduled_date and fixture.scheduled_date > world.current_date:
        return "This fixture is not available yet. Advance the calendar to matchday first."
    return None

def _process_completed_preseason_market_round(season_start, gameweek):
    """Run every playable league's market after all active cup fixtures in a GW finish."""
    cup_fixtures = SeasonFixture.objects.filter(
        start=season_start, gw=gameweek, cup__isnull=False,
        league=LeagueChoices.PRE_SEASON_CUP,
    )
    if not cup_fixtures.exists() or cup_fixtures.filter(played=False).exists():
        return

    leagues = Club.objects.exclude(
        league__in=(
            LeagueChoices.FRIENDLY,
            LeagueChoices.PRE_SEASON_CUP,
            LeagueChoices.UCL,
        )
    ).values_list("league", flat=True).distinct()
    processors = (
        ("AI transfer market", process_ai_transfer_market),
        ("AI loan market", process_ai_loan_market),
        ("Career loan-market interest", process_career_loan_market_interest),
        ("Career transfer-market interest", process_career_transfer_market_interest),
    )
    for league in leagues:
        for label, processor in processors:
            try:
                processor(season_start, league, gameweek, allow_preseason=True)
            except Exception:
                logger.exception(
                    "%s failed during pre-season for %s season %s GW%s",
                    label, league, season_start, gameweek,
                )


def _process_completed_market_round(season_start, league, gameweek):
    """Run every gameweek-driven transfer and loan market after a domestic league round."""
    if league == LeagueChoices.UCL:
        return
    processors = (
        ("Transfer instalments", lambda _season, _league, gameweek: process_due_transfer_instalments(season_start) if int(gameweek) == 1 else 0),
        ("AI transfer market", process_ai_transfer_market),
        ("AI loan market", process_ai_loan_market),
        ("Career loan-market interest", process_career_loan_market_interest),
        ("Career transfer-market interest", process_career_transfer_market_interest),
    )
    for label, processor in processors:
        try:
            processor(season_start, league, gameweek)
        except Exception:
            logger.exception(
                "%s failed for %s season %s GW%s",
                label, league, season_start, gameweek,
            )



def _match_squad_players(stats):
    """Return every player record captured in a match snapshot."""
    squad_stats = stats.squad
    return [
        *squad_stats.attack,
        *squad_stats.midfield,
        *squad_stats.defence,
        *squad_stats.goalkeeper,
        *squad_stats.subs,
    ]


def _match_player_by_name(stats, full_name):
    """Resolve substitution names through match IDs, not a mutable club/name query."""
    match_player = next(
        (item for item in _match_squad_players(stats) if item.full_name == full_name),
        None,
    )
    if match_player is None:
        raise Player.DoesNotExist(
            "Player %r was not present in the saved match snapshot." % full_name
        )
    return Player.objects.get(pk=match_player.id)


def _record_match_performances(fixture, home_stats, away_stats):
    """Persist the complete player match line against its fixture and competition."""
    stat_fields = {
        "shots": "shots_stat",
        "shots_on_target": "shots_on_target_stat",
        "xg": "xg_stat",
        "xa": "xa_stat",
        "dribbles": "dribbles_stat",
        "dribbles_complete": "dribble_completion",
        "progressive_carries": "progressive_carries_stat",
        "progressive_passes": "progressive_passes_stat",
        "progressive_carry_attempts": "progressive_carry_attempts_stat",
        "progressive_pass_attempts": "progressive_pass_attempts_stat",
        "interceptions": "interceptions_stat",
        "tackles": "tackles_stat",
        "crosses": "crosses_stat",
        "crosses_complete": "cross_completion",
        "passes": "passes_stat",
        "passes_complete": "pass_completion",
        "chance_creation": "chance_creation",
        "chance_creation_complete": "chance_creation_completion",
        "saves": "saves_stat",
        "minutes_played": "minutes_played",
    }
    for stats, club in ((home_stats, fixture.home), (away_stats, fixture.away)):
        for match_player in _match_squad_players(stats):
            goals = int(getattr(match_player, "goals_stat", 0) or 0)
            assists = int(getattr(match_player, "assists_stat", 0) or 0)
            match_position = getattr(match_player, "match_position", "") or ""
            match_position = getattr(match_position, "value", match_position)
            defaults = {
                "club": club,
                "start": fixture.start,
                "end": fixture.end,
                "gw": fixture.gw,
                "match_rating": float(getattr(match_player, "form_stat", 0.0) or 0.0),
                "goals": goals,
                "assists": assists,
                # A populated match_position means the player was in the starting XI or entered as a substitute.
                # Do not rely on minutes_played alone: that stat is not consistently populated for starters.
                "appeared": bool(match_position) or float(getattr(match_player, "minutes_played", 0.0) or 0.0) > 0,
                "match_position": str(match_position or ""),
            }
            for field, source in stat_fields.items():
                value = getattr(match_player, source, 0) or 0
                defaults[field] = float(value) if field in ("xg", "xa", "minutes_played") else int(value)
            _, created = PlayerMatchPerformance.objects.update_or_create(
                fixture=fixture,
                player_id=match_player.id,
                defaults=defaults,
            )
            if not created:
                continue

            # Preserve legacy all-competition season totals for existing screens.
            player = Player.objects.get(pk=match_player.id)
            for _ in range(goals):
                player.update_career_goals()
            for _ in range(assists):
                player.update_career_assists()


def manager_match_profile(manager, club_name, match_importance=0.5, fixture=None):
    if manager is None:
        return {}

    def rating(attribute):
        value = getattr(manager, attribute, None)
        return round(value.overall(), 1) if value else 5.0

    return {
        "full_name": manager.full_name,
        "image": manager.image.url if manager.image else "",
        "club": club_name,
        "formation": manager.formation,
        "game_management": rating("game_management"),
        "man_management": rating("man_management"),
        "tactical_awareness": rating("tactical_awareness"),
        "influence": rating("influence"),
        "player_development": rating("player_development"),
        "fixture_importance": match_importance,
        "unlimited_substitutions": bool(fixture and fixture.cup_id and fixture.cup.name not in ("The FA Cup", "Carabao Cup")),
    }


def fixture_importance(fixture):
    """Estimate selection pressure from competition and season timing."""
    if fixture.league == LeagueChoices.FRIENDLY:
        return 0.1
    if fixture.league == LeagueChoices.UCL:
        return 0.8
    max_gameweeks = 46 if fixture.league == LeagueChoices.CHAMPIONSHIP else 34 if fixture.league == LeagueChoices.BUNDESLIGA else 38
    progress = min(1.0, max(0.0, float(fixture.gw) / max_gameweeks))
    if progress >= 0.8:
        return 0.9
    if progress >= 0.6:
        return 0.7
    return 0.45


def attach_market_valuations(player_rows):
    """Add current form/ability valuation in memory, using one bulk form query."""
    rows = list(player_rows)
    if not rows:
        return rows

    player_ids = [row["id"] for row in rows]
    form_rows = (
        Player.form.through.objects
        .filter(player_id__in=player_ids)
        .order_by("player_id", "-playerform__gw")
        .values_list("player_id", "playerform__form")
    )
    recent_forms = {}
    for player_id, form in form_rows:
        values = recent_forms.setdefault(player_id, [])
        if len(values) < 5:
            values.append(float(form))

    season_start = season_year()["start"]
    for row in rows:
        recent = recent_forms.get(row["id"], [])
        form_rating = round(sum(recent) / len(recent), 2) if recent else 6.5

        # The queryset's overall annotation is the exact position-weighted
        # rating displayed by the UI. Recalculate from it rather than rebuilding
        # the profile here: not every attribute has a dedicated *_overall
        # annotation (notably control), which can materially underprice players.
        overall = float(row.get("overall") or 5.0)

        player_age = max(15, season_start - int(row.get("age") or season_start - 15))
        row["form_rating"] = form_rating
        row["style_badges"] = build_style_badges(
            speed=row.get("speed_overall"),
            dribbling=row.get("dribbling_overall"),
            vision=row.get("vision_overall"),
            passing=row.get("passing_overall"),
            positioning=row.get("positioning_overall"),
            interceptions=row.get("interceptions_overall"),
            tackling=row.get("tackling_overall"),
            physicality=row.get("physicality_overall"),
            position=row.get("position"),
        )
        row.update(_market_valuation(overall, player_age, form_rating))

    return rows


class LeagueTableAPI(APIView):
    model_class = Club
    serializer_class = LeagueTableSerializer

    def get(self, request, format=None):
        league = request.GET.get("club_league", LeagueChoices.PREMIER_LEAGUE)
        print(f"\n\n{league}\n\n")
        clubs = self.model_class.objects.filter(league=league)

        table_data = []

        for club in clubs:
            table = club.table()
            table_data.append(
                {
                    "club": club.name,
                    "pts": table["pts"],
                    "gp": table["gp"],
                    "gf": table["gf"],
                    "ga": table["ga"],
                    "gd": table["gd"],
                    "wins": table["wins"],
                    "loses": table["loses"],
                    "draws": table["draws"],
                    "image": club.image,
                }
            )

        # Sort the table_data based on points in descending order
        table_data = sorted(table_data, key=lambda x: (x["pts"], x["gd"]), reverse=True)
        serializer = self.serializer_class(table_data, many=True).data
        return Response(serializer, status=status.HTTP_200_OK)


league_table_api = LeagueTableAPI.as_view()


class ClubsAPI(APIView):
    model_class = Club
    serializer_class = ClubSerializer

    def get(self, request, format=None):
        club_id = request.GET.get("club_id", None)
        club_league = request.GET.get(
            "club_league", LeagueChoices.PREMIER_LEAGUE.replace(" ", "-").lower()
        )

        if club_league == "free-agents":
            club_id = None

        qs = self.model_class.objects.filter(slug=club_league)
        if club_id != None:  # only search club by id.
            club_qs = qs.filter(id=club_id)  # club data

            qs = (
                club_qs[0]
                .player_club.all()
                .overall()
                .annotate(
                    potm_awards=Count(
                        "awards",
                        filter=Q(awards__title=PremierLeagueAwardChoices.PTOM),
                        distinct=True,
                    ),
                    apps=Avg(
                        Case(
                            When(
                                career_stats__start=season_year()["start"],
                                then=F("career_stats__apps"),
                            )
                        )
                    ),
                    goals=Avg(
                        Case(
                            When(
                                career_stats__start=season_year()["start"],
                                then=F("career_stats__goals"),
                            )
                        )
                    ),
                    assists=Avg(
                        Case(
                            When(
                                career_stats__start=season_year()["start"],
                                then=F("career_stats__assists"),
                            )
                        )
                    ),
                    objective=Case(
                        When(
                            club__objective__start=season_year()["start"],
                            then=F("club__objective__expectancy"),
                        )
                    ),
                )
            )  # player data

            club_data = club_qs.annotate(
                league_objective=Case(
                    When(
                        objective__start=season_year()["start"],
                        then=F("objective__expectancy"),
                    ),
                    default=Value(0),
                    output_field=IntegerField(),
                )
            ).values()[0]
            club_data["league_trophies"] = list(
                club_qs[0].league_trophies.values(
                    "id", "league", "season_start", "season_end", "manager__full_name"
                ).order_by("-season_start")
            )
            for trophy in club_data["league_trophies"]:
                trophy["trophy_name"] = {
                    LeagueChoices.UCL: "Champions League",
                    LeagueChoices.PREMIER_LEAGUE: "Premier League",
                    LeagueChoices.LA_LIGA: "La Liga",
                    LeagueChoices.CHAMPIONSHIP: "Championship",
                }.get(trophy["league"], trophy["league"])
                trophy["manager_name"] = trophy.pop("manager__full_name")

            squad_data = attach_market_valuations(qs.values())
            return Response(
                {"club": [club_data], "squad": squad_data}, status=status.HTTP_200_OK
            )

        elif club_league == "free-agents" and club_id == None:
            print(f"\n\n{club_league}\n\n")
            qs = (
                Player.objects.filter(club=None)
                .overall()
            )  # player data
            squad_data = attach_market_valuations(qs.values())
            return Response(
                {"club": ["Free Agents"], "squad": squad_data}, status=status.HTTP_200_OK
            )

        return Response(
            qs.values("id", "name", "image", "influence", "country", "league", "slug"),
            status=status.HTTP_200_OK,
        )


clubs_api = ClubsAPI.as_view()


class GetFixtureAPI(APIView):
    model_class = SeasonFixture
    serializer_class = SeasonFixtureSerializer

    def get(self, request, format=None):
        wt = request.GET.get("watch_token", None)

        season_fixture = self.model_class.objects.get_fixture(wt)
        if season_fixture != None:
            return Response(
                self.serializer_class(season_fixture).data, status=status.HTTP_200_OK
            )
        return Response({"message": "No Fixtures"}, status=status.HTTP_400_BAD_REQUEST)


get_fixture_api = GetFixtureAPI.as_view()


class GWFixturesAPI(APIView):
    model_class = SeasonFixture
    serializer_class = SeasonFixtureSerializer

    def get(self, request, format=None):
        league = request.GET.get("league")
        qs = self.model_class.objects.gw_fixtures(league=league)
        serializer = self.serializer_class(qs, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


gw_fixtures_api = GWFixturesAPI.as_view()


class ClubFormAPI(APIView):
    model_class = Club

    def get(self, request, id, format=None):
        if Club.objects.filter(id=id).exists():
            return Response(
                Club.objects.get(id=self.kwargs["id"]).form(), status=status.HTTP_200_OK
            )
        return Response({"message": "Invalid"}, status=status.HTTP_400_BAD_REQUEST)


club_form_api = ClubFormAPI.as_view()


class PromotionAPI(APIView):
    model_class = Club

    def get(self, request, format=None):
        if SeasonFixture.objects.filter(
            played=True, gw__in=[38, 46], start=season_year()["start"]
        ).exists():
            # promote/demote teams that are in top/bottom 3 in league.
            premier_league_qs = self.model_class.objects.filter(
                league=LeagueChoices.PREMIER_LEAGUE
            )
            championship_qs = self.model_class.objects.filter(
                league=LeagueChoices.CHAMPIONSHIP
            )
            premier_league = []
            championship = []

            for club in premier_league_qs:
                table = club.table()
                premier_league.append(
                    {
                        "club": club.name,
                        "pts": table["pts"],
                        "gp": table["gp"],
                        "gf": table["gf"],
                        "ga": table["ga"],
                        "gd": table["gd"],
                        "wins": table["wins"],
                        "loses": table["loses"],
                        "draws": table["draws"],
                        "image": club.image,
                    }
                )

            for club in championship_qs:
                table = club.table()
                championship.append(
                    {
                        "club": club.name,
                        "pts": table["pts"],
                        "gp": table["gp"],
                        "gf": table["gf"],
                        "ga": table["ga"],
                        "gd": table["gd"],
                        "wins": table["wins"],
                        "loses": table["loses"],
                        "draws": table["draws"],
                        "image": club.image,
                    }
                )

            # Sort the table_data based on points in descending order
            premier_league_standing = sorted(
                premier_league, key=lambda x: (x["pts"], x["gd"]), reverse=True
            )
            championship_standing = sorted(
                championship, key=lambda x: (x["pts"], x["gd"]), reverse=True
            )

            # Review the manager's board confidence once the season has reached
            # its final matchweek. The review is idempotent per season.
            standings_by_league = {
                LeagueChoices.PREMIER_LEAGUE: premier_league_standing,
                LeagueChoices.CHAMPIONSHIP: championship_standing,
            }
            for career in ManagerCareer.objects.select_related("club").all():
                league_fixtures = SeasonFixture.objects.filter(
                    league=career.club.league,
                    start=season_year()["start"],
                )
                if not league_fixtures.exists() or league_fixtures.filter(played=False).exists():
                    continue

                standings = standings_by_league.get(career.club.league, [])
                final_position = next(
                    (index for index, row in enumerate(standings, start=1)
                     if row["club"] == career.club.name),
                    None,
                )
                if final_position is not None:
                    career.review_season(final_position, season_year()["start"])

            top_3 = [idx["club"] for idx in championship_standing[:3]]
            bottom_3 = [idx["club"] for idx in premier_league_standing[-3:]]

            # promotion prize money
            PROMOTION_PRIZE = 45000000  # 45,000,000

            # promote the top 3 clubs in the championship (top_3) to the premier league
            top_3_clubs = self.model_class.objects.filter(name__in=top_3)
            top_3_clubs.update(
                league=LeagueChoices.PREMIER_LEAGUE,
                slug=LeagueChoices.PREMIER_LEAGUE.lower().replace(" ", "-"),
            )

            for club in top_3_clubs:  # update promoted teams budget
                # allocate a percentage of promotion money to clubs (60%)
                budget = club.transfer_budget + PROMOTION_PRIZE
                allocate = (60 / 100) * budget
                club.transfer_budget = allocate
                club.save()

            # relegate the bottom 3 clubs in the premier league (bottom_3) to the championship
            bottom_3_clubs = self.model_class.objects.filter(name__in=bottom_3)
            bottom_3_clubs.update(
                league=LeagueChoices.CHAMPIONSHIP,
                slug=LeagueChoices.CHAMPIONSHIP.lower().replace(" ", "-"),
            )

            # Deferred payments may already have created next-season records.
            # Refresh their league snapshot after promotion/relegation is decided.
            from managers.models import ClubFinancialSeason
            for next_record in ClubFinancialSeason.objects.filter(
                season_start=season_year()["start"] + 1
            ).select_related("club"):
                if next_record.league != next_record.club.league:
                    next_record.league = next_record.club.league
                    next_record.save(update_fields=("league",))

            # Financial breaches are assessed after the season and stored as
            # deductions for the following season, never applied retroactively.
            from managers.financial_fair_play import assess_season_financial_sanctions
            assess_season_financial_sanctions(season_year()["start"])

            return Response({"message": "success"}, status=status.HTTP_200_OK)
        return Response(
            {"message": "not all fixtures have been played"}, status=status.HTTP_200_OK
        )


promotion_api = PromotionAPI.as_view()


class CreateAllFixturesAPI(APIView):
    model_class = SeasonFixture
    serializer_class = SeasonFixtureSerializer

    def get(self, request, format=None):
        premier_league = Club.objects.filter(league=LeagueChoices.PREMIER_LEAGUE)
        championship = Club.objects.filter(league=LeagueChoices.CHAMPIONSHIP)
        la_liga = Club.objects.filter(league=LeagueChoices.LA_LIGA)
        bundesliga = Club.objects.filter(league=LeagueChoices.BUNDESLIGA)
        if not self.model_class.objects.filter(played=False).exists():
            bundesliga_count = bundesliga.count()
            if bundesliga_count != 18:
                return Response(
                    {"message": f"Bundesliga fixture generation requires exactly 18 active clubs; found {bundesliga_count}."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            CreateFixtures(premier_league).create()
            CreateFixtures(championship).create(league=LeagueChoices.CHAMPIONSHIP)
            CreateFixtures(la_liga).create(league=LeagueChoices.LA_LIGA)
            if bundesliga.count() >= 2:
                CreateFixtures(bundesliga).create(league=LeagueChoices.BUNDESLIGA)
            qs = self.model_class.objects.filter(
                league__in=[
                    LeagueChoices.PREMIER_LEAGUE,
                    LeagueChoices.CHAMPIONSHIP,
                    LeagueChoices.LA_LIGA,
                    LeagueChoices.BUNDESLIGA,
                ]
            ).annotate(home_image=F("home__image"), away_image=F("away__image"))
            serializer = self.serializer_class(qs, many=True)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(
            {"message": "Still have unplayed fixtures"},
            status=status.HTTP_400_BAD_REQUEST,
        )


create_all_fixtures_api = CreateAllFixturesAPI.as_view()


class AllFixturesAPI(APIView):
    model_class = SeasonFixture
    serializer_class = SeasonFixtureSerializer

    def get(self, request, format=None):
        gw = request.GET.get("gw", 1)
        league = request.GET.get(
            "league", LeagueChoices.PREMIER_LEAGUE.lower().replace(" ", "-")
        )
        fixture_type = request.GET.get("fixture_type", "league")
        fixtures = self.model_class.objects.filter(start=season_year()["start"])
        if fixture_type == "cup":
            fixtures = fixtures.filter(cup__isnull=False, gw=gw)
            cup_name = request.GET.get("cup_name")
            if cup_name and cup_name != "all":
                fixtures = fixtures.filter(cup__name=cup_name)
        else:
            fixtures = fixtures.filter(slug=league, gw=gw, cup__isnull=True)
        qs = (
            fixtures.annotate(home_image=F("home__image"), away_image=F("away__image"))
            .select_related("cup")
            .order_by("-end", "scheduled_date", "id")
        )
        serializer = self.serializer_class(qs, many=True)
        results = serializer.data if fixture_type == "cup" else serializer.data[:10]
        return Response(results, status=status.HTTP_200_OK)


all_fixtures_api = AllFixturesAPI.as_view()


class GameweekResultsAPI(APIView):
    """Return completed results for the selected fixture's league and gameweek."""

    model_class = SeasonFixture
    serializer_class = SeasonFixtureSerializer

    def get(self, request, format=None):
        watch_token_value = request.GET.get("watch_token")
        if not watch_token_value:
            return Response(
                {"message": "A watch token is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        selected_fixture = self.model_class.objects.get_fixture(watch_token_value)
        if selected_fixture is None:
            return Response(
                {"message": "Fixture not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        results = (
            self.model_class.objects.filter(
                league=selected_fixture.league,
                gw=selected_fixture.gw,
                start=selected_fixture.start,
                end=selected_fixture.end,
                played=True,
            )
            .exclude(watch_token__token=watch_token_value)
            .annotate(home_image=F("home__image"), away_image=F("away__image"))
            .order_by("home__name")
        )
        return Response(
            self.serializer_class(results, many=True).data,
            status=status.HTTP_200_OK,
        )


gameweek_results_api = GameweekResultsAPI.as_view()


class CreateFixtureAPI(APIView):
    model_class = SeasonFixture
    serializer_class = SeasonFixtureSerializer

    def get(self, request, format=None):
        # delete friendlies.
        WatchToken.objects.filter(
            season_fixture_wt__league=LeagueChoices.FRIENDLY
        ).delete()

        home_id = request.GET.get("home_id", None)
        away_id = request.GET.get("away_id", None)

        wt = WatchToken.objects.create(token=watch_token())  # create watch token
        self.model_class.objects.create(
            watch_token=wt,
            start=start_season_year()["start_year"],
            end=start_season_year()["end_year"],
            gw=1,
            league=LeagueChoices.FRIENDLY,
            home=Club.objects.get(id=home_id),
            away=Club.objects.get(id=away_id),
        )
        qs = self.model_class.objects.get_fixture(wt)
        serializer = self.serializer_class(qs)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


create_fixture_api = CreateFixtureAPI.as_view()



def apply_manager_career_draft(team_data, roster, draft, manager_data):
    """Replace the AI-selected XI with a complete saved manager-career selection."""
    slots = draft.starting_xi or []
    if len(slots) != 11 or any(not isinstance(slot, dict) or slot.get("player_id") is None for slot in slots):
        raise ValueError("Complete all 11 starting positions in your tactics draft before matchday.")

    selected_ids = [int(slot["player_id"]) for slot in slots]
    if len(set(selected_ids)) != 11:
        raise ValueError("Your starting XI contains duplicate players.")

    players_by_id = {player.id: player for player in roster}
    if any(player_id not in players_by_id for player_id in selected_ids):
        raise ValueError("Your saved starting XI contains a player who is no longer at the club.")

    goalkeeper_slots = [slot for slot in slots if slot.get("key") == "GK"]
    if len(goalkeeper_slots) != 1:
        raise ValueError("Your formation must contain exactly one goalkeeper.")

    formation_groups = {
        "4-3-3": ({"LB", "LCB", "RCB", "RB"}, {"LCM", "CM", "RCM"}, {"LW", "ST", "RW"}),
        "4-2-3-1": ({"LB", "LCB", "RCB", "RB"}, {"LCDM", "RCDM"}, {"LW", "CAM", "RW", "ST"}),
        "4-2-2-2": ({"LB", "LCB", "RCB", "RB"}, {"LCDM", "RCDM"}, {"LAM", "RAM", "LS", "RS"}),
        "4-1-2-1-2": ({"LB", "LCB", "RCB", "RB"}, {"CDM", "LCM", "RCM"}, {"CAM", "LS", "RS"}),
        "4-4-2": ({"LB", "LCB", "RCB", "RB"}, {"LM", "LCM", "RCM", "RM"}, {"LS", "RS"}),
        "3-5-2": ({"LCB", "CB", "RCB"}, {"LWB", "LCM", "CM", "RCM", "RWB"}, {"LS", "RS"}),
        "3-4-3": ({"LCB", "CB", "RCB"}, {"LM", "LCM", "RCM", "RM"}, {"LW", "ST", "RW"}),
        "3-2-4-1": ({"LCB", "CB", "RCB"}, {"LCDM", "RCDM"}, {"LW", "LAM", "RAM", "RW", "ST"}),
    }
    defenders, midfielders, attackers = formation_groups[draft.formation]
    attack, midfield, defence = [], [], []

    for slot in slots:
        key = slot.get("key")
        player = players_by_id[int(slot["player_id"])]
        match_position = slot.get("position") or key
        entry = {"match_position": match_position, "players": [player]}
        if key == "GK":
            continue
        if key in defenders:
            defence.append(entry)
        elif key in midfielders:
            midfield.append(entry)
        elif key in attackers:
            attack.append(entry)
        else:
            raise ValueError("Your tactical draft contains an unsupported position.")

    substitute_ids = [int(player_id) for player_id in (draft.substitutes or [])]
    if len(substitute_ids) != len(set(substitute_ids)) or set(substitute_ids).intersection(selected_ids):
        raise ValueError("Your substitutes contain duplicate players or players already in the starting XI.")

    # Transfers and loans can make a previously saved bench stale between
    # matchdays. Prune those IDs at the lineup boundary and persist the repair
    # so subsequent requests do not repeatedly encounter the same bad entry.
    valid_substitute_ids = [
        player_id for player_id in substitute_ids if player_id in players_by_id
    ]
    if valid_substitute_ids != substitute_ids:
        draft.substitutes = valid_substitute_ids
        draft.save(update_fields=("substitutes", "updated_at"))
    substitute_ids = valid_substitute_ids

    team_data.clear()
    team_data.update({
        "att_xi": attack,
        "mid_xi": midfield,
        "def_xi": defence,
        "gk_xi": {"match_position": "GK", "players": [players_by_id[int(goalkeeper_slots[0]["player_id"])]]},
        "subs": [players_by_id[player_id] for player_id in substitute_ids],
        "formation": draft.formation.replace("-", ""),
    })
    role_aliases = {
        "Balanced": "none",
        "Defend": "no_nonsense_centre_back",
        "Stay Back": "defensive_fullback",
        "Wing Back": "attacking_fullback",
        "Ball Playing": "ball_playing_defender",
        "Holding": "deep_lying_playmaker",
        "Deep Lying Playmaker": "deep_lying_playmaker",
        "Box to Box": "box_to_box_midfielder",
        "Advanced Playmaker": "deep_lying_playmaker",
        "Wide Playmaker": "deep_lying_playmaker",
        "Inside Forward": "inside_forward",
        "Winger": "none",
        "Pressing Forward": "none",
        "Target Forward": "target_forward",
        "Poacher": "none",
        "Sweeper Keeper": "sweeper_keeper",
    }
    player_instructions = {}
    engine_roles = {
        "none", "ball_playing_defender", "no_nonsense_centre_back",
        "deep_lying_playmaker", "box_to_box_midfielder", "inside_forward",
        "target_forward", "sweeper_keeper", "attacking_fullback",
        "underlapping_fullback", "inverted_fullback", "defensive_fullback",
    }
    for slot in slots:
        player_id = str(slot["player_id"])
        saved_role = slot.get("role", "none")
        role = role_aliases.get(saved_role, saved_role if saved_role in engine_roles else "none")
        instructions = slot.get("instructions", {})
        player_instructions[player_id] = {
            "role": role,
            "pressing": (instructions or {}).get("pressing", "standard"),
            "attacking_movement": (instructions or {}).get("attacking_movement", "balanced"),
            "defensive_duty": (instructions or {}).get("defensive_duty", "balanced"),
        }
    manager_data["career_tactics"] = {
        "formation": draft.formation,
        "tactics": draft.tactics or {},
        "starting_xi": slots,
        "player_instructions": player_instructions,
    }
    manager_data["corner_taker_id"] = (
        (draft.tactics or {}).get("set_pieces", {}).get("corner_taker_id")
        if isinstance((draft.tactics or {}).get("set_pieces", {}), dict)
        else None
    )


class FixtureLineupAPI(APIView):
    model_class = SeasonFixture

    def get(self, request, format=None):
        wt = request.GET.get("watch_token", None)

        season_fixture = self.model_class.objects.get_fixture(wt)
        if season_fixture != None:
            career_id = request.query_params.get("career_id")
            live_state = get_live_match(season_fixture.pk)
            if live_state and career_id:
                active_career = ManagerCareer.objects.filter(pk=career_id).first()
                if (
                    active_career
                    and active_career.club_id in (season_fixture.home_id, season_fixture.away_id)
                    and active_career.pk == live_state.get("career_id")
                ):
                    return Response(live_state["match"], status=status.HTTP_200_OK)

            home_players = season_fixture.home.player_club.all()
            away_players = season_fixture.away.player_club.all()
            home_roster = [_build_player_match_stats(item) for item in home_players]
            away_roster = [_build_player_match_stats(item) for item in away_players]

            home_manager = season_fixture.home.manager_club.first()
            away_manager = season_fixture.away.manager_club.first()

            home_squad = {
                "team": squad(
                    home_roster,
                    str(home_manager.formation),
                    manager=manager_match_profile(home_manager, season_fixture.home.name, fixture_importance(season_fixture), season_fixture),
                    match_importance=fixture_importance(season_fixture),
                    opponent_strength=season_fixture.away.influence,
                    team_strength=season_fixture.home.influence,
                ),
                "manager": manager_match_profile(home_manager, season_fixture.home.name, fixture_importance(season_fixture), season_fixture),
            }

            away_squad = {
                "team": squad(
                    away_roster,
                    str(away_manager.formation),
                    manager=manager_match_profile(away_manager, season_fixture.away.name, fixture_importance(season_fixture), season_fixture),
                    match_importance=fixture_importance(season_fixture),
                    opponent_strength=season_fixture.home.influence,
                    team_strength=season_fixture.away.influence,
                ),
                "manager": manager_match_profile(away_manager, season_fixture.away.name, fixture_importance(season_fixture), season_fixture),
            }

            career_id = request.query_params.get("career_id")
            if career_id:
                try:
                    career = ManagerCareer.objects.get(pk=career_id)
                except (ManagerCareer.DoesNotExist, TypeError, ValueError):
                    return Response({"message": "Career save not found."}, status=status.HTTP_404_NOT_FOUND)
                if career.club_id not in (season_fixture.home_id, season_fixture.away_id):
                    return Response({"message": "This fixture does not involve your career club."}, status=status.HTTP_400_BAD_REQUEST)
                availability_error = career_fixture_availability_error(career, season_fixture)
                if availability_error:
                    return Response({"message": availability_error}, status=status.HTTP_409_CONFLICT)
                draft = ManagerTacticsDraft.objects.filter(career=career).first()
                if draft is None:
                    return Response({"message": "Save your starting XI and tactics before matchday."}, status=status.HTTP_400_BAD_REQUEST)
                try:
                    if career.club_id == season_fixture.home_id:
                        apply_manager_career_draft(home_squad["team"], home_roster, draft, home_squad["manager"])
                    else:
                        apply_manager_career_draft(away_squad["team"], away_roster, draft, away_squad["manager"])
                except (TypeError, ValueError) as error:
                    return Response({"message": str(error)}, status=status.HTTP_400_BAD_REQUEST)

            data = pre_match(home_squad, away_squad)

            return Response(data.dict(), status=status.HTTP_200_OK)
        return Response({"message": "No Fixtures"}, status=status.HTTP_400_BAD_REQUEST)


fixture_lineup_api = FixtureLineupAPI.as_view()


class ProcessCpuUsageAPI(APIView):
    """Expose cumulative CPU time for lightweight client-side usage sampling."""

    def get(self, request, format=None):
        return Response({
            "process_cpu_seconds": time.process_time(),
            "logical_cpu_count": os.cpu_count() or 1,
        }, status=status.HTTP_200_OK)


process_cpu_usage_api = ProcessCpuUsageAPI.as_view()


class PlayMatchAPI(APIView):
    model_class = SeasonFixture

    def get(self, request, format=None):
        return self._play(request, format)

    def post(self, request, format=None):
        return self._play(request, format)

    def _play(self, request, format=None):
        payload = request.data if request.method == "POST" else request.GET
        pre_match_data = payload.get("pre_match")
        wt = payload.get("watch_token", None)
        live_session = payload.get("live_session") in (True, 1, "1", "true", "True")
        gameweek_only = payload.get("gameweek_only") in (True, 1, "1", "true", "True")
        scheduled_date_only = payload.get("scheduled_date_only") in (True, 1, "1", "true", "True")
        exclude_club_id = payload.get("exclude_club_id")

        ts = season_year()  # timestamp (current season)

        fixture_qs = ""
        if wt != None:
            fixture_qs = self.model_class.objects.get_fixture(wt)

            if (
                fixture_qs.league != LeagueChoices.FRIENDLY
                and (not live_session or gameweek_only)
            ):  # Keep live kickoff fast; settle the rest of the gameweek separately.
                if scheduled_date_only:
                    # Calendar progression settles every AI fixture on this exact
                    # date, across competitions, without touching the manager's club.
                    gw_fixtures_qs = self.model_class.objects.filter(
                        played=False,
                        start=fixture_qs.start,
                        scheduled_date=fixture_qs.scheduled_date,
                    ).filter(
                        league__in=(
                            LeagueChoices.UCL,
                            LeagueChoices.PREMIER_LEAGUE,
                            LeagueChoices.CHAMPIONSHIP,
                            LeagueChoices.LA_LIGA,
                            LeagueChoices.BUNDESLIGA,
                        )
                    )
                    if exclude_club_id:
                        gw_fixtures_qs = gw_fixtures_qs.exclude(
                            Q(home_id=exclude_club_id) | Q(away_id=exclude_club_id)
                        )
                else:
                    # Settle only fixtures scheduled for the same calendar day.
                    # A gameweek can span Friday through Sunday, so settling by
                    # gameweek here would incorrectly play future-dated matches early.
                    gw_fixtures_qs = self.model_class.objects.exclude(
                        watch_token__token=wt
                    ).filter(
                        played=False,
                        start=fixture_qs.start,
                        scheduled_date=fixture_qs.scheduled_date,
                    )
                    if fixture_qs.cup_id:
                        gw_fixtures_qs = gw_fixtures_qs.filter(
                            cup_id=fixture_qs.cup_id, cup_round=fixture_qs.cup_round
                        )
                    else:
                        gw_fixtures_qs = gw_fixtures_qs.filter(
                            cup__isnull=True, league=fixture_qs.league
                        )
                # Normal settlement stays competition-round scoped; calendar
                # settlement is scoped to the exact scheduled date.
                for item in gw_fixtures_qs:  # iterate over gameweek fixtures
                    # 1st fixture of gameweek.
                    home_players = item.home.player_club.all()
                    away_players = item.away.player_club.all()

                    home_manager = item.home.manager_club.first()
                    away_manager = item.away.manager_club.first()

                    home_squad = {
                        "team": squad(
                            [
                                _build_player_match_stats(x_item)
                                for x_item in home_players
                            ],
                            str(home_manager.formation),
                            manager=manager_match_profile(home_manager, item.home.name, fixture_importance(item), item),
                            match_importance=fixture_importance(item),
                            opponent_strength=item.away.influence,
                            team_strength=item.home.influence,
                        ),
                        "formation": str(home_manager.formation),
                        "manager": manager_match_profile(home_manager, item.home.name, fixture_importance(item), item),
                    }

                    away_squad = {
                        "team": squad(
                            [
                                _build_player_match_stats(x_item)
                                for x_item in away_players
                            ],
                            str(away_manager.formation),
                            manager=manager_match_profile(away_manager, item.away.name, fixture_importance(item), item),
                            match_importance=fixture_importance(item),
                            opponent_strength=item.home.influence,
                            team_strength=item.away.influence,
                        ),
                        "formation": str(away_manager.formation),
                        "manager": manager_match_profile(away_manager, item.away.name, fixture_importance(item), item),
                    }

                    pre_match_stats = pre_match(
                        home_squad, away_squad
                    )  # get pre-match data.

                    # get and save post match data
                    post_match_stats = match_engine(
                        pre_match_stats.stats.home.squad,
                        pre_match_stats.stats.away.squad,
                        timeline=pre_match_stats,
                    )
                    fixture_qs = self.model_class.objects.get(id=item.pk)
                    fixture_qs.played = True
                    fixture_qs.home_score = int(post_match_stats.scoreboard.home_score)
                    fixture_qs.away_score = int(post_match_stats.scoreboard.away_score)
                    fixture_qs.save()
                    if fixture_qs.cup_id:
                        advance_pre_season_cup(fixture_qs.cup_id)
                        _process_completed_preseason_market_round(
                            fixture_qs.start, fixture_qs.gw
                        )
                    record_monthly_fixture(fixture_qs, post_match_stats, home_manager, away_manager)
                    if fixture_qs.gw == {
                        LeagueChoices.PREMIER_LEAGUE: 38,
                        LeagueChoices.LA_LIGA: 38,
                        LeagueChoices.BUNDESLIGA: 34,
                        LeagueChoices.CHAMPIONSHIP: 46,
                    }.get(fixture_qs.league):
                        award_league_title_if_complete(
                            fixture_qs.league, fixture_qs.start, fixture_qs.end
                        )

                    _record_match_performances(
                        fixture_qs, post_match_stats.stats.home, post_match_stats.stats.away
                    )
                    try:
                        advance_champions_league(fixture_qs)
                    except Exception:
                        logger.exception("Champions League progression failed for fixture %s", fixture_qs.pk)

                    # home attackers shots
                    [
                        Player.objects.get(pk=item.id).update_shots(item.shots_stat)
                        for item in post_match_stats.stats.home.squad.attack
                    ]

                    # home attackers dribbles
                    [
                        Player.objects.get(pk=item.id).update_dribbles(item.dribbles_stat)
                        for item in post_match_stats.stats.home.squad.attack
                    ]

                    # home attackers dribbles complete
                    [
                        Player.objects.get(pk=item.id).update_dribbles_complete(item.dribble_completion)
                        for item in post_match_stats.stats.home.squad.attack
                    ]

                    # home midfields shots
                    [
                        Player.objects.get(pk=item.id).update_shots(item.shots_stat)
                        for item in post_match_stats.stats.home.squad.midfield
                    ]

                    # home midfields dribbles complete
                    [
                        Player.objects.get(pk=item.id).update_dribbles_complete(item.dribble_completion)
                        for item in post_match_stats.stats.home.squad.midfield
                    ]

                    # home midfields dribbles
                    [
                        Player.objects.get(pk=item.id).update_dribbles(item.dribbles_stat)
                        for item in post_match_stats.stats.home.squad.midfield
                    ]

                    # home defence shots
                    [
                        Player.objects.get(pk=item.id).update_shots(item.shots_stat)
                        for item in post_match_stats.stats.home.squad.defence
                    ]

                    # home defence dribbles
                    [
                        Player.objects.get(pk=item.id).update_dribbles(item.dribbles_stat)
                        for item in post_match_stats.stats.home.squad.defence
                    ]

                    # home defence dribbles complete
                    [
                        Player.objects.get(pk=item.id).update_dribbles_complete(item.dribble_completion)
                        for item in post_match_stats.stats.home.squad.defence
                    ]

                    # away attackers shots
                    [
                        Player.objects.get(pk=item.id).update_shots(item.shots_stat)
                        for item in post_match_stats.stats.away.squad.attack
                    ]

                    # away attackers dribbles
                    [
                        Player.objects.get(pk=item.id).update_dribbles(item.dribbles_stat)
                        for item in post_match_stats.stats.away.squad.attack
                    ]

                    # away attackers dribbles comeplete
                    [
                        Player.objects.get(pk=item.id).update_dribbles_complete(item.dribble_completion)
                        for item in post_match_stats.stats.away.squad.attack
                    ]

                    # away midfields shots
                    [
                        Player.objects.get(pk=item.id).update_shots(item.shots_stat)
                        for item in post_match_stats.stats.away.squad.midfield
                    ]

                    # away midfields dribbles
                    [
                        Player.objects.get(pk=item.id).update_dribbles(item.dribbles_stat)
                        for item in post_match_stats.stats.away.squad.midfield
                    ]

                    # away midfields dribbles complete
                    [
                        Player.objects.get(pk=item.id).update_dribbles_complete(item.dribble_completion)
                        for item in post_match_stats.stats.away.squad.midfield
                    ]

                    # away defence shots
                    [
                        Player.objects.get(pk=item.id).update_shots(item.shots_stat)
                        for item in post_match_stats.stats.away.squad.defence
                    ]

                    # away defence dribbles
                    [
                        Player.objects.get(pk=item.id).update_dribbles(item.dribbles_stat)
                        for item in post_match_stats.stats.away.squad.defence
                    ]

                    # away defence dribbles
                    [
                        Player.objects.get(pk=item.id).update_dribbles_complete(item.dribble_completion)
                        for item in post_match_stats.stats.away.squad.defence
                    ]

                    home_squad_apps = [
                        *post_match_stats.stats.home.squad.attack,
                        *post_match_stats.stats.home.squad.midfield,
                        *post_match_stats.stats.home.squad.defence,
                        *post_match_stats.stats.home.squad.goalkeeper,
                    ]
                    [
                        Player.objects.get(pk=item.id).update_career_apps()
                        for item in home_squad_apps
                    ]  # update players (home) career appearances

                    [
                        Player.objects.get(pk=item.id).update_stamina(item.stamina)
                        for item in home_squad_apps
                    ]  # update players (home) stamina

                    [
                        _match_player_by_name(post_match_stats.stats.home, item.off).update_career_apps()
                        for item in post_match_stats.stats.home.squad.sub_changes
                    ]  # update subbed players (home) career appearances

                    [
                        Player.objects.get(pk=item.id).update_stamina(item.stamina)
                        for item in post_match_stats.stats.home.squad.subs
                    ]  # update subbed players (home) stamina

                    away_squad_apps = [
                        *post_match_stats.stats.away.squad.attack,
                        *post_match_stats.stats.away.squad.midfield,
                        *post_match_stats.stats.away.squad.defence,
                        *post_match_stats.stats.away.squad.goalkeeper,
                    ]
                    [
                        Player.objects.get(pk=item.id).update_career_apps()
                        for item in away_squad_apps
                    ]  # update players (away) career appearances

                    [
                        Player.objects.get(pk=item.id).update_stamina(item.stamina)
                        for item in away_squad_apps
                    ]  # update players (away) stamina

                    [
                        _match_player_by_name(post_match_stats.stats.away, item.off).update_career_apps()
                        for item in post_match_stats.stats.away.squad.sub_changes
                    ]  # update subbed players (away) career appearances

                    [
                        Player.objects.get(pk=item.id).update_stamina(item.stamina)
                        for item in post_match_stats.stats.away.squad.subs
                    ]  # update subbed players (away) stamina

                    [
                        item.recover_stamina()
                        for item in fixture_qs.home.player_club.all()
                    ]  # recovered players (home) stamina
                    [
                        item.recover_stamina()
                        for item in fixture_qs.away.player_club.all()
                    ]  # recovered players (away) stamina

                    # home form
                    home_attack = post_match_stats.stats.home.squad.attack
                    home_midfield = post_match_stats.stats.home.squad.midfield
                    home_defence = post_match_stats.stats.home.squad.defence
                    home_sub = post_match_stats.stats.home.squad.subs
                    home_goalkeeper = post_match_stats.stats.home.squad.goalkeeper
                    [
                        Player.objects.get(pk=item.id).form.create(form=item.form_stat, gw=fixture_qs.gw)
                        for item in home_attack
                    ]
                    [
                        Player.objects.get(pk=item.id).form.create(form=item.form_stat, gw=fixture_qs.gw)
                        for item in home_midfield
                    ]
                    [
                        Player.objects.get(pk=item.id).form.create(form=item.form_stat, gw=fixture_qs.gw)
                        for item in home_defence
                    ]
                    [
                        Player.objects.get(pk=item.id).form.create(form=item.form_stat, gw=fixture_qs.gw)
                        for item in home_goalkeeper
                    ]
                    [
                        Player.objects.get(pk=item.id).form.create(form=item.form_stat, gw=fixture_qs.gw)
                        for item in home_sub
                    ]

                    # away form
                    away_attack = post_match_stats.stats.away.squad.attack
                    away_midfield = post_match_stats.stats.away.squad.midfield
                    away_defence = post_match_stats.stats.away.squad.defence
                    away_sub = post_match_stats.stats.away.squad.subs
                    away_goalkeeper = post_match_stats.stats.away.squad.goalkeeper
                    [
                        Player.objects.get(pk=item.id).form.create(form=item.form_stat, gw=fixture_qs.gw)
                        for item in away_attack
                    ]
                    [
                        Player.objects.get(pk=item.id).form.create(form=item.form_stat, gw=fixture_qs.gw)
                        for item in away_midfield
                    ]
                    [
                        Player.objects.get(pk=item.id).form.create(form=item.form_stat, gw=fixture_qs.gw)
                        for item in away_defence
                    ]
                    [
                        Player.objects.get(pk=item.id).form.create(form=item.form_stat, gw=fixture_qs.gw)
                        for item in away_sub
                    ]
                    [
                        Player.objects.get(pk=item.id).form.create(form=item.form_stat, gw=fixture_qs.gw)
                        for item in away_goalkeeper
                    ]

                    # Process manager/job-security consequences only after every participant's
                    # post-match statistics have been attributed to their matchday club.
                    process_completed_fixture(fixture_qs)

            # This mode is used by a separate, non-blocking request after live
            # kickoff. It settles only the other fixtures and must not start
            # or overwrite the manager-controlled match.
            if gameweek_only:
                return Response({"completed": True}, status=status.HTTP_200_OK)

        if live_session:
            # Normal live-session requests skip gameweek pre-simulation, so the
            # requested fixture loaded at the start of this method is still active.
            if fixture_qs == "" or fixture_qs is None:
                return Response({"message": "A fixture token is required for live match sessions."}, status=status.HTTP_400_BAD_REQUEST)
            if fixture_qs.played:
                return Response({"message": "This fixture has already been completed."}, status=status.HTTP_400_BAD_REQUEST)

            career_id = payload.get("career_id")
            career = ManagerCareer.objects.filter(pk=career_id).first() if career_id else None
            if career is None or career.club_id not in (fixture_qs.home_id, fixture_qs.away_id):
                return Response({"message": "The active career does not control either club in this fixture."}, status=status.HTTP_403_FORBIDDEN)
            availability_error = career_fixture_availability_error(career, fixture_qs)
            if availability_error:
                return Response({"message": availability_error}, status=status.HTTP_409_CONFLICT)
            live_state = get_live_match(fixture_qs.pk)
            if live_state and live_state.get("career_id") != career.pk:
                return Response({"message": "This live match is already associated with another career save."}, status=status.HTTP_403_FORBIDDEN)

            if live_state:
                match = Match(**live_state["match"])
            else:
                convert_to_obj = (
                    json.loads(pre_match_data)
                    if isinstance(pre_match_data, str)
                    else pre_match_data
                )
                if not isinstance(convert_to_obj, dict):
                    return Response({"message": "Match setup data is required to start a live session."}, status=status.HTTP_400_BAD_REQUEST)
                match = Match(**convert_to_obj)

            # Keep the human-controlled side out of autonomous manager reviews
            # and AI substitutions; the opposing manager remains AI-controlled.
            if career.club_id == fixture_qs.home_id:
                match.stats.home.squad.human_manager_controlled = True
            else:
                match.stats.away.squad.human_manager_controlled = True

            # Advance one in-game minute at a time. The engine stops only at a
            # completed action boundary, leaving a serializable state for the
            # next request and for manager instructions made while paused.
            next_checkpoint = min(
                float(match.simulation_minute or 0.0) + 1.0, 92.0
            )
            post_match_stats = advance_match_engine(match, next_checkpoint)
            if post_match_stats.simulation_status != "completed":
                set_live_match(
                    fixture_qs.pk,
                    {
                        "career_id": career.pk,
                        "match": post_match_stats.dict(),
                        "status": post_match_stats.simulation_status,
                        "minute": float(post_match_stats.simulation_minute or 0.0),
                    },
                )
                return Response(post_match_stats.dict(), status=status.HTTP_200_OK)

            # Retain the completed payload in memory until all final accounting
            # succeeds. If accounting raises, the next request can retry it.
            set_live_match(
                fixture_qs.pk,
                {
                    "career_id": career.pk,
                    "match": post_match_stats.dict(),
                    "status": post_match_stats.simulation_status,
                    "minute": float(post_match_stats.simulation_minute or 0.0),
                },
            )
        else:
            convert_to_obj = (
                json.loads(pre_match_data)
                if isinstance(pre_match_data, str)
                else pre_match_data
            )
            match = Match(**dict(convert_to_obj))
            for current_squad in (match.stats.home.squad, match.stats.away.squad):
                for key, value in (current_squad.runtime_context or {}).items():
                    current_squad.__dict__[key] = value

            career_id = payload.get("career_id")
            if career_id and wt:
                active_career = ManagerCareer.objects.filter(pk=career_id).first()
                active_fixture = self.model_class.objects.get_fixture(wt)
                if active_career and active_fixture:
                    if active_career.club_id == active_fixture.home_id:
                        match.stats.home.squad.human_manager_controlled = True
                    elif active_career.club_id == active_fixture.away_id:
                        match.stats.away.squad.human_manager_controlled = True

            post_match_stats = match_engine(
                match.stats.home.squad, match.stats.away.squad, timeline=match
            )

        if fixture_qs != "":
            fixture_qs = self.model_class.objects.get(watch_token__token=wt)
            fixture_qs.played = True
            fixture_qs.home_score = int(post_match_stats.scoreboard.home_score)
            fixture_qs.away_score = int(post_match_stats.scoreboard.away_score)
            fixture_qs.save()
            if fixture_qs.cup_id:
                advance_pre_season_cup(fixture_qs.cup_id)
                _process_completed_preseason_market_round(
                    fixture_qs.start, fixture_qs.gw
                )
            record_monthly_fixture(
                fixture_qs,
                post_match_stats,
                fixture_qs.home.manager_club.first(),
                fixture_qs.away.manager_club.first(),
            )
            if fixture_qs.league != LeagueChoices.FRIENDLY and not fixture_qs.cup_id:
                completed_rounds = SeasonFixture.objects.filter(
                    start=fixture_qs.start,
                    end=fixture_qs.end,
                    gw=fixture_qs.gw,
                    played=True,
                ).exclude(league=LeagueChoices.FRIENDLY).values_list(
                    "league", "start", "gw"
                ).distinct()
                for completed_league, season_start, completed_gameweek in completed_rounds:
                    _process_completed_market_round(
                        season_start, completed_league, completed_gameweek
                    )
            if fixture_qs.gw == {
                LeagueChoices.PREMIER_LEAGUE: 38,
                LeagueChoices.LA_LIGA: 38,
                LeagueChoices.BUNDESLIGA: 34,
                LeagueChoices.CHAMPIONSHIP: 46,
            }.get(fixture_qs.league):
                award_league_title_if_complete(
                    fixture_qs.league, fixture_qs.start, fixture_qs.end
                )

            _record_match_performances(
                fixture_qs, post_match_stats.stats.home, post_match_stats.stats.away
            )
            try:
                advance_champions_league(fixture_qs)
            except Exception:
                logger.exception("Champions League progression failed for fixture %s", fixture_qs.pk)

            # home attackers shots
            [
                Player.objects.get(pk=item.id).update_shots(item.shots_stat)
                for item in post_match_stats.stats.home.squad.attack
            ]

            # home attackers dribbles
            [
                Player.objects.get(pk=item.id).update_dribbles(item.dribbles_stat)
                for item in post_match_stats.stats.home.squad.attack
            ]

            # home attackers dribbles complete
            [
                Player.objects.get(pk=item.id).update_dribbles_complete(item.dribble_completion)
                for item in post_match_stats.stats.home.squad.attack
            ]

            # home midfields shots
            [
                Player.objects.get(pk=item.id).update_shots(item.shots_stat)
                for item in post_match_stats.stats.home.squad.midfield
            ]

            # home midfields dribbles
            [
                Player.objects.get(pk=item.id).update_dribbles(item.dribbles_stat)
                for item in post_match_stats.stats.home.squad.midfield
            ]

            # home midfields dribbles complete
            [
                Player.objects.get(pk=item.id).update_dribbles_complete(item.dribble_completion)
                for item in post_match_stats.stats.home.squad.midfield
            ]

            # home defence shots
            [
                Player.objects.get(pk=item.id).update_shots(item.shots_stat)
                for item in post_match_stats.stats.home.squad.defence
            ]

            # home defence dribbles
            [
                Player.objects.get(pk=item.id).update_dribbles(item.dribbles_stat)
                for item in post_match_stats.stats.home.squad.defence
            ]

            # home defence dribbles complete
            [
                Player.objects.get(pk=item.id).update_dribbles_complete(item.dribble_completion)
                for item in post_match_stats.stats.home.squad.defence
            ]

            # away attackers shots
            [
                Player.objects.get(pk=item.id).update_shots(item.shots_stat)
                for item in post_match_stats.stats.away.squad.attack
            ]

            # away attackers dribble
            [
                Player.objects.get(pk=item.id).update_dribbles(item.dribbles_stat)
                for item in post_match_stats.stats.away.squad.attack
            ]

             # away attackers dribble complete
            [
                Player.objects.get(pk=item.id).update_dribbles_complete(item.dribble_completion)
                for item in post_match_stats.stats.away.squad.attack
            ]

            # away midfields shots
            [
                Player.objects.get(pk=item.id).update_shots(item.shots_stat)
                for item in post_match_stats.stats.away.squad.midfield
            ]

            # away midfields dribbles
            [
                Player.objects.get(pk=item.id).update_dribbles(item.dribbles_stat)
                for item in post_match_stats.stats.away.squad.midfield
            ]

            # away midfields dribbles complete
            [
                Player.objects.get(pk=item.id).update_dribbles_complete(item.dribble_completion)
                for item in post_match_stats.stats.away.squad.midfield
            ]

            # away defence shots
            [
                Player.objects.get(pk=item.id).update_shots(item.shots_stat)
                for item in post_match_stats.stats.away.squad.defence
            ]

            # away defence dribbles
            [
                Player.objects.get(pk=item.id).update_dribbles(item.dribbles_stat)
                for item in post_match_stats.stats.away.squad.defence
            ]

            # away defence dribbles complete
            [
                Player.objects.get(pk=item.id).update_dribbles_complete(item.dribble_completion)
                for item in post_match_stats.stats.away.squad.defence
            ]

            home_squad_apps = [
                *post_match_stats.stats.home.squad.attack,
                *post_match_stats.stats.home.squad.midfield,
                *post_match_stats.stats.home.squad.defence,
                *post_match_stats.stats.home.squad.goalkeeper,
            ]
            [
                Player.objects.get(pk=item.id).update_career_apps()
                for item in home_squad_apps
            ]

            [
                Player.objects.get(pk=item.id).update_stamina(item.stamina)
                for item in home_squad_apps
            ]

            [
                _match_player_by_name(post_match_stats.stats.home, item.off).update_career_apps()
                for item in post_match_stats.stats.home.squad.sub_changes
            ]

            [
                Player.objects.get(pk=item.id).update_stamina(item.stamina)
                for item in post_match_stats.stats.home.squad.subs
            ]

            away_squad_apps = [
                *post_match_stats.stats.away.squad.attack,
                *post_match_stats.stats.away.squad.midfield,
                *post_match_stats.stats.away.squad.defence,
                *post_match_stats.stats.away.squad.goalkeeper,
            ]
            [
                Player.objects.get(pk=item.id).update_career_apps()
                for item in away_squad_apps
            ]

            [
                Player.objects.get(pk=item.id).update_stamina(item.stamina)
                for item in away_squad_apps
            ]

            [
                _match_player_by_name(post_match_stats.stats.away, item.off).update_career_apps()
                for item in post_match_stats.stats.away.squad.sub_changes
            ]

            [
                Player.objects.get(pk=item.id).update_stamina(item.stamina)
                for item in post_match_stats.stats.away.squad.subs
            ]

            [
                item.recover_stamina() for item in fixture_qs.home.player_club.all()
            ]  # recovered players (home) stamina
            [
                item.recover_stamina() for item in fixture_qs.away.player_club.all()
            ]  # recovered players (away) stamina

            # home form
            home_attack = post_match_stats.stats.home.squad.attack
            home_midfield = post_match_stats.stats.home.squad.midfield
            home_defence = post_match_stats.stats.home.squad.defence
            home_sub = post_match_stats.stats.home.squad.subs
            home_goalkeeper = post_match_stats.stats.home.squad.goalkeeper
            [
                Player.objects.get(pk=item.id).form.create(form=item.form_stat, gw=fixture_qs.gw)
                for item in home_attack
            ]
            [
                Player.objects.get(pk=item.id).form.create(form=item.form_stat, gw=fixture_qs.gw)
                for item in home_midfield
            ]
            [
                Player.objects.get(pk=item.id).form.create(form=item.form_stat, gw=fixture_qs.gw)
                for item in home_defence
            ]
            [
                Player.objects.get(pk=item.id).form.create(form=item.form_stat, gw=fixture_qs.gw)
                for item in home_goalkeeper
            ]
            [
                Player.objects.get(pk=item.id).form.create(form=item.form_stat, gw=fixture_qs.gw)
                for item in home_sub
            ]

            # away form
            away_attack = post_match_stats.stats.away.squad.attack
            away_midfield = post_match_stats.stats.away.squad.midfield
            away_defence = post_match_stats.stats.away.squad.defence
            away_sub = post_match_stats.stats.away.squad.subs
            away_goalkeeper = post_match_stats.stats.away.squad.goalkeeper
            [
                Player.objects.get(pk=item.id).form.create(form=item.form_stat)
                for item in away_attack
            ]
            [
                Player.objects.get(pk=item.id).form.create(form=item.form_stat, gw=fixture_qs.gw)
                for item in away_midfield
            ]
            [
                Player.objects.get(pk=item.id).form.create(form=item.form_stat, gw=fixture_qs.gw)
                for item in away_defence
            ]
            [
                Player.objects.get(pk=item.id).form.create(form=item.form_stat, gw=fixture_qs.gw)
                for item in away_sub
            ]
            [
                Player.objects.get(pk=item.id).form.create(form=item.form_stat, gw=fixture_qs.gw)
                for item in away_goalkeeper
            ]

        # A single match request can simulate the rest of its gameweek across
        # several leagues. Check every completed league round so each league
        # receives its own scouting report exactly once.
        if fixture_qs != "" and fixture_qs.league != LeagueChoices.FRIENDLY:
            completed_rounds = self.model_class.objects.filter(
                start=fixture_qs.start,
                gw__in=(18, 19),
            ).values_list("league", "gw").distinct()
            market_index = None
            for league, gameweek in completed_rounds:
                round_fixtures = self.model_class.objects.filter(
                    league=league,
                    start=fixture_qs.start,
                    gw=gameweek,
                )
                if not round_fixtures.exists() or round_fixtures.filter(played=False).exists():
                    continue
                window = "JANUARY" if gameweek == 18 else "SUMMER"
                if ScoutingRun.objects.filter(
                    league=league,
                    season_start=fixture_qs.start,
                    gameweek=gameweek,
                ).exists():
                    continue
                try:
                    if market_index is None:
                        market_index = build_market_index()
                    run_scouting(
                        window=window,
                        league=league,
                        season_start=fixture_qs.start,
                        gameweek=gameweek,
                        market_index=market_index,
                    )
                except Exception:
                    logger.exception(
                        "Scouting round failed for %s season %s GW%s",
                        league, fixture_qs.start, gameweek,
                    )

        if fixture_qs != "" and fixture_qs.league != LeagueChoices.FRIENDLY:
            # Process due loans only after the relevant league gameweek is complete.
            from managers.loan_management import process_completed_loan_returns

            completed_rounds = self.model_class.objects.filter(
                start=fixture_qs.start,
                gw=fixture_qs.gw,
                played=True,
            ).values_list("league", "gw").distinct()
            for completed_league, completed_gameweek in completed_rounds:
                process_completed_loan_returns(
                    fixture_qs.start, completed_league, completed_gameweek
                )
                _process_completed_market_round(
                    fixture_qs.start, completed_league, completed_gameweek
                )

        if live_session:
            clear_live_match(fixture_qs.pk)

        return Response(post_match_stats.dict(), status=status.HTTP_200_OK)



class LiveMatchManagementAPI(APIView):
    """Apply manager instructions to the cached safe checkpoint of a live match."""

    # Keep these role maps in lockstep with the formations offered by
    # CareerTacticsDraftAPI and the dashboard pitch editor.
    FORMATION_ROLES = {
        "4-3-3": (["LB", "LCB", "RCB", "RB"], ["LCM", "CM", "RCM"], ["LW", "ST", "RW"]),
        "433": (["LB", "LCB", "RCB", "RB"], ["LCM", "CM", "RCM"], ["LW", "ST", "RW"]),
        "4231": (["LB", "LCB", "RCB", "RB"], ["LCDM", "RCDM"], ["LW", "CAM", "RW", "ST"]),
        "442": (["LB", "LCB", "RCB", "RB"], ["LM", "LCM", "RCM", "RM"], ["LS", "RS"]),
        "4222": (["LB", "LCB", "RCB", "RB"], ["LCDM", "RCDM"], ["LAM", "RAM", "LS", "RS"]),
        "4-2-2-2": (["LB", "LCB", "RCB", "RB"], ["LCDM", "RCDM"], ["LAM", "RAM", "LS", "RS"]),
        "41212": (["LB", "LCB", "RCB", "RB"], ["CDM", "LCM", "RCM"], ["CAM", "LS", "RS"]),
        "4-1-2-1-2": (["LB", "LCB", "RCB", "RB"], ["CDM", "LCM", "RCM"], ["CAM", "LS", "RS"]),
        "352": (["LCB", "CB", "RCB"], ["LWB", "LCM", "CM", "RCM", "RWB"], ["LS", "RS"]),
        "4-2-3-1": (["LB", "LCB", "RCB", "RB"], ["LCDM", "RCDM"], ["LW", "CAM", "RW", "ST"]),
        "4-4-2": (["LB", "LCB", "RCB", "RB"], ["LM", "LCM", "RCM", "RM"], ["LS", "RS"]),
        "3-5-2": (["LCB", "CB", "RCB"], ["LWB", "LCM", "CM", "RCM", "RWB"], ["LS", "RS"]),
        "3-4-3": (["LCB", "CB", "RCB"], ["LM", "LCM", "RCM", "RM"], ["LW", "ST", "RW"]),
        "343": (["LCB", "CB", "RCB"], ["LM", "LCM", "RCM", "RM"], ["LW", "ST", "RW"]),
        "3241": (["LCB", "CB", "RCB"], ["LCDM", "RCDM"], ["LW", "LAM", "RAM", "RW", "ST"]),
        "3-2-4-1": (["LCB", "CB", "RCB"], ["LCDM", "RCDM"], ["LW", "LAM", "RAM", "RW", "ST"]),
    }

    def post(self, request, format=None):
        watch_token_value = request.data.get("watch_token")
        career_id = request.data.get("career_id")
        action = request.data.get("action")
        fixture = SeasonFixture.objects.filter(
            watch_token__token=watch_token_value
        ).select_related("home", "away").first()
        if fixture is None:
            return Response({"message": "Live fixture not found."}, status=status.HTTP_404_NOT_FOUND)
        career = ManagerCareer.objects.filter(pk=career_id).first() if career_id else None
        if career is None or career.club_id not in (fixture.home_id, fixture.away_id):
            return Response({"message": "The active career does not control either club in this fixture."}, status=status.HTTP_403_FORBIDDEN)
        live_state = get_live_match(fixture.pk)
        if not live_state or live_state.get("career_id") != career.pk:
            return Response({"message": "This live match belongs to a different career save or is no longer active."}, status=status.HTTP_403_FORBIDDEN)
        if fixture.played or live_state.get("status") == "completed":
            return Response({"message": "This match has already finished."}, status=status.HTTP_400_BAD_REQUEST)
        if live_state.get("status") != "paused" or not live_state.get("match"):
            return Response({"message": "Wait for the next safe match checkpoint before making changes."}, status=status.HTTP_409_CONFLICT)

        match = Match(**live_state["match"])
        team = match.stats.home if career.club_id == fixture.home_id else match.stats.away
        squad = team.squad
        manager = getattr(squad, "manager", {}) or {}
        minute = float(match.simulation_minute or 0.0)
        event_type = "TACTICAL_INSTRUCTION"
        description = ""

        if action == "substitution":
            player_on_id = str(request.data.get("player_on_id", ""))
            player_off_id = str(request.data.get("player_off_id", ""))
            if len(squad.sub_changes) >= 5:
                return Response({"message": "Your team has used all five substitutions."}, status=status.HTTP_400_BAD_REQUEST)

            active_groups = ("goalkeeper", "defence", "midfield", "attack")
            player_off = next(
                (player for group in active_groups for player in getattr(squad, group)
                 if str(player.id) == player_off_id), None
            )
            player_on = next(
                (player for player in squad.subs if str(player.id) == player_on_id), None
            )
            if player_off is None or player_on is None:
                return Response({"message": "Choose a player currently on the pitch and an available substitute."}, status=status.HTTP_400_BAD_REQUEST)
            if not (
                player_off.position == player_on.position
                or player_off.position in player_on.alt_position
                or player_on.position in player_off.alt_position
            ):
                return Response({"message": "That substitute is not eligible for the selected player's position."}, status=status.HTTP_400_BAD_REQUEST)
            used_names = {
                name for change in squad.sub_changes for name in (change.on, change.off)
            }
            if player_off.full_name in used_names or player_on.full_name in used_names:
                return Response({"message": "A player who has already been substituted cannot take part again."}, status=status.HTTP_400_BAD_REQUEST)

            target_group = next(
                group for group in active_groups
                if player_off in getattr(squad, group)
            )
            players = getattr(squad, target_group)
            off_index = players.index(player_off)
            player_on.match_position = player_off.match_position
            player_on.sub = False
            player_off.sub = True
            off_instruction = squad.tactics.player_instructions.pop(str(player_off.id), None)
            if off_instruction is not None:
                squad.tactics.player_instructions[str(player_on.id)] = off_instruction
            players[off_index] = player_on
            squad.subs[squad.subs.index(player_on)] = player_off
            squad.sub_changes.append(SubChanges(
                on=player_on.full_name, off=player_off.full_name, minute=minute
            ))
            event_type = "SUBSTITUTION"
            description = f"{player_on.full_name} replaces {player_off.full_name}."
        elif action == "player_position":
            player_id = str(request.data.get("player_id", ""))
            target_position = str(request.data.get("position", "")).upper()
            valid_positions = {choice.value for choice in PositionChoices}
            if target_position not in valid_positions or target_position == PositionChoices.GK:
                return Response({"message": "Choose a valid outfield position."}, status=status.HTTP_400_BAD_REQUEST)

            active_groups = ("defence", "midfield", "attack")
            active_players = [player for group in active_groups for player in getattr(squad, group)]
            player = next((item for item in active_players if str(item.id) == player_id), None)
            if player is None:
                return Response({"message": "Choose a player currently on the pitch."}, status=status.HTTP_400_BAD_REQUEST)
            old_position = str(player.match_position or player.position)
            if old_position == target_position:
                return Response({"message": "That player is already in that position."}, status=status.HTTP_400_BAD_REQUEST)

            defensive_positions = {"LB", "RB", "LCB", "RCB", "CB", "LWB", "RWB"}
            attacking_positions = {"ST", "LS", "RS", "LW", "RW"}
            formation_key = str(manager.get("formation", getattr(squad, "_manager_formation", "")))
            formation_roles = self.FORMATION_ROLES.get(formation_key) or self.FORMATION_ROLES.get(formation_key.replace("-", ""))
            def group_for(position):
                if formation_roles:
                    for group_name, roles in zip(active_groups, formation_roles):
                        if position in roles:
                            return group_name
                if position in defensive_positions:
                    return "defence"
                if position in attacking_positions:
                    return "attack"
                return "midfield"

            occupant = next((item for item in active_players if item.id != player.id and str(item.match_position or item.position) == target_position), None)
            player.match_position = target_position
            if occupant is not None:
                occupant.match_position = old_position

            def move_to_position_group(item):
                target_group = group_for(str(item.match_position or item.position))
                for group in active_groups:
                    current_group = getattr(squad, group)
                    if item in current_group:
                        current_group.remove(item)
                getattr(squad, target_group).append(item)

            move_to_position_group(player)
            if occupant is not None:
                move_to_position_group(occupant)
            event_type = "POSITION_CHANGE"
            description = f"{player.full_name} moves from {old_position} to {target_position}" + (f", swapping positions with {occupant.full_name}." if occupant else ".")
        elif action == "formation":
            formation = str(request.data.get("formation", ""))
            formation_key = formation.replace("-", "")
            role_map = self.FORMATION_ROLES.get(formation) or self.FORMATION_ROLES.get(formation_key)
            if role_map is None:
                return Response({"message": "Choose a supported formation."}, status=status.HTTP_400_BAD_REQUEST)
            defenders, midfielders, attackers = role_map
            available = [
                player for group in ("defence", "midfield", "attack")
                for player in getattr(squad, group)
            ]
            if len(available) != 10:
                return Response({"message": "The current outfield lineup cannot be reshaped safely."}, status=status.HTTP_400_BAD_REQUEST)

            def assign_roles(roles):
                assigned = []
                for role in roles:
                    player = next((item for item in available if _fits_role(item, role)), None)
                    if player is None:
                        player = available[0]
                    available.remove(player)
                    player.match_position = role
                    assigned.append(player)
                return assigned

            squad.defence = assign_roles(defenders)
            squad.midfield = assign_roles(midfielders)
            squad.attack = assign_roles(attackers)
            if isinstance(manager, dict):
                manager["formation"] = formation_key
            squad.__dict__["_manager_formation"] = formation_key
            squad.runtime_context["_manager_formation"] = formation_key
            event_type = "FORMATION_CHANGE"
            description = f"The team changes shape to {formation}."
        elif action == "tactics":
            updates = request.data.get("tactics", {})
            if not isinstance(updates, dict):
                return Response({"message": "Tactical settings must be an object."}, status=status.HTTP_400_BAD_REQUEST)
            current = squad.tactics.model_dump()
            for section in ("in_possession", "out_of_possession", "transitions"):
                if isinstance(updates.get(section), dict):
                    current[section].update(updates[section])
            if "identity" in updates:
                current["identity"] = updates["identity"]
            if isinstance(updates.get("player_instructions"), dict):
                for player_id, instruction in updates["player_instructions"].items():
                    if not isinstance(instruction, dict):
                        return Response({"message": "Player instructions must be objects."}, status=status.HTTP_400_BAD_REQUEST)
                    current["player_instructions"].setdefault(str(player_id), {}).update(instruction)
            try:
                squad.tactics = TacticalSettings(**current)
            except Exception as error:
                return Response({"message": f"Invalid tactical instruction: {error}"}, status=status.HTTP_400_BAD_REQUEST)
            squad.__dict__["tactical_instruction"] = {
                "balanced": "balanced",
                "gegenpress": "attacking",
                "possession": "creative",
                "counter_attack": "wide_play",
                "explosive_counter": "attacking",
                "park_the_bus": "protect_lead",
                "positional_play": "central_play",
                "direct_play": "wide_play",
            }.get(squad.tactics.identity, "balanced")
            squad.runtime_context["tactical_instruction"] = squad.__dict__["tactical_instruction"]
            defensive_profile = dict(squad.__dict__.get("_manager_defensive_profile", {}) or {})
            defensive_profile["identity"] = squad.tactics.identity
            defensive_profile["label"] = (
                f"{squad.tactics.out_of_possession.block.title()} block · "
                f"{squad.tactics.out_of_possession.defensive_line.title()} line"
            )
            squad.__dict__["_manager_defensive_profile"] = defensive_profile
            squad.runtime_context["_manager_defensive_profile"] = defensive_profile
            event_type = "TACTICAL_INSTRUCTION"
            description = "The manager updates the team's tactical instructions."
        elif action == "player_role":
            player_id = str(request.data.get("player_id", ""))
            role_data = request.data.get("instruction", {})
            player = next(
                (player for group in ("goalkeeper", "defence", "midfield", "attack")
                 for player in getattr(squad, group) if str(player.id) == player_id),
                None
            )
            if player is None or not isinstance(role_data, dict):
                return Response({"message": "Choose a player currently on the pitch and a valid role instruction."}, status=status.HTTP_400_BAD_REQUEST)
            current = squad.tactics.model_dump()
            current["player_instructions"].setdefault(player_id, {}).update(role_data)
            try:
                squad.tactics = TacticalSettings(**current)
            except Exception as error:
                return Response({"message": f"Invalid player role: {error}"}, status=status.HTTP_400_BAD_REQUEST)
            event_type = "POSITION_CHANGE"
            description = f"The manager changes the role instructions for {player.full_name}."
        else:
            return Response({"message": "Unsupported manager action."}, status=status.HTTP_400_BAD_REQUEST)

        snapshot = ManagerDecisionEngine._record_tactical_snapshot(
            match, squad, manager, minute
        )
        manager_timeline_event = Timeline(
            commentary=description,
            min=minute,
            manager_event={
                "manager_name": manager.get("full_name", "The manager") if isinstance(manager, dict) else "The manager",
                "manager_image": manager.get("image", "") if isinstance(manager, dict) else "",
                "club": team.name,
                "title": "Manager change",
                "description": description,
                "reason_type": "tactical",
                "event_type": event_type,
                "tactical_snapshot": snapshot,
            },
        )
        if action == "substitution":
            manager_timeline_event.player = player_on
        elif action in ("player_role", "player_position"):
            manager_timeline_event.player = player
        match.timeline.append(manager_timeline_event)

        # Mirror every in-match tactical change back into the career draft.
        # This keeps the dashboard and the next match on the same saved setup.
        draft, _ = ManagerTacticsDraft.objects.get_or_create(career=career)
        active_players = [
            player
            for group in ("goalkeeper", "defence", "midfield", "attack")
            for player in getattr(squad, group)
        ]
        slot_rows = []
        for player in active_players:
            position = str(player.match_position or player.position)
            key = {
                "LCDM": "LCDM", "RCDM": "RCDM", "LS": "LS", "RS": "RS",
            }.get(position, position)
            instruction = squad.tactics.player_instructions.get(str(player.id), {})
            role = instruction.get("role", "none") if isinstance(instruction, dict) else getattr(instruction, "role", "none")
            role_labels = {
                "none": "Standard role",
                "ball_playing_defender": "Ball-playing defender",
                "no_nonsense_centre_back": "No-nonsense defender",
                "deep_lying_playmaker": "Deep-lying playmaker",
                "box_to_box_midfielder": "Box-to-box midfielder",
                "inside_forward": "Inside forward",
                "target_forward": "Target forward",
                "sweeper_keeper": "Sweeper keeper",
                "attacking_fullback": "Attacking fullback",
                "underlapping_fullback": "Underlapping fullback",
                "inverted_fullback": "Inverted fullback",
                "defensive_fullback": "Defensive fullback",
            }
            slot_rows.append({
                "key": key,
                "label": key,
                "position": position,
                "player_id": player.id,
                "role": role,
                "instructions": squad.tactics.player_instructions.get(str(player.id), {}).model_dump()
                    if hasattr(squad.tactics.player_instructions.get(str(player.id), {}), "model_dump")
                    else dict(squad.tactics.player_instructions.get(str(player.id), {}) or {}),
            })

        tactics = squad.tactics
        live_formation = str(getattr(squad, "_manager_formation", None) or manager.get("formation", draft.formation)).replace("-", "")
        draft.formation = {
            "433": "4-3-3", "4231": "4-2-3-1", "442": "4-4-2",
            "352": "3-5-2", "343": "3-4-3", "4222": "4-2-2-2", "41212": "4-1-2-1-2", "3241": "3-2-4-1",
        }.get(live_formation, draft.formation)
        draft.starting_xi = slot_rows
        draft.substitutes = [player.id for player in squad.subs]
        saved_set_pieces = (draft.tactics or {}).get("set_pieces", {})
        draft.tactics = tactics.model_dump()
        if isinstance(saved_set_pieces, dict):
            draft.tactics["set_pieces"] = saved_set_pieces
        draft.save(update_fields=("formation", "starting_xi", "substitutes", "tactics", "updated_at"))

        live_state["match"] = match.dict()
        live_state["status"] = match.simulation_status
        live_state["minute"] = float(match.simulation_minute or 0.0)
        set_live_match(fixture.pk, live_state)
        return Response({
            "match": match.dict(),
            "applies_from_minute": match.engine_state.get("minute", minute) if match.engine_state else minute,
        }, status=status.HTTP_200_OK)


live_match_management_api = LiveMatchManagementAPI.as_view()

play_match_api = PlayMatchAPI.as_view()
