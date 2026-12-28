import random

from datetime import date, timedelta

from django.db import transaction
from django.db.models import F, Q

from clubs.models import (
    Club,
    LeagueChoices,
    PreSeasonCup,
    PreSeasonCupHonour,
    PreSeasonCupPrize,
    SeasonFixture,
    WatchToken,
)
from utilities.utils import season_year, watch_token


CUP_NAMES = (
    "Audi Cup",
    "Boyle Sports Cup",
    "Emirates Cup",
    "Summer Invitational",
    "Pre-Season Trophy",
)
CUP_PRIZES = {
    "participation": 500_000,
    "round_of_16": 1_000_000,
    "quarter_final": 2_000_000,
    "semi_final": 3_000_000,
    "final": 5_000_000,
}
CUP_ROUNDS = (
    ("Round of 16", "round_of_16"),
    ("Quarter-final", "quarter_final"),
    ("Semi-final", "semi_final"),
    ("Final", "final"),
)


def _credit_prize(cup, club, stage):
    amount = CUP_PRIZES[stage]
    prize, created = PreSeasonCupPrize.objects.get_or_create(
        cup=cup, club=club, stage=stage, defaults={"amount": amount}
    )
    if created:
        Club.objects.filter(pk=club.pk).update(
            transfer_budget=F("transfer_budget") + amount
        )
        club.transfer_budget += amount
    return prize


def ensure_pre_season_cup_draws(selected_club=None):
    """Create this season's five 16-team draws once, with the career club included."""
    season = season_year()
    start, end = season["start"], season["end"]
    available = list(Club.objects.exclude(league__in=[
        LeagueChoices.FRIENDLY, LeagueChoices.PRE_SEASON_CUP, LeagueChoices.UCL
    ]).exclude(pk=getattr(selected_club, "pk", None)))
    if selected_club is not None:
        available = [club for club in available if club.pk != selected_club.pk]
    if len(available) < 15:
        return []

    cups = []
    for name in CUP_NAMES:
        cup, created = PreSeasonCup.objects.get_or_create(
            name=name,
            season_start=start,
            defaults={"season_end": end, "prize_pool": 35_000_000},
        )
        cup.season_end = end
        cup.save(update_fields=("season_end",))
        participants = list(cup.participants.all())
        if not participants:
            draw = random.sample(available, 15)
            if selected_club is not None:
                draw.append(selected_club)
            else:
                draw = random.sample(list(Club.objects.exclude(league__in=[
                    LeagueChoices.FRIENDLY, LeagueChoices.PRE_SEASON_CUP, LeagueChoices.UCL
                ])), 16)
            random.shuffle(draw)
            cup.participants.set(draw)
        elif selected_club is not None and selected_club not in participants and not cup.fixtures.exists():
            participants[-1] = selected_club
            cup.participants.set(participants)
        cups.append(cup)
    return cups


def activate_pre_season_cup(cup):
    """Create the opening round and participation payments once a career enters."""
    with transaction.atomic():
        cup = PreSeasonCup.objects.select_for_update().get(pk=cup.pk)
        if cup.fixtures.exists():
            return cup
        participants = list(cup.participants.all())
        if len(participants) != 16:
            raise ValueError("A pre-season cup must have exactly 16 entrants.")
        random.shuffle(participants)
        fixtures = []
        for index in range(0, 16, 2):
            token = WatchToken.objects.create(token=watch_token())
            fixtures.append(SeasonFixture(
                watch_token=token,
                start=cup.season_start,
                end=cup.season_end,
                gw=1,
                league=LeagueChoices.PRE_SEASON_CUP,
                home=participants[index],
                away=participants[index + 1],
                cup=cup,
                cup_round="Round of 16",
                scheduled_date=date(cup.season_start, 7, 15),
            ))
        SeasonFixture.objects.bulk_create(fixtures)
        for club in participants:
            _credit_prize(cup, club, "participation")
        return cup


def _fixture_winner(fixture):
    if fixture.home_score > fixture.away_score:
        return fixture.home
    if fixture.away_score > fixture.home_score:
        return fixture.away
    # A level score after normal time is settled as a penalty shoot-out.
    # Club strength gives a small, bounded advantage without another match simulation.
    home_weight = max(1.0, float(fixture.home.influence or 1.0))
    away_weight = max(1.0, float(fixture.away.influence or 1.0))
    return random.choices((fixture.home, fixture.away), weights=(home_weight, away_weight), k=1)[0]



ENGLISH_CUP_CONFIG = {
    "The FA Cup": {
        "dates": {"First Round": (11, 1), "Second Round": (1, 10), "Round of 16": (2, 7),
                  "Quarter-final": (3, 7), "Semi-final": (4, 11), "Final": (5, 16)},
        "rounds": ("First Round", "Second Round", "Round of 16", "Quarter-final", "Semi-final", "Final"),
    },
    "Carabao Cup": {
        "dates": {"First Round": (8, 10), "Second Round": (8, 27), "Third Round": (9, 24),
                  "Fourth Round": (10, 29), "Quarter-final": (12, 17),
                  "Semi-final 1st Leg": (1, 7), "Semi-final 2nd Leg": (1, 28), "Final": (2, 28)},
        "rounds": ("First Round", "Second Round", "Third Round", "Fourth Round",
                   "Quarter-final", "Semi-final 1st Leg", "Semi-final 2nd Leg", "Final"),
    },
}


def ensure_english_cup_competitions():
    """Create this season's FA Cup and Carabao Cup for the 44 English clubs."""
    season = season_year()
    start, end = season["start"], season["end"]
    premier = list(Club.objects.filter(league=LeagueChoices.PREMIER_LEAGUE).order_by("name"))
    championship = list(Club.objects.filter(league=LeagueChoices.CHAMPIONSHIP).order_by("name"))
    if len(premier) != 20 or len(championship) != 24:
        return []
    cups = []
    for name in ENGLISH_CUP_CONFIG:
        cup, _ = PreSeasonCup.objects.get_or_create(
            name=name, season_start=start,
            defaults={"season_end": end, "prize_pool": 0},
        )
        cup.season_end, cup.prize_pool = end, 0
        cup.save(update_fields=("season_end", "prize_pool"))
        if not cup.fixtures.exists():
            cup.participants.set(premier + championship)
            entrants = championship[:]
            random.shuffle(entrants)
            _create_english_cup_round(cup, "First Round", entrants, 1)
        cups.append(cup)
    return cups


def _english_cup_date(cup, round_name):
    month, day = ENGLISH_CUP_CONFIG[cup.name]["dates"][round_name]
    return date(cup.season_start + (1 if month < 7 else 0), month, day)


def _available_english_cup_dates(cup, round_name, matchups):
    """Place a whole round on one Tuesday/Wednesday pair without club conflicts."""
    configured_date = _english_cup_date(cup, round_name)
    weekday = configured_date.weekday()
    if weekday in (1, 2):
        tuesday = configured_date - timedelta(days=weekday - 1)
    else:
        tuesday = configured_date + timedelta(days=(1 - weekday) % 7)

    # Keep every tie in the round on the same two dates. If any tie cannot
    # use either day, move the entire round to the next Tuesday/Wednesday pair.
    while True:
        candidates = (tuesday, tuesday + timedelta(days=1))
        available_by_match = []
        for home, away in matchups:
            club_ids = (home.pk, away.pk)
            available = []
            for candidate in candidates:
                conflict = SeasonFixture.objects.filter(
                    start=cup.season_start, scheduled_date=candidate,
                ).filter(Q(home_id__in=club_ids) | Q(away_id__in=club_ids)).exists()
                if not conflict:
                    available.append(candidate)
            available_by_match.append(available)
        if all(available_by_match):
            break
        tuesday += timedelta(days=7)

    day_load = {candidates[0]: 0, candidates[1]: 0}
    scheduled_dates = []
    for available in available_by_match:
        chosen = min(available, key=lambda day: (day_load[day], day.weekday()))
        day_load[chosen] += 1
        scheduled_dates.append(chosen)
    return scheduled_dates


def _create_english_cup_round(cup, round_name, entrants, gameweek):
    entrants = list(entrants)
    if len(entrants) % 2:
        raise ValueError(
            f"Cannot create {round_name} for {cup.name}: "
            f"expected an even number of entrants, got {len(entrants)}."
        )
    random.shuffle(entrants)
    matchups = [
        (entrants[index], entrants[index + 1])
        for index in range(0, len(entrants), 2)
    ]
    scheduled_dates = _available_english_cup_dates(cup, round_name, matchups)
    fixtures = []
    for (home, away), match_date in zip(matchups, scheduled_dates):
        token = WatchToken.objects.create(token=watch_token())
        fixtures.append(SeasonFixture(
            watch_token=token, start=cup.season_start, end=cup.season_end,
            gw=gameweek, league=home.league, home=home, away=away,
            cup=cup, cup_round=round_name, scheduled_date=match_date,
        ))
    if fixtures:
        SeasonFixture.objects.bulk_create(fixtures)


def advance_english_cup(cup):
    """Advance a domestic cup after every fixture in the current round is complete."""
    rounds = ENGLISH_CUP_CONFIG[cup.name]["rounds"]
    current_round = next(
        (name for name in reversed(rounds) if cup.fixtures.filter(cup_round=name).exists()),
        None,
    )
    if current_round is None:
        return cup
    fixtures = list(cup.fixtures.filter(cup_round=current_round).select_related(
        "home", "away", "cup_winner"
    ).order_by("id"))
    if not fixtures or any(not fixture.played for fixture in fixtures):
        return cup

    winners = []
    if current_round == "Semi-final 2nd Leg":
        first_legs = list(cup.fixtures.filter(cup_round="Semi-final 1st Leg", played=True))
        for second in fixtures:
            first = next((item for item in first_legs
                          if {item.home_id, item.away_id} == {second.home_id, second.away_id}), None)
            if first is None:
                # A legacy or partially generated first-leg tie must not remove
                # a club from the cup. Resolve this second leg as a standalone
                # tie so the round always produces one winner per fixture.
                winners.append(second.cup_winner or _fixture_winner(second))
                continue
            home_total = int(first.away_score) + int(second.home_score)
            away_total = int(first.home_score) + int(second.away_score)
            winners.append(second.home if home_total > away_total else
                           second.away if away_total > home_total else _fixture_winner(second))
    else:
        for fixture in fixtures:
            winner = fixture.cup_winner or _fixture_winner(fixture)
            if fixture.cup_winner_id != winner.pk:
                fixture.cup_winner = winner
                fixture.save(update_fields=("cup_winner",))
            winners.append(winner)

    if current_round == "Final":
        final = fixtures[0]
        winner = final.cup_winner or _fixture_winner(final)
        runner_up = final.away if final.home_id == winner.pk else final.home
        cup.winner, cup.runner_up, cup.is_complete = winner, runner_up, True
        cup.save(update_fields=("winner", "runner_up", "is_complete"))
        for club, placement in ((winner, "winner"), (runner_up, "runner_up")):
            PreSeasonCupHonour.objects.get_or_create(
                cup=cup, placement=placement,
                defaults={"club": club, "manager": club.manager_club.first(),
                          "season_start": cup.season_start, "season_end": cup.season_end},
            )
        return cup

    next_index = rounds.index(current_round) + 1
    next_round = rounds[next_index]
    if cup.fixtures.filter(cup_round=next_round).exists():
        return cup
    if current_round == "First Round":
        entrants = winners + list(cup.participants.filter(league=LeagueChoices.PREMIER_LEAGUE))
    elif current_round == "Semi-final 1st Leg":
        second_legs = []
        for fixture in fixtures:
            token = WatchToken.objects.create(token=watch_token())
            second_legs.append(SeasonFixture(
                watch_token=token, start=cup.season_start, end=cup.season_end,
                gw=next_index + 1, league=fixture.away.league,
                home=fixture.away, away=fixture.home, cup=cup,
                cup_round=next_round,
                scheduled_date=_available_english_cup_dates(
                    cup, next_round, [(fixture.away, fixture.home)]
                )[0],
            ))
        SeasonFixture.objects.bulk_create(second_legs)
        return cup
    else:
        entrants = winners
    _create_english_cup_round(cup, next_round, entrants, next_index + 1)
    return cup


def advance_pre_season_cup(cup_id):
    """Advance one completed knockout round; safe to call after every cup fixture."""
    with transaction.atomic():
        cup = PreSeasonCup.objects.select_for_update().get(pk=cup_id)
        if cup.name in ENGLISH_CUP_CONFIG:
            return advance_english_cup(cup)
        if cup.is_complete:
            return cup
        current = list(cup.fixtures.filter(cup_round__in=[name for name, _ in CUP_ROUNDS]).order_by("id"))
        if not current:
            return cup
        current_round = current[-1].cup_round
        round_fixtures = [fixture for fixture in current if fixture.cup_round == current_round]
        if not round_fixtures or any(not fixture.played for fixture in round_fixtures):
            return cup

        winners = []
        for fixture in round_fixtures:
            winner = fixture.cup_winner or _fixture_winner(fixture)
            if fixture.cup_winner_id != winner.pk:
                fixture.cup_winner = winner
                fixture.save(update_fields=("cup_winner",))
            winners.append(winner)

        round_index = next(i for i, (name, _) in enumerate(CUP_ROUNDS) if name == current_round)
        _, prize_stage = CUP_ROUNDS[round_index]
        for club in winners:
            _credit_prize(cup, club, prize_stage)

        if current_round == "Final":
            final = round_fixtures[0]
            winner = final.cup_winner
            runner_up = final.away if final.home_id == winner.pk else final.home
            cup.winner = winner
            cup.runner_up = runner_up
            cup.is_complete = True
            cup.save(update_fields=("winner", "runner_up", "is_complete"))
            for club, placement in ((winner, "winner"), (runner_up, "runner_up")):
                manager = club.manager_club.first()
                PreSeasonCupHonour.objects.get_or_create(
                    cup=cup,
                    placement=placement,
                    defaults={
                        "club": club,
                        "manager": manager,
                        "season_start": cup.season_start,
                        "season_end": cup.season_end,
                    },
                )
            return cup

        next_round_name = CUP_ROUNDS[round_index + 1][0]
        if cup.fixtures.filter(cup_round=next_round_name).exists():
            return cup
        next_fixtures = []
        for index in range(0, len(winners), 2):
            token = WatchToken.objects.create(token=watch_token())
            next_fixtures.append(SeasonFixture(
                watch_token=token,
                start=cup.season_start,
                end=cup.season_end,
                gw=round_index + 2,
                league=LeagueChoices.PRE_SEASON_CUP,
                home=winners[index],
                away=winners[index + 1],
                cup=cup,
                cup_round=next_round_name,
                scheduled_date=date(cup.season_start, 7, 15) + timedelta(days=(round_index + 1) * 7),
            ))
        SeasonFixture.objects.bulk_create(next_fixtures)
        return cup
