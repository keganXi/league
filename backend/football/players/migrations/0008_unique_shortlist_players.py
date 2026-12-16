from django.db import migrations, models


def merge_duplicate_recommendations(apps, schema_editor):
    Recommendation = apps.get_model("players", "ShortlistRecommendation")
    db = schema_editor.connection.alias
    groups = (
        Recommendation.objects.using(db)
        .values("shortlist_id", "player_id", "window", "season_start")
        .annotate(total=models.Count("id"))
        .filter(total__gt=1)
    )
    for group in list(groups):
        rows = list(
            Recommendation.objects.using(db)
            .filter(
                shortlist_id=group["shortlist_id"],
                player_id=group["player_id"],
                window=group["window"],
                season_start=group["season_start"],
            )
            .order_by("-fit_score", "estimated_fee")
        )
        keeper = rows[0]
        priority_rank = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
        keeper.priority = min((row.priority for row in rows), key=lambda value: priority_rank.get(value, 4))
        positions = []
        for row in rows:
            for position in row.target_position.split(" / "):
                if position not in positions:
                    positions.append(position)
        keeper.target_position = " / ".join(positions)[:30]
        keeper.save(update_fields=["target_position", "priority"])
        Recommendation.objects.using(db).filter(
            id__in=[row.id for row in rows[1:]]
        ).delete()

    shortlist_windows = Recommendation.objects.using(db).values("shortlist_id", "window", "season_start").distinct()
    priority_rank = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
    for group in list(shortlist_windows):
        rows = list(Recommendation.objects.using(db).filter(
            shortlist_id=group["shortlist_id"],
            window=group["window"],
            season_start=group["season_start"],
        ))
        rows.sort(key=lambda row: (priority_rank.get(row.priority, 4), -row.fit_score, row.estimated_fee))
        Recommendation.objects.using(db).filter(id__in=[row.id for row in rows[11:]]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("players", "0007_recommendation_season"),
    ]

    operations = [
        # Widen the column before merging positions such as "CM / CAM".
        migrations.AlterField(
            model_name="shortlistrecommendation",
            name="target_position",
            field=models.CharField(max_length=30),
        ),
        migrations.RunPython(merge_duplicate_recommendations, migrations.RunPython.noop),
        migrations.AlterUniqueTogether(
            name="shortlistrecommendation",
            unique_together={("shortlist", "player", "window", "season_start")},
        ),
    ]
}
