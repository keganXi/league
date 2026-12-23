# Add gameweek-timed manager listings and unsolicited transfer bid metadata.

from django.db import migrations, models
from django.db.models import F
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("managers", "0012_career_transfer_negotiations"),
    ]

    operations = [
        migrations.AddField(
            model_name="careertransferoffer",
            name="market_value",
            field=models.PositiveBigIntegerField(default=1),
        ),
        migrations.RunPython(
            lambda apps, schema_editor: apps.get_model("managers", "CareerTransferOffer").objects.filter(market_value=1).update(market_value=F("asking_price")),
            migrations.RunPython.noop,
        ),
        migrations.AddField(
            model_name="careertransferoffer",
            name="approach_type",
            field=models.CharField(
                choices=[("listed", "Listed"), ("unsolicited", "Unsolicited")],
                default="listed",
                max_length=16,
            ),
        ),
        migrations.CreateModel(
            name="CareerTransferListing",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("asking_price", models.PositiveBigIntegerField()),
                ("season_start", models.IntegerField()),
                ("listed_gameweek", models.PositiveSmallIntegerField(default=1)),
                ("last_interest_gameweek", models.PositiveSmallIntegerField(default=0)),
                ("status", models.CharField(
                    choices=[("active", "Active"), ("completed", "Completed"), ("withdrawn", "Withdrawn")],
                    default="active", max_length=12,
                )),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("career", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="transfer_listings", to="managers.managercareer")),
                ("player", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="career_transfer_listings", to="players.player")),
                ("seller_club", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="career_outgoing_transfer_listings", to="clubs.club")),
            ],
            options={"ordering": ("-created_at",)},
        ),
        migrations.AddConstraint(
            model_name="careertransferlisting",
            constraint=models.UniqueConstraint(
                condition=models.Q(("status", "active")),
                fields=("career", "player"),
                name="uniq_active_career_transfer_listing",
            ),
        ),
        migrations.CreateModel(
            name="CareerTransferMarketRun",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("league", models.CharField(max_length=50)),
                ("season_start", models.IntegerField()),
                ("gameweek", models.PositiveSmallIntegerField()),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
        ),
        migrations.AddConstraint(
            model_name="careertransfermarketrun",
            constraint=models.UniqueConstraint(
                fields=("league", "season_start", "gameweek"),
                name="uniq_career_transfer_market_round",
            ),
        ),
    ]
