from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("players", "0010_merge_20261216_1325"),
    ]

    operations = [
        migrations.AddField(
            model_name="shortlistrecommendation",
            name="market_value",
            field=models.BigIntegerField(default=0),
        ),
        migrations.AddField(
            model_name="shortlistrecommendation",
            name="value_change_amount",
            field=models.BigIntegerField(default=0),
        ),
        migrations.AddField(
            model_name="shortlistrecommendation",
            name="value_change_percent",
            field=models.FloatField(default=0.0),
        ),
    ]
