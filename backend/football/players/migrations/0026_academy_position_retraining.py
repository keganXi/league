from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("players", "0025_remove_playermatchperformance_started"),
    ]

    operations = [
        migrations.AddField(
            model_name="player",
            name="is_academy_graduate",
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name="playermatchperformance",
            name="match_position",
            field=models.CharField(
                blank=True,
                choices=[
                    ("ST", "ST"), ("LS", "LS"), ("RS", "RS"),
                    ("LW", "LW"), ("RW", "RW"), ("LM", "LM"), ("RM", "RM"),
                    ("CAM", "CAM"), ("CM", "CM"), ("RCM", "RCM"), ("LCM", "LCM"),
                    ("CDM", "CDM"), ("LAM", "LAM"), ("RAM", "RAM"),
                    ("RCDM", "RCDM"), ("LCDM", "LCDM"), ("CB", "CB"),
                    ("RCB", "RCB"), ("LCB", "LCB"), ("RB", "RB"), ("RWB", "RWB"),
                    ("LWB", "LWB"), ("LB", "LB"), ("GK", "GK"),
                ],
                default="",
                max_length=5,
            ),
        ),
    ]
