from django.db import migrations


def enforce_eleven_player_limit(apps, schema_editor):
    Recommendation = apps.get_model("players", "ShortlistRecommendation")
    db = schema_editor.connection.alias
    groups = list(
        Recommendation.objects.using(db)
        .values("shortlist_id", "window", "season_start")
        .distinct()
    )
    priority_rank = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
    for group in groups:
        rows = list(
            Recommendation.objects.using(db).filter(
                shortlist_id=group["shortlist_id"],
                window=group["window"],
                season_start=group["season_start"],
            )
        )
        rows.sort(
            key=lambda row: (
                priority_rank.get(row.priority, 4),
                -row.fit_score,
                row.estimated_fee,
            )
        )
        Recommendation.objects.using(db).filter(
            id__in=[row.id for row in rows[11:]]
        ).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("players", "0008_unique_shortlist_players"),
    ]

    operations = [
        migrations.RunPython(enforce_eleven_player_limit, migrations.RunPython.noop),
    ]
