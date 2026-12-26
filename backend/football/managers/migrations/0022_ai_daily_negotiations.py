from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("clubs", "0010_global_world_calendar"),
        ("managers", "0021_merge_20261224_1805"),
    ]

    operations = [
        migrations.CreateModel(
            name="AIClubTransferNegotiation",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("offered_fee", models.PositiveBigIntegerField()),
                ("seller_counter_fee", models.PositiveBigIntegerField(default=0)),
                ("agreed_fee", models.PositiveBigIntegerField(blank=True, null=True)),
                ("negotiation_rounds", models.PositiveSmallIntegerField(default=0)),
                ("status", models.CharField(choices=[("pending", "Awaiting seller response"), ("countered", "Seller countered"), ("completed", "Completed"), ("rejected", "Rejected")], default="pending", max_length=12)),
                ("next_action_date", models.DateField(db_index=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("resolved_at", models.DateTimeField(blank=True, null=True)),
                ("buyer_club", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="ai_transfer_negotiations", to="clubs.club")),
                ("listing", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="negotiations", to="managers.aiclubtransferlisting")),
            ],
            options={"ordering": ("next_action_date", "created_at")},
        ),
        migrations.CreateModel(
            name="AIClubLoanNegotiation",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("proposed_fee", models.PositiveBigIntegerField(default=0)),
                ("status", models.CharField(choices=[("pending", "Awaiting parent response"), ("completed", "Completed"), ("rejected", "Rejected")], default="pending", max_length=12)),
                ("next_action_date", models.DateField(db_index=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("resolved_at", models.DateTimeField(blank=True, null=True)),
                ("borrower_club", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="ai_loan_negotiations", to="clubs.club")),
                ("listing", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="negotiations", to="managers.aiclubloanlisting")),
            ],
            options={"ordering": ("next_action_date", "created_at")},
        ),
        migrations.AddConstraint(
            model_name="aiclubtransfernegotiation",
            constraint=models.UniqueConstraint(condition=models.Q(("status__in", ("pending", "countered"))), fields=("listing", "buyer_club"), name="uniq_pending_ai_transfer_negotiation"),
        ),
        migrations.AddConstraint(
            model_name="aiclubloannegotiation",
            constraint=models.UniqueConstraint(condition=models.Q(("status", "pending")), fields=("listing", "borrower_club"), name="uniq_pending_ai_loan_negotiation"),
        ),
    ]
