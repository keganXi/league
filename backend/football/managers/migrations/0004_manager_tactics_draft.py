from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("managers", "0003_manager_career"),
    ]

    operations = [
        migrations.CreateModel(
            name="ManagerTacticsDraft",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("formation", models.CharField(default="4-3-3", max_length=20)),
                ("starting_xi", models.JSONField(blank=True, default=list)),
                ("substitutes", models.JSONField(blank=True, default=list)),
                ("tactics", models.JSONField(blank=True, default=dict)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("career", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="tactics_draft", to="managers.managercareer")),
            ],
        ),
    ]
