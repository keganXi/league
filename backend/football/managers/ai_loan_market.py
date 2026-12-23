"""AI club-to-club loan activity for Career Mode."""

from django.db import IntegrityError, transaction

from clubs.models import Club, SeasonFixture
from managers.models import AIClubLoanListing, AIClubLoanMarketRun, ManagerCareer
from players.models import Player, TransferStatusChoices
from players.scouting import _age


POSITION_GROUPS = {
    "goalkeeper": {"GK"},
    "defence": {"CB", "RCB", "LCB", "RB", "LB", "RWB", "LWB"},
    "midfield": {"CDM", "RCDM", "LCDM", "CM", "RCM", "LCM", "CAM", "LAM", "RAM"},
    "attack": {"ST", "LS", "RS", "LW", "RW", "LM", "RM"},
}
GROUP_LIMITS = {"goalkeeper": 2, "defence": 6, "midfield": 7, "attack": 5}


def _group(position):
    return next((name for name, positions in POSITION_GROUPS.items() if position in positions), "attack")


def _ratings(club):
    return {
        row["id"]: float(row.get("overall") or 0)
        for row in club.player_club.all().overall()
    }


def _complete_due_loans(season_start, league, gameweek):
    due = AIClubLoanListing.objects.filter(
        status="active",
        season_start=season_start,
        end_gameweek__lte=gameweek,
        parent_club__league=league,
    ).select_related("player", "parent_club", "borrower_club")
    returned = 0
    for listing in due:
        with transaction.atomic():
            locked = AIClubLoanListing.objects.select_for_update().select_related(
                "player", "parent_club", "borrower_club"
            ).get(pk=listing.pk)
            if locked.status != "active":
                continue
            player = Player.objects.select_for_update().get(pk=locked.player_id)
            if player.club_id == locked.borrower_club_id:
                player.club = locked.parent_club
                player.transfer_status = TransferStatusChoices.NOT_FOR_SALE
                player.save(update_fields=("club", "transfer_status"))
            locked.status = "completed"
            locked.save(update_fields=("status", "updated_at"))
            returned += 1
    return returned


def _list_surplus_players(clubs, season_start, gameweek, window):
    """List every genuine loan prospect while preserving two available players per group.

    Young players are assessed against competition in their exact position rather
    than being hidden by a broad defence/midfield/attack ranking. Older players
    retain the stricter surplus-player rule.
    """
    listed = 0
    for club in clubs:
        players = list(
            club.player_club.all().order_by("position", "full_name")
        )
        ratings = _ratings(club)
        available_by_group = {}
        players_by_position = {}
        players_by_group = {}
        for player in players:
            if player.transfer_status != TransferStatusChoices.NOT_FOR_SALE:
                continue
            group = _group(player.position)
            available_by_group[group] = available_by_group.get(group, 0) + 1
            players_by_position.setdefault(player.position, []).append(player)
            players_by_group.setdefault(group, []).append(player)

        position_ranks = {}
        for position, members in players_by_position.items():
            ranked = sorted(
                members, key=lambda p: ratings.get(p.id, 0), reverse=True
            )
            position_ranks.update(
                {player.id: rank for rank, player in enumerate(ranked, start=1)}
            )

        candidates = []
        for group, members in players_by_group.items():
            if len(members) < 3:
                continue
            ranked_group = sorted(
                members, key=lambda p: ratings.get(p.id, 0), reverse=True
            )
            group_ranks = {
                player.id: rank
                for rank, player in enumerate(ranked_group, start=1)
            }
            for player in members:
                age = _age(player, season_start)
                if age <= 21:
                    # A prospect is loan-listed when an older, at-least-as-good
                    # player occupies the same position. Broad group rankings
                    # must not hide blocked young forwards or midfielders.
                    player_rating = ratings.get(player.id, 0)
                    blocked_by_senior = any(
                        other.id != player.id
                        and _age(other, season_start) > 21
                        and ratings.get(other.id, 0) >= player_rating
                        for other in players_by_position.get(player.position, [])
                    )
                    if blocked_by_senior:
                        candidates.append(
                            (0, ratings.get(player.id, 0), player, "prospect")
                        )
                elif len(members) >= 4 and group_ranks[player.id] > 2:
                    candidates.append(
                        (1, ratings.get(player.id, 0), player, "squad")
                    )

        # Prioritise younger blocked prospects, then the weakest eligible
        # surplus players. Recheck group depth after every successful listing.
        candidates.sort(key=lambda item: (item[0], item[1], item[2].full_name))
        for _, _, candidate, playing_time in candidates:
            group = _group(candidate.position)
            if available_by_group.get(group, 0) <= 2:
                continue
            try:
                with transaction.atomic():
                    locked = Player.objects.select_for_update().get(pk=candidate.pk)
                    if (
                        locked.club_id != club.id
                        or locked.transfer_status != TransferStatusChoices.NOT_FOR_SALE
                        or available_by_group.get(group, 0) <= 2
                    ):
                        continue
                    AIClubLoanListing.objects.create(
                        player=locked,
                        parent_club=club,
                        season_start=season_start,
                        listed_gameweek=gameweek,
                        duration_gameweeks=12,
                        playing_time=playing_time,
                        wage_contribution_percent=50,
                        recall_terms="window",
                    )
                    locked.transfer_status = TransferStatusChoices.LOAN_LISTED
                    locked.save(update_fields=("transfer_status",))
                    available_by_group[group] -= 1
                    listed += 1
            except IntegrityError:
                continue
    return listed

def _find_borrower_need(club, player, player_overall):
    group = _group(player.position)
    positions = POSITION_GROUPS[group]
    squad = list(club.player_club.filter(position__in=positions))
    limit = GROUP_LIMITS[group]
    if len(squad) >= limit:
        return False
    ratings = _ratings(club)
    average = sum(ratings.get(item.id, 0) for item in squad) / len(squad) if squad else 0
    return player_overall >= max(4.5, average - 1.5)


def _register_loans(clubs, season_start, gameweek):
    registered = 0
    listings = list(AIClubLoanListing.objects.filter(
        status="listed",
        season_start=season_start,
        listed_gameweek__lte=gameweek,
    ).select_related("player", "parent_club").order_by("listed_gameweek", "created_at"))
    player_ratings = {
        row["id"]: float(row.get("overall") or 0)
        for row in Player.objects.filter(pk__in=[item.player_id for item in listings]).overall()
    }
    for borrower in clubs:
        if borrower.player_club.count() >= 40:
            continue
        candidates = [
            item for item in listings
            if item.parent_club_id != borrower.id
            and _find_borrower_need(borrower, item.player, player_ratings.get(item.player_id, 0))
        ]
        if not candidates:
            continue
        candidates.sort(key=lambda item: (
            player_ratings.get(item.player_id, 0),
            item.playing_time == "prospect",
        ), reverse=True)
        listing = candidates[0]
        with transaction.atomic():
            locked = AIClubLoanListing.objects.select_for_update().select_related(
                "player", "parent_club"
            ).get(pk=listing.pk)
            if locked.status != "listed":
                continue
            player = Player.objects.select_for_update().get(pk=locked.player_id)
            locked_borrower = Club.objects.select_for_update().get(pk=borrower.pk)
            if (
                player.club_id != locked.parent_club_id
                or player.transfer_status != TransferStatusChoices.LOAN_LISTED
                or locked_borrower.player_club.count() >= 40
            ):
                continue
            duration = locked.duration_gameweeks
            max_gw = 46 if borrower.league == "Championship" else 38
            end_gw = min(gameweek + duration - 1, max_gw)
            player.club = locked_borrower
            player.transfer_status = TransferStatusChoices.NOT_FOR_SALE
            player.save(update_fields=("club", "transfer_status"))
            locked.borrower_club = locked_borrower
            locked.start_gameweek = gameweek
            locked.end_gameweek = end_gw
            locked.status = "active"
            locked.save(update_fields=(
                "borrower_club", "start_gameweek", "end_gameweek", "status", "updated_at"
            ))
            registered += 1
            listings = [item for item in listings if item.pk != locked.pk]
    return registered


def process_ai_loan_market(season_start, league, gameweek):
    """Run AI loan decisions once after the complete league round has finished."""
    fixtures = SeasonFixture.objects.filter(start=season_start, league=league, gw=gameweek)
    if not fixtures.exists() or fixtures.filter(played=False).exists():
        return {"listed": 0, "registered": 0, "returned": 0}
    try:
        with transaction.atomic():
            _, created = AIClubLoanMarketRun.objects.get_or_create(
                league=league, season_start=season_start, gameweek=gameweek,
            )
            if not created:
                return {"listed": 0, "registered": 0, "returned": 0}
            returned = _complete_due_loans(season_start, league, gameweek)
            managed_ids = ManagerCareer.objects.values_list("club_id", flat=True)
            clubs = list(
                Club.objects.filter(league=league)
                .exclude(pk__in=managed_ids)
                .order_by("name")
            )
            if not clubs:
                return {"listed": 0, "registered": 0, "returned": returned}
            window = (1, 4) if 1 <= gameweek <= 4 else (20, 22) if 20 <= gameweek <= 22 else None
            if window is None:
                return {"listed": 0, "registered": 0, "returned": returned}
            listed = _list_surplus_players(clubs, season_start, gameweek, window)
            registered = _register_loans(clubs, season_start, gameweek)
            return {"listed": listed, "registered": registered, "returned": returned}
    except IntegrityError:
        return {"listed": 0, "registered": 0, "returned": 0}
