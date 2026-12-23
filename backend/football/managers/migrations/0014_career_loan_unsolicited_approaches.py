from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("managers", "0013_career_transfer_market_interest"),
    ]

    operations = [
        migrations.AddField(
            model_name="careerloanlisting",
            name="approach_type",
            field=models.CharField(
                choices=[("listed", "Listed"), ("unsolicited", "Unsolicited")],
                default="listed",
                max_length=16,
            ),
        ),
        migrations.AlterField(
            model_name="careerloanlisting",
            name="status",
            field=models.CharField(
                choices=[
                    ("listed", "Listed for loan"),
                    ("approached", "Unsolicited loan approach"),
                    ("loaned", "Currently out on loan"),
                    ("completed", "Loan completed"),
                    ("withdrawn", "Withdrawn"),
                ],
                default="listed",
                max_length=12,
            ),
        ),
    ]
