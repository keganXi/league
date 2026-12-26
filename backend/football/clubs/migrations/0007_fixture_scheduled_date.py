from datetime import date, timedelta

from django.db import migrations, models


def assign_fixture_dates(apps, schema_editor):
    SeasonFixture = apps.get_model("clubs", "SeasonFixture")
    fixtures = list(SeasonFixture.objects.all().order_by("start", "league", "gw", "id"))
    round_offsets = {}
    for fixture in fixtures:
        season_start = fixture.start or date.today().year
        if fixture.cup_id:
            scheduled = date(season_start, 7, 15) + timedelta(days=max(0, int(fixture.gw or 1) - 1) * 7)
        else:
            first_august = date(season_start, 8, 1)
            first_saturday = first_august + timedelta(days=(5 - first_august.weekday()) % 7)
            key = (fixture.start, fixture.league, fixture.gw)
            index = round_offsets.get(key, 0)
            round_offsets[key] = index + 1
            # Spread a round across Friday, Saturday and Sunday.
            day_offset = (-1, 0, 1)[index % 3]
            scheduled = first_saturday + timedelta(days=max(0, int(fixture.gw or 1) - 1) * 7 + day_offset)
        fixture.scheduled_date = scheduled
    if fixtures:
        SeasonFixture.objects.bulk_update(fixtures, ["scheduled_date"], batch_size=500)


class Migration(migrations.Migration):
    dependencies = [("clubs", "0006_pre_season_cups")]

    operations = [
        migrations.AddField(
            model_name="seasonfixture",
            name="scheduled_date",
            field=models.DateField(blank=True, db_index=True, null=True),
        ),
        migrations.RunPython(assign_fixture_dates, migrations.RunPython.noop),
    ]
