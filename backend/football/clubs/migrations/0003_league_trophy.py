from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("clubs", "0002_alter_club_name_alter_club_stadium"),
        ("managers", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="LeagueTrophy",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("league", models.CharField(choices=[
                    ("Premier League", "Premier League"),
                    ("La Liga", "La Liga"),
                    ("English Championship League", "English Championship League"),
                ], max_length=50)),
                ("season_start", models.IntegerField()),
                ("season_end", models.IntegerField()),
                ("club", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="league_trophies", to="clubs.club")),
                ("manager", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="league_trophies", to="managers.manager")),
            ],
            options={
                "ordering": ("-season_start", "league"),
                "constraints": [
                    models.UniqueConstraint(fields=("league", "season_start"), name="unique_league_title_per_season"),
                ],
            },
        ),
    ]
