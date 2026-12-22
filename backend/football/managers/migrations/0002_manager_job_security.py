from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [("clubs", "0001_initial"), ("managers", "0001_initial")]
    operations = [
        migrations.CreateModel(
            name="ManagerJobSecurity",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("season_start", models.IntegerField()),
                ("board_pressure", models.FloatField(default=0.0)),
                ("losing_streak", models.PositiveSmallIntegerField(default=0)),
                ("status", models.CharField(choices=[("secure", "Secure"), ("pressure", "Under pressure"), ("rumours", "Dismissal rumours"), ("critical", "Critical"), ("replaced", "Manager replaced"), ("vacant", "Manager position vacant")], default="secure", max_length=16)),
                ("last_processed_gw", models.PositiveSmallIntegerField(default=0)),
                ("midseason_reviewed", models.BooleanField(default=False)),
                ("endseason_reviewed", models.BooleanField(default=False)),
                ("club", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="manager_job_security", to="clubs.club")),
                ("manager", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="job_security_records", to="managers.manager")),
            ],
            options={"ordering": ("-season_start", "club__name")},
        ),
        migrations.AddConstraint(model_name="managerjobsecurity", constraint=models.UniqueConstraint(fields=("club", "season_start"), name="uniq_club_manager_job_season")),
    ]
