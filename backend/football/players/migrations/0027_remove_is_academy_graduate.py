from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("players", "0026_academy_position_retraining"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="player",
            name="is_academy_graduate",
        ),
    ]
