from django.db import migrations, models


def grant_full_budget_access(apps, schema_editor):
    ManagerCareer = apps.get_model("managers", "ManagerCareer")
    ManagerCareer.objects.all().update(budget_access_percentage=100.0)


class Migration(migrations.Migration):
    dependencies = [
        ("managers", "0026_club_financial_season_league"),
    ]

    operations = [
        migrations.RunPython(grant_full_budget_access, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="managercareer",
            name="budget_access_percentage",
            field=models.FloatField(default=100.0),
        ),
    ]
