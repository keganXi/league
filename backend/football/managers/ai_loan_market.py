"""AI club-to-club loan activity for Career Mode."""

from django.db import IntegrityError, transaction

from clubs.models import Club, SeasonFixture
from managers.models import AIClubLoanListing, AIClubLoanMarketRun, ManagerCareer
from players.models import Player, TransferStatusChoices
from players.scouting import _age
from managers.market_performance import load_market_snapshot
from managers.loan_finance import calculate_loan_fee
from managers.loan_rules import active_loan_player_ids
from managers.squad_planning import (
    can_release_player, formation_requirements, manager_formations,
    player_roles, role_depths, top_two_by_position_ids,
    available_squad_players,
)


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
        borrower_club__league=league,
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


def _list_surplus_players(clubs, season_start, gameweek):
    """List surplus players from one preloaded squad/rating snapshot."""
    listed = 0
    players_by_club, ratings = load_market_snapshot(clubs)
    formations = manager_formations(clubs)
    for club in clubs:
        players = players_by_club.get(club.pk, [])
        loaned_ids = active_loan_player_ids(player.pk for player in players)
        requirements = formation_requirements(formations[club.pk])
        # Players already listed for permanent transfer are unavailable as
        # squad cover, even if their transfer has not completed yet.
        remaining_players = [
            player for player in available_squad_players(players)
            if player.pk not in loaned_ids
        ]
        candidates = []

        # Protect the two highest-rated players in each exact primary position.
        # Alternative positions affect formation depth only, not this ranking.
        # Youth alone is not a reason to loan a player; lower-rated eligible
        # players are considered first, regardless of age.
        protected_ids = top_two_by_position_ids(remaining_players, ratings)
        for player in players:
            if (
                player.transfer_status != TransferStatusChoices.NOT_FOR_SALE
                or player.pk in loaned_ids
                or player.pk in protected_ids
            ):
                continue

            age = _age(player, season_start)
            playing_time = "prospect" if age <= 21 else "squad"
            candidates.append((
                ratings.get(player.pk, 0), age, player, playing_time,
            ))

        candidates.sort(key=lambda item: (item[0], -item[1], item[2].full_name))
        for _, _, candidate, playing_time in candidates:
            if not can_release_player(remaining_players, candidate, requirements):
                continue
            try:
                with transaction.atomic():
                    locked = Player.objects.select_for_update().get(pk=candidate.pk)
                    if (
                        locked.club_id != club.pk
                        or locked.transfer_status != TransferStatusChoices.NOT_FOR_SALE
                        or not can_release_player(remaining_players, candidate, requirements)
                    ):
                        continue
                    AIClubLoanListing.objects.create(
                        player=locked, parent_club=club,
                        season_start=season_start, listed_gameweek=gameweek,
                        duration_gameweeks=12, playing_time=playing_time,
                        wage_contribution_percent=50, recall_terms="window",
                    )
                    locked.transfer_status = TransferStatusChoices.LOAN_LISTED
                    locked.save(update_fields=("transfer_status",))
                    candidate.transfer_status = TransferStatusChoices.LOAN_LISTED
                    remaining_players.remove(candidate)
                    listed += 1
            except IntegrityError:
                continue
    return listed


def _register_loans(clubs, season_start, gameweek):
    registered = 0
    listings = list(AIClubLoanListing.objects.filter(
        status="listed", season_start=season_start, listed_gameweek__lte=gameweek,
    ).select_related("player", "parent_club").prefetch_related("player__alt_position").order_by("listed_gameweek", "created_at"))
    if not listings:
        return 0

    # Loan listings are global. Load each parent club as well as this
    # league's borrowers so cross-league players have ratings and their
    # parent squad cache can be updated safely after registration.
    parent_ids = {listing.parent_club_id for listing in listings}
    parent_clubs = list(Club.objects.filter(pk__in=parent_ids))
    snapshot_clubs_by_id = {club.pk: club for club in clubs}
    snapshot_clubs_by_id.update({club.pk: club for club in parent_clubs})
    snapshot_clubs = list(snapshot_clubs_by_id.values())
    players_by_club, ratings = load_market_snapshot(snapshot_clubs)
    profiles = {}
    for club in snapshot_clubs:
        squad = players_by_club.get(club.pk, [])
        grouped = {}
        for player in squad:
            grouped.setdefault(_group(player.position), []).append(
                ratings.get(player.pk, 0.0)
            )
        profiles[club.pk] = {
            "count": len(squad),
            "groups": {
                group: {
                    "depth": len(values),
                    "average": sum(values) / len(values) if values else 0.0,
                }
                for group, values in grouped.items()
            },
        }

    formations = manager_formations(clubs)
    for borrower in clubs:
        profile = profiles[borrower.pk]
        if profile["count"] >= 40:
            continue
        borrower_squad = players_by_club.get(borrower.pk, [])
        requirements = formation_requirements(formations[borrower.pk])
        depths = role_depths(borrower_squad, requirements)
        candidates = []
        for listing in listings:
            if listing.status != "listed" or listing.parent_club_id == borrower.pk:
                continue
            useful_roles = [
                role for role, required in requirements.items()
                if role in player_roles(listing.player) and depths.get(role, 0) < required
            ]
            if not useful_roles:
                continue
            player_overall = ratings.get(listing.player_id, 0.0)
            role_averages = []
            for role in useful_roles:
                members = [member for member in borrower_squad if role in player_roles(member)]
                role_averages.append(
                    sum(ratings.get(member.pk, 0.0) for member in members) / len(members)
                    if members else 0.0
                )
            if player_overall < max(4.5, min(role_averages) - 1.5):
                continue
            candidates.append(listing)
        if not candidates:
            continue
        candidates.sort(key=lambda item: (
            ratings.get(item.player_id, 0.0), item.playing_time == "prospect",
        ), reverse=True)
        listing = candidates[0]
        with transaction.atomic():
            locked = AIClubLoanListing.objects.select_for_update().select_related(
                "player", "parent_club"
            ).get(pk=listing.pk)
            if locked.status != "listed":
                listing.status = locked.status
                continue
            player = Player.objects.select_for_update().get(pk=locked.player_id)
            locked_borrower = Club.objects.select_for_update().get(pk=borrower.pk)
            locked_parent = Club.objects.select_for_update().get(pk=locked.parent_club_id)
            if (
                player.club_id != locked.parent_club_id
                or player.transfer_status != TransferStatusChoices.LOAN_LISTED
                or locked_borrower.player_club.count() >= 40
            ):
                continue

            loan_fee = calculate_loan_fee(
                player, locked.duration_gameweeks, locked.playing_time,
                overall=ratings.get(player.pk, 0.0),
            )
            if loan_fee > max(0, int(locked_borrower.transfer_budget or 0)):
                continue
            locked_borrower.transfer_budget -= loan_fee
            locked_parent.transfer_budget += loan_fee
            locked_borrower.save(update_fields=("transfer_budget",))
            locked_parent.save(update_fields=("transfer_budget",))
            locked.loan_fee = loan_fee
            max_gw = 46 if borrower.league == "Championship" else 38
            end_gw = min(gameweek + locked.duration_gameweeks - 1, max_gw)
            player.club = locked_borrower
            player.transfer_status = TransferStatusChoices.NOT_FOR_SALE
            player.save(update_fields=("club", "transfer_status"))
            locked.borrower_club = locked_borrower
            locked.start_gameweek = gameweek
            locked.end_gameweek = end_gw
            locked.status = "active"
            locked.save(update_fields=(
                "borrower_club", "start_gameweek", "end_gameweek", "loan_fee", "status", "updated_at"
            ))
            listing.status = "active"
            # Update cached squads so the next buyer sees the new registration.
            parent_squad = players_by_club.get(locked.parent_club_id, [])
            if player in parent_squad:
                parent_squad.remove(player)
            players_by_club.setdefault(borrower.pk, []).append(player)
            group = _group(player.position)
            player_rating = ratings.get(player.pk, 0.0)

            # The player left the parent squad: keep its cached headcount and
            # positional average accurate if that club is evaluated later.
            parent_profile = profiles[locked.parent_club_id]
            parent_profile["count"] -= 1
            parent_group = parent_profile["groups"].get(group)
            if parent_group:
                old_depth = parent_group["depth"]
                parent_group["depth"] = max(0, old_depth - 1)
                if parent_group["depth"]:
                    parent_group["average"] = (
                        (parent_group["average"] * old_depth - player_rating)
                        / parent_group["depth"]
                    )
                else:
                    parent_group["average"] = 0.0

            profile["count"] += 1
            group_profile = profile["groups"].setdefault(group, {"depth": 0, "average": 0.0})
            old_depth = group_profile["depth"]
            group_profile["depth"] += 1
            group_profile["average"] = (
                (group_profile["average"] * old_depth + player_rating)
                / group_profile["depth"]
            )
            registered += 1
            listings = [item for item in listings if item.pk != locked.pk]
    return registered

def process_ai_loan_market(season_start, league, gameweek, allow_preseason=False):
    """Run AI loan decisions after a league round or completed pre-season cup round."""
    if not allow_preseason:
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
            listed = _list_surplus_players(clubs, season_start, gameweek)
            registered = _register_loans(clubs, season_start, gameweek)
            return {"listed": listed, "registered": registered, "returned": returned}
    except IntegrityError:
        return {"listed": 0, "registered": 0, "returned": 0}
