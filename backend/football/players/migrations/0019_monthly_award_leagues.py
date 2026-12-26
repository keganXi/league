from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("players", "0018_player_potential"),
    ]

    operations = [
        migrations.AlterField(
            model_name="playerawards",
            name="title",
            field=models.CharField(
                choices=[
                    ("Premier League PTOM", "Premier League PTOM"),
                    ("Championship Player of the Month", "Championship Player of the Month"),
                    ("La Liga Player of the Month", "La Liga Player of the Month"),
                    ("Premier League Player Of The Season", "Premier League Player Of The Season"),
                    ("Premier League Young Player Of The Season", "Premier League Young Player Of The Season"),
                    ("Premier League Golden Boot", "Premier League Golden Boot"),
                    ("Premier League Golden Glove", "Premier League Golden Glove"),
                ],
                max_length=100,
            ),
        ),
    ]
