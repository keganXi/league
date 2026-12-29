from game.schema.match_schema import Match, Squad, Timeline
from game.match_engine.player_utils import apply_match_position, effective_attribute
from game.match_engine.spatial import role_coordinates
from game.schema.tactical_schema import PlayerTacticalInstructions


class ManagerDecisionEngine:
    """Reviews match state and applies manager instructions to a squad."""

    REVIEW_INTERVAL = 10.0

    @staticmethod
    def _name(value):
        return str(getattr(value, "value", value))

    @classmethod
    def _club_stats(cls, squad, match):
        manager = getattr(squad, "manager", {}) or {}
        club = cls._name(manager.get("club", ""))
        for stats in (match.stats.home, match.stats.away):
            if cls._name(stats.name) == club:
                return stats
        return None

    @classmethod
    def _score_difference(cls, squad, match):
        stats = cls._club_stats(squad, match)
        if stats is None:
            return 0
        if cls._name(stats.name) == cls._name(match.stats.home.name):
            return match.scoreboard.home_score - match.scoreboard.away_score
        return match.scoreboard.away_score - match.scoreboard.home_score

    @staticmethod
    def _stat_snapshot(stats):
        if stats is None:
            return {}
        return {
            "passes": int(stats.passes.total),
            "completed_passes": int(stats.passes.completion),
            "crosses": int(stats.crosses.total),
            "completed_crosses": int(stats.crosses.completion),
            "chances": int(stats.chance_creation.total),
            "completed_chances": int(stats.chance_creation.completion),
            "shots": int(stats.shots),
        }

    @staticmethod
    def _delta(current, previous):
        return max(0, int(current) - int(previous))

    @classmethod
    def _recent_performance(cls, squad, opponent, match):
        own_stats = cls._club_stats(squad, match)
        opponent_stats = cls._club_stats(opponent, match)
        current = {
            "own": cls._stat_snapshot(own_stats),
            "opponent": cls._stat_snapshot(opponent_stats),
        }
        previous = squad.__dict__.get("_manager_match_snapshot")
        squad.__dict__["_manager_match_snapshot"] = current
        if not previous:
            return None

        own = {
            key: cls._delta(value, previous.get("own", {}).get(key, value))
            for key, value in current["own"].items()
        }
        opposition = {
            key: cls._delta(value, previous.get("opponent", {}).get(key, value))
            for key, value in current["opponent"].items()
        }
        pass_rate = own["completed_passes"] / own["passes"] if own["passes"] else 1.0
        cross_rate = own["completed_crosses"] / own["crosses"] if own["crosses"] else 1.0
        chance_rate = own["completed_chances"] / own["chances"] if own["chances"] else 1.0
        return {
            "own": own,
            "opponent": opposition,
            "pass_rate": pass_rate,
            "cross_rate": cross_rate,
            "chance_rate": chance_rate,
        }

    @staticmethod
    def _players(squad):
        return [
            player
            for group in (squad.attack, squad.midfield, squad.defence, squad.goalkeeper)
            for player in group
        ]

    @staticmethod
    def _role_coordinates(position, group):
        """Compatibility wrapper around the shared normalized pitch model."""
        return role_coordinates(position, group)

    @classmethod
    def _tactical_snapshot(cls, squad, manager):
        # Only players in these four groups are on the pitch. The bench is
        # deliberately excluded. De-duplicate by database ID because tactical
        # group transitions can otherwise leave the same player referenced
        # from more than one group in a snapshot.
        groups = ("goalkeeper", "defence", "midfield", "attack")
        players = []
        seen = set()
        for group in groups:
            for player in getattr(squad, group, []):
                player_id = getattr(player, "id", None)
                identity = str(player_id) if player_id is not None else str(
                    getattr(player, "full_name", id(player))
                )
                if identity in seen:
                    continue
                seen.add(identity)
                x, y = cls._role_coordinates(getattr(player, "match_position", ""), group)
                players.append({
                    "id": identity,
                    "name": getattr(player, "full_name", "Player"),
                    "position": str(getattr(player, "match_position", "")),
                    "group": group,
                    "role": (
                        squad.tactics.player_instructions.get(identity).role
                        if getattr(squad, "tactics", None)
                        and squad.tactics.player_instructions.get(identity)
                        else "none"
                    ),
                    "x": x,
                    "y": y,
                })
        profile = squad.__dict__.get("_manager_defensive_profile", {}) or {}
        return {
            "club": str(manager.get("club", "")),
            "manager_name": manager.get("full_name", "The manager"),
            "formation": str(squad.__dict__.get("_manager_formation") or manager.get("formation", "")),
            "instruction": str(squad.__dict__.get("tactical_instruction", "balanced")),
            "defensive_shape": str(profile.get("label", "Balanced defensive block")),
            "player_count": len(players),
            "players": players,
        }

    @classmethod
    def _record_tactical_snapshot(cls, match, squad, manager, minute):
        snapshots = match.tactical_snapshots
        snapshot = cls._tactical_snapshot(squad, manager)
        snapshot["minute"] = round(minute, 1)
        snapshots.append(snapshot)
        return snapshot

    @classmethod
    def _struggling_player(cls, squad):
        players = cls._players(squad)
        if not players:
            return None
        return min(
            players,
            key=lambda player: (
                float(getattr(player, "form_stat", 6.5)) * 0.65
                + float(getattr(player, "stamina", 5.0)) * 0.35
            ),
        )

    @classmethod
    def _adjust_midfield_role(cls, squad, match, manager, instruction, awareness, minute):
        current_change = squad.__dict__.get("_manager_role_change")
        if instruction == "protect_lead" and current_change:
            player = next(
                (item for item in squad.midfield if item.full_name == current_change["player"]),
                None,
            )
            if player:
                apply_match_position(player, current_change["from_position"])
                description = (
                    f"{manager.get('full_name', 'The manager')} restores "
                    f"{player.full_name} from the advanced role to "
                    f"{current_change['from_position']} to help protect the midfield."
                )
                tactical_snapshot = cls._record_tactical_snapshot(match, squad, manager, minute)
                match.timeline.append(
                    Timeline(
                        min=round(minute, 1),
                        commentary=description,
                        manager_event={
                            "manager_name": manager.get("full_name", "The manager"),
                            "manager_image": manager.get("image", ""),
                            "club": manager.get("club", ""),
                            "reason_type": "tactical",
                            "event_type": "POSITION_CHANGE",
                            "instruction": instruction,
                            "title": "Midfield role restored",
                            "description": description,
                            "tactical_snapshot": tactical_snapshot,
                        },
                    )
                )
            squad.__dict__.pop("_manager_role_change", None)
            return

        if instruction not in ("attacking", "creative", "central_play") or awareness < 5.0 or current_change:
            return

        candidates = [
            player for player in squad.midfield
            if str(getattr(player, "match_position", "")).upper() in ("CM", "LCM", "RCM")
        ]
        if not candidates:
            return

        player = max(
            candidates,
            key=lambda item: (
                float(getattr(item, "vision", 0.0)) * 0.4
                + float(getattr(item, "passing", 0.0)) * 0.4
                + float(getattr(item, "positioning", 0.0)) * 0.2
            ),
        )
        old_position = player.match_position
        apply_match_position(player, "CAM")
        squad.__dict__["_manager_role_change"] = {
            "player": player.full_name,
            "from_position": old_position,
        }
        description = (
            f"{manager.get('full_name', 'The manager')} moves {player.full_name} "
            f"from {old_position} into a more advanced CAM role. Their vision "
            f"({player.vision:.1f}) and passing ({player.passing:.1f}) make them "
            "the team's best option to create chances between the lines."
        )
        tactical_snapshot = cls._record_tactical_snapshot(match, squad, manager, minute)
        match.timeline.append(
            Timeline(
                min=round(minute, 1),
                commentary=description,
                manager_event={
                    "manager_name": manager.get("full_name", "The manager"),
                    "manager_image": manager.get("image", ""),
                    "club": manager.get("club", ""),
                    "reason_type": "tactical",
                    "event_type": "POSITION_CHANGE",
                    "instruction": instruction,
                    "title": "Midfield role change",
                    "description": description,
                    "tactical_snapshot": tactical_snapshot,
                },
            )
        )

    @staticmethod
    def _risk_appetite(manager, assessment=None):
        """Estimate how willing this manager is to accept tactical risk."""
        awareness = max(0.0, min(10.0, float(manager.get("tactical_awareness", 5.0))))
        influence = max(0.0, min(10.0, float(manager.get("influence", 5.0))))
        game_management = max(0.0, min(10.0, float(manager.get("game_management", 5.0))))
        risk = (awareness * 0.45 + influence * 0.35 + game_management * 0.20) / 10.0
        assessment = assessment or {}
        if (
            float(assessment.get("strength_gap", 0.0)) <= -0.55
            and float(assessment.get("counter_outlet_strength", 0.0)) >= 5.8
        ):
            # A capable manager with a genuine counter-attacking outlet may
            # choose to challenge a stronger side rather than automatically retreat.
            risk += 0.08
        return max(0.0, min(1.0, risk))

    @classmethod
    def _choose_instruction(
        cls, score_difference, minute, game_management, awareness, performance,
        risk_appetite=0.0, pre_match_assessment=None,
    ):
        attacking_minute = 62.0 - (game_management * 0.8)
        protecting_minute = 76.0 - (game_management * 0.6)
        assessment = pre_match_assessment or {}
        strength_gap = float(assessment.get("strength_gap", 0.0))
        counter_outlet = float(assessment.get("counter_outlet_strength", 0.0))

        # A tactically capable manager with a usable attacking outlet can
        # deliberately challenge a stronger opponent before desperation time.
        if (
            risk_appetite >= 0.70 and awareness >= 6.0 and minute >= 40
            and score_difference <= 0 and strength_gap <= -0.55
            and counter_outlet >= 5.8
        ):
            return "attacking", "Taking the game to the opposition", (
                "The manager recognises that sitting deep is allowing the stronger "
                "opposition to dictate the match. With enough pace and quality to "
                "threaten on the break, the team takes a more ambitious approach, "
                "pressing higher and committing runners into attacking spaces."
            )

        if score_difference < 0 and minute >= attacking_minute:
            return "attacking", "Pushing for a goal", (
                "The manager asks the team to take more attacking risks and find quicker routes into the final third."
            )
        if score_difference > 0 and minute >= protecting_minute:
            return "protect_lead", "Protecting the lead", (
                "The manager asks the team to keep the ball more carefully and reduce unnecessary attacking risks."
            )

        if performance:
            own = performance["own"]
            opposition = performance["opponent"]
            if own["crosses"] >= 3 and performance["cross_rate"] < 0.35 and awareness >= 5.0:
                return "central_play", "Switching play inside", (
                    "The manager sees the wide deliveries breaking down and asks the team to work the ball through central areas instead."
                )
            if (
                own["passes"] >= 5
                and performance["pass_rate"] < 0.55
                and opposition["chances"] >= own["chances"] + 1
                and awareness >= 6.0
            ):
                return "protect_lead", "Regaining control", (
                    "The manager sees the team losing the ball too cheaply and asks them to keep possession more safely while they regain control."
                )
            if (
                own["chances"] >= 2
                and own["shots"] == 0
                and score_difference <= 0
                and awareness >= 5.0
            ):
                return "attacking", "Turning pressure into shots", (
                    "The team is creating openings without testing the goalkeeper, so the manager asks players to attack the box more decisively."
                )
            if (
                opposition["shots"] >= own["shots"] + 2
                and score_difference == 0
                and awareness >= 6.0
            ):
                return "protect_lead", "Shoring up the midfield", (
                    "The opposition is getting too many attempts away, so the manager asks the team to become more compact and protect the space in front of the defence."
                )

        if minute >= 55 and awareness >= 4.0:
            return "creative", "Looking for more creativity", (
                "The manager asks the team to be more ambitious with forward passing and look for runners between the lines."
            )
        return "balanced", "", ""


    @classmethod
    def _apply_defensive_setup(
        cls, squad, match, manager, score_difference, minute, performance,
        strength, risk_appetite=0.0,
    ):
        """Set a pressing/block profile and expose its trade-offs to defensive duels."""
        manager_awareness = max(0.0, min(10.0, float(manager.get("tactical_awareness", 5.0))))
        game_management = max(0.0, min(10.0, float(manager.get("game_management", 5.0))))
        parks_the_bus = (
            score_difference >= 2
            and minute >= 78
            and manager_awareness >= 5.5
            and game_management >= 6.5
        )

        if parks_the_bus:
            pressing, line, label = 0.05, -0.95, "Parking the bus"
            explanation = (
                "With a two-goal cushion late in the match, the manager orders a deep, "
                "narrow defensive shell. The forwards drop into their own half, the "
                "midfield screens the space in front of the defence, and the team "
                "prioritises protecting its lead."
            )
        elif score_difference < 0 and minute >= 55:
            pressing, line, label = 0.75, 0.65, "High press and high line"
            explanation = (
                "The side is chasing the game, so the manager pushes the press higher "
                "and squeezes the pitch. This can force hurried passes, but leaves more "
                "space behind the defence for through balls."
            )
        elif (
            risk_appetite >= 0.72 and manager_awareness >= 6.0
            and minute >= 40 and score_difference <= 0
        ):
            pressing, line, label = 0.62, 0.42, "Daring high press"
            explanation = (
                "The manager chooses to challenge the opposition higher up the pitch, "
                "committing more players to the press and keeping the defensive line "
                "brave. This can win the ball closer to goal, but leaves space behind "
                "the defence if the opposition plays through the pressure."
            )
        elif score_difference > 0 and minute >= 65:
            pressing, line, label = -0.25, -0.55, "Compact low block"
            explanation = (
                "The side is protecting its lead, so the manager drops the defensive line "
                "and reduces the press. This protects space behind the defence, but gives "
                "the opposition more time to build attacks."
            )
        elif performance and (
            performance["opponent"]["passes"] >= 6
            and performance["opponent"]["completed_passes"] >= 5
        ):
            pressing, line, label = 0.55, 0.15, "More aggressive pressing"
            explanation = (
                "The opposition is circulating the ball too comfortably, so the manager "
                "asks the team to press passing options more aggressively. The extra pressure "
                "can disrupt possession, but committing defenders higher leaves space to play through if the press is bypassed."
            )
        else:
            pressing, line, label = 0.15, 0.0, "Balanced defensive block"
            explanation = (
                "The manager keeps a balanced defensive block, preserving the team's shape "
                "without committing too many players forward."
            )

        profile = {
            "pressing": round(pressing * strength, 2),
            "line_risk": round(line, 2),
            "label": label,
            "identity": "park_the_bus" if parks_the_bus else None,
        }
        previous = squad.__dict__.get("_manager_defensive_profile")
        squad.__dict__["_manager_defensive_profile"] = profile

        for player in cls._players(squad):
            player.__dict__["manager_pressing_bonus"] = profile["pressing"]
            player.__dict__["manager_line_risk"] = profile["line_risk"]

        if previous and previous.get("label") == label:
            return

        description = explanation
        tactical_snapshot = cls._record_tactical_snapshot(match, squad, manager, minute)
        match.timeline.append(
            Timeline(
                min=round(minute, 1),
                commentary=description,
                manager_event={
                    "manager_name": manager.get("full_name", "The manager"),
                    "manager_image": manager.get("image", ""),
                    "club": manager.get("club", ""),
                    "reason_type": "tactical",
                    "event_type": "DEFENSIVE_SHAPE",
                    "instruction": label.lower().replace(" ", "_"),
                    "title": label,
                    "description": description,
                    "tactical_snapshot": tactical_snapshot,
                },
            )
        )

    @staticmethod
    def _formation_event(match, manager, squad, minute, instruction, title, description):
        tactical_snapshot = ManagerDecisionEngine._record_tactical_snapshot(match, squad, manager, minute)
        match.timeline.append(
            Timeline(
                min=round(minute, 1),
                commentary=description,
                manager_event={
                    "manager_name": manager.get("full_name", "The manager"),
                    "manager_image": manager.get("image", ""),
                    "club": manager.get("club", ""),
                    "reason_type": "tactical",
                    "event_type": "FORMATION_CHANGE",
                    "instruction": instruction,
                    "title": title,
                    "description": description,
                    "tactical_snapshot": tactical_snapshot,
                },
            )
        )

    @classmethod
    def _apply_formation(cls, squad, match, manager, instruction, awareness, minute):
        """Apply a reversible 4-2-3-1 shift to 4-3-3 or 4-4-2 starting shapes."""
        active = cls._players(squad)
        current_shape = squad.__dict__.get("_manager_formation")
        starting_shape = str(manager.get("formation", ""))

        if (
            instruction == "attacking"
            and starting_shape in ("433", "442")
            and not current_shape
            and awareness >= 6.0
        ):
            attack = list(squad.attack)
            midfield = list(squad.midfield)

            if starting_shape == "433":
                wide = {
                    str(getattr(player, "match_position", "")).upper(): player
                    for player in attack
                    if str(getattr(player, "match_position", "")).upper() in ("LW", "RW")
                }
                strikers = [
                    player for player in attack
                    if str(getattr(player, "match_position", "")).upper() in ("ST", "LS", "RS")
                ]
                if len(wide) != 2 or not strikers or len(midfield) != 3 or len(squad.defence) != 4:
                    return

                creator = max(
                    midfield,
                    key=lambda player: (
                        float(getattr(player, "vision", 0.0)) * 0.4
                        + float(getattr(player, "passing", 0.0)) * 0.4
                        + float(getattr(player, "positioning", 0.0)) * 0.2
                    ),
                )
                pivots = [player for player in midfield if player is not creator]
                left_winger, right_winger = wide["LW"], wide["RW"]
                striker = max(
                    strikers,
                    key=lambda player: float(getattr(player, "shooting", 0.0))
                    + float(getattr(player, "finishing", 0.0))
                    + float(getattr(player, "positioning", 0.0)),
                )
            else:
                wide = {
                    str(getattr(player, "match_position", "")).upper(): player
                    for player in midfield
                    if str(getattr(player, "match_position", "")).upper() in ("LM", "RM")
                }
                central = [
                    player for player in midfield
                    if str(getattr(player, "match_position", "")).upper()
                    not in ("LM", "RM")
                ]
                if len(wide) != 2 or len(central) != 2 or len(attack) != 2 or len(squad.defence) != 4:
                    return

                striker = max(
                    attack,
                    key=lambda player: float(getattr(player, "shooting", 0.0))
                    + float(getattr(player, "finishing", 0.0))
                    + float(getattr(player, "positioning", 0.0)),
                )
                creator = next(player for player in attack if player is not striker)
                pivots = central
                left_winger, right_winger = wide["LM"], wide["RM"]

            for group_name in ("attack", "midfield", "defence"):
                for player in getattr(squad, group_name):
                    player.__dict__["manager_base_group"] = group_name
                    player.__dict__["manager_base_position"] = player.match_position
            squad.__dict__["_manager_base_formation"] = starting_shape

            pivots.sort(
                key=lambda player: (
                    float(getattr(player, "interceptions", 0.0)) * 0.35
                    + float(getattr(player, "tackling", 0.0)) * 0.30
                    + float(getattr(player, "positioning", 0.0)) * 0.20
                    + float(getattr(player, "passing", 0.0)) * 0.15
                ),
                reverse=True,
            )
            apply_match_position(creator, "CAM")
            apply_match_position(pivots[0], "LCDM")
            apply_match_position(pivots[1], "RCDM")
            apply_match_position(left_winger, "LM")
            apply_match_position(right_winger, "RM")
            squad.attack[:] = [striker]
            squad.midfield[:] = [
                pivots[0], creator, pivots[1], left_winger, right_winger
            ]
            squad.__dict__["_manager_formation"] = "4231"

            old_label = "4-3-3" if starting_shape == "433" else "4-4-2"
            description = (
                f"{manager.get('full_name', 'The manager')} changes the shape "
                f"from {old_label} to 4-2-3-1. The wide players move into midfield, "
                f"{creator.full_name} takes the number 10 role, and "
                f"{pivots[0].full_name} and {pivots[1].full_name} form a double pivot. "
                "The change adds central support behind the striker while keeping "
                "the existing back four in place."
            )
            cls._formation_event(
                match, manager, squad, minute, "attacking", "Switching to 4-2-3-1", description
            )
            return

        if instruction == "protect_lead" and current_shape == "4231":
            restored = {"attack": [], "midfield": [], "defence": []}
            for player in active:
                group = player.__dict__.get("manager_base_group")
                position = player.__dict__.get("manager_base_position")
                if group in restored:
                    apply_match_position(player, position)
                    restored[group].append(player)

            if all(restored.values()):
                squad.attack[:] = restored["attack"]
                squad.midfield[:] = restored["midfield"]
                squad.defence[:] = restored["defence"]
                original_shape = squad.__dict__.pop("_manager_base_formation", "433")
                squad.__dict__.pop("_manager_formation", None)
                for player in active:
                    player.__dict__.pop("manager_base_group", None)
                    player.__dict__.pop("manager_base_position", None)

                original_label = "4-4-2" if original_shape == "442" else "4-3-3"
                description = (
                    f"{manager.get('full_name', 'The manager')} restores the "
                    f"side's original {original_label} shape while protecting the lead. "
                    "The wide players return to their starting roles and the midfield "
                    "returns to its original structure."
                )
                cls._formation_event(
                    match, manager, squad, minute, "protect_lead",
                    f"Restoring the {original_label}", description
                )


    @staticmethod
    def _attribute(player, name):
        try:
            return max(0.0, min(10.0, effective_attribute(player, name)))
        except (TypeError, ValueError):
            return 0.0

    @classmethod
    def _role_suitability(cls, player, role):
        weights = {
            "ball_playing_defender": {"passing": .25, "vision": .20, "control": .15, "positioning": .15, "interceptions": .10, "composure": .10, "speed": .05},
            "no_nonsense_centre_back": {"tackling": .30, "interceptions": .25, "positioning": .20, "physicality": .15, "heading": .10},
            "deep_lying_playmaker": {"passing": .30, "vision": .30, "control": .15, "positioning": .15, "interceptions": .10},
            "box_to_box_midfielder": {"stamina": .25, "speed": .15, "passing": .20, "tackling": .15, "positioning": .15, "physicality": .10},
            "inside_forward": {"dribbling": .25, "finishing": .25, "speed": .20, "shooting": .15, "control": .15},
            "target_forward": {"physicality": .25, "heading": .25, "finishing": .20, "positioning": .15, "control": .15},
            "sweeper_keeper": {"gk": .35, "passing": .20, "vision": .15, "speed": .15, "positioning": .15},
            "attacking_fullback": {"stamina": .25, "speed": .20, "crossing": .25, "positioning": .15, "dribbling": .15},
            "underlapping_fullback": {"stamina": .20, "speed": .20, "dribbling": .20, "passing": .20, "positioning": .20},
            "inverted_fullback": {"passing": .25, "vision": .20, "control": .20, "positioning": .20, "interceptions": .15},
            "defensive_fullback": {"tackling": .25, "interceptions": .20, "positioning": .25, "stamina": .10, "physicality": .10, "speed": .10},
        }
        return sum(cls._attribute(player, key) * weight for key, weight in weights[role].items())


    @classmethod
    def _assign_fullback_roles(cls, squad, instructions, threshold):
        """Choose complementary fullback roles rather than pushing both forward by default."""
        fullbacks = [
            player for player in getattr(squad, "defence", [])
            if str(getattr(player, "match_position", "") or getattr(player, "position", "")).upper()
            in ("LB", "RB", "LWB", "RWB")
        ]
        if not fullbacks:
            return

        identity = getattr(getattr(squad, "tactics", None), "identity", "balanced")
        if identity == "park_the_bus":
            for player in fullbacks:
                role = max(
                    ("defensive_fullback", "inverted_fullback"),
                    key=lambda candidate: cls._role_suitability(player, candidate),
                )
                if cls._role_suitability(player, role) >= threshold:
                    instructions[str(getattr(player, "id", ""))] = {
                        "role": role,
                        "pressing": "standard",
                        "attacking_movement": "balanced",
                        "defensive_duty": "stay_back",
                    }
            return

        if identity in ("counter_attack", "explosive_counter"):
            for player in fullbacks:
                role = max(
                    ("attacking_fullback", "underlapping_fullback"),
                    key=lambda candidate: cls._role_suitability(player, candidate),
                )
                score = cls._role_suitability(player, role)
                stamina = cls._attribute(player, "stamina")
                if score >= threshold and stamina >= 5.5:
                    instructions[str(getattr(player, "id", ""))] = {
                        "role": role,
                        "pressing": "press_more" if stamina >= 7.5 else "standard",
                        "attacking_movement": "balanced",
                        "defensive_duty": "join_attack" if identity == "explosive_counter" else "balanced",
                    }
            return

        # One fullback is the primary attacking outlet. The opposite side
        # balances that run by stepping into midfield or holding the back line.
        attacking_options = []
        for player in fullbacks:
            position = str(getattr(player, "match_position", "") or getattr(player, "position", "")).upper()
            winger_position = "RW" if position in ("RB", "RWB") else "LW"
            winger = next(
                (
                    item for item in getattr(squad, "attack", [])
                    if str(getattr(item, "match_position", "") or getattr(item, "position", "")).upper()
                    in (winger_position, "RM" if winger_position == "RW" else "LM")
                ),
                None,
            )
            winger_instruction = instructions.get(str(getattr(winger, "id", ""))) if winger else None
            winger_role = (
                winger_instruction.get("role", "none")
                if isinstance(winger_instruction, dict)
                else getattr(winger_instruction, "role", "none")
            )
            preferred_role = (
                "attacking_fullback"
                if winger_role == "inside_forward"
                else max(
                    ("attacking_fullback", "underlapping_fullback"),
                    key=lambda role: cls._role_suitability(player, role),
                )
            )
            attacking_options.append((
                player,
                preferred_role,
                cls._role_suitability(player, preferred_role),
            ))

        attacking, attacking_role, attacking_score = max(
            attacking_options, key=lambda item: item[2]
        )
        if attacking_score >= threshold:
            instructions[str(getattr(attacking, "id", ""))] = {
                "role": attacking_role,
                "pressing": "press_more" if cls._attribute(attacking, "stamina") >= 7.5 else "standard",
                "attacking_movement": "balanced",
                "defensive_duty": (
                    "join_attack" if attacking_role == "attacking_fullback" else "balanced"
                ),
            }

        supporting = [player for player in fullbacks if player is not attacking]
        if supporting:
            balancing_player = max(
                supporting,
                key=lambda player: max(
                    cls._role_suitability(player, "inverted_fullback"),
                    cls._role_suitability(player, "defensive_fullback"),
                ),
            )
            inverted_score = cls._role_suitability(balancing_player, "inverted_fullback")
            defensive_score = cls._role_suitability(balancing_player, "defensive_fullback")
            balancing_role = (
                "inverted_fullback"
                if inverted_score >= defensive_score
                else "defensive_fullback"
            )
            if max(inverted_score, defensive_score) >= threshold:
                instructions[str(getattr(balancing_player, "id", ""))] = {
                    "role": balancing_role,
                    "pressing": "standard",
                    "attacking_movement": "balanced",
                    "defensive_duty": "stay_back",
                }

    @classmethod
    def prepare(cls, squad):
        """Assign specialist roles automatically before kickoff."""
        if squad.__dict__.get("_manager_roles_prepared"):
            return
        manager = getattr(squad, "manager", {}) or {}
        if not manager:
            squad.__dict__["_manager_roles_prepared"] = True
            return
        awareness = max(0.0, min(10.0, float(manager.get("tactical_awareness", 5.0))))
        development = max(0.0, min(10.0, float(manager.get("player_development", 5.0))))
        game_management = max(0.0, min(10.0, float(manager.get("game_management", 5.0))))
        expertise = awareness * .55 + development * .25 + game_management * .20
        threshold = 7.2 - (expertise * .22)
        instructions = {}
        role_groups = {
            "goalkeeper": [("sweeper_keeper", ("GK",))],
            "defence": [("ball_playing_defender", ("CB", "LCB", "RCB")), ("no_nonsense_centre_back", ("CB", "LCB", "RCB"))],
            "midfield": [("deep_lying_playmaker", ("CM", "LCM", "RCM", "CDM", "LCDM", "RCDM", "CAM")), ("box_to_box_midfielder", ("CM", "LCM", "RCM"))],
            "attack": [("inside_forward", ("LW", "RW", "LM", "RM", "LAM", "RAM")), ("target_forward", ("ST", "LS", "RS"))],
            # Prepare substitutes too, so a player entering later already has
            # a role selected for their natural position and attributes.
            "subs": [
                ("sweeper_keeper", ("GK",)),
                ("ball_playing_defender", ("CB", "LCB", "RCB")),
                ("no_nonsense_centre_back", ("CB", "LCB", "RCB")),
                ("deep_lying_playmaker", ("CM", "LCM", "RCM", "CDM", "LCDM", "RCDM", "CAM")),
                ("box_to_box_midfielder", ("CM", "LCM", "RCM")),
                ("inside_forward", ("LW", "RW", "LM", "RM", "LAM", "RAM")),
                ("target_forward", ("ST", "LS", "RS")),
                ("attacking_fullback", ("LB", "RB", "LWB", "RWB")),
                ("underlapping_fullback", ("LB", "RB", "LWB", "RWB")),
                ("inverted_fullback", ("LB", "RB", "LWB", "RWB")),
                ("defensive_fullback", ("LB", "RB", "LWB", "RWB")),
            ],
        }
        movements = {
            "ball_playing_defender": ("balanced", "stay_back"),
            "no_nonsense_centre_back": ("balanced", "stay_back"),
            "deep_lying_playmaker": ("roam", "balanced"),
            "box_to_box_midfielder": ("get_forward", "balanced"),
            "inside_forward": ("cut_inside", "balanced"),
            "target_forward": ("balanced", "balanced"),
            "sweeper_keeper": ("balanced", "balanced"),
            "attacking_fullback": ("balanced", "join_attack"),
            "underlapping_fullback": ("balanced", "balanced"),
            "inverted_fullback": ("balanced", "stay_back"),
            "defensive_fullback": ("balanced", "stay_back"),
        }
        for group, options in role_groups.items():
            for player in getattr(squad, group, []):
                position = str(getattr(player, "match_position", "") or getattr(player, "position", "")).upper()
                candidates = [(role, cls._role_suitability(player, role)) for role, positions in options if position in positions]
                if not candidates:
                    continue
                identity = getattr(getattr(squad, "tactics", None), "identity", "balanced")
                if group == "defence" and identity == "park_the_bus":
                    candidates = [
                        (role, score + (0.45 if role == "no_nonsense_centre_back" else -0.10))
                        for role, score in candidates
                    ]
                elif group == "defence" and identity in ("counter_attack", "explosive_counter"):
                    candidates = [
                        (role, score + (0.30 if role == "ball_playing_defender" else 0.0))
                        for role, score in candidates
                    ]
                role, score = max(candidates, key=lambda item: item[1])
                if score < threshold:
                    continue
                attacking_movement, defensive_duty = movements[role]
                pressing = "press_more" if (
                    cls._attribute(player, "stamina") >= 7.5
                    and cls._attribute(player, "positioning") >= 6.0
                    and expertise >= 5.5
                ) else "standard"
                instructions[str(getattr(player, "id", ""))] = {
                    "role": role,
                    "pressing": pressing,
                    "attacking_movement": attacking_movement,
                    "defensive_duty": defensive_duty,
                }
        cls._assign_fullback_roles(squad, instructions, threshold)
        squad.tactics.player_instructions = {
            player_id: PlayerTacticalInstructions(**instruction)
            for player_id, instruction in instructions.items()
        }
        squad.__dict__["_manager_roles_prepared"] = True

    @classmethod
    def _adapt_roles_to_match_state(cls, squad, match, manager, score_difference, minute, awareness):
        if awareness < 5.0:
            return
        instructions = squad.tactics.player_instructions
        changes = []
        if score_difference < 0 and minute >= 65:
            candidates = [p for p in squad.attack if str(getattr(p, "match_position", "")).upper() in ("ST", "LS", "RS")]
            if candidates:
                player = max(candidates, key=lambda p: cls._role_suitability(p, "target_forward"))
                current = instructions.get(str(player.id))
                if current is None:
                    current = PlayerTacticalInstructions()
                    instructions[str(player.id)] = current
                if current.role != "target_forward":
                    current.role = "target_forward"
                    current.attacking_movement = "get_forward"
                    changes.append(f"{player.full_name} is now being used as a Target Forward")
        elif score_difference > 0 and minute >= 70:
            candidates = [p for p in squad.midfield if str(getattr(p, "match_position", "")).upper() in ("CM", "LCM", "RCM", "CDM", "LCDM", "RCDM")]
            if candidates:
                player = max(candidates, key=lambda p: cls._role_suitability(p, "deep_lying_playmaker"))
                current = instructions.get(str(player.id))
                if current is None:
                    current = PlayerTacticalInstructions()
                    instructions[str(player.id)] = current
                if current.role != "deep_lying_playmaker":
                    current.role = "deep_lying_playmaker"
                    current.attacking_movement = "balanced"
                    current.defensive_duty = "stay_back"
                    changes.append(f"{player.full_name} is dropping into a Deep-Lying Playmaker role")
        # Fullback roles respond to the game state too. When chasing, use the
        # best available runner as an extra outlet; when protecting a lead,
        # restore the advanced fullback to a more conservative role.
        fullbacks = [
            player for player in getattr(squad, "defence", [])
            if str(getattr(player, "match_position", "") or getattr(player, "position", "")).upper()
            in ("LB", "RB", "LWB", "RWB")
        ]
        if score_difference < 0 and minute >= 65 and fullbacks:
            runner = max(fullbacks, key=lambda player: cls._role_suitability(player, "attacking_fullback"))
            current = instructions.get(str(runner.id))
            if current is None:
                current = PlayerTacticalInstructions()
                instructions[str(runner.id)] = current
            if current.role != "attacking_fullback":
                current.role = "attacking_fullback"
                current.attacking_movement = "balanced"
                current.defensive_duty = "join_attack"
                changes.append(f"{runner.full_name} is pushing forward as an attacking fullback")
        elif score_difference > 0 and minute >= 70:
            advanced = [
                player for player in fullbacks
                if getattr(instructions.get(str(player.id)), "role", "none") == "attacking_fullback"
            ]
            if advanced:
                player = max(advanced, key=lambda item: cls._role_suitability(item, "defensive_fullback"))
                current = instructions[str(player.id)]
                safer_role = (
                    "inverted_fullback"
                    if cls._role_suitability(player, "inverted_fullback")
                    >= cls._role_suitability(player, "defensive_fullback")
                    else "defensive_fullback"
                )
                current.role = safer_role
                current.attacking_movement = "balanced"
                current.defensive_duty = "stay_back"
                changes.append(f"{player.full_name} is holding a more conservative fullback position")

        if not changes:
            return
        situation = "chasing the game" if score_difference < 0 else "protecting its lead"
        description = (
            f"{manager.get('full_name', 'The manager')} adjusts player roles because the team is {situation}: "
            + "; ".join(changes) + "."
        )
        snapshot = cls._record_tactical_snapshot(match, squad, manager, minute)
        match.timeline.append(Timeline(
            min=round(minute, 1), commentary=description,
            manager_event={
                "manager_name": manager.get("full_name", "The manager"),
                "manager_image": manager.get("image", ""),
                "club": manager.get("club", ""),
                "reason_type": "tactical",
                "event_type": "POSITION_CHANGE",
                "title": "Manager adjusts player roles",
                "description": description,
                "tactical_snapshot": snapshot,
            },
        ))

    @classmethod
    def review(cls, squad: Squad, opponent: Squad, match: Match, minute: float):
        manager = getattr(squad, "manager", {}) or {}
        # A career manager owns their tactical decisions and substitutions.
        # The AI continues to manage the opposing side normally.
        if getattr(squad, "human_manager_controlled", False):
            return
        if not manager:
            return
        last_review = float(squad.__dict__.get("_manager_last_review_minute", 0.0))
        if minute < 35 or minute - last_review < cls.REVIEW_INTERVAL:
            return

        squad.__dict__["_manager_last_review_minute"] = minute
        awareness = max(0.0, min(10.0, float(manager.get("tactical_awareness", 5.0))))
        game_management = max(0.0, min(10.0, float(manager.get("game_management", 5.0))))
        influence = max(0.0, min(10.0, float(manager.get("influence", 5.0))))
        score_difference = cls._score_difference(squad, match)
        assessment = squad.__dict__.get("_manager_pre_match_assessment", {}) or {}
        risk_appetite = cls._risk_appetite(manager, assessment)
        squad.__dict__["_manager_attacking_risk"] = risk_appetite
        cls._adapt_roles_to_match_state(squad, match, manager, score_difference, minute, awareness)
        performance = cls._recent_performance(squad, opponent, match)
        instruction, title, description = cls._choose_instruction(
            score_difference, minute, game_management, awareness, performance,
            risk_appetite=risk_appetite, pre_match_assessment=assessment,
        )

        squad.__dict__["tactical_strength"] = 0.75 + (influence * 0.05)
        cls._apply_formation(squad, match, manager, instruction, awareness, minute)
        cls._apply_defensive_setup(
            squad, match, manager, score_difference, minute, performance,
            squad.__dict__["tactical_strength"], risk_appetite=risk_appetite,
        )
        current = squad.__dict__.get("tactical_instruction", "balanced")
        if instruction == current:
            return

        squad.__dict__["tactical_instruction"] = instruction
        cls._adjust_midfield_role(squad, match, manager, instruction, awareness, minute)
        if not title:
            return

        struggling = cls._struggling_player(squad)
        if struggling and (
            float(getattr(struggling, "form_stat", 6.5)) < 5.5
            or float(getattr(struggling, "stamina", 5.0)) < 3.0
        ):
            description += (
                f" {struggling.full_name} is also showing signs of struggling "
                f"(form {struggling.form_stat:.1f}, stamina {struggling.stamina:.1f}), "
                "so the manager will need to consider a change."
            )

        tactical_snapshot = cls._record_tactical_snapshot(match, squad, manager, minute)
        match.timeline.append(
            Timeline(
                min=round(minute, 1),
                commentary=description,
                manager_event={
                    "manager_name": manager.get("full_name", "The manager"),
                    "manager_image": manager.get("image", ""),
                    "club": manager.get("club", ""),
                    "reason_type": "tactical",
                    "event_type": "TACTICAL_INSTRUCTION",
                    "instruction": instruction,
                    "title": title,
                    "description": description,
                    "tactical_snapshot": tactical_snapshot,
                },
            )
        )
