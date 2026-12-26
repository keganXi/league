import random

from datetime import date, timedelta

from django.db import transaction
from django.db.models import F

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


def advance_pre_season_cup(cup_id):
    """Advance one completed knockout round; safe to call after every cup fixture."""
    with transaction.atomic():
        cup = PreSeasonCup.objects.select_for_update().get(pk=cup_id)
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
