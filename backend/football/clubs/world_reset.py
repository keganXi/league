import logging
from datetime import date

from django.core.management import call_command
from django.db import transaction

from clubs.models import Club, PreSeasonCup, SeasonExpectancy, SeasonFixture, WatchToken, FootballWorldCalendar
from managers.models import (
    AIClubLoanMarketRun,
    AIClubMarketRun,
    CareerTransferMarketRun,
    Manager,
)
from news.models import News
from utilities.utils import season_year

from players.models import (
    AttributeRating,
    Player,
    PlayerAwards,
    PlayerForm,
    PlayerSeasonStats,
    PlayerTrait,
    Position,
    ScoutingRun,
    Shortlist,
    ShortlistRecommendation,
    Transfer,
)

logger = logging.getLogger(__name__)


@transaction.atomic
def reset_and_regenerate_world():
    """
    Remove generated football-world state and rebuild it from the checked-in
    datasets. Django auth users, sessions, content types and migrations remain
    untouched.
    """
    logger.info("Starting full football-world reset")

    # Remove records that are not guaranteed to be removed by deleting clubs
    # or players (including free-agent players and season-only records).
    News.objects.all().delete()
    ScoutingRun.objects.all().delete()
    ShortlistRecommendation.objects.all().delete()
    Shortlist.objects.all().delete()
    Transfer.objects.all().delete()
    SeasonFixture.objects.all().delete()
    # Cup definitions are season-specific world data. Unlike clubs and fixtures,
    # PreSeasonCup rows survive club deletion because winner/runner-up are SET_NULL.
    PreSeasonCup.objects.all().delete()
    WatchToken.objects.all().delete()
    SeasonExpectancy.objects.all().delete()

    # Market-run rows have no foreign keys to the generated world, so they
    # must be cleared explicitly to avoid stale idempotency records blocking
    # market processing in the newly generated world.
    AIClubMarketRun.objects.all().delete()
    AIClubLoanMarketRun.objects.all().delete()
    CareerTransferMarketRun.objects.all().delete()

    # Delete entities before their shared AttributeRating rows. This also
    # removes free agents, whose club foreign key is nullable.
    Manager.objects.all().delete()
    Player.objects.all().delete()
    PlayerAwards.objects.all().delete()
    PlayerSeasonStats.objects.all().delete()
    PlayerForm.objects.all().delete()
    PlayerTrait.objects.all().delete()
    Position.objects.all().delete()
    AttributeRating.objects.all().delete()
    Club.objects.all().delete()

    # Rebuild in dependency order: clubs -> players/managers -> fixtures ->
    # initial league objectives. Each existing command retains its own data
    # definitions, image handling and generation logic.
    call_command("club_data")
    call_command("player_data")
    call_command("manager_data")
    call_command("create_fixtures_data")
    call_command("objective")
    FootballWorldCalendar.objects.update_or_create(
        pk=1,
        defaults={"current_date": date(season_year()["start"], 7, 1)},
    )

    result = {
        "clubs": Club.objects.count(),
        "players": Player.objects.count(),
        "managers": Manager.objects.count(),
        "fixtures": SeasonFixture.objects.count(),
        "news": News.objects.count(),
        "scouting_runs": ScoutingRun.objects.count(),
    }
    logger.info("Football-world reset completed: %s", result)
    return result
