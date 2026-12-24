from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("managers", "0019_manager_loan_approaches"),
        ("players", "0018_player_potential"),
    ]

    operations = [
        migrations.CreateModel(
            name="AcademyProspect",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("slot", models.PositiveSmallIntegerField()),
                ("full_name", models.CharField(max_length=100)),
                ("age", models.PositiveSmallIntegerField(default=15)),
                ("position", models.CharField(max_length=5)),
                ("overall", models.FloatField(default=5.5)),
                ("potential", models.FloatField(default=7.0)),
                ("attributes", models.JSONField(blank=True, default=dict)),
                ("strong_foot", models.CharField(default="Right", max_length=10)),
                ("height", models.PositiveSmallIntegerField(default=175)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("club", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="academy_prospects", to="clubs.club")),
                ("promoted_player", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="academy_origin", to="players.player")),
            ],
            options={"ordering": ("slot",)},
        ),
        migrations.AddConstraint(
            model_name="academyprospect",
            constraint=models.UniqueConstraint(fields=("club", "slot"), name="uniq_academy_club_slot"),
        ),
    ]
