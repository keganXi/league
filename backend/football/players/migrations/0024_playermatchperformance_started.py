from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("players", "0023_alter_playerawards_title"),
    ]

    def mark_likely_starters(apps, schema_editor):
        Performance = apps.get_model("players", "PlayerMatchPerformance")
        Performance.objects.filter(appeared=True, minutes_played__gte=45).update(started=True)

    operations = [
        migrations.AddField(
            model_name="playermatchperformance",
            name="started",
            field=models.BooleanField(default=False),
        ),
        migrations.RunPython(mark_likely_starters, migrations.RunPython.noop),
    ]
