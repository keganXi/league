from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("players", "0013_playerawards_assessment_gameweeks"),
        ("clubs", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="PlayerMatchPerformance",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("start", models.IntegerField(null=True)),
                ("end", models.IntegerField(null=True)),
                ("real_date", models.DateTimeField(auto_now=True)),
                ("gw", models.PositiveIntegerField()),
                ("match_rating", models.FloatField(default=0.0)),
                ("goals", models.PositiveIntegerField(default=0)),
                ("assists", models.PositiveIntegerField(default=0)),
                ("appeared", models.BooleanField(default=True)),
                ("club", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="player_match_performances", to="clubs.club")),
                ("fixture", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="player_performances", to="clubs.seasonfixture")),
                ("player", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="match_performances", to="players.player")),
            ],
            options={"ordering": ("-gw", "player__full_name")},
        ),
        migrations.AddConstraint(
            model_name="playermatchperformance",
            constraint=models.UniqueConstraint(fields=("fixture", "player"), name="uniq_player_fixture_performance"),
        ),
    ]
