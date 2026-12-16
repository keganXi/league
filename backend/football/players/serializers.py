from rest_framework import serializers

from players.scouting import _age, _estimated_upfront, _market_valuation, _role_overall, POSITION_GROUPS
from utilities.utils import season_year

# models
from players.models import (
    Player,
    PlayerForm,
    PlayerSeasonStats,
    PlayerTrait,
    Position,
    Shortlist,
    ShortlistRecommendation,
)

# create serializers below.


class PlayerTraitSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlayerTrait
        fields = "__all__"


class PositionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Position
        fields = "__all__"


class PlayerSerializer(serializers.ModelSerializer):
    traits = PlayerTraitSerializer(read_only=True, many=True)
    alt_position = PositionSerializer(read_only=True, many=True)
    club = serializers.SlugField()
    club_name = serializers.CharField(source="club.name", read_only=True, allow_null=True)
    potm_form = serializers.IntegerField(default=0)
    potm_awards = serializers.IntegerField(default=0)

    class Meta:
        model = Player
        fields = "__all__"


class ShortlistRecommendationSerializer(serializers.ModelSerializer):
    player = PlayerSerializer(read_only=True)

    class Meta:
        model = ShortlistRecommendation
        fields = "__all__"

    def to_representation(self, instance):
        data = super().to_representation(instance)
        # Backfill values at read time for recommendation rows created before
        # valuation snapshots were added. New scouting runs persist the snapshot.
        if not instance.market_value:
            player = instance.player
            position_group = next(
                (group for group, positions in POSITION_GROUPS.items()
                 if player.position in positions),
                None,
            )
            overall = _role_overall(player, position_group) if position_group else instance.current_overall
            age = _age(player, instance.season_start or season_year()["start"])
            forms = [item.form for item in list(player.form.all())[:5]]
            form = round(sum(forms) / len(forms), 2) if forms else 6.5
            valuation = _market_valuation(overall, age, form)
            data.update(valuation)
            data["estimated_upfront"] = _estimated_upfront(valuation["market_value"])
        return data


class ShortlistSerializer(serializers.ModelSerializer):
    club_name = serializers.CharField(source="club.name", read_only=True)
    players = PlayerSerializer(many=True, read_only=True)
    recommendations = ShortlistRecommendationSerializer(many=True, read_only=True)

    class Meta:
        model = Shortlist
        fields = "__all__"


class PlayerFormSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlayerForm
        fields = "__all__"


class PlayerSeasonStatsSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlayerSeasonStats
        fields = "__all__"


class PlayerTableSerializer(serializers.ModelSerializer):
    club = serializers.SlugField()
    form_rating = serializers.FloatField(required=False, default=6.0)

    clean_sheets = serializers.IntegerField(required=False, default=0)
    shot_conversion = serializers.FloatField(required=False, default=0.0)
    goals = serializers.IntegerField(required=False, default=0)
    assists = serializers.IntegerField(required=False, default=0)
    shots = serializers.IntegerField(required=False, default=0)
    dribbles = serializers.IntegerField(required=False, default=0)
    dribbles_complete = serializers.IntegerField(required=False, default=0)

    class Meta:
        model = Player
        fields = [
            "club",
            "image",
            "full_name",
            "form_rating",
            "goals",
            "assists",
            "shots",
            "clean_sheets",
            "shot_conversion",
            "dribbles",
            "dribbles_complete"
        ]
