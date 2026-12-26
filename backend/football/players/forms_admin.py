from django import forms
from django.db import transaction

from clubs.models import Club
from players.models import (
    AttributeRating,
    FootChoices,
    MoraleChoices,
    Player,
    PositionChoices,
    SquadStatusChoices,
    TransferStatusChoices,
)


ATTRIBUTE_FIELDS = (
    "gk", "passing", "control", "vision", "positioning", "dribbling",
    "shooting", "finishing", "heading", "interceptions", "tackling",
    "speed", "fitness", "stamina", "crossing", "physicality",
)


class QuickAddPlayerForm(forms.Form):
    full_name = forms.CharField(max_length=100)
    club = forms.ModelChoiceField(queryset=Club.objects.only("id", "name").order_by("name"))
    age = forms.IntegerField(min_value=15, max_value=50, initial=20)
    height = forms.IntegerField(min_value=140, max_value=230, initial=180)
    strong_foot = forms.ChoiceField(choices=FootChoices.choices, initial=FootChoices.RIGHT)
    morale = forms.ChoiceField(choices=MoraleChoices.choices, initial=MoraleChoices.CONTENT)
    position = forms.ChoiceField(choices=PositionChoices.choices)
    squad_status = forms.ChoiceField(choices=SquadStatusChoices.choices, initial=SquadStatusChoices.SQUAD)
    value = forms.IntegerField(min_value=0, initial=1000000)
    transfer_status = forms.ChoiceField(choices=TransferStatusChoices.choices, initial=TransferStatusChoices.NOT_FOR_SALE)
    potential = forms.FloatField(min_value=0, max_value=10, initial=7.0)
    image = forms.ImageField(required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for attribute in ATTRIBUTE_FIELDS:
            self.fields["attribute_" + attribute] = forms.FloatField(
                label=attribute.replace("_", " ").title(),
                min_value=0,
                max_value=10,
                initial=6.0,
            )

    @transaction.atomic
    def save(self):
        if not self.is_valid():
            raise ValueError("Cannot save an invalid player form.")

        data = self.cleaned_data
        attributes = {
            name: AttributeRating.objects.create(rating=data["attribute_" + name])
            for name in ATTRIBUTE_FIELDS
        }
        player = Player.objects.create(
            full_name=data["full_name"],
            club=data["club"],
            age=data["age"],
            height=data["height"],
            strong_foot=data["strong_foot"],
            morale=data["morale"],
            position=data["position"],
            squad_status=data["squad_status"],
            value=data["value"],
            transfer_status=data["transfer_status"],
            potential=data["potential"],
            image=data.get("image") or "",
            **attributes,
        )
        return player
