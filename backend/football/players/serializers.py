import re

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
    potm_award_history = serializers.SerializerMethodField()

    def get_potm_award_history(self, player):
        return list(player.awards.filter(title="Premier League PTOM").order_by("-gameweek").values("id", "month", "gameweek", "start", "end"))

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
        # Recalculate from the current valuation model so existing shortlist
        # snapshots also reflect market-wide valuation tuning.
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

        # Always derive the upfront instalment from the current market value,
        # including rows that already have a valuation snapshot but retain an
        # older 35% upfront amount.
        market_value = data.get("market_value") or 0
        upfront = _estimated_upfront(market_value)
        data["estimated_upfront"] = upfront

        # Recommendation reasons are stored when scouting runs, so normalize
        # older rows that still describe an asking fee and a 35% instalment.
        reason = data.get("reason", "")
        legacy_financial_text = re.compile(
            r" Estimated fee £[\d,]+; estimated initial instalment "
            r"£[\d,]+ \([^)]*\), with the remaining transfer balance "
            r"paid in staged instalments\."
        )
        replacement = (
            f" Market value £{market_value:,}; estimated upfront "
            f"£{upfront:,} (65% of market value), with the remaining balance "
            f"paid in staged instalments."
        )
        data["reason"] = legacy_financial_text.sub(replacement, reason)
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
    shots_on_target = serializers.IntegerField(required=False, default=0)
    xg = serializers.FloatField(required=False, default=0.0)
    xa = serializers.FloatField(required=False, default=0.0)
    tackles = serializers.IntegerField(required=False, default=0)
    interceptions = serializers.IntegerField(required=False, default=0)
    passes = serializers.IntegerField(required=False, default=0)
    passes_complete = serializers.IntegerField(required=False, default=0)
    crosses = serializers.IntegerField(required=False, default=0)
    crosses_complete = serializers.IntegerField(required=False, default=0)
    chance_creation = serializers.IntegerField(required=False, default=0)
    chance_creation_complete = serializers.IntegerField(required=False, default=0)
    minutes_played = serializers.FloatField(required=False, default=0.0)
    saves = serializers.IntegerField(required=False, default=0)
    progressive_carries = serializers.IntegerField(required=False, default=0)
    progressive_passes = serializers.IntegerField(required=False, default=0)
    progressive_carry_attempts = serializers.IntegerField(required=False, default=0)
    progressive_pass_attempts = serializers.IntegerField(required=False, default=0)
    xg_xa = serializers.FloatField(required=False, default=0.0)
    defensive_contributions = serializers.IntegerField(required=False, default=0)
    progressive_pass_success_rate = serializers.FloatField(required=False, default=0.0)
    progressive_carry_success_rate = serializers.FloatField(required=False, default=0.0)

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
            "dribbles_complete",
            "shots_on_target",
            "xg",
            "xa",
            "tackles",
            "interceptions",
            "passes",
            "passes_complete",
            "crosses",
            "crosses_complete",
            "chance_creation",
            "chance_creation_complete",
            "minutes_played",
            "saves",
            "progressive_carries",
            "progressive_passes",
            "progressive_carry_attempts",
            "progressive_pass_attempts",
            "xg_xa",
            "defensive_contributions",
            "progressive_pass_success_rate",
            "progressive_carry_success_rate"
        ]
