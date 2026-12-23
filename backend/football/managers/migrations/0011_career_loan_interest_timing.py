# Track manager-listed loan offers against Career Mode gameweek progression.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("managers", "0010_ai_club_loan_market"),
    ]

    operations = [
        migrations.AddField(
            model_name="careerloanlisting",
            name="season_start",
            field=models.IntegerField(default=0),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="careerloanlisting",
            name="listed_gameweek",
            field=models.PositiveSmallIntegerField(default=1),
        ),
        migrations.AddField(
            model_name="careerloanlisting",
            name="last_interest_gameweek",
            field=models.PositiveSmallIntegerField(default=0),
        ),
    ]
