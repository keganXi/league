"""Formation-aware squad depth calculations shared by AI market decisions."""

POSITION_ROLES = {
    "GK": {"goalkeeper"},
    "CB": {"centre_back"}, "RCB": {"centre_back"}, "LCB": {"centre_back"},
    "RB": {"full_back"}, "LB": {"full_back"}, "RWB": {"full_back"}, "LWB": {"full_back"},
    "CDM": {"defensive_midfield"}, "RCDM": {"defensive_midfield"}, "LCDM": {"defensive_midfield"},
    "CM": {"central_midfield"}, "RCM": {"central_midfield"}, "LCM": {"central_midfield"},
    "CAM": {"attacking_midfield"}, "LAM": {"attacking_midfield"}, "RAM": {"attacking_midfield"},
    "LW": {"wide"}, "RW": {"wide"}, "LM": {"wide"}, "RM": {"wide"},
    "LS": {"striker", "wide"}, "RS": {"striker", "wide"}, "ST": {"striker"},
}

FORMATION_SHAPES = {
    "433": {"goalkeeper": 1, "centre_back": 2, "full_back": 2, "central_midfield": 3, "wide": 2, "striker": 1},
    "4231": {"goalkeeper": 1, "centre_back": 2, "full_back": 2, "defensive_midfield": 2, "attacking_midfield": 1, "wide": 2, "striker": 1},
    "442": {"goalkeeper": 1, "centre_back": 2, "full_back": 2, "central_midfield": 2, "wide": 2, "striker": 2},
    "352": {"goalkeeper": 1, "centre_back": 3, "full_back": 2, "central_midfield": 2, "attacking_midfield": 1, "striker": 2},
    "343": {"goalkeeper": 1, "centre_back": 3, "full_back": 2, "central_midfield": 2, "wide": 2, "striker": 1},
    "4222": {"goalkeeper": 1, "centre_back": 2, "full_back": 2, "defensive_midfield": 2, "attacking_midfield": 2, "striker": 2},
    "41212": {"goalkeeper": 1, "centre_back": 2, "full_back": 2, "defensive_midfield": 1, "central_midfield": 2, "attacking_midfield": 1, "striker": 2},
    "3241": {"goalkeeper": 1, "centre_back": 3, "full_back": 2, "defensive_midfield": 2, "attacking_midfield": 2, "striker": 1},
}


def normalise_formation(formation):
    return str(formation or "433").replace("-", "").replace(" ", "")


def formation_requirements(formation):
    """Two-deep cover for every role in the manager's starting formation."""
    shape = FORMATION_SHAPES.get(normalise_formation(formation), FORMATION_SHAPES["433"])
    return {role: slots * 2 for role, slots in shape.items()}


def player_roles(player):
    roles = set(POSITION_ROLES.get(player.position, ()))
    # alt_position is a M2M of Position objects; tolerate snapshots without prefetch.
    try:
        roles.update(
            role
            for position in player.alt_position.all()
            for role in POSITION_ROLES.get(position.title, ())
        )
    except (AttributeError, ValueError):
        pass
    return roles


def role_depths(players, requirements):
    """Maximum one-player/one-role assignment, so versatile players aren't double-counted."""
    slots = [
        role
        for role, required in requirements.items()
        for _ in range(required)
    ]
    assigned = {}

    def place(player, visited):
        for index, role in enumerate(slots):
            if index in visited or role not in player_roles(player):
                continue
            visited.add(index)
            incumbent = assigned.get(index)
            if incumbent is None or place(incumbent, visited):
                assigned[index] = player
                return True
        return False

    for player in players:
        place(player, set())

    depths = {role: 0 for role in requirements}
    for index in assigned:
        depths[slots[index]] += 1
    return depths


def available_squad_players(players):
    """Players not committed to either market; only these count as squad cover."""
    return [
        player for player in players
        if player.transfer_status == "Not For Sale"
    ]


def top_two_by_position_ids(players, ratings):
    """Return the two highest-rated players in each exact primary position.

    Alternative positions do not affect this ranking. They remain relevant
    only to the separate formation-depth calculation.
    """
    position_players = {}
    for player in players:
        position_players.setdefault(player.position, []).append(player)

    protected = set()
    for position_squad in position_players.values():
        ranked = sorted(
            position_squad,
            key=lambda player: (-float(ratings.get(player.pk, 0)), player.pk),
        )
        protected.update(player.pk for player in ranked[:2])
    return protected


def can_release_player(players, candidate, requirements):
    remaining = [player for player in players if player.pk != candidate.pk]
    depths = role_depths(remaining, requirements)
    return all(depths.get(role, 0) >= required for role, required in requirements.items())


def manager_formations(clubs):
    """Return AI manager formations keyed by club, defaulting to 4-3-3."""
    from managers.models import Manager
    formations = {
        club_id: formation
        for club_id, formation in Manager.objects.filter(
            club_id__in=[club.pk for club in clubs]
        ).values_list("club_id", "formation")
    }
    return {club.pk: formations.get(club.pk, 433) for club in clubs}


def career_formation(career):
    """Use the human manager's currently saved tactical formation."""
    from managers.models import ManagerTacticsDraft
    draft = ManagerTacticsDraft.objects.filter(career=career).only("formation").first()
    return draft.formation if draft and draft.formation else 433
