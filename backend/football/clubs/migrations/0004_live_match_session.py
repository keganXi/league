from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("clubs", "0003_league_trophy"),
    ]

    operations = [
        migrations.AddField(
            model_name="seasonfixture",
            name="live_match_data",
            field=models.JSONField(blank=True, default=dict),
        ),
        migrations.AddField(
            model_name="seasonfixture",
            name="live_match_status",
            field=models.CharField(default="ready", max_length=16),
        ),
        migrations.AddField(
            model_name="seasonfixture",
            name="live_match_minute",
            field=models.FloatField(default=0.0),
        ),
    ]
