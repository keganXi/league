from rest_framework import serializers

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
