from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("managers", "0022_ai_daily_negotiations"),
    ]

    operations = [
        migrations.AddField(
            model_name="careertransferoffer",
            name="next_action_date",
            field=models.DateField(blank=True, db_index=True, null=True),
        ),
        migrations.AddField(
            model_name="careerloanoffer",
            name="next_action_date",
            field=models.DateField(blank=True, db_index=True, null=True),
        ),
        migrations.AlterField(
            model_name="careertransferoffer",
            name="status",
            field=models.CharField(
                choices=[
                    ("pending", "Pending"),
                    ("buyer_countered", "Buyer countered"),
                    ("agreed", "Fee agreed"),
                    ("accepted", "Accepted"),
                    ("rejected", "Rejected"),
                    ("manager_countered", "Manager countered"),
                ],
                default="pending",
                max_length=20,
            ),
        ),
        migrations.AlterField(
            model_name="careertransferoffer",
            name="approach_type",
            field=models.CharField(
                choices=[
                    ("listed", "Listed"),
                    ("unsolicited", "Unsolicited"),
                    ("manager", "Manager-initiated"),
                ],
                default="listed",
                max_length=20,
            ),
        ),
    ]
