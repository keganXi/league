from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("players", "0012_playerawards_potm_snapshot"),
    ]

    operations = [
        migrations.AddField(
            model_name="playerawards",
            name="assessment_gameweeks",
            field=models.JSONField(blank=True, default=list),
        ),
    ]
