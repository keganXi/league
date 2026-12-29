"""Career Champions League selection, league-phase scheduling and progression."""

import random
from datetime import date, timedelta

from django.db import transaction
from django.db.models import Q
from django.db.models import Avg

from clubs.models import (
    Club,
    LeagueChoices,
    LeagueTrophy,
    SeasonFixture,
    WatchToken,
)
from utilities.utils import watch_token


DOMESTIC_QUALIFYING_LEAGUES = (
    LeagueChoices.PREMIER_LEAGUE,
    LeagueChoices.LA_LIGA,
    LeagueChoices.BUNDESLIGA,
)
LEAGUE_PHASE_ROUNDS = 9
LEAGUE_PHASE_MATCHES_PER_CLUB = 8
LEAGUE_PHASE_FIXTURE_COUNT = 60


def _club_strength(club):
    average = club.player_club.all().overall().aggregate(value=Avg("overall"))["value"]
    objective = (
        club.objective.filter(start=club._ucl_season_start)
        .order_by("-real_date")
        .first()
    )
    objective_rank = int(objective.expectancy) if objective else 10
    reputation = float(club.influence or 0.0)
    # Squad quality is the main signal; objective rank and club reputation
    # provide smaller adjustments so qualification is not rating-only.
    return (
        float(average or 0.0)
        + (6 - min(20, max(1, objective_rank))) * 0.06
        + reputation * 0.015
    )


def _select_qualifiers(season_start):
    selected = []
    for league in DOMESTIC_QUALIFYING_LEAGUES:
        clubs = list(
            Club.objects.filter(league=league).prefetch_related("objective")
        )
        if len(clubs) < 5:
            raise ValueError(
                f"{league} needs at least five active clubs to enter the Champions League."
            )
        for club in clubs:
            club._ucl_season_start = season_start
        clubs.sort(key=lambda club: (_club_strength(club), club.name), reverse=True)
        selected.extend(clubs[:5])
    return selected


def _pair_bye_clubs(bye_clubs, existing_pairs):
    """Find four new pairings for the eight clubs that had a bye in rounds 1–8."""
    def find_pairings(remaining):
        if not remaining:
            return []
        first = remaining[0]
        for index in range(1, len(remaining)):
            opponent = remaining[index]
            pair = frozenset((first.pk, opponent.pk))
            if pair in existing_pairs:
                continue
            rest = remaining[1:index] + remaining[index + 1:]
            result = find_pairings(rest)
            if result is not None:
                return [(first, opponent)] + result
        return None

    return find_pairings(list(bye_clubs))


def _build_rounds(clubs, season_start):
    """Create 60 unique pairings: eight opponents per club across nine matchdays."""
    rng = random.Random(int(season_start) * 1009)
    for _attempt in range(200):
        rotation = list(clubs)
        rng.shuffle(rotation)
        rotation.append(None)
        rounds = []
        byes = []
        existing_pairs = set()

        for _round_index in range(8):
            games = []
            for pair_index in range(8):
                left = rotation[pair_index]
                right = rotation[-(pair_index + 1)]
                if left is None or right is None:
                    byes.append(right if left is None else left)
                    continue
                pair = frozenset((left.pk, right.pk))
                if pair in existing_pairs:
                    break
                existing_pairs.add(pair)
                games.append((left, right))
            else:
                rounds.append(games)
                rotation = [rotation[0], rotation[-1], *rotation[1:-1]]
                continue
            break
        if len(rounds) != 8 or len(byes) != 8:
            continue

        final_round = _pair_bye_clubs(byes, existing_pairs)
        if final_round is None:
            continue
        rounds.append(final_round)
        if sum(len(matchday) for matchday in rounds) == LEAGUE_PHASE_FIXTURE_COUNT:
            return rounds

    raise RuntimeError("Unable to construct a valid Champions League league-phase schedule.")


def _orient_rounds(rounds):
    """Orient the 8-regular fixture graph so every club has four home and four away games."""
    edges = [edge for matchday in rounds for edge in matchday]
    adjacency = {}
    for edge_id, (left, right) in enumerate(edges):
        adjacency.setdefault(left.pk, []).append((edge_id, right.pk))
        adjacency.setdefault(right.pk, []).append((edge_id, left.pk))

    used = set()
    directed = {}
    for start in adjacency:
        if not any(edge_id not in used for edge_id, _other in adjacency[start]):
            continue
        stack = [(start, None, None)]
        circuit_edges = []
        while stack:
            node = stack[-1][0]
            candidate = next(
                ((edge_id, other) for edge_id, other in adjacency[node] if edge_id not in used),
                None,
            )
            if candidate is None:
                popped, incoming_edge, parent = stack.pop()
                if incoming_edge is not None:
                    circuit_edges.append((incoming_edge, parent, popped))
            else:
                edge_id, other = candidate
                used.add(edge_id)
                stack.append((other, edge_id, node))
        circuit_edges.reverse()
        for edge_id, home_id, away_id in circuit_edges:
            directed[edge_id] = (home_id, away_id)

    if len(directed) != LEAGUE_PHASE_FIXTURE_COUNT:
        raise RuntimeError("Champions League home/away balancing failed.")

    home_counts = {}
    away_counts = {}
    for home_id, away_id in directed.values():
        home_counts[home_id] = home_counts.get(home_id, 0) + 1
        away_counts[away_id] = away_counts.get(away_id, 0) + 1
    if any(home_counts.get(club_id, 0) != 4 or away_counts.get(club_id, 0) != 4 for club_id in adjacency):
        raise RuntimeError("Each Champions League club must have four home and four away fixtures.")

    edge_id = 0
    oriented_rounds = []
    for matchday in rounds:
        oriented = []
        for _left, _right in matchday:
            home_id, away_id = directed[edge_id]
            oriented.append((home_id, away_id))
            edge_id += 1
        oriented_rounds.append(oriented)
    return oriented_rounds


def _next_tuesday(value):
    return value + timedelta(days=(1 - value.weekday()) % 7)


def _spread_matchday_dates(matchday, tuesday, season_start):
    """Split a UCL matchday across Tuesday and Wednesday without club clashes.

    A club may have domestic league or cup fixtures on either candidate date.
    If any tie conflicts, move the entire UCL matchday to the next Tuesday /
    Wednesday pair so all clubs in the round retain a consistent matchweek.
    """
    while True:
        candidates = (tuesday, tuesday + timedelta(days=1))
        club_ids = {
            club_id
            for home_id, away_id in matchday
            for club_id in (home_id, away_id)
        }
        conflicts = SeasonFixture.objects.filter(
            start=season_start,
            scheduled_date__in=candidates,
        ).filter(
            # Any existing fixture involving a UCL participant blocks that day.
            Q(home_id__in=club_ids)
            | __import__("django.db.models", fromlist=["Q"]).Q(away_id__in=club_ids)
        ).exists()
        if not conflicts:
            break
        tuesday += timedelta(days=7)

    day_load = {candidates[0]: 0, candidates[1]: 0}
    scheduled = []
    for home_id, away_id in matchday:
        available = [
            day for day in candidates
            if not SeasonFixture.objects.filter(
                start=season_start,
                scheduled_date=day,
            ).filter(
                __import__("django.db.models", fromlist=["Q"]).Q(home_id__in=(home_id, away_id))
                | __import__("django.db.models", fromlist=["Q"]).Q(away_id__in=(home_id, away_id))
            ).exists()
        ]
        chosen = min(available, key=lambda day: (day_load[day], day.weekday()))
        day_load[chosen] += 1
        scheduled.append((home_id, away_id, chosen))
    return scheduled


def _create_fixture(season_start, season_end, gameweek, home, away, scheduled_date, stage):
    token = WatchToken.objects.create(token=watch_token())
    return SeasonFixture.objects.create(
        watch_token=token,
        start=season_start,
        end=season_end,
        gw=gameweek,
        league=LeagueChoices.UCL,
        home=home,
        away=away,
        scheduled_date=scheduled_date,
        cup_round=stage,
    )


def _ensure_domestic_fixtures(season_start):
    """A career can be started before the simulator's fixture-generation screen is opened."""
    from game.fixtures.fixtures import CreateFixtures

    domestic_leagues = (
        LeagueChoices.PREMIER_LEAGUE,
        LeagueChoices.CHAMPIONSHIP,
        LeagueChoices.LA_LIGA,
        LeagueChoices.BUNDESLIGA,
    )
    for league in domestic_leagues:
        if not SeasonFixture.objects.filter(
            start=season_start, league=league, cup__isnull=True
        ).exists():
            if league == LeagueChoices.BUNDESLIGA and Club.objects.filter(league=league).count() != 18:
                raise ValueError("Bundesliga career integration requires exactly 18 active clubs.")
            CreateFixtures().create(league=league)


@transaction.atomic
def ensure_champions_league(season_start, season_end):
    """Create the 15 qualified clubs and their eight-opponent league phase once per season."""
    existing = SeasonFixture.objects.filter(
        start=season_start, league=LeagueChoices.UCL
    )
    if existing.exists():
        return list({
            club.pk: club
            for fixture in existing.select_related("home", "away")
            for club in (fixture.home, fixture.away)
        }.values())

    _ensure_domestic_fixtures(season_start)
    latest_domestic_fixture = SeasonFixture.objects.filter(
        league=LeagueChoices.PREMIER_LEAGUE
    ).order_by("-end").first()
    if latest_domestic_fixture:
        season_start = latest_domestic_fixture.start
        season_end = latest_domestic_fixture.end

    existing = SeasonFixture.objects.filter(
        start=season_start, league=LeagueChoices.UCL
    )
    if existing.exists():
        return list({
            club.pk: club
            for fixture in existing.select_related("home", "away")
            for club in (fixture.home, fixture.away)
        }.values())

    qualifiers = _select_qualifiers(season_start)
    rounds = _build_rounds(qualifiers, season_start)
    oriented_rounds = _orient_rounds(rounds)
    first_matchday = _next_tuesday(date(season_start, 9, 1))

    by_id = {club.pk: club for club in qualifiers}
    for gameweek, matchday in enumerate(oriented_rounds, start=1):
        tuesday = first_matchday + timedelta(days=(gameweek - 1) * 14)
        for home_id, away_id, scheduled_date in _spread_matchday_dates(matchday, tuesday, season_start):
            _create_fixture(
                season_start,
                season_end,
                gameweek,
                by_id[home_id],
                by_id[away_id],
                scheduled_date,
                "League Phase",
            )
    return qualifiers


def champions_league_standings(season_start):
    fixtures = list(
        SeasonFixture.objects.filter(
            start=season_start,
            league=LeagueChoices.UCL,
            cup_round="League Phase",
        ).select_related("home", "away")
    )
    clubs = {}
    for fixture in fixtures:
        clubs[fixture.home_id] = fixture.home
        clubs[fixture.away_id] = fixture.away

    table = {
        club_id: {
            "club_id": club_id,
            "club": club.name,
            "image": club.image.url if club.image else "",
            "played": 0,
            "wins": 0,
            "draws": 0,
            "losses": 0,
            "gf": 0,
            "ga": 0,
            "gd": 0,
            "points": 0,
        }
        for club_id, club in clubs.items()
    }
    for fixture in fixtures:
        if not fixture.played:
            continue
        home = table[fixture.home_id]
        away = table[fixture.away_id]
        home["played"] += 1
        away["played"] += 1
        home["gf"] += fixture.home_score
        home["ga"] += fixture.away_score
        away["gf"] += fixture.away_score
        away["ga"] += fixture.home_score
        if fixture.home_score > fixture.away_score:
            home["wins"] += 1
            away["losses"] += 1
            home["points"] += 3
        elif fixture.away_score > fixture.home_score:
            away["wins"] += 1
            home["losses"] += 1
            away["points"] += 3
        else:
            home["draws"] += 1
            away["draws"] += 1
            home["points"] += 1
            away["points"] += 1

    rows = list(table.values())
    for row in rows:
        row["gd"] = row["gf"] - row["ga"]
    rows.sort(
        key=lambda row: (
            row["points"], row["gd"], row["gf"], row["club"].lower()
        ),
        reverse=True,
    )
    phase_complete = (
        len(fixtures) == LEAGUE_PHASE_FIXTURE_COUNT
        and all(fixture.played for fixture in fixtures)
        and all(row["played"] == LEAGUE_PHASE_MATCHES_PER_CLUB for row in rows)
    )
    for index, row in enumerate(rows, start=1):
        row["position"] = index
        row["qualified"] = phase_complete and index <= 8
    return rows, phase_complete


def _seed_positions(season_start):
    rows, _complete = champions_league_standings(season_start)
    return {row["club_id"]: row["position"] for row in rows}


def _knockout_winner(fixture, seed_positions):
    if fixture.home_score > fixture.away_score:
        winner = fixture.home
    elif fixture.away_score > fixture.home_score:
        winner = fixture.away
    else:
        # A level knockout match is decided by the higher league-phase seed.
        home_seed = seed_positions.get(fixture.home_id, 99)
        away_seed = seed_positions.get(fixture.away_id, 99)
        winner = fixture.home if home_seed <= away_seed else fixture.away
    if fixture.cup_winner_id != winner.pk:
        fixture.cup_winner = winner
        fixture.save(update_fields=("cup_winner",))
    return winner


def _knockout_tie_winners(fixtures, seed_positions):
    """Resolve two-legged ties by aggregate score, using league-phase seed on a tie."""
    tie_count = len(fixtures) // 2
    winners = []
    for index in range(tie_count):
        first_leg = fixtures[index]
        second_leg = fixtures[index + tie_count]
        team_a = first_leg.home
        team_b = first_leg.away
        aggregate_a = first_leg.home_score + second_leg.away_score
        aggregate_b = first_leg.away_score + second_leg.home_score
        if aggregate_a > aggregate_b:
            winner = team_a
        elif aggregate_b > aggregate_a:
            winner = team_b
        else:
            winner = (
                team_a
                if seed_positions.get(team_a.pk, 99) <= seed_positions.get(team_b.pk, 99)
                else team_b
            )
        for leg in (first_leg, second_leg):
            if leg.cup_winner_id != winner.pk:
                leg.cup_winner = winner
                leg.save(update_fields=("cup_winner",))
        winners.append(winner)
    return winners


def _create_quarter_finals(season_start, season_end, rows):
    qualifiers = [row for row in rows if row["position"] <= 8]
    by_id = {row["club_id"]: Club.objects.get(pk=row["club_id"]) for row in qualifiers}
    pairs = [
        (qualifiers[0], qualifiers[7]),
        (qualifiers[1], qualifiers[6]),
        (qualifiers[2], qualifiers[5]),
        (qualifiers[3], qualifiers[4]),
    ]
    first_leg = _next_tuesday(date(season_end, 2, 9))
    second_leg = first_leg + timedelta(days=7)
    for home_row, away_row in pairs:
        home = by_id[home_row["club_id"]]
        away = by_id[away_row["club_id"]]
        _create_fixture(
            season_start, season_end, 10, home, away,
            first_leg, "Quarter-finals",
        )
    for home_row, away_row in pairs:
        home = by_id[away_row["club_id"]]
        away = by_id[home_row["club_id"]]
        _create_fixture(
            season_start, season_end, 11, home, away,
            second_leg, "Quarter-finals",
        )


def _create_semi_finals(season_start, season_end, quarter_finals, seed_positions):
    winners = _knockout_tie_winners(quarter_finals, seed_positions)
    pairs = ((winners[0], winners[3]), (winners[1], winners[2]))
    first_leg = _next_tuesday(date(season_end, 5, 4))
    second_leg = first_leg + timedelta(days=7)
    for home, away in pairs:
        _create_fixture(
            season_start, season_end, 12,
            home, away, first_leg, "Semi-finals",
        )
    for home, away in pairs:
        _create_fixture(
            season_start, season_end, 13,
            away, home, second_leg, "Semi-finals",
        )


def _create_final(season_start, season_end, semi_finals, seed_positions):
    winners = _knockout_tie_winners(semi_finals, seed_positions)
    match_date = _next_tuesday(date(season_end, 5, 25))
    _create_fixture(
        season_start, season_end, 14,
        winners[0], winners[1], match_date, "Final",
    )


@transaction.atomic
def advance_champions_league(fixture):
    """Idempotently create the next Champions League knockout round after results finish."""
    if fixture.league != LeagueChoices.UCL:
        return

    season_start, season_end = fixture.start, fixture.end
    rows, phase_complete = champions_league_standings(season_start)
    if not phase_complete:
        return

    quarter_finals = list(
        SeasonFixture.objects.filter(
            start=season_start, league=LeagueChoices.UCL, cup_round="Quarter-finals"
        ).select_related("home", "away").order_by("gw", "id")
    )
    if not quarter_finals:
        _create_quarter_finals(season_start, season_end, rows)
        return
    if len(quarter_finals) != 8 or any(not item.played for item in quarter_finals):
        return

    seed_positions = _seed_positions(season_start)
    semi_finals = list(
        SeasonFixture.objects.filter(
            start=season_start, league=LeagueChoices.UCL, cup_round="Semi-finals"
        ).select_related("home", "away").order_by("gw", "id")
    )
    if not semi_finals:
        _create_semi_finals(season_start, season_end, quarter_finals, seed_positions)
        return
    if len(semi_finals) != 4 or any(not item.played for item in semi_finals):
        return

    final = SeasonFixture.objects.filter(
        start=season_start, league=LeagueChoices.UCL, cup_round="Final"
    ).select_related("home", "away").first()
    if final is None:
        _create_final(season_start, season_end, semi_finals, seed_positions)
        return
    if not final.played:
        return

    champion = _knockout_winner(final, seed_positions)
    manager = champion.manager_club.order_by("id").first()
    LeagueTrophy.objects.get_or_create(
        league=LeagueChoices.UCL,
        season_start=season_start,
        defaults={
            "club": champion,
            "manager": manager,
            "season_end": season_end,
        },
    )
