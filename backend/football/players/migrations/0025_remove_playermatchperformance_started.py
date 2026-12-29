from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("players", "0024_playermatchperformance_started"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="playermatchperformance",
            name="started",
        ),
    ]
