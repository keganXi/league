from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("players", "0006_scoutingrun"),
    ]

    operations = [
        migrations.AddField(
            model_name="shortlistrecommendation",
            name="season_start",
            field=models.IntegerField(default=0),
        ),
        migrations.AlterUniqueTogether(
            name="shortlistrecommendation",
            unique_together={("shortlist", "player", "target_position", "window", "season_start")},
        ),
    ]
