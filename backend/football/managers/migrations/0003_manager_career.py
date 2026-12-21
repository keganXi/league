from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("clubs", "0003_league_trophy"),
        ("managers", "0002_monthly_awards"),
    ]

    operations = [
        migrations.AlterField(
            model_name="manager",
            name="full_name",
            field=models.CharField(max_length=100),
        ),
        migrations.AlterField(
            model_name="manager",
            name="image",
            field=models.ImageField(blank=True, default=None, null=True, upload_to="upload/managers/"),
        ),
        migrations.AddField(
            model_name="manager",
            name="age",
            field=models.PositiveSmallIntegerField(default=38),
        ),
        migrations.CreateModel(
            name="ManagerCareer",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("board_trust", models.FloatField(default=25.0)),
                ("budget_access_percentage", models.FloatField(default=25.0)),
                ("last_reviewed_start", models.IntegerField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("club", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="manager_careers", to="clubs.club")),
                ("manager", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="career", to="managers.manager")),
            ],
        ),
    ]
