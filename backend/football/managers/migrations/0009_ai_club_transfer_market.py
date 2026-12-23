# Generated for the Career Mode AI club transfer market.

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("clubs", "0001_initial"),
        ("managers", "0008_career_loan_market"),
        ("players", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="AIClubMarketRun",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("league", models.CharField(max_length=50)),
                ("season_start", models.IntegerField()),
                ("gameweek", models.PositiveSmallIntegerField()),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={
                "constraints": [
                    models.UniqueConstraint(fields=("league", "season_start", "gameweek"), name="uniq_ai_club_market_round"),
                ],
            },
        ),
        migrations.CreateModel(
            name="AIClubTransferListing",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("asking_price", models.PositiveBigIntegerField()),
                ("season_start", models.IntegerField()),
                ("listed_gameweek", models.PositiveSmallIntegerField()),
                ("completed_gameweek", models.PositiveSmallIntegerField(blank=True, null=True)),
                ("status", models.CharField(choices=[("active", "Available"), ("completed", "Transferred"), ("withdrawn", "Withdrawn")], default="active", max_length=12)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("buyer_club", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="ai_incoming_transfer_listings", to="clubs.club")),
                ("player", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="ai_transfer_listings", to="players.player")),
                ("seller_club", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="ai_outgoing_transfer_listings", to="clubs.club")),
            ],
            options={
                "ordering": ("-created_at",),
                "constraints": [
                    models.UniqueConstraint(condition=models.Q(("status", "active")), fields=("player",), name="uniq_active_ai_transfer_listing"),
                ],
            },
        ),
    ]
