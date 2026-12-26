import datetime

from django.db import migrations, models


def initialise_career_dates(apps, schema_editor):
    ManagerCareer = apps.get_model("managers", "ManagerCareer")
    today = datetime.date.today()
    season_start = today.year if today.month >= 7 else today.year - 1
    initial_date = datetime.date(season_start, 7, 1)
    ManagerCareer.objects.all().update(current_date=initial_date)


class Migration(migrations.Migration):
    dependencies = [
        ("managers", "0021_merge_20261224_1805"),
        ("clubs", "0007_fixture_scheduled_date"),
    ]

    operations = [
        migrations.AddField(
            model_name="managercareer",
            name="current_date",
            field=models.DateField(blank=True, db_index=True, null=True),
        ),
        migrations.RunPython(initialise_career_dates, migrations.RunPython.noop),
    ]
