from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("players", "0023_alter_playerawards_title"),
    ]

    operations = [
        migrations.AddField(
            model_name="playermatchperformance",
            name="started",
            field=models.BooleanField(default=False),
        ),
    ]
