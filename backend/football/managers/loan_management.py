from django.db import IntegrityError, transaction
from django.utils import timezone

from clubs.models import Club, SeasonFixture, FootballWorldCalendar
from managers.models import CareerLoanListing, CareerLoanOffer, ManagerCareer
from managers.models import CareerLoanAgreement, ManagerTacticsDraft, AIClubLoanListing
from managers.loan_finance import calculate_loan_fee
from players.models import Player, TransferStatusChoices
from players.scouting import _age
from managers.market_performance import load_market_snapshot
from managers.squad_planning import can_release_player, career_formation, formation_requirements


def _remove_player_from_parent_tactics(career, player_id):
    """Keep the parent club's saved XI valid while a player is registered elsewhere."""
    draft = ManagerTacticsDraft.objects.filter(career=career).first()
    if draft is None:
        return

    changed = False
    starting_xi = draft.starting_xi or []
    filtered_xi = [
        slot for slot in starting_xi
        if not isinstance(slot, dict) or str(slot.get("player_id")) != str(player_id)
    ]
    if len(filtered_xi) != len(starting_xi):
        draft.starting_xi = filtered_xi
        changed = True

    substitutes = draft.substitutes or []
    filtered_substitutes = [
        value for value in substitutes if str(value) != str(player_id)
    ]
    if len(filtered_substitutes) != len(substitutes):
        draft.substitutes = filtered_substitutes
        changed = True

    slots = draft.slots or {}
    for slot_data in slots.values():
        if not isinstance(slot_data, dict):
            continue
        xi = slot_data.get("starting_xi", [])
        filtered = [
            slot for slot in xi
            if not isinstance(slot, dict) or str(slot.get("player_id")) != str(player_id)
        ]
        if len(filtered) != len(xi):
            slot_data["starting_xi"] = filtered
            changed = True
        subs = slot_data.get("substitutes", [])
        filtered = [value for value in subs if str(value) != str(player_id)]
        if len(filtered) != len(subs):
            slot_data["substitutes"] = filtered
            changed = True

    if changed:
        draft.slots = slots
        draft.save(update_fields=("starting_xi", "substitutes", "slots", "updated_at"))


def return_career_loan(agreement, status_value="completed"):
    """Return a registered loanee to the parent club exactly once."""
    with transaction.atomic():
        locked = (
            CareerLoanAgreement.objects.select_for_update()
            .select_related("listing", "player", "parent_club", "borrower_club", "listing__career")
            .get(pk=agreement.pk)
        )
        if locked.status != "active":
            return False

        player = Player.objects.select_for_update().get(pk=locked.player_id)
        if player.club_id == locked.borrower_club_id:
            player.club = locked.parent_club
            player.transfer_status = TransferStatusChoices.NOT_FOR_SALE
            player.save(update_fields=("club", "transfer_status"))

        locked.status = status_value
        locked.save(update_fields=("status",))
        AIClubLoanListing.objects.filter(
            player_id=locked.player_id, parent_club_id=locked.parent_club_id, status="active",
        ).update(status="completed", updated_at=timezone.now())
        listing = locked.listing
        listing.status = "completed"
        listing.save(update_fields=("status", "updated_at"))
        return True


def process_completed_loan_returns(season_start, league, gameweek):
    """Complete due loans only after the parent club's entire league round is played."""
    fixtures = SeasonFixture.objects.filter(
        start=season_start, league=league, gw=gameweek
    )
    if not fixtures.exists() or fixtures.filter(played=False).exists():
        return 0

    due = CareerLoanAgreement.objects.filter(
        status="active",
        season_start=season_start,
        end_gameweek__lte=gameweek,
        parent_club__league=league,
    ).select_related("listing", "player", "parent_club", "borrower_club", "listing__career")

    returned = 0
    for agreement in due:
        if return_career_loan(agreement, status_value="completed"):
            returned += 1
    return returned


def process_due_loan_returns_for_career(career):
    """Catch up any due returns when the manager opens or uses the loan centre."""
    rounds = CareerLoanAgreement.objects.filter(
        status="active",
        listing__career=career,
    ).values_list(
        "season_start", "parent_club__league", "end_gameweek"
    ).distinct()

    returned = 0
    for season_start, league, end_gameweek in rounds:
        returned += process_completed_loan_returns(
            season_start, league, end_gameweek
        )
    return returned


def recall_career_loan(agreement):
    """Recall an active loan when its agreed recall clause permits it."""
    return return_career_loan(agreement, status_value="recalled")



def _loan_position_group(position):
    if position == "GK":
        return {"GK"}, 2
    if position in {"CB", "RCB", "LCB", "RB", "LB", "RWB", "LWB"}:
        return {"CB", "RCB", "LCB", "RB", "LB", "RWB", "LWB"}, 6
    if position in {"CDM", "RCDM", "LCDM", "CM", "RCM", "LCM", "CAM", "LAM", "RAM"}:
        return {"CDM", "RCDM", "LCDM", "CM", "RCM", "LCM", "CAM", "LAM", "RAM"}, 7
    return {"ST", "LS", "RS", "LW", "RW", "LM", "RM"}, 5


def process_career_loan_market_interest(season_start, league, gameweek, allow_preseason=False):
    """Evaluate career loan targets after league or completed pre-season cup rounds."""
    if not allow_preseason:
        fixtures = SeasonFixture.objects.filter(start=season_start, league=league, gw=gameweek)
        if not fixtures.exists() or fixtures.filter(played=False).exists():
            return 0
    if not (1 <= gameweek <= 4 or 20 <= gameweek <= 22):
        return 0
    world_date = FootballWorldCalendar.objects.filter(pk=1).values_list("current_date", flat=True).first()

    human_careers = list(
        ManagerCareer.objects.select_related("club").filter(club__league=league)
    )
    human_club_ids = set(ManagerCareer.objects.values_list("club_id", flat=True))
    listings = list(
        CareerLoanListing.objects.filter(
            season_start=season_start, parent_club__league=league,
            status="listed", listed_gameweek__lte=gameweek,
            last_interest_gameweek__lt=gameweek,
        ).select_related("player", "parent_club", "career")
    )
    # Include every club in the relevant countries, matching the original
    # cross-league loan search while avoiding per-listing/per-club ORM queries.
    countries = {listing.parent_club.country for listing in listings}
    countries.update(career.club.country for career in human_careers)
    clubs = list(Club.objects.filter(country__in=countries).order_by("name"))
    players_by_club, ratings = load_market_snapshot(clubs)
    profile_by_club = {}
    for club in clubs:
        squad = players_by_club.get(club.pk, [])
        groups = {}
        players_by_position = {}
        for member in squad:
            group = frozenset(_loan_position_group(member.position)[0])
            groups.setdefault(group, []).append(ratings.get(member.pk, 0.0))
            players_by_position.setdefault(member.position, []).append(member)
        position_ranks = {}
        for members in players_by_position.values():
            ranked = sorted(
                members, key=lambda player: ratings.get(player.pk, 0.0),
                reverse=True,
            )
            position_ranks.update({
                player.pk: rank for rank, player in enumerate(ranked, start=1)
            })
        profile_by_club[club.pk] = {
            "count": len(squad),
            "position_ranks": position_ranks,
            "groups": {
                group: {
                    "depth": len(values),
                    "average": sum(values) / len(values) if values else 0.0,
                }
                for group, values in groups.items()
            },
        }

    unsolicited_by_player = {
        listing.player_id: listing
        for listing in CareerLoanListing.objects.filter(
            career__in=human_careers, approach_type="unsolicited",
            season_start=season_start, status="approached",
        )
    }
    offers_by_listing = {}
    for listing_id, borrower_id in CareerLoanOffer.objects.filter(
        listing__in=listings
    ).values_list("listing_id", "borrower_club_id"):
        offers_by_listing.setdefault(listing_id, set()).add(borrower_id)
    for listing_id, borrower_id in CareerLoanOffer.objects.filter(
        listing__career__in=human_careers,
        listing__approach_type="unsolicited",
        listing__season_start=season_start,
        listing__status="approached",
    ).values_list("listing_id", "borrower_club_id"):
        offers_by_listing.setdefault(listing_id, set()).add(borrower_id)

    created = 0
    listings_to_update = []
    for listing in listings:
        listing.last_interest_gameweek = gameweek
        listing.updated_at = timezone.now()
        listings_to_update.append(listing)
        previous_ids = offers_by_listing.get(listing.pk, set())
        if len(previous_ids) >= 3:
            continue

        position_group, depth_limit = _loan_position_group(listing.player.position)
        player_overall = ratings.get(listing.player_id, 0.0)
        candidates = []
        for club in clubs:
            if (
                club.country != listing.parent_club.country
                or club.pk == listing.parent_club_id
                or club.pk in human_club_ids
                or club.pk in previous_ids
            ):
                continue
            profile = profile_by_club[club.pk]
            positional = profile["groups"].get(
                frozenset(position_group), {"depth": 0, "average": 0.0}
            )
            depth, average_quality = positional["depth"], positional["average"]
            if depth > depth_limit:
                continue
            if player_overall < max(4.5, average_quality - 2.0):
                continue
            need_score = (depth_limit - depth + 1) * 2
            quality_fit = max(0.0, min(3.0, player_overall - average_quality + 1.5))
            age = listing.player.age or 0
            development_fit = (
                1.5 if listing.playing_time == "prospect" and age <= 23
                else 0.5 if listing.playing_time in {"regular", "important"} and age > 23
                else 0.0
            )
            candidates.append((need_score + quality_fit + development_fit, club))

        candidates.sort(
            key=lambda item: (-item[0], float(item[1].influence or 0), item[1].name)
        )
        if not candidates:
            continue
        loan_fee = calculate_loan_fee(
            listing.player, listing.duration_gameweeks, listing.playing_time,
            overall=player_overall,
        )
        borrower = next(
            (club for _, club in candidates if loan_fee <= max(0, int(club.transfer_budget or 0))),
            None,
        )
        if borrower is None:
            continue
        try:
            CareerLoanOffer.objects.create(
                listing=listing, borrower_club=borrower,
                duration_gameweeks=listing.duration_gameweeks,
                playing_time=listing.playing_time,
                wage_contribution_percent=listing.wage_contribution_percent,
                recall_terms=listing.recall_terms, loan_fee=loan_fee, status="pending",
                next_action_date=world_date,
            )
        except IntegrityError:
            continue
        offers_by_listing.setdefault(listing.pk, set()).add(borrower.pk)
        created += 1

    # Unsolicited approaches use the same cached squad depth and ratings.
    for career in human_careers:
        parent_squad = players_by_club.get(career.club_id, [])
        requirements = formation_requirements(career_formation(career))
        available_parent_squad = sorted(
            [
                player for player in parent_squad
                if player.transfer_status == TransferStatusChoices.NOT_FOR_SALE
            ],
            key=lambda player: (ratings.get(player.pk, 0.0), player.full_name),
        )
        for player in list(available_parent_squad):
            if not can_release_player(available_parent_squad, player, requirements):
                continue
            # Reserve the released depth immediately so a second approach cannot
            # also rely on the same fifth centre-back or spare full-back.
            available_parent_squad.remove(player)
            listing = unsolicited_by_player.get(player.pk)
            if listing is None:
                listing = CareerLoanListing.objects.create(
                    career=career, player=player, parent_club=career.club,
                    season_start=season_start, listed_gameweek=gameweek,
                    last_interest_gameweek=0, duration_gameweeks=12,
                    playing_time="prospect" if _age(player, season_start) <= 23 else "regular",
                    wage_contribution_percent=50, recall_terms="window",
                    approach_type="unsolicited", status="approached",
                )
                unsolicited_by_player[player.pk] = listing
                offers_by_listing[listing.pk] = set()
            if listing.last_interest_gameweek >= gameweek:
                continue
            listing.last_interest_gameweek = gameweek
            listing.updated_at = timezone.now()
            listings_to_update.append(listing)
            previous_ids = offers_by_listing.setdefault(listing.pk, set())
            if len(previous_ids) >= 3:
                continue

            position_group, depth_limit = _loan_position_group(player.position)
            player_overall = ratings.get(player.pk, 0.0)
            candidates = []
            for club in clubs:
                if (
                    club.country != career.club.country
                    or club.pk == career.club_id
                    or club.pk in human_club_ids
                    or club.pk in previous_ids
                    or profile_by_club[club.pk]["count"] >= 40
                ):
                    continue
                positional = profile_by_club[club.pk]["groups"].get(
                    frozenset(position_group), {"depth": 0, "average": 0.0}
                )
                depth, average_quality = positional["depth"], positional["average"]
                if depth > depth_limit:
                    continue
                if player_overall < max(4.5, average_quality - 2.0):
                    continue
                need_score = (depth_limit - depth + 1) * 2
                quality_fit = max(0.0, min(3.0, player_overall - average_quality + 1.5))
                development_fit = 1.5 if _age(player, season_start) <= 23 else 0.0
                candidates.append((need_score + quality_fit + development_fit, club))
            candidates.sort(
                key=lambda item: (-item[0], float(item[1].influence or 0), item[1].name)
            )
            if candidates:
                loan_fee = calculate_loan_fee(
                    player, listing.duration_gameweeks, listing.playing_time,
                    overall=player_overall,
                )
                borrower = next(
                    (club for _, club in candidates if loan_fee <= max(0, int(club.transfer_budget or 0))),
                    None,
                )
                if borrower is None:
                    continue
                try:
                    CareerLoanOffer.objects.create(
                        listing=listing, borrower_club=borrower,
                        duration_gameweeks=listing.duration_gameweeks,
                        playing_time=listing.playing_time,
                        wage_contribution_percent=listing.wage_contribution_percent,
                        recall_terms=listing.recall_terms, loan_fee=loan_fee, status="pending",
                        next_action_date=world_date,
                    )
                except IntegrityError:
                    continue
                previous_ids.add(borrower.pk)
                created += 1

    if listings_to_update:
        # Deduplicate instances in case a listing was touched in both passes.
        unique = {item.pk: item for item in listings_to_update}
        CareerLoanListing.objects.bulk_update(
            list(unique.values()), ("last_interest_gameweek", "updated_at")
        )
    return created
