from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("players", "0017_transfer_instalments"),
    ]

    operations = [
        migrations.AddField(
            model_name="player",
            name="potential",
            field=models.FloatField(default=0.0),
        ),
    ]
