from django.db import migrations, models


def ensure_suspended_matches_column(apps, schema_editor):
    table = "players_player"
    column = "suspended_matches"

    with schema_editor.connection.cursor() as cursor:
        tables = schema_editor.connection.introspection.table_names(cursor)
        if table not in tables:
            return
        columns = {
            item.name
            for item in schema_editor.connection.introspection.get_table_description(
                cursor, table
            )
        }

    if column not in columns:
        field = models.PositiveSmallIntegerField(default=0)
        field.set_attributes_from_name(column)
        field.model = apps.get_model("players", "Player")
        schema_editor.add_field(field.model, field)


class Migration(migrations.Migration):
    dependencies = [
        ("players", "0015_repair_playermatchperformance_real_date"),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunPython(
                    ensure_suspended_matches_column,
                    migrations.RunPython.noop,
                ),
            ],
            state_operations=[
                migrations.AddField(
                    model_name="player",
                    name="suspended_matches",
                    field=models.PositiveSmallIntegerField(default=0),
                ),
            ],
        ),
    ]
