from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("managers", "0001_initial"),
        ("clubs", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="ManagerMatchResult",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("league", models.CharField(max_length=40)),
                ("start", models.IntegerField()),
                ("end", models.IntegerField()),
                ("gw", models.PositiveIntegerField()),
                ("goals_for", models.PositiveIntegerField(default=0)),
                ("goals_against", models.PositiveIntegerField(default=0)),
                ("club", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="manager_match_results", to="clubs.club")),
                ("fixture", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="manager_results", to="clubs.seasonfixture")),
                ("manager", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="match_results", to="managers.manager")),
            ],
        ),
        migrations.AddConstraint(
            model_name="managermatchresult",
            constraint=models.UniqueConstraint(fields=("fixture", "club"), name="uniq_manager_fixture_club_result"),
        ),
        migrations.CreateModel(
            name="ManagerMonthlyAward",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("league", models.CharField(max_length=40)),
                ("start", models.IntegerField()),
                ("end", models.IntegerField()),
                ("month", models.CharField(max_length=16)),
                ("gameweek", models.PositiveIntegerField()),
                ("assessment_gameweeks", models.JSONField(blank=True, default=list)),
                ("wins", models.PositiveIntegerField(default=0)),
                ("draws", models.PositiveIntegerField(default=0)),
                ("losses", models.PositiveIntegerField(default=0)),
                ("points", models.PositiveIntegerField(default=0)),
                ("goals_for", models.PositiveIntegerField(default=0)),
                ("goals_against", models.PositiveIntegerField(default=0)),
                ("contenders", models.JSONField(blank=True, default=list)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("club", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="manager_monthly_awards", to="clubs.club")),
                ("manager", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="monthly_awards", to="managers.manager")),
            ],
            options={"ordering": ("-end", "-gameweek")},
        ),
        migrations.AddConstraint(
            model_name="managermonthlyaward",
            constraint=models.UniqueConstraint(fields=("league", "start", "end", "gameweek"), name="uniq_manager_monthly_award_period"),
        ),
    ]
