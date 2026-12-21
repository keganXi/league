from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("clubs", "0004_live_match_session"),
    ]

    operations = [
        migrations.AddField(
            model_name="seasonfixture",
            name="live_match_career_id",
            field=models.PositiveIntegerField(blank=True, null=True),
        ),
    ]
