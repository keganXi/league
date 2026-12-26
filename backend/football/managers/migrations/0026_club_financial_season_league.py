from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("managers", "0025_club_financial_season"),
    ]

    operations = [
        migrations.AddField(
            model_name="clubfinancialseason",
            name="league",
            field=models.CharField(blank=True, default="", max_length=100),
        ),
    ]
