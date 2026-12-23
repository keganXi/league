from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("managers", "0014_career_loan_unsolicited_approaches"),
    ]

    operations = [
        migrations.AddField(
            model_name="careerloanoffer",
            name="duration_gameweeks",
            field=models.PositiveSmallIntegerField(default=12),
        ),
        migrations.AddField(
            model_name="careerloanoffer",
            name="playing_time",
            field=models.CharField(
                choices=[
                    ("prospect", "Develop as a prospect"),
                    ("squad", "Squad player"),
                    ("regular", "Regular starter"),
                    ("important", "Important first-team player"),
                ],
                default="regular",
                max_length=12,
            ),
        ),
        migrations.AddField(
            model_name="careerloanoffer",
            name="wage_contribution_percent",
            field=models.PositiveSmallIntegerField(default=50),
        ),
        migrations.AddField(
            model_name="careerloanoffer",
            name="recall_terms",
            field=models.CharField(
                choices=[
                    ("immediate", "Recall at any time"),
                    ("window", "Recall during transfer windows only"),
                    ("none", "No recall clause"),
                ],
                default="window",
                max_length=12,
            ),
        ),
        migrations.AddField(
            model_name="careerloanoffer",
            name="negotiation_rounds",
            field=models.PositiveSmallIntegerField(default=0),
        ),
        migrations.RunPython(
            code=lambda apps, schema_editor: [
                apps.get_model("managers", "CareerLoanOffer").objects.filter(pk=offer.pk).update(
                    duration_gameweeks=offer.listing.duration_gameweeks,
                    playing_time=offer.listing.playing_time,
                    wage_contribution_percent=offer.listing.wage_contribution_percent,
                    recall_terms=offer.listing.recall_terms,
                )
                for offer in apps.get_model("managers", "CareerLoanOffer").objects.select_related("listing").all()
            ],
            reverse_code=migrations.RunPython.noop,
        ),
        migrations.AlterField(
            model_name="careerloanoffer",
            name="status",
            field=models.CharField(
                choices=[
                    ("pending", "Pending"),
                    ("buyer_countered", "AI countered"),
                    ("agreed", "Terms agreed"),
                    ("accepted", "Accepted"),
                    ("rejected", "Rejected"),
                ],
                default="pending",
                max_length=16,
            ),
        ),
    ]
