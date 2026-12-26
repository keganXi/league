from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("players", "0021_expand_playermatchperformance_stats"),
    ]

    operations = [
        migrations.AddField(
            model_name="playermatchperformance",
            name="progressive_carry_attempts",
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.AddField(
            model_name="playermatchperformance",
            name="progressive_pass_attempts",
            field=models.PositiveIntegerField(default=0),
        ),
    ]
}
