import datetime

from django.db import migrations, models


def initialise_career_dates(apps, schema_editor):
    ManagerCareer = apps.get_model("managers", "ManagerCareer")
    for career in ManagerCareer.objects.all().iterator():
        ManagerCareer.objects.filter(pk=career.pk).update(
            current_date=datetime.date(2026, 7, 1)
        )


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
