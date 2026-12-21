from django.db import migrations, models


def ensure_real_date_column(apps, schema_editor):
    table = "players_playermatchperformance"
    column = "real_date"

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
        field = models.DateTimeField(auto_now=True)
        field.set_attributes_from_name(column)
        field.model = apps.get_model("players", "PlayerMatchPerformance")
        schema_editor.add_field(field.model, field)


class Migration(migrations.Migration):
    dependencies = [
        ("players", "0014_playermatchperformance"),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunPython(
                    ensure_real_date_column,
                    migrations.RunPython.noop,
                ),
            ],
            state_operations=[
                migrations.AddField(
                    model_name="playermatchperformance",
                    name="real_date",
                    field=models.DateTimeField(auto_now=True),
                ),
            ],
        ),
    ]
