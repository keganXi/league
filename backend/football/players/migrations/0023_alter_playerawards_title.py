from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("players", "0022_progressive_action_attempts"),
    ]

    operations = [
        migrations.AlterField(
            model_name="playerawards",
            name="title",
            field=models.CharField(
                choices=[
                    ("Premier League PTOM", "Ptom"),
                    ("Championship Player of the Month", "Championship Ptom"),
                    ("La Liga Player of the Month", "La Liga Ptom"),
                    ("Bundesliga Player of the Month", "Bundesliga Ptom"),
                    ("Premier League Player Of The Season", "Pots"),
                    ("Premier League Young Player Of The Season", "Ypots"),
                    ("Premier League Golden Boot", "Golden Boot"),
                    ("Premier League Golden Glove", "Golden Glove"),
                ],
                max_length=100,
            ),
        ),
    ]
