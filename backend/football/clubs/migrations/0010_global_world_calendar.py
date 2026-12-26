import datetime

from django.db import migrations, models


def create_world_calendar(apps, schema_editor):
    FootballWorldCalendar = apps.get_model("clubs", "FootballWorldCalendar")
    today = datetime.date.today()
    season_start = today.year if today.month >= 7 else today.year - 1
    FootballWorldCalendar.objects.get_or_create(
        pk=1,
        defaults={"current_date": datetime.date(season_start, 7, 1)},
    )


class Migration(migrations.Migration):
    dependencies = [("clubs", "0009_merge_fixture_calendar")]

    operations = [
        migrations.CreateModel(
            name="FootballWorldCalendar",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("current_date", models.DateField(db_index=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
        ),
        migrations.RunPython(create_world_calendar, migrations.RunPython.noop),
    ]
