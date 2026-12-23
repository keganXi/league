from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("managers", "0017_career_loan_fees"),
    ]

    operations = [
        migrations.AddField(
            model_name="aiclubloanlisting",
            name="loan_fee",
            field=models.PositiveBigIntegerField(default=0),
        ),
    ]
