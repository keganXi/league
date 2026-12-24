from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("clubs", "0005_live_match_career"),
        ("managers", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="PreSeasonCup",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=80)),
                ("season_start", models.IntegerField()),
                ("season_end", models.IntegerField()),
                ("prize_pool", models.PositiveBigIntegerField(default=35000000)),
                ("is_complete", models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("participants", models.ManyToManyField(blank=True, related_name="pre_season_cups", to="clubs.club")),
                ("runner_up", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="pre_season_cup_runner_ups", to="clubs.club")),
                ("winner", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="pre_season_cup_wins", to="clubs.club")),
            ],
            options={"ordering": ("season_start", "name")},
        ),
        migrations.AddConstraint(
            model_name="preseasoncup",
            constraint=models.UniqueConstraint(fields=("name", "season_start"), name="uniq_preseason_cup_name_season"),
        ),
        migrations.AddField(
            model_name="seasonfixture",
            name="cup",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name="fixtures", to="clubs.preseasoncup"),
        ),
        migrations.AddField(
            model_name="seasonfixture",
            name="cup_round",
            field=models.CharField(blank=True, default="", max_length=24),
        ),
        migrations.CreateModel(
            name="PreSeasonCupHonour",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("placement", models.CharField(choices=[("winner", "Winner"), ("runner_up", "Runner-up")], max_length=12)),
                ("season_start", models.IntegerField()),
                ("season_end", models.IntegerField()),
                ("medal_awarded", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("club", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="pre_season_cup_honours", to="clubs.club")),
                ("cup", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="honours", to="clubs.preseasoncup")),
                ("manager", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="pre_season_cup_honours", to="managers.manager")),
            ],
            options={"ordering": ("-season_start", "cup__name")},
        ),
        migrations.AddConstraint(
            model_name="preseasoncuphounour",
            constraint=models.UniqueConstraint(fields=("cup", "placement"), name="uniq_preseason_cup_placement"),
        ),
        migrations.AddConstraint(
            model_name="preseasoncuphounour",
            constraint=models.UniqueConstraint(fields=("cup", "club"), name="uniq_preseason_cup_club_honour"),
        ),
    ]
