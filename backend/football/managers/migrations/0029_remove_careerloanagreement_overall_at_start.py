from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("managers", "0028_career_loan_development_baseline"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="careerloanagreement",
            name="overall_at_start",
        ),
    ]
