from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("clubs", "0010_global_world_calendar"),
        ("managers", "0024_manager_loan_counter_status"),
    ]

    operations = [
        migrations.CreateModel(
            name="ClubFinancialSeason",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("season_start", models.IntegerField()),
                ("baseline_budget", models.PositiveBigIntegerField(default=1)),
                ("transfer_spend", models.PositiveBigIntegerField(default=0)),
                ("transfer_income", models.PositiveBigIntegerField(default=0)),
                ("points_deduction", models.PositiveSmallIntegerField(default=0)),
                ("assessed", models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("club", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="financial_seasons", to="clubs.club")),
            ],
            options={"ordering": ("-season_start", "club__name")},
        ),
        migrations.AddConstraint(
            model_name="clubfinancialseason",
            constraint=models.UniqueConstraint(fields=("club", "season_start"), name="uniq_club_financial_season"),
        ),
    ]
