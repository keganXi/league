# Generated for manager-driven scouting recommendations.

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("players", "0004_shortlist"),
    ]

    operations = [
        migrations.CreateModel(
            name="ShortlistRecommendation",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("target_position", models.CharField(choices=[("ST", "ST"), ("LS", "LS"), ("RS", "RS"), ("LW", "LW"), ("RW", "RW"), ("LM", "LM"), ("RM", "RM"), ("CAM", "CAM"), ("CM", "CM"), ("RCM", "RCM"), ("LCM", "LCM"), ("CDM", "CDM"), ("LAM", "LAM"), ("RAM", "RAM"), ("RCDM", "RCDM"), ("LCDM", "LCDM"), ("CB", "CB"), ("RCB", "RCB"), ("LCB", "LCB"), ("RB", "RB"), ("RWB", "RWB"), ("LWB", "LWB"), ("LB", "LB"), ("GK", "GK")], max_length=5)),
                ("window", models.CharField(choices=[("JANUARY", "January window"), ("SUMMER", "Summer window")], max_length=10)),
                ("priority", models.CharField(choices=[("CRITICAL", "Critical"), ("HIGH", "High"), ("MEDIUM", "Medium"), ("LOW", "Low")], default="MEDIUM", max_length=10)),
                ("fit_score", models.FloatField(default=0.0)),
                ("current_overall", models.FloatField(default=0.0)),
                ("projected_ceiling", models.FloatField(default=0.0)),
                ("estimated_fee", models.BigIntegerField(default=0)),
                ("estimated_upfront", models.BigIntegerField(default=0)),
                ("reason", models.TextField(blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("player", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="shortlist_recommendations", to="players.player")),
                ("shortlist", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="recommendations", to="players.shortlist")),
            ],
            options={
                "ordering": ("-fit_score", "estimated_fee"),
                "unique_together": {("shortlist", "player", "target_position", "window")},
            },
        ),
    ]
