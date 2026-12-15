import random


def adjudicate_missed_tackle(defender, attacker, timeline, minute):
    """
    Decide whether a beaten defender commits a foul and whether it merits a card.

    Tackling, positioning and current stamina influence mistiming. Cards are
    deliberately uncommon; a second yellow in the same match is an automatic
    dismissal, while a straight red is reserved for rare dangerous challenges.
    """
    tackling = max(0.0, min(10.0, float(getattr(defender, "tackling", 5.0))))
    positioning = max(0.0, min(10.0, float(getattr(defender, "positioning", 5.0))))
    stamina = max(0.0, min(10.0, float(getattr(defender, "stamina", 5.0))))
    physicality = max(0.0, min(10.0, float(getattr(defender, "physicality", 5.0))))

    challenge_quality = (tackling * 0.55) + (positioning * 0.30) + (stamina * 0.15)
    foul_chance = max(0.035, min(0.19, 0.055 + ((6.5 - challenge_quality) * 0.022)))
    if random.random() >= foul_chance:
        return None

    defender.__dict__["fouls_committed"] = int(getattr(defender, "fouls_committed", 0)) + 1
    yellow_count = int(getattr(defender, "yellow_cards", 0))
    second_yellow = yellow_count >= 1

    dangerous_challenge_chance = min(
        0.035,
        0.004 + (max(0.0, 5.0 - tackling) * 0.004)
        + (max(0.0, physicality - 7.0) * 0.001),
    )
    straight_red = not second_yellow and random.random() < dangerous_challenge_chance
    card = None

    if second_yellow or straight_red:
        card = "red"
        if second_yellow:
            defender.__dict__["yellow_cards"] = yellow_count + 1
        defender.__dict__["red_card"] = True
        defender.__dict__["sent_off"] = True
        reason = "a second yellow card" if second_yellow else "a dangerous, mistimed challenge"
        event_type = "RED_CARD"
        commentary = (
            f"{defender.full_name} is sent off after {reason}. "
            f"{attacker.full_name} was fouled."
        )
    else:
        # A foul is not automatically a booking. Referees issue yellows for
        # reckless or tactical fouls, with lower discipline increasing risk.
        yellow_chance = max(0.12, min(0.42, 0.22 + ((5.5 - tackling) * 0.025)))
        if random.random() < yellow_chance:
            card = "yellow"
            defender.__dict__["yellow_cards"] = yellow_count + 1
            reason = "a mistimed challenge"
            event_type = "YELLOW_CARD"
            commentary = (
                f"Yellow card for {defender.full_name} after a mistimed challenge "
                f"on {attacker.full_name}."
            )
        else:
            reason = "a mistimed challenge"
            event_type = "FOUL"
            commentary = f"Foul by {defender.full_name} on {attacker.full_name}."

    event = {
        "event_type": event_type,
        "card": card,
        "player_name": defender.full_name,
        "club": str(getattr(defender, "club", "")),
        "victim_name": attacker.full_name,
        "reason": reason,
    }
    from game.schema.match_schema import Timeline

    timeline.timeline.append(
        Timeline(
            min=round(minute, 1),
            commentary=commentary,
            player=defender,
            disciplinary_event=event,
        )
    )
    return event
