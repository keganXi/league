from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("managers", "0018_ai_loan_fees"),
    ]

    operations = [
        migrations.AlterField(
            model_name="careerloanlisting",
            name="approach_type",
            field=models.CharField(
                choices=[
                    ("listed", "Listed"),
                    ("unsolicited", "Unsolicited"),
                    ("manager", "Manager-initiated"),
                ],
                default="listed",
                max_length=16,
            ),
        ),
        migrations.AlterField(
            model_name="aiclubloanlisting",
            name="status",
            field=models.CharField(
                choices=[
                    ("listed", "Available"),
                    ("negotiating", "Negotiation in progress"),
                    ("active", "Currently loaned"),
                    ("completed", "Completed"),
                    ("withdrawn", "Withdrawn"),
                ],
                default="listed",
                max_length=12,
            ),
        ),
    ]