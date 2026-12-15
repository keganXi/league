from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("players", "0006_player_suspended_matches"),
    ]

    operations = [
        migrations.AddField(
            model_name="playerseasonstats",
            name="yellow_cards",
            field=models.PositiveSmallIntegerField(default=0),
        ),
        migrations.AddField(
            model_name="playerseasonstats",
            name="red_cards",
            field=models.PositiveSmallIntegerField(default=0),
        ),
    ]
