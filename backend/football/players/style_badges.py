"""Attribute-based player style badges shared by squad and match responses."""


def build_style_badges(*, speed, dribbling, vision, passing):
    """Return badges earned from the player's underlying attribute ratings."""
    def rating(value):
        try:
            return round(float(value), 1)
        except (TypeError, ValueError):
            return 0.0

    speed_rating = rating(speed)
    dribbling_rating = rating(dribbling)
    vision_rating = rating(vision)
    passing_rating = rating(passing)

    carrier_average = (speed_rating + dribbling_rating + vision_rating) / 3
    playmaker_average = (vision_rating + passing_rating) / 2
    carrier_rating = round(carrier_average, 1)
    playmaker_rating = round(playmaker_average, 1)

    badges = []
    if carrier_average >= 8.3:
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
    if playmaker_average >= 8.6:
        badges.append({
            "name": "Playmaker",
            "rating": playmaker_rating,
            "attributes": ["Vision", "Passing"],
        })
    return badges
