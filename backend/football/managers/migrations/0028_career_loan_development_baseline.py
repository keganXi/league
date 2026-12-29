from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("managers", "0027_remove_manager_budget_cap"),
    ]

    operations = [
        migrations.AddField(
            model_name="careerloanagreement",
            name="overall_at_start",
            field=models.FloatField(default=0.0),
        ),
    ]
