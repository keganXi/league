# AI club-to-club loan market.

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("clubs", "0001_initial"),
        ("managers", "0009_ai_club_transfer_market"),
        ("players", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="AIClubLoanListing",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("season_start", models.IntegerField()),
                ("listed_gameweek", models.PositiveSmallIntegerField()),
                ("start_gameweek", models.PositiveSmallIntegerField(blank=True, null=True)),
                ("end_gameweek", models.PositiveSmallIntegerField(blank=True, null=True)),
                ("duration_gameweeks", models.PositiveSmallIntegerField(default=12)),
                ("playing_time", models.CharField(choices=[("prospect", "Develop as a prospect"), ("squad", "Squad player"), ("regular", "Regular starter")], default="prospect", max_length=12)),
                ("wage_contribution_percent", models.PositiveSmallIntegerField(default=50)),
                ("recall_terms", models.CharField(choices=[("immediate", "Recall at any time"), ("window", "Recall during transfer windows only"), ("none", "No recall clause")], default="window", max_length=12)),
                ("status", models.CharField(choices=[("listed", "Available"), ("active", "Currently loaned"), ("completed", "Completed"), ("withdrawn", "Withdrawn")], default="listed", max_length=12)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("borrower_club", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="ai_incoming_loan_listings", to="clubs.club")),
                ("parent_club", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="ai_outgoing_loan_listings", to="clubs.club")),
                ("player", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="ai_loan_listings", to="players.player")),
            ],
            options={
                "ordering": ("-created_at",),
                "constraints": [
                    models.UniqueConstraint(condition=models.Q(("status__in", ("listed", "active"))), fields=("player",), name="uniq_active_ai_loan_listing"),
                ],
            },
        ),
        migrations.CreateModel(
            name="AIClubLoanMarketRun",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("league", models.CharField(max_length=50)),
                ("season_start", models.IntegerField()),
                ("gameweek", models.PositiveSmallIntegerField()),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={
                "constraints": [
                    models.UniqueConstraint(fields=("league", "season_start", "gameweek"), name="uniq_ai_club_loan_market_round"),
                ],
            },
        ),
    ]
