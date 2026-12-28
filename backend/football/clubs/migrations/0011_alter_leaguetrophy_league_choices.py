from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("clubs", "0010_global_world_calendar"),
    ]

    operations = [
        migrations.AlterField(
            model_name="leaguetrophy",
            name="league",
            field=models.CharField(
                choices=[
                    ("UEFA Champions League", "Champions League"),
                    ("Premier League", "Premier League"),
                    ("La Liga", "La Liga"),
                    ("Bundesliga", "Bundesliga"),
                    ("English Championship League", "Championship"),
                ],
                max_length=50,
            ),
        ),
    ]
