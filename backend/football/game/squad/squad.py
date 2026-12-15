# models
import random

from players.models import PositionChoices

from game.schema.match_schema import PlayerMatchStats

# schema
from game.schema.player_schema import Player
from game.squad.overall import overall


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


def squad(players: list[PlayerMatchStats], formation: str = "343"):
    cm_xi = []
    cam_xi = []
    cdm_xi = []
    lb_xi, rb_xi, cb_xi, lwb_xi, rwb_xi = [], [], [], [], []
    gk_xi = []
    st_xi, lw_xi, rw_xi = [], [], []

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

    # benched players.

    def_xi = []
    mid_xi = []
    att_xi = []
    if formation == "433":  # FORMATION 4-3-3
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

    return {
        "att_xi": att_xi,
        "mid_xi": mid_xi,
        "def_xi": def_xi,
        "gk_xi": {"match_position": PositionChoices.GK, "players": [gk_xi[0]]},
        "subs": subs,
    }
