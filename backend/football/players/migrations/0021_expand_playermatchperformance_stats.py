from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("players", "0020_alter_playerawards_title"),
    ]

    operations = [
        migrations.AddField(model_name="playermatchperformance", name="shots", field=models.PositiveIntegerField(default=0)),
        migrations.AddField(model_name="playermatchperformance", name="shots_on_target", field=models.PositiveIntegerField(default=0)),
        migrations.AddField(model_name="playermatchperformance", name="xg", field=models.FloatField(default=0.0)),
        migrations.AddField(model_name="playermatchperformance", name="xa", field=models.FloatField(default=0.0)),
        migrations.AddField(model_name="playermatchperformance", name="dribbles", field=models.PositiveIntegerField(default=0)),
        migrations.AddField(model_name="playermatchperformance", name="dribbles_complete", field=models.PositiveIntegerField(default=0)),
        migrations.AddField(model_name="playermatchperformance", name="progressive_carries", field=models.PositiveIntegerField(default=0)),
        migrations.AddField(model_name="playermatchperformance", name="progressive_passes", field=models.PositiveIntegerField(default=0)),
        migrations.AddField(model_name="playermatchperformance", name="interceptions", field=models.PositiveIntegerField(default=0)),
        migrations.AddField(model_name="playermatchperformance", name="tackles", field=models.PositiveIntegerField(default=0)),
        migrations.AddField(model_name="playermatchperformance", name="crosses", field=models.PositiveIntegerField(default=0)),
        migrations.AddField(model_name="playermatchperformance", name="crosses_complete", field=models.PositiveIntegerField(default=0)),
        migrations.AddField(model_name="playermatchperformance", name="passes", field=models.PositiveIntegerField(default=0)),
        migrations.AddField(model_name="playermatchperformance", name="passes_complete", field=models.PositiveIntegerField(default=0)),
        migrations.AddField(model_name="playermatchperformance", name="chance_creation", field=models.PositiveIntegerField(default=0)),
        migrations.AddField(model_name="playermatchperformance", name="chance_creation_complete", field=models.PositiveIntegerField(default=0)),
        migrations.AddField(model_name="playermatchperformance", name="saves", field=models.PositiveIntegerField(default=0)),
        migrations.AddField(model_name="playermatchperformance", name="minutes_played", field=models.FloatField(default=0.0)),
    ]
}
