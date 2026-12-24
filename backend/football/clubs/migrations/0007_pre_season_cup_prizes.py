from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("clubs", "0006_pre_season_cups"),
    ]

    operations = [
        migrations.AddField(
            model_name="seasonfixture",
            name="cup_winner",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="decided_cup_fixtures", to="clubs.club"),
        ),
        migrations.CreateModel(
            name="PreSeasonCupPrize",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("stage", models.CharField(max_length=24)),
                ("amount", models.PositiveBigIntegerField()),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("club", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="pre_season_cup_prizes", to="clubs.club")),
                ("cup", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="prizes", to="clubs.preseasoncup")),
            ],
            options={"ordering": ("created_at",)},
        ),
        migrations.AddConstraint(
            model_name="preseasoncupprize",
            constraint=models.UniqueConstraint(fields=("cup", "club", "stage"), name="uniq_preseason_cup_prize_stage"),
        ),
    ]
