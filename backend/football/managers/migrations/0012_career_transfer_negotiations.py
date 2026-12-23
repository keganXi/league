# Add iterative counteroffers to manager-listed permanent transfers.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("managers", "0011_career_loan_interest_timing"),
    ]

    operations = [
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
                ],
                default="pending",
                max_length=16,
            ),
        ),
        migrations.AddField(
            model_name="careertransferoffer",
            name="counter_amount",
            field=models.PositiveBigIntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="careertransferoffer",
            name="buyer_counter_amount",
            field=models.PositiveBigIntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="careertransferoffer",
            name="negotiation_rounds",
            field=models.PositiveSmallIntegerField(default=0),
        ),
    ]
