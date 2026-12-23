from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("managers", "0016_career_inbox_message"),
    ]

    operations = [
        migrations.AddField(
            model_name="careerloanoffer",
            name="loan_fee",
            field=models.PositiveBigIntegerField(default=0),
        ),
        migrations.AddField(
            model_name="careerloanagreement",
            name="loan_fee",
            field=models.PositiveBigIntegerField(default=0),
        ),
    ]
