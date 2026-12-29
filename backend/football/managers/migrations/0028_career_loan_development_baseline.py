from django.db import migrations, models


def capture_existing_loan_baselines(apps, schema_editor):
    Agreement = apps.get_model("managers", "CareerLoanAgreement")
    Player = apps.get_model("players", "Player")
    for agreement in Agreement.objects.select_related("player").iterator():
        row = Player.objects.filter(pk=agreement.player_id).overall().first() or {}
        agreement.overall_at_start = float(row.get("overall") or 0)
        agreement.save(update_fields=("overall_at_start",))


class Migration(migrations.Migration):

    dependencies = [
        ("managers", "0027_remove_manager_budget_cap"),
        ("players", "0024_playermatchperformance_started"),
    ]

    operations = [
        migrations.AddField(
            model_name="careerloanagreement",
            name="overall_at_start",
            field=models.FloatField(default=0.0),
        ),
        migrations.RunPython(capture_existing_loan_baselines, migrations.RunPython.noop),
    ]
