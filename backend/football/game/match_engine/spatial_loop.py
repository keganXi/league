"""Central fixed-tick match progression loop.

The loop can run generic spatial states or adapt the existing football
positioning/tactical movement builder into fixed-tick player intents. Legacy
action resolution remains a separate compatibility path during migration.
"""

from copy import deepcopy

from game.match_engine.spatial import build_spatial_snapshot, clamp_point, distance
from game.match_engine.spatial_simulation import SpatialSimulation


class SpatialMatchLoop:
    def __init__(self, tick_seconds=0.1, default_player_speed=6.0):
        self.simulation = SpatialSimulation(
            tick_seconds=tick_seconds,
            default_player_speed=default_player_speed,
        )

    def run(self, state, decide, resolve=None, record=None,
            max_ticks=None, stop_when=None):
        """Run ticks until the stop predicate succeeds or max_ticks is reached.

        At least one stopping condition is required to prevent an accidental
        unbounded simulation. Returns the final state and events in tick order.
        """
        if max_ticks is None and stop_when is None:
            raise ValueError("max_ticks or stop_when is required")
        if max_ticks is not None and int(max_ticks) < 0:
            raise ValueError("max_ticks cannot be negative")

        current = state
        all_events = []
        ticks_run = 0
        while max_ticks is None or ticks_run < int(max_ticks):
            if stop_when is not None and stop_when(current):
                break
            current, events = self.simulation.tick(
                current, decide, resolve=resolve, record=record
            )
            all_events.extend(events)
            ticks_run += 1
        return current, all_events

    def tick_match(
        self, match, team_a, team_b, ball_to, minute, through_ball=False,
        ball_carrier_id=None, pass_from_player_id=None, target_player_id=None,
        pass_type=None, interception=None, resolve=None, record=None,
        snapshot_builder=None, proposed_snapshot=None,
    ):
        """Advance one match tick using the established tactical positioning.

        The spatial snapshot builder still determines role anchors, compactness,
        pressing, marking, support runs, and transition movement. The tick
        applies those proposed positions with a player-speed time limit.
        """
        builder = snapshot_builder or build_spatial_snapshot
        current = getattr(match, "spatial_state", None) or {}
        if not current:
            history = getattr(match, "spatial_snapshots", []) or []
            current = history[-1] if history else {}

        if not current:
            current = builder(
                match, team_a, team_b, ball_to, minute,
                through_ball=through_ball,
                previous_snapshot={},
                ball_carrier_id=ball_carrier_id,
                pass_from_player_id=pass_from_player_id,
                target_player_id=target_player_id,
                pass_type=pass_type,
                interception=interception,
            )

        player_objects = {}
        for squad in (team_a, team_b):
            for group in ("goalkeeper", "defence", "midfield", "attack"):
                for player in getattr(squad, group, []) or []:
                    identity = getattr(player, "id", None)
                    if identity is not None:
                        player_objects[str(identity)] = player

        corner_delivery = {}

        def decide(previous_state):
            # The legacy action adapter may already have built this exact
            # tactical snapshot from the same pre-tick state for replay history.
            # Reuse it rather than running the full 22-player positioning pass twice.
            proposed = proposed_snapshot if proposed_snapshot is not None else builder(
                match, team_a, team_b, ball_to, minute,
                through_ball=through_ball,
                previous_snapshot=previous_state,
                pass_from_player_id=pass_from_player_id,
                target_player_id=target_player_id,
                ball_carrier_id=ball_carrier_id,
                pass_type=pass_type,
                interception=interception,
            )
            old_players = {
                str(player.get("id")): player
                for team in previous_state.get("teams", [])
                for player in team.get("players", [])
            }
            proposed_positions = {
                str(player.get("id")): (player.get("x", 50.0), player.get("y", 50.0))
                for team in proposed.get("teams", [])
                for player in team.get("players", [])
            }
            refreshed_teams = deepcopy(proposed.get("teams", []))
            player_intents = {}
            for team in refreshed_teams:
                for player in team.get("players", []):
                    identity = str(player.get("id"))
                    previous = old_players.get(identity)
                    if previous:
                        player["x"], player["y"] = previous["x"], previous["y"]
                        if "tackle_cooldown" in previous:
                            player["tackle_cooldown"] = previous["tackle_cooldown"]
                    source = player_objects.get(identity)
                    player_speed = (
                        float(getattr(source, "speed", 5.0) or 0.0)
                        if source else 5.0
                    )
                    if source is not None:
                        for attribute in (
                            "passing", "vision", "shooting", "tackling", "positioning", "aggression", "control",
                            "dribbling", "strength", "first_touch", "interceptions",
                            "crossing", "heading", "jumping",
                        ):
                            value = getattr(source, attribute, None)
                            if value is not None:
                                player[attribute] = float(value)
                    player["speed"] = player_speed
                    player_intents[identity] = {
                        "target": proposed_positions.get(
                            identity, (player["x"], player["y"])
                        ),
                        "max_speed": max(2.0, 4.0 + (player_speed * 0.6)),
                        "movement": player.get(
                            "movement_intent", player.get("movement", "tick_movement")
                        ),
                    }

            metadata = {
                key: deepcopy(value)
                for key, value in proposed.items()
                if key not in ("teams", "ball", "ball_state", "simulation_time", "tick")
            }
            metadata["teams"] = refreshed_teams
            previous_ball_state = previous_state.get("ball_state", {}) or {}
            metadata["ball_state"] = deepcopy(
                previous_ball_state
                if previous_ball_state.get("mode") == "in_flight"
                else proposed.get("ball_state", {})
            )
            # Preserve an active trajectory across builder refreshes. The
            # formation builder describes tactical shape, not ball ownership.
            metadata["ball"] = deepcopy(
                previous_state.get("ball", proposed.get("ball", {}))
            )

            # Make on-ball decisions from one shared pre-movement snapshot.
            ball_intent = {}
            ball_state = previous_state.get("ball_state", {}) or {}
            carrier_id = ball_state.get("carrier_id")
            if ball_state.get("mode") == "controlled" and carrier_id is not None:
                carrier_team = next(
                    (team for team in previous_state.get("teams", [])
                     if any(str(p.get("id")) == str(carrier_id)
                            for p in team.get("players", []))),
                    None,
                )
                carrier = next(
                    (p for p in (carrier_team or {}).get("players", [])
                     if str(p.get("id")) == str(carrier_id)),
                    None,
                )
                if carrier is not None and carrier_team is not None:
                    point = (float(carrier.get("x", 50.0)), float(carrier.get("y", 50.0)))
                    direction = 1.0 if carrier_team.get("attacks_right", True) else -1.0
                    opponents = [
                        p for team in previous_state.get("teams", [])
                        if team.get("club") != carrier_team.get("club")
                        for p in team.get("players", [])
                    ]
                    teammates = [
                        p for team in previous_state.get("teams", [])
                        if team.get("club") == carrier_team.get("club")
                        for p in team.get("players", [])
                        if str(p.get("id")) != str(carrier_id)
                    ]
                    pressure = min(
                        (distance(point, (float(p.get("x", 50.0)), float(p.get("y", 50.0))))
                         for p in opponents), default=30.0
                    )
                    goal_x = 100.0 if direction > 0 else 0.0
                    goal_distance = distance(point, (goal_x, 50.0))
                    shooting = float(carrier.get("shooting", 5.0) or 0.0)
                    if shooting > 10.0:
                        shooting /= 10.0
                    keeper = next(
                        (p for team in previous_state.get("teams", [])
                         if team.get("club") != carrier_team.get("club")
                         for p in team.get("players", [])
                         if str(p.get("position", "")).upper() == "GK"
                         or str(p.get("group", "")).lower() == "goalkeeper"),
                        None,
                    )
                    # Wide players in the final third can deliver an aerial
                    # ball across the face of goal. Goalkeeper and boundary
                    # outcomes are resolved by the shared ball-flight model.
                    crossing = float(carrier.get("crossing", 5.0) or 0.0)
                    if crossing > 10.0:
                        crossing /= 10.0
                    is_wide = point[1] <= 27.0 or point[1] >= 73.0
                    if (
                        goal_distance <= 38.0 and goal_distance > 22.0
                        and is_wide and crossing >= 4.5
                    ):
                        box_options = []
                        for teammate in teammates:
                            teammate_point = (
                                float(teammate.get("x", 50.0)),
                                float(teammate.get("y", 50.0)),
                            )
                            forward_run = (teammate_point[0] - point[0]) * direction
                            if forward_run < 4.0 or not 30.0 <= teammate_point[1] <= 70.0:
                                continue
                            aerial_quality = (
                                float(teammate.get("jumping", 5.0) or 0.0) * 0.55
                                + float(teammate.get("heading", 5.0) or 0.0) * 0.45
                            )
                            if aerial_quality > 10.0:
                                aerial_quality /= 10.0
                            box_options.append((
                                aerial_quality + min(forward_run, 18.0) * 0.08,
                                teammate,
                            ))
                        if box_options:
                            _, cross_receiver = max(box_options, key=lambda item: item[0])
                            target_y = 43.0 if point[1] < 50.0 else 57.0
                            ball_intent = {
                                "target": (goal_x, target_y),
                                "receiver_id": str(cross_receiver.get("id")),
                                "speed": 27.0 + crossing * 0.25,
                                "flight_type": "aerial", "action": "cross",
                                "peak_height": 8.0,
                            }

                    if not ball_intent and goal_distance <= 22.0 and shooting >= 5.0:
                        keeper_y = float((keeper or {}).get("y", 50.0))
                        target_y = 43.0 if keeper_y >= 50.0 else 57.0
                        ball_intent = {
                            "target": (goal_x, target_y),
                            "speed": 34.0 + shooting * 0.35,
                            "flight_type": "ground", "action": "shot",
                        }
                    else:
                        passing = float(carrier.get("passing", 5.0) or 0.0)
                        vision = float(carrier.get("vision", 5.0) or 0.0)
                        if passing > 10.0:
                            passing /= 10.0
                        if vision > 10.0:
                            vision /= 10.0
                        options = []
                        for teammate in teammates:
                            target = (float(teammate.get("x", 50.0)), float(teammate.get("y", 50.0)))
                            separation = distance(point, target)
                            if separation < 4.0 or separation > 34.0:
                                continue
                            forward = (target[0] - point[0]) * direction
                            receiver_pressure = min(
                                (distance(target, (float(op.get("x", 50.0)), float(op.get("y", 50.0))))
                                 for op in opponents), default=25.0
                            )
                            midpoint = ((point[0] + target[0]) / 2.0, (point[1] + target[1]) / 2.0)
                            lane_clearance = min(
                                (distance(midpoint, (float(op.get("x", 50.0)), float(op.get("y", 50.0))))
                                 for op in opponents), default=20.0
                            )
                            receiver_role = str(teammate.get("position", "")).upper()
                            # The CAM is the link between midfield and attack.
                            # Reward a central pocket option slightly ahead of
                            # the carrier, even when it is not the most forward
                            # pass available.
                            central_pocket = (
                                receiver_role in ("CAM", "LAM", "RAM")
                                and -2.0 <= forward <= 12.0
                                and 34.0 <= target[1] <= 66.0
                                and receiver_pressure >= 3.5
                                and lane_clearance >= 2.5
                            )
                            score = (
                                forward * 0.48 + min(receiver_pressure, 15.0) * 0.42
                                + min(lane_clearance, 12.0) * 0.30
                                + passing * 0.10 + vision * 0.08 - separation * 0.12
                                + (3.0 if central_pocket else 0.0)
                            )
                            options.append((score, teammate, target, central_pocket))
                        options.sort(key=lambda item: item[0], reverse=True)
                        if options:
                            score, receiver, target, central_pocket = options[0]
                            if (pressure <= 3.2 and score >= 2.0) or (
                                score >= 8.0 and (target[0] - point[0]) * direction >= 3.0
                            ) or (
                                central_pocket and score >= 7.0
                            ):
                                ball_intent = {
                                    "target": target,
                                    "receiver_id": str(receiver.get("id")),
                                    "speed": 27.0,
                                    "flight_type": "ground", "action": "pass",
                                }

                    # If no pass or shot is selected, carry into the best
                    # available channel. Evaluate candidate routes against
                    # actual defender positions rather than formation labels.
                    if not ball_intent:
                        dribbling = float(carrier.get("dribbling", 5.0) or 0.0)
                        control = float(carrier.get("control", 5.0) or 0.0)
                        strength = float(carrier.get("strength", 5.0) or 0.0)
                        if dribbling > 10.0:
                            dribbling /= 10.0
                        if control > 10.0:
                            control /= 10.0
                        if strength > 10.0:
                            strength /= 10.0
                        # More skilled carriers can commit to a longer carry;
                        # pressure shortens the safe distance.
                        carry_distance = max(
                            2.0, min(6.0, 2.5 + dribbling * 0.25
                                     + control * 0.12 - max(0.0, 5.0-pressure) * 0.35)
                        )
                        directions = (
                            (1.0, 0.0), (1.0, -0.65), (1.0, 0.65),
                            (0.45, -1.0), (0.45, 1.0),
                            (-0.25, -1.0), (-0.25, 1.0),
                        )
                        routes = []
                        for dx, dy in directions:
                            target = clamp_point((
                                point[0] + dx * carry_distance * direction,
                                point[1] + dy * carry_distance,
                            ))
                            progress = (target[0] - point[0]) * direction
                            endpoint_space = min(
                                (distance(target, (float(op.get("x", 50.0)),
                                                   float(op.get("y", 50.0))))
                                 for op in opponents), default=20.0
                            )
                            midpoint = ((point[0] + target[0]) / 2.0,
                                        (point[1] + target[1]) / 2.0)
                            lane_space = min(
                                (distance(midpoint, (float(op.get("x", 50.0)),
                                                     float(op.get("y", 50.0))))
                                 for op in opponents), default=20.0
                            )
                            # Avoid carrying straight into a defender; retain
                            # forward intent but allow a lateral escape route.
                            score = (
                                min(endpoint_space, 14.0) * 0.75
                                + min(lane_space, 12.0) * 0.45
                                + progress * 0.55
                                + dribbling * 0.12 + control * 0.08
                                - max(0.0, 2.0-endpoint_space) * (1.2-strength*0.04)
                                - (2.0 if target[1] < 2.0 or target[1] > 98.0 else 0.0)
                            )
                            routes.append((score, target))
                        if routes:
                            _, carry_target = max(routes, key=lambda item: item[0])
                            carrier_intent = player_intents.get(str(carrier_id))
                            if carrier_intent is not None:
                                carrier_intent["target"] = carry_target
                                carrier_intent["movement"] = "spatial_dribble"
                                carrier_intent["max_speed"] = max(
                                    2.5, carrier_intent["max_speed"] * 0.92
                                )

            # Restart deliveries are executed from the actual restart point.
            # Corner takers follow the saved selection while available; AI sides
            # select primarily on crossing ability and fall back after substitutions.
            restart = previous_state.get("pending_restart") or {}
            restart_type = restart.get("type")
            if restart_type in ("corner", "throw_in", "goal_kick"):
                restart_club = restart.get("club")
                attacking_team = next(
                    (team for team in refreshed_teams if team.get("club") == restart_club),
                    None,
                )
                if attacking_team:
                    direction = 1.0 if attacking_team.get("attacks_right", True) else -1.0
                    restart_x = float(restart.get("x", 100.0 if direction > 0 else 0.0))
                    restart_y = float(restart.get(
                        "y", 0.0 if restart.get("side") == "left" else 100.0
                    ))
                    if restart_type == "goal_kick":
                        restart_point = (6.0 if direction > 0 else 94.0, 50.0)
                    else:
                        restart_point = (
                            restart_x,
                            restart_y if restart_type == "corner"
                            else (1.0 if restart_y <= 50.0 else 99.0),
                        )
                    manager_a = getattr(team_a, "manager", {}) or {}
                    manager_a_club = manager_a.get("club", "") if isinstance(manager_a, dict) else getattr(manager_a, "club", "")
                    if not manager_a_club:
                        home_keeper = next(iter(getattr(team_a, "goalkeeper", []) or []), None)
                        manager_a_club = getattr(home_keeper, "club", "") if home_keeper is not None else ""
                    squad_for_team = team_a if str(manager_a_club) == str(restart_club) else team_b
                    manager_profile = getattr(squad_for_team, "manager", {}) or {}
                    preferred_id = (
                        manager_profile.get("corner_taker_id")
                        if restart_type == "corner" and isinstance(manager_profile, dict)
                        else None
                    )
                    active_players = attacking_team.get("players", [])

                    def rating(player, attribute, default=5.0):
                        try:
                            value = float(player.get(attribute, default) or 0.0)
                        except (TypeError, ValueError):
                            value = float(default)
                        return max(0.0, min(10.0, value / 10.0 if value > 10.0 else value))

                    taker = (
                        next(
                            (player for player in active_players
                             if str(player.get("position", "")).upper() == "GK"
                             or str(player.get("group", "")).lower() == "goalkeeper"),
                            None,
                        )
                        if restart_type == "goal_kick"
                        else next(
                            (player for player in active_players
                             if preferred_id is not None and str(player.get("id")) == str(preferred_id)),
                            None,
                        )
                    )
                    if taker is None and active_players:
                        if restart_type == "corner":
                            taker = max(
                                active_players,
                                key=lambda player: rating(player, "crossing")
                                + rating(player, "passing") * 0.12
                                + rating(player, "vision") * 0.08,
                            )
                        else:
                            taker = min(
                                active_players,
                                key=lambda player: distance(
                                    (float(player.get("x", 50.0)), float(player.get("y", 50.0))),
                                    restart_point,
                                ),
                            )
                    if taker is not None:
                        taker_id = str(taker.get("id"))
                        target_point = (
                            (92.0 if direction > 0 else 8.0, 50.0)
                            if restart_type == "corner"
                            else clamp_point((
                                restart_point[0] + direction * (25.0 if restart_type == "goal_kick" else 8.0),
                                50.0 if restart_type == "goal_kick" else (8.0 if restart_y <= 50.0 else 92.0),
                            ))
                        )
                        player_intents.setdefault(taker_id, {}).update({
                            "target": restart_point, "max_speed": 100.0,
                            "movement": (
                                "corner_taker" if restart_type == "corner"
                                else "goal_kick_taker" if restart_type == "goal_kick"
                                else "throw_in_taker"
                            ),
                        })
                        other_players = [
                            player for player in active_players
                            if str(player.get("id")) != taker_id
                        ]
                        if restart_type == "corner":
                            receiver = max(
                                other_players,
                                key=lambda player: (
                                    rating(player, "jumping") * 0.55
                                    + rating(player, "heading") * 0.45
                                    + (1.0 if str(player.get("group", "")).lower() == "attack" else 0.0)
                                ),
                                default=None,
                            )
                            for player in other_players:
                                position = str(player.get("position", "")).upper()
                                if position in {"ST", "LS", "RS", "LW", "RW", "CB", "LCB", "RCB"}:
                                    player_intents.setdefault(str(player.get("id")), {}).update({
                                        "target": (
                                            target_point[0],
                                            max(30.0, min(70.0, 50.0 + (float(player.get("y", 50.0)) - 50.0) * 0.35)),
                                        ),
                                        "movement": "attack_corner",
                                    })
                            if receiver is not None:
                                player_intents.setdefault(str(receiver.get("id")), {}).update({
                                    "target": target_point,
                                    "movement": "attack_corner",
                                })
                        else:
                            receiver = max(
                                other_players,
                                key=lambda player: (
                                    (float(player.get("x", 50.0)) - restart_x) * direction * 0.45
                                    + rating(player, "control") * 0.30
                                    + rating(player, "positioning") * 0.20
                                ),
                                default=None,
                            )
                            if receiver is not None:
                                player_intents.setdefault(str(receiver.get("id")), {}).update({
                                    "target": target_point,
                                    "movement": "receive_restart",
                                })
                        metadata["pending_restart"] = None
                        metadata["possession_club"] = restart_club
                        metadata["ball"] = {
                            "x": restart_point[0], "y": restart_point[1], "z": 0.0,
                            "mode": "controlled", "carrier_id": taker_id,
                        }
                        metadata["ball_state"] = {
                            "mode": "controlled", "carrier_id": taker_id,
                            "vx": 0.0, "vy": 0.0,
                        }
                        ball_intent = {
                            "target": target_point,
                            "receiver_id": str(receiver.get("id")) if receiver else None,
                            "speed": 23.0 if restart_type == "corner" else 22.0 if restart_type == "goal_kick" else 17.0,
                            "flight_type": "aerial",
                            "action": restart_type,
                            "peak_height": 8.0 if restart_type == "corner" else 5.0 if restart_type == "goal_kick" else 3.5,
                        }
                        corner_delivery.update({
                            "type": (
                                "corner_delivery" if restart_type == "corner"
                                else "goal_kick_delivery" if restart_type == "goal_kick"
                                else "throw_in_delivery"
                            ),
                            "club": restart_club,
                            "passer_id": taker_id,
                            "receiver_id": str(receiver.get("id")) if receiver else None,
                            "side": restart.get("side"),
                        })

            return {
                "players": player_intents,
                "ball": ball_intent,
                "state_updates": metadata,
            }

        updated, events = self.simulation.tick(
            current, decide, resolve=resolve, record=record
        )
        if corner_delivery:
            events.append(corner_delivery)
        try:
            match.spatial_state = updated
        except (AttributeError, TypeError):
            if hasattr(match, "__dict__"):
                match.__dict__["spatial_state"] = updated
        return updated, events
