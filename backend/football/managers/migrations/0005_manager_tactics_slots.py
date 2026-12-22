from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("managers", "0004_manager_tactics_draft"),
        ("managers", "0003_manager_job_tenure"),
    ]

    operations = [
        migrations.AddField(
            model_name="managertacticsdraft",
            name="slots",
            field=models.JSONField(blank=True, default=dict),
        ),
        migrations.AddField(
            model_name="managertacticsdraft",
            name="active_slot",
            field=models.CharField(default="A", max_length=1),
        ),
    ]
