from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("managers", "0002_manager_job_security")]
    operations = [
        migrations.AddField(
            model_name="managerjobsecurity",
            name="manager_since_gw",
            field=models.PositiveSmallIntegerField(default=1),
        ),
    ]
