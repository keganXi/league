from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("players", "0005_shortlistrecommendation"),
    ]

    operations = [
        migrations.CreateModel(
            name="ScoutingRun",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("league", models.CharField(max_length=50)),
                ("season_start", models.IntegerField()),
                ("gameweek", models.IntegerField()),
                ("window", models.CharField(choices=[("JANUARY", "January window"), ("SUMMER", "Summer window")], max_length=10)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={
                "unique_together": {("league", "season_start", "gameweek")},
            },
        ),
    ]
