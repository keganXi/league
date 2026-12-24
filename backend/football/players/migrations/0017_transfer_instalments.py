from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("players", "0016_player_suspended_matches"),
    ]

    operations = [
        migrations.AddField(
            model_name="transfer",
            name="upfront_paid",
            field=models.PositiveBigIntegerField(default=0),
        ),
        migrations.AddField(
            model_name="transfer",
            name="outstanding_amount",
            field=models.PositiveBigIntegerField(default=0),
        ),
        migrations.AddField(
            model_name="transfer",
            name="instalment_due_season",
            field=models.IntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="transfer",
            name="instalment_paid_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]
