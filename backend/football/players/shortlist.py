from django.db import transaction
from django.db.models import Q
from clubs.models import Club
from news.models import News
from players.models import Player, Shortlist
from utilities.utils import season_year

POSITION_GROUPS = {
    "GK": ("GK",), "LB": ("LB", "LWB"), "RB": ("RB", "RWB"),
    "CB": ("CB", "LCB", "RCB"), "CDM": ("CDM", "LCDM", "RCDM"),
    "CM": ("CM", "LCM", "RCM"), "CAM": ("CAM", "LAM", "RAM"),
    "LW": ("LW", "LM"), "RW": ("RW", "RM"), "ST": ("ST", "LS", "RS"),
}
BANDS = ((4.5, 7.8, 8.6), (4.0, 7.4, 7.95), (3.5, 7.0, 7.7), (0, 6.7, 7.45))


class ShortlistPlayers:
    def run(self, gameweek=None):
        season = season_year()
        season_label = f"{season['start']}/{season['end']}"
        prefix = f"Scouting update — GW {gameweek}:"
        if gameweek is not None and News.objects.filter(
            news_type="TRANSFERS", season=season_label, title__startswith=prefix
        ).exists():
            return {"created": 0, "skipped": True}

        ratings = {p["id"]: p["overall"] for p in Player.objects.all().overall()}
        created = 0
        with transaction.atomic():
            for club in Club.objects.all():
                manager = club.manager_club.select_related("recruitment").first()
                _, floor, ceiling = next((b for b in BANDS if club.influence >= b[0]), BANDS[-1])
                if manager and manager.recruitment:
                    adjustment = max(-0.15, min(0.15, (manager.recruitment.overall() - 5) * 0.03))
                    floor, ceiling = floor + adjustment, ceiling + adjustment

                squad = list(club.player_club.prefetch_related("alt_position"))
                needs = []
                for role, positions in POSITION_GROUPS.items():
                    role_players = [p for p in squad if p.position in positions or
                                    p.alt_position.filter(title__in=positions).exists()]
                    quality = [p for p in role_players if (ratings.get(p.id) or 0) >= floor and p.age < 31]
                    ageing = any(p.age >= 31 and p.squad_status in ("Star", "Important") for p in role_players)
                    if len(quality) < 2 or ageing:
                        needs.append((role, positions, ageing))

                shortlist, _ = Shortlist.objects.get_or_create(club=club)
                existing = set(shortlist.players.values_list("id", flat=True))
                squad_ids = {p.id for p in squad}
                for role, positions, ageing in needs:
                    candidates = Player.objects.filter(
                        Q(position__in=positions) | Q(alt_position__title__in=positions)
                    ).distinct().exclude(id__in=existing | squad_ids).exclude(club=club)
                    ranked = []
                    for player in candidates:
                        rating = ratings.get(player.id) or 0
                        if rating < floor or rating > ceiling or player.age > 34:
                            continue
                        score = rating + (0.18 if player.age <= 23 else 0)
                        score += 0.12 if player.morale in ("Unhappy", "Exploring Options") else 0
                        score += 0.08 if player.transfer_status in ("Transfer Listed", "Loan Listed", "Free Agent") else 0
                        ranked.append((score, player, rating))
                    ranked.sort(key=lambda item: item[0], reverse=True)
                    for _, player, rating in ranked[:3]:
                        if player.id in existing:
                            continue
                        shortlist.players.add(player)
                        existing.add(player.id)
                        title = f"{prefix} {club.name} monitoring {player.full_name}" if gameweek is not None else f"{club.name} monitoring {player.full_name}"
                        reason = "succession planning for an ageing starter" if ageing else f"greater depth and quality in {role}"
                        News.objects.create(
                            title=title,
                            content=(f"{club.name} have added {player.full_name} to their transfer shortlist. "
                                     f"The {player.position} is rated {rating:.1f} overall and is being considered "
                                     f"because the squad needs {reason}. This recommendation reflects club "
                                     f"influence and the manager's recruitment profile."),
                            news_type="TRANSFERS", season=season_label,
                        )
                        created += 1
        return {"created": created, "skipped": False}
