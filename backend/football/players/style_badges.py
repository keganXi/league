"""Attribute-based player style badges shared by squad and match responses."""


def build_style_badges(*, speed, dribbling, vision, passing, positioning=None, interceptions=None, tackling=None, physicality=None, position=None):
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
    positioning_rating = rating(positioning)
    interceptions_rating = rating(interceptions)
    tackling_rating = rating(tackling)
    physicality_rating = rating(physicality)

    carrier_average = (speed_rating + dribbling_rating + vision_rating) / 3
    playmaker_average = (vision_rating + passing_rating) / 2
    destroyer_average = (physicality_rating + tackling_rating) / 2
    ball_playing_cb_average = (passing_rating + vision_rating) / 2
    ball_winner_average = (
        positioning_rating + interceptions_rating + tackling_rating + speed_rating
    ) / 4

    badges = []
    if position in {"CB", "RCB", "LCB"} and ball_playing_cb_average >= 7.5:
        badges.append({
            "name": "Ball Playing CB",
            "rating": round(ball_playing_cb_average, 1),
            "attributes": ["Passing", "Vision"],
        })
    if carrier_average >= 8.3:
        badges.append({
            "name": "Carrier",
            "rating": round(carrier_average, 1),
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
            "rating": round(playmaker_average, 1),
            "attributes": ["Vision", "Passing"],
        })
    if destroyer_average >= 8.3:
        badges.append({
            "name": "Destroyer",
            "rating": round(destroyer_average, 1),
            "attributes": ["Physicality", "Tackling"],
        })
    if ball_winner_average >= 8.3:
        badges.append({
            "name": "Ball Winner",
            "rating": round(ball_winner_average, 1),
            "attributes": ["Positioning", "Interceptions", "Tackling", "Speed"],
        })
    return badges
