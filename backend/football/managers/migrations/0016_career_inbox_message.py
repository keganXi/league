from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("managers", "0015_career_loan_term_negotiations"),
    ]

    operations = [
        migrations.CreateModel(
            name="CareerInboxMessage",
            fields=[
                ("id", models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("event_key", models.CharField(max_length=180)),
                ("category", models.CharField(default="transfer", max_length=24)),
                ("sender", models.CharField(default="Transfer Desk", max_length=100)),
                ("subject", models.CharField(max_length=180)),
                ("body", models.TextField()),
                ("is_read", models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("career", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="inbox_messages", to="managers.managercareer")),
            ],
            options={"ordering": ("-created_at", "-id")},
        ),
        migrations.AddConstraint(
            model_name="careerinboxmessage",
            constraint=models.UniqueConstraint(fields=("career", "event_key"), name="uniq_career_inbox_event"),
        ),
    ]
