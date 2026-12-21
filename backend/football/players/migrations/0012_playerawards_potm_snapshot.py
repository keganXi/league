from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("players", "0011_shortlistrecommendation_market_valuation"),
    ]

    operations = [
        migrations.AddField(
            model_name="playerawards",
            name="month",
            field=models.CharField(blank=True, max_length=12, null=True),
        ),
        migrations.AddField(
            model_name="playerawards",
            name="gameweek",
            field=models.IntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="playerawards",
            name="contenders",
            field=models.JSONField(blank=True, default=list),
        ),
    ]
