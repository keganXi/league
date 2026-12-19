"""Attribute-based player style badges shared by squad and match responses."""


def build_style_badges(*, speed, dribbling, vision, passing):
    """Return badges earned from the player's underlying attribute ratings."""
    def rating(value):
        try:
            return float(value)
        except (TypeError, ValueError):
            return 0.0

    speed_rating = rating(speed)
    dribbling_rating = rating(dribbling)
    vision_rating = rating(vision)
    passing_rating = rating(passing)

    carrier_rating = round(
        (speed_rating + dribbling_rating + vision_rating) / 3, 1
    )
    playmaker_rating = round((vision_rating + passing_rating) / 2, 1)

    badges = []
    if carrier_rating >= 8.3:
        badges.append({
            "name": "Carrier",
            "rating": carrier_rating,
            "attributes": ["Speed", "Dribbling", "Vision"],
        })
    if dribbling_rating >= 8.4:
        badges.append({
            "name": "Dribbler",
            "rating": round(dribbling_rating, 1),
            "attributes": ["Dribbling"],
        })
    if playmaker_rating >= 8.6:
        badges.append({
            "name": "Playmaker",
            "rating": playmaker_rating,
            "attributes": ["Vision", "Passing"],
        })
    return badges
