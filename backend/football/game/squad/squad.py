# models
import random

from players.models import PositionChoices

from game.schema.match_schema import PlayerMatchStats

# schema
from game.schema.player_schema import Player
from game.squad.overall import overall
from game.match_engine.player_utils import position_penalty


def _merge_sort(arr: list[PlayerMatchStats]):
    if len(arr) > 1:
        mid = len(arr) // 2  # divid array

        L = arr[:mid]  # left half of array

        R = arr[mid:]  # right half of array

        # sort the left half
        _merge_sort(L)

        # sort the right half
        _merge_sort(R)

        i = j = k = 0

        while i < len(L) and j < len(R):
            l_ovr = overall(
                position=L[i].position,
                shooting=round(random.uniform(L[i].shooting - 0.4, L[i].shooting), 1),
                finishing=round(
                    random.uniform(L[i].finishing - 0.4, L[i].finishing), 1
                ),
                positioning=round(
                    random.uniform(L[i].positioning - 0.4, L[i].positioning), 1
                ),
                dribbling=round(
                    random.uniform(L[i].dribbling - 0.4, L[i].dribbling), 1
                ),
                vision=round(random.uniform(L[i].vision - 0.4, L[i].vision), 1),
                crossing=round(random.uniform(L[i].crossing - 0.4, L[i].crossing), 1),
                speed=round(random.uniform(L[i].speed - 0.4, L[i].speed), 1),
                physicality=round(L[i].physicality, 1),
                passing=round(random.uniform(L[i].passing - 0.4, L[i].passing), 1),
                interceptions=round(
                    random.uniform(L[i].interceptions - 0.4, L[i].interceptions), 1
                ),
                tackling=round(random.uniform(L[i].tackling - 0.4, L[i].tackling), 1),
                gk=round(random.uniform(L[i].gk - 0.4, L[i].gk), 1),
            )

            r_ovr = overall(
                position=R[j].position,
                shooting=round(random.uniform(R[j].shooting - 0.4, R[j].shooting), 1),
                finishing=round(
                    random.uniform(R[j].finishing - 0.4, R[j].finishing), 1
                ),
                positioning=round(
                    random.uniform(R[j].positioning - 0.4, R[j].positioning), 1
                ),
                dribbling=round(
                    random.uniform(R[j].dribbling - 0.4, R[j].dribbling), 1
                ),
                vision=round(random.uniform(R[j].vision - 0.4, R[j].vision), 1),
                crossing=round(random.uniform(R[j].crossing - 0.4, R[j].crossing), 1),
                speed=round(random.uniform(R[j].speed - 0.4, R[j].speed), 1),
                physicality=round(R[j].physicality, 1),
                passing=round(random.uniform(R[j].passing - 0.4, R[j].passing), 1),
                interceptions=round(
                    random.uniform(R[j].interceptions - 0.4, R[j].interceptions), 1
                ),
                tackling=round(random.uniform(R[j].tackling - 0.4, R[j].tackling), 1),
                gk=round(random.uniform(R[j].gk - 0.4, R[j].gk), 1),
            )

            if (l_ovr >= r_ovr and L[i].stamina >= 6.0) or (
                L[i].stamina > R[j].stamina and R[j].stamina < 5.5
            ):
                arr[k] = L[i]
                i += 1
            else:
                arr[k] = R[j]
                j += 1
            k += 1

        while i < len(L):
            arr[k] = L[i]
            i += 1
            k += 1

        while j < len(R):
            arr[k] = R[j]
            j += 1
            k += 1


def fill_alt_position(
    players: list[PlayerMatchStats],
    all_positions: list[PlayerMatchStats],
    position: PositionChoices,
):
    """
    NOTE:
        - check if list (players) is empty in that position
          then add player if their alternative position matches.
    """
    if len(players) < 1:
        for x in all_positions:
            if position in x.alt_position:
                players.append(x)

    if len(players) < 1:
        # if the position cannot be filled alternatively then
        # use player in a position that closely fits it.
        if position == PositionChoices.LWB:
            for x in all_positions:
                if x.position in [PositionChoices.LB]:
                    players.append(x)

    if len(players) < 2:
        if position == PositionChoices.CDM:
            for item in all_positions:
                if (item.position == PositionChoices.CM) or (
                    item.position == PositionChoices.CB
                ):
                    players.append(item)

        elif position == PositionChoices.ST:
            for item in all_positions:
                if (
                    (item.position == PositionChoices.LW)
                    or (item.position == PositionChoices.RW)
                    or (item.position == PositionChoices.CAM)
                ):
                    players.append(item)



def _player_key(player):
    return getattr(player, "player_id", None) or getattr(player, "full_name", None) or str(id(player))


def _role_positions(role):
    role = str(getattr(role, "value", role)).upper()
    return {
        "RCB": {PositionChoices.RCB, PositionChoices.CB}, "LCB": {PositionChoices.LCB, PositionChoices.CB},
        "CB": {PositionChoices.CB, PositionChoices.LCB, PositionChoices.RCB},
        "LB": {PositionChoices.LB, PositionChoices.LWB},
        "RB": {PositionChoices.RB, PositionChoices.RWB},
        "LWB": {PositionChoices.LWB, PositionChoices.LB},
        "RWB": {PositionChoices.RWB, PositionChoices.RB},
        "LCM": {PositionChoices.LCM, PositionChoices.CM, PositionChoices.CAM},
        "RCM": {PositionChoices.RCM, PositionChoices.CM, PositionChoices.CDM},
        "CM": {PositionChoices.CM, PositionChoices.LCM, PositionChoices.RCM, PositionChoices.CAM, PositionChoices.CDM},
        "CAM": {PositionChoices.CAM, PositionChoices.LAM, PositionChoices.RAM, PositionChoices.CM},
        "LCDM": {PositionChoices.LCDM, PositionChoices.CDM, PositionChoices.CM, PositionChoices.CB},
        "RCDM": {PositionChoices.RCDM, PositionChoices.CDM, PositionChoices.CM, PositionChoices.CB},
        "LAM": {PositionChoices.LAM, PositionChoices.CAM, PositionChoices.LW, PositionChoices.LM},
        "RAM": {PositionChoices.RAM, PositionChoices.CAM, PositionChoices.RW, PositionChoices.RM},
        "LM": {PositionChoices.LM, PositionChoices.LW, PositionChoices.CM},
        "RM": {PositionChoices.RM, PositionChoices.RW, PositionChoices.CM},
        "LW": {PositionChoices.LW, PositionChoices.LM, PositionChoices.CAM},
        "RW": {PositionChoices.RW, PositionChoices.RM, PositionChoices.CAM},
        "ST": {PositionChoices.ST, PositionChoices.LS, PositionChoices.RS, PositionChoices.LW, PositionChoices.RW, PositionChoices.CAM},
        "LS": {PositionChoices.LS, PositionChoices.ST, PositionChoices.LW, PositionChoices.CAM},
        "RS": {PositionChoices.RS, PositionChoices.ST, PositionChoices.RW, PositionChoices.CAM},
        "GK": {PositionChoices.GK},
    }.get(role, {PositionChoices.CM, PositionChoices.CAM, PositionChoices.CDM})


def _fits_role(player, role):
    eligible = _role_positions(role)
    positions = {player.position, *getattr(player, "alt_position", [])}
    return bool(positions.intersection(eligible))


def _development_selection_score(player, manager, match_importance, opponent_strength, team_strength, role=None):
    role_code = str(getattr(role, "value", role) or "").upper()
    role_rating_positions = {
        "RCB": PositionChoices.CB, "LCB": PositionChoices.CB, "CB": PositionChoices.CB,
        "LB": PositionChoices.LB, "LWB": PositionChoices.LB,
        "RB": PositionChoices.RB, "RWB": PositionChoices.RB,
        "LCDM": PositionChoices.CDM, "RCDM": PositionChoices.CDM, "CDM": PositionChoices.CDM,
        "LCM": PositionChoices.CM, "RCM": PositionChoices.CM, "CM": PositionChoices.CM,
        "LAM": PositionChoices.CAM, "RAM": PositionChoices.CAM, "CAM": PositionChoices.CAM,
        "LS": PositionChoices.ST, "RS": PositionChoices.ST, "ST": PositionChoices.ST,
    }
    rating_position = role_rating_positions.get(role_code, role or player.position)
    base = overall(
        position=rating_position, shooting=player.shooting, finishing=player.finishing,
        positioning=player.positioning, dribbling=player.dribbling, vision=player.vision,
        crossing=player.crossing, speed=player.speed, physicality=player.physicality,
        passing=player.passing, interceptions=player.interceptions,
        tackling=player.tackling, gk=player.gk,
    )
    if base is None:
        # Wing-back positions are not covered by the legacy overall helper.
        base = sum((
            float(player.tackling), float(player.positioning), float(player.crossing),
            float(player.interceptions), float(player.passing), float(player.speed),
        )) / 6.0
    development = max(0.0, min(10.0, float((manager or {}).get("player_development", 5.0))))
    importance = max(0.0, min(1.0, float(match_importance)))
    if float(opponent_strength) > float(team_strength) + 0.5:
        importance = min(1.0, importance + 0.15)

    # Player.age is the current age; player_age is the stored birth year.
    age = int(getattr(player, "age", 99) or 99)
    youth_factor = 1.0 if age <= 18 else 0.8 if age <= 20 else 0.5 if age <= 22 else 0.0
    development_bonus = (development / 10.0) * (0.35 + (0.65 * (1.0 - importance))) * youth_factor * 1.1
    form = float(getattr(player, "form_stat", 6.5))
    stamina = float(getattr(player, "stamina", 5.0))
    positional_penalty = position_penalty(player, role) if role is not None else 0.0
    return base + (form * 0.06) + (stamina * 0.05) + development_bonus - positional_penalty


def _finalize_unique_squad(att_xi, mid_xi, def_xi, gk_xi, subs, roster,
                           manager, match_importance, opponent_strength, team_strength,
                           formation):
    """Guarantee that every selected player occupies exactly one matchday slot."""
    roster_by_key = {}
    for player in roster:
        roster_by_key.setdefault(_player_key(player), player)
    candidates = list(roster_by_key.values())
    used = set()

    def best_candidate(role, allow_out_of_position=False):
        available = [
            player for player in candidates
            if _player_key(player) not in used
            and player.position != PositionChoices.GK
            and (allow_out_of_position or _fits_role(player, role))
        ]
        if not available and not allow_out_of_position:
            return best_candidate(role, allow_out_of_position=True)
        if not available:
            return None
        return max(
            available,
            key=lambda player: _development_selection_score(
                player, manager, match_importance, opponent_strength, team_strength, role
            ),
        )

    goalkeeper = []
    preferred_keeper = next(
        (player for player in gk_xi.get("players", [])
         if player.position == PositionChoices.GK and _player_key(player) not in used),
        None,
    )
    if preferred_keeper is None:
        keepers = [p for p in candidates if p.position == PositionChoices.GK]
        preferred_keeper = next((p for p in keepers if _player_key(p) not in used), None)
    if preferred_keeper is not None:
        goalkeeper = [preferred_keeper]
        used.add(_player_key(preferred_keeper))

    for group in (def_xi, mid_xi, att_xi):
        for slot in group:
            role = slot["match_position"]
            available = [
                player for player in candidates
                if _player_key(player) not in used
                and player.position != PositionChoices.GK
            ]
            # Compare the whole available squad. Natural and listed
            # alternate roles receive no deduction; other roles compete with
            # the explicit 0.3 match-only penalty in the selection score.
            options = available
            selected = max(
                options,
                key=lambda player: _development_selection_score(
                    player, manager, match_importance, opponent_strength, team_strength, role
                ),
            ) if options else None
            slot["players"] = [selected] if selected is not None else []
            if selected is not None:
                used.add(_player_key(selected))

    unique_subs = []
    sub_keys = set()
    for player in subs:
        key = _player_key(player)
        if key not in used and key not in sub_keys:
            unique_subs.append(player)
            sub_keys.add(key)
            if len(unique_subs) == 9:
                break
    if len(unique_subs) < 9:
        remaining = sorted(
            candidates,
            key=lambda item: _development_selection_score(
                item, manager, match_importance, opponent_strength, team_strength
            ),
            reverse=True,
        )
        for player in remaining:
            key = _player_key(player)
            if key in used or key in sub_keys:
                continue
            unique_subs.append(player)
            sub_keys.add(key)
            if len(unique_subs) == 9:
                break

    return {
        "att_xi": att_xi,
        "mid_xi": mid_xi,
        "def_xi": def_xi,
        "gk_xi": {"match_position": PositionChoices.GK, "players": goalkeeper},
        "subs": unique_subs,
        "formation": formation,
    }


def _formation_fit_score(formation, players, manager, match_importance, opponent_strength, team_strength):
    requirements = {
        "433": ["LCB", "RCB", "LB", "RB", "LCM", "CM", "RCM", "LW", "ST", "RW"],
        "4231": ["LB", "LCB", "RCB", "RB", "LCDM", "RCDM", "LW", "CAM", "RW", "ST"],
        "4222": ["LB", "LCB", "RCB", "RB", "LCDM", "RCDM", "LAM", "RAM", "LS", "RS"],
        "41212": ["LB", "LCB", "RCB", "RB", "CDM", "LCM", "RCM", "CAM", "LS", "RS"],
        "343": ["LCB", "CB", "RCB", "LM", "LCM", "RCM", "RM", "LW", "ST", "RW"],
        "442": ["LB", "LCB", "RCB", "RB", "LM", "LCM", "RCM", "RM", "LS", "RS"],
        "352": ["LCB", "CB", "RCB", "LWB", "RWB", "LCM", "CM", "RCM", "LS", "RS"],
        "3241": ["LCB", "CB", "RCB", "LCDM", "RCDM", "LW", "LAM", "RAM", "RW", "ST"],
    }
    used = set()
    scores = []
    for role in requirements[formation]:
        options = [
            player for player in players
            if _player_key(player) not in used
            and player.position != PositionChoices.GK
        ]
        if not options:
            scores.append(2.5)
            continue
        selected = max(
            options,
            key=lambda player: _development_selection_score(
                player, manager, match_importance, opponent_strength, team_strength, role
            ),
        )
        used.add(_player_key(selected))
        scores.append(_development_selection_score(
            selected, manager, match_importance, opponent_strength, team_strength, role
        ))
    return sum(scores) / len(scores)


def _choose_formation(preferred, players, manager, match_importance, opponent_strength, team_strength):
    preferred = str(preferred or "343").replace("-", "")
    if not manager or float((manager or {}).get("tactical_awareness", 5.0)) < 5.0:
        return preferred

    gap = float(team_strength) - float(opponent_strength)
    best_formation = preferred
    best_score = float("-inf")
    for candidate in ("433", "4231", "4222", "41212", "343", "442", "352", "3241"):
        score = _formation_fit_score(
            candidate, players, manager, match_importance, opponent_strength, team_strength
        )
        if candidate == preferred:
            score += 0.25
        if gap <= -0.75:
            score += {"442": 0.35, "352": 0.3, "4231": 0.2, "4222": 0.15, "343": 0.2, "433": 0.0, "41212": 0.0, "3241": -0.1}[candidate]
        elif gap >= 0.75:
            score += {"433": 0.3, "4231": 0.25, "41212": 0.2, "3241": 0.2, "343": 0.05, "442": -0.05, "352": -0.05, "4222": 0.1}[candidate]
        if score > best_score:
            best_score = score
            best_formation = candidate

    if isinstance(manager, dict):
        manager["formation"] = best_formation
    return best_formation


def squad(players: list[PlayerMatchStats], formation: str = "343", manager=None, match_importance=0.5, opponent_strength=5.0, team_strength=5.0):
    cm_xi = []
    cam_xi = []
    cdm_xi = []
    lb_xi, rb_xi, cb_xi, lwb_xi, rwb_xi = [], [], [], [], []
    gk_xi = []
    st_xi, lw_xi, rw_xi = [], [], []

    # Remove duplicate roster entries before assigning positional pools.
    unique_players = {}
    for player in players:
        unique_players.setdefault(_player_key(player), player)
    players = list(unique_players.values())
    formation = _choose_formation(
        formation, players, manager, match_importance, opponent_strength, team_strength
    )

    # add players to a list representing their positions
    for x in players:
        position = x.position
        if position == PositionChoices.CB:
            cb_xi.append(x)
        elif position == PositionChoices.RB:
            rb_xi.append(x)
        elif position == PositionChoices.LB:
            lb_xi.append(x)
        elif position == PositionChoices.LWB:
            lwb_xi.append(x)
        elif position == PositionChoices.RWB:
            rwb_xi.append(x)
        elif position == PositionChoices.GK:
            gk_xi.append(x)
        elif position == PositionChoices.CM:
            cm_xi.append(x)
        elif position == PositionChoices.CAM:
            cam_xi.append(x)
        elif position == PositionChoices.CDM:
            cdm_xi.append(x)
        elif position == PositionChoices.ST:
            st_xi.append(x)
        elif position == PositionChoices.LW:
            lw_xi.append(x)
        elif position == PositionChoices.RW:
            rw_xi.append(x)

    # sort team positions.
    _merge_sort(gk_xi)
    _merge_sort(cb_xi)
    _merge_sort(rb_xi)
    _merge_sort(lb_xi)
    _merge_sort(lwb_xi)
    _merge_sort(rwb_xi)
    _merge_sort(cm_xi)
    _merge_sort(cam_xi)
    _merge_sort(st_xi)
    _merge_sort(cdm_xi)
    _merge_sort(lw_xi)
    _merge_sort(rw_xi)

    # Development-minded managers may favour a promising youngster when the
    # ability gap is small and the fixture is not especially high stakes.
    for pool in (gk_xi, cb_xi, rb_xi, lb_xi, lwb_xi, rwb_xi, cm_xi, cam_xi,
                 st_xi, cdm_xi, lw_xi, rw_xi):
        pool.sort(
            key=lambda player: _development_selection_score(
                player, manager, match_importance, opponent_strength, team_strength
            ),
            reverse=True,
        )

    # benched players.

    def_xi = []
    mid_xi = []
    att_xi = []
    engine_formations = {
        "433": (["LB", "LCB", "RCB", "RB"], ["LCM", "CM", "RCM"], ["LW", "ST", "RW"]),
        "4231": (["LB", "LCB", "RCB", "RB"], ["LCDM", "RCDM"], ["LW", "CAM", "RW", "ST"]),
        "4222": (["LB", "LCB", "RCB", "RB"], ["LCDM", "RCDM"], ["LAM", "RAM", "LS", "RS"]),
        "41212": (["LB", "LCB", "RCB", "RB"], ["CDM", "LCM", "RCM"], ["CAM", "LS", "RS"]),
        "442": (["LB", "LCB", "RCB", "RB"], ["LM", "LCM", "RCM", "RM"], ["LS", "RS"]),
        "352": (["LCB", "CB", "RCB"], ["LWB", "LCM", "CM", "RCM", "RWB"], ["LS", "RS"]),
        "343": (["LCB", "CB", "RCB"], ["LM", "LCM", "RCM", "RM"], ["LW", "ST", "RW"]),
        "3241": (["LCB", "CB", "RCB"], ["LCDM", "RCDM"], ["LW", "LAM", "RAM", "RW", "ST"]),
    }
    if formation in engine_formations:
        defender_roles, midfield_roles, attack_roles = engine_formations[formation]
        def_xi = [
            {"match_position": getattr(PositionChoices, role), "players": []}
            for role in defender_roles
        ]
        mid_xi = [
            {"match_position": getattr(PositionChoices, role), "players": []}
            for role in midfield_roles
        ]
        att_xi = [
            {"match_position": getattr(PositionChoices, role), "players": []}
            for role in attack_roles
        ]
        subs = []
    elif formation == "433":  # FORMATION 4-3-3
        all_players = [
            *cb_xi[3:],
            *lb_xi[2:],
            *rb_xi[2:],
            *cdm_xi[2:],
            *rw_xi[2:],
            *lw_xi[2:],
            *st_xi[2:],
            *cm_xi[2:],
            *cam_xi[2:],
        ]

        fill_alt_position(rw_xi, all_players, PositionChoices.RW)
        fill_alt_position(lw_xi, all_players, PositionChoices.LW)
        fill_alt_position(rw_xi, all_players, PositionChoices.RM)
        fill_alt_position(lw_xi, all_players, PositionChoices.LM)
        fill_alt_position(st_xi, all_players, PositionChoices.ST)
        fill_alt_position(cdm_xi, all_players, PositionChoices.CDM)
        fill_alt_position(cam_xi, all_players, PositionChoices.CAM)
        fill_alt_position(cm_xi, all_players, PositionChoices.CM)
        fill_alt_position(lb_xi, all_players, PositionChoices.LB)
        fill_alt_position(rb_xi, all_players, PositionChoices.RB)

        def_xi = [
            {"match_position": PositionChoices.RCB, "players": cb_xi[:1]},
            {"match_position": PositionChoices.LCB, "players": cb_xi[1:2]},
            {"match_position": PositionChoices.LB, "players": lb_xi[:1]},
            {"match_position": PositionChoices.RB, "players": rb_xi[:1]},
        ]  # 4 defenders (2 center halves & 2 fullbacks)
        mid_xi = [
            {"match_position": PositionChoices.LCM, "players": cm_xi[:1]},
            {"match_position": PositionChoices.CAM, "players": cam_xi[:1]},
            {"match_position": PositionChoices.RCDM, "players": cdm_xi[:1]},
        ]
        att_xi = [
            {"match_position": PositionChoices.RW, "players": rw_xi[:1]},
            {"match_position": PositionChoices.LW, "players": lw_xi[:1]},
            {"match_position": PositionChoices.ST, "players": st_xi[:1]},
        ]

        subs = (
            gk_xi[1:2]
            + cb_xi[2:3]
            + lb_xi[1:2]
            + rb_xi[1:2]
            + [*cam_xi[1:2], *cdm_xi[1:2]][:1]
            + cm_xi[1:2]
            + lw_xi[1:2]
            + rw_xi[1:2]
            + st_xi[1:2]
        )
        if len(subs) < 9:
            total = 9 - len(subs)
            options = [
                *cam_xi[2:],
                *cm_xi[2:],
                *cdm_xi[2:],
                *lw_xi[2:],
                *rw_xi[2:],
                *st_xi[2:],
            ]
            random.shuffle(options)
            subs += options[:total]

    elif formation == "343":  # FORMATION 3-4-3
        all_players = [
            *cb_xi[4:],
            *lb_xi,
            *rb_xi,
            *cdm_xi[2:],
            *rw_xi[2:],
            *lw_xi[2:],
            *st_xi[2:],
            *cm_xi[2:],
            *cam_xi[3:],
            *lwb_xi[2:],
            *rwb_xi[2:],
        ]

        fill_alt_position(rw_xi, all_players, PositionChoices.RW)
        fill_alt_position(lw_xi, all_players, PositionChoices.LW)
        fill_alt_position(rw_xi, all_players, PositionChoices.RM)
        fill_alt_position(lw_xi, all_players, PositionChoices.LM)
        fill_alt_position(st_xi, all_players, PositionChoices.ST)
        fill_alt_position(cdm_xi, all_players, PositionChoices.CDM)
        fill_alt_position(cam_xi, all_players, PositionChoices.CAM)
        fill_alt_position(cm_xi, all_players, PositionChoices.CM)
        fill_alt_position(lb_xi, all_players, PositionChoices.LB)
        fill_alt_position(rb_xi, all_players, PositionChoices.RB)
        fill_alt_position(rwb_xi, all_players, PositionChoices.RWB)
        fill_alt_position(lwb_xi, all_players, PositionChoices.LWB)

        def_xi = [
            {"match_position": PositionChoices.CB, "players": cb_xi[:1]},
            {"match_position": PositionChoices.RCB, "players": cb_xi[1:2]},
            {"match_position": PositionChoices.LCB, "players": cb_xi[2:3]},
            {"match_position": PositionChoices.LWB, "players": lwb_xi[:1]},
            {"match_position": PositionChoices.RWB, "players": rwb_xi[:1]},
        ]  # 3 defenders (all center halves)

        mid_xi = [
            {"match_position": PositionChoices.RCDM, "players": cdm_xi[:1]},
            {"match_position": PositionChoices.LCDM, "players": cm_xi[:1]},
        ]  # 2 wingbacks and a double pivot
        att_xi = [
            {"match_position": PositionChoices.RAM, "players": cam_xi[:1]},
            {"match_position": PositionChoices.LAM, "players": cam_xi[1:2]},
            {"match_position": PositionChoices.ST, "players": st_xi[:1]},
        ]

        subs = (
            gk_xi[1:2]
            + cb_xi[3:4]
            + lb_xi[1:2]
            + rb_xi[1:2]
            + [*cm_xi[1:2], *cam_xi[2:3]][:1]
            + cdm_xi[1:2]
            + rw_xi[1:2]
            + lw_xi[1:2]
            + st_xi[1:2]
        )

        if len(subs) < 9:
            total = 9 - len(subs)
            options = [
                *cam_xi[3:],
                *cm_xi[2:],
                *cdm_xi[2:],
                *lw_xi[2:],
                *rw_xi[2:],
                *st_xi[2:],
            ]
            random.shuffle(options)
            subs += options[:total]
    elif formation == "442":  # FORMATION 4-4-2
        all_players = [
            *cb_xi[3:],
            *lb_xi[2:],
            *rb_xi[2:],
            *cdm_xi[2:],
            *rw_xi[2:],
            *lw_xi[2:],
            *st_xi[3:],
            *cm_xi[2:],
            *cam_xi,
        ]

        fill_alt_position(rw_xi, all_players, PositionChoices.RW)
        fill_alt_position(lw_xi, all_players, PositionChoices.LW)
        fill_alt_position(rw_xi, all_players, PositionChoices.RM)
        fill_alt_position(lw_xi, all_players, PositionChoices.LM)
        fill_alt_position(st_xi, all_players, PositionChoices.ST)
        fill_alt_position(cm_xi, all_players, PositionChoices.CM)
        fill_alt_position(cm_xi, all_players, PositionChoices.CAM)
        fill_alt_position(cdm_xi, all_players, PositionChoices.CDM)
        fill_alt_position(lb_xi, all_players, PositionChoices.LB)
        fill_alt_position(rb_xi, all_players, PositionChoices.RB)

        def_xi = [
            {"match_position": PositionChoices.RCB, "players": cb_xi[:1]},
            {"match_position": PositionChoices.LCB, "players": cb_xi[1:2]},
            {"match_position": PositionChoices.LB, "players": lb_xi[:1]},
            {"match_position": PositionChoices.RB, "players": rb_xi[:1]},
        ]  # 4 defenders (2 center halves & 2 fullbacks)
        mid_xi = [
            {"match_position": PositionChoices.RCDM, "players": cdm_xi[:1]},
            {"match_position": PositionChoices.CM, "players": cm_xi[:1]},
            {"match_position": PositionChoices.RM, "players": rw_xi[:1]},
            {"match_position": PositionChoices.LM, "players": lw_xi[:1]},
        ]
        att_xi = [
            {"match_position": PositionChoices.LS, "players": st_xi[:1]},
            {"match_position": PositionChoices.RS, "players": st_xi[1:2]},
        ]

        subs = (
            gk_xi[1:2]
            + cb_xi[2:3]
            + lb_xi[1:2]
            + rb_xi[1:2]
            + cm_xi[1:2]
            + cdm_xi[1:2]
            + rw_xi[1:2]
            + lw_xi[1:2]
            + st_xi[2:3]
        )
        if len(subs) < 9:
            total = 9 - len(subs)
            options = [
                *cm_xi[2:],
                *cdm_xi[2:],
                *lw_xi[2:],
                *rw_xi[2:],
                *st_xi[3:],
            ]
            random.shuffle(options)
            subs += options[:total]
    elif formation == "3241":  # FORMATION 3-2-4-1
        all_players = [
            *cb_xi[2:],
            *lb_xi[2:],
            *rb_xi[2:],
            *cdm_xi[3:],
            *rw_xi[2:],
            *lw_xi[2:],
            *st_xi[2:],
            *cm_xi[2:],
            *cam_xi[2:],
        ]

        fill_alt_position(rw_xi, all_players, PositionChoices.RW)
        fill_alt_position(lw_xi, all_players, PositionChoices.LW)
        fill_alt_position(rw_xi, all_players, PositionChoices.RM)
        fill_alt_position(lw_xi, all_players, PositionChoices.LM)
        fill_alt_position(st_xi, all_players, PositionChoices.ST)
        fill_alt_position(cdm_xi, all_players, PositionChoices.CDM)
        fill_alt_position(cam_xi, all_players, PositionChoices.CAM)
        fill_alt_position(cm_xi, all_players, PositionChoices.CM)
        fill_alt_position(lb_xi, all_players, PositionChoices.LB)
        fill_alt_position(rb_xi, all_players, PositionChoices.RB)

        def_xi = [
            {"match_position": PositionChoices.CB, "players": cb_xi[:1]},
            {"match_position": PositionChoices.RB, "players": rb_xi[:1]},
            {"match_position": PositionChoices.LB, "players": lb_xi[:1]},
        ]  # 3 defenders (1 center halve & 2 fullbacks)
        mid_xi = [
            {"match_position": PositionChoices.RCDM, "players": cdm_xi[:1]},
            {"match_position": PositionChoices.LCDM, "players": cm_xi[:1]},
            {"match_position": PositionChoices.LAM, "players": cam_xi[:1]},
            {"match_position": PositionChoices.RAM, "players": cam_xi[1:2]},
        ]  # double pivot & 1 cm & 1 cam
        att_xi = [
            {"match_position": PositionChoices.RW, "players": rw_xi[:1]},
            {"match_position": PositionChoices.LW, "players": lw_xi[:1]},
            {"match_position": PositionChoices.ST, "players": st_xi[:1]},
        ]

        subs = (
            gk_xi[1:2]
            + cb_xi[1:2]
            + lb_xi[1:2]
            + rb_xi[1:2]
            + [*cm_xi[1:2], *cam_xi[2:3]][:1]
            + cdm_xi[1:2]
            + rw_xi[1:2]
            + lw_xi[1:2]
            + st_xi[1:2]
        )
        if len(subs) < 9:
            total = 9 - len(subs)
            options = [
                *cam_xi[3:],
                *cm_xi[2:],
                *cdm_xi[2:],
                *lw_xi[2:],
                *rw_xi[2:],
                *st_xi[2:],
            ]
            random.shuffle(options)
            subs += options[:total]

    return _finalize_unique_squad(
        att_xi, mid_xi, def_xi,
        {"match_position": PositionChoices.GK, "players": gk_xi[:1]},
        subs, players, manager, match_importance, opponent_strength, team_strength,
        formation,
    )
