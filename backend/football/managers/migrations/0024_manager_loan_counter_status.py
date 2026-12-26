from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("managers", "0023_manager_calendar_negotiations"),
    ]

    operations = [
        migrations.AlterField(
            model_name="careerloanoffer",
            name="status",
            field=models.CharField(
                choices=[
                    ("pending", "Pending"),
                    ("buyer_countered", "AI countered"),
                    ("agreed", "Terms agreed"),
                    ("accepted", "Accepted"),
                    ("rejected", "Rejected"),
                    ("manager_countered", "Manager countered"),
                ],
                default="pending",
                max_length=16,
            ),
        ),
    ]
