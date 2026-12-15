from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("players", "0005_playerform_gw"),
    ]

    operations = [
        migrations.AddField(
            model_name="player",
            name="suspended_matches",
            field=models.PositiveSmallIntegerField(default=0),
        ),
    ]
