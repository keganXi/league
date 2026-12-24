from rest_framework import serializers

# models
from managers.models import Manager, ManagerMonthlyAward
from clubs.serializers import LeagueTrophySerializer
from clubs.models import PreSeasonCupHonour
from players.models import AttributeRating


class ManagerMonthlyAwardSerializer(serializers.ModelSerializer):
    club_name = serializers.CharField(source="club.name", read_only=True, allow_null=True)

    class Meta:
        model = ManagerMonthlyAward
        fields = ("id", "club_name", "league", "start", "end", "month", "gameweek", "assessment_gameweeks", "wins", "draws", "losses", "points", "goals_for", "goals_against", "contenders")


# Create serializers below


class AttributeRatingSerializer(serializers.ModelSerializer):

    class Meta:
        model = AttributeRating
        fields = "__all__"


class PreSeasonCupHonourSerializer(serializers.ModelSerializer):
    cup_name = serializers.CharField(source="cup.name", read_only=True)
    club_name = serializers.CharField(source="club.name", read_only=True)

    class Meta:
        model = PreSeasonCupHonour
        fields = ("id", "cup_name", "club_name", "placement", "season_start", "season_end", "medal_awarded")


class ManagersSerializer(serializers.ModelSerializer):
    league_trophies = LeagueTrophySerializer(many=True, read_only=True)
    monthly_awards = ManagerMonthlyAwardSerializer(many=True, read_only=True)
    pre_season_cup_honours = PreSeasonCupHonourSerializer(many=True, read_only=True)
    game_management = AttributeRatingSerializer()
    man_management = AttributeRatingSerializer()
    player_development = AttributeRatingSerializer()
    tactical_awareness = AttributeRatingSerializer()
    influence = AttributeRatingSerializer()
    recruitment = AttributeRatingSerializer()

    game_management_overall = serializers.FloatField()
    man_management_overall = serializers.FloatField()
    recruitment_overall = serializers.FloatField()
    tactical_awareness_overall = serializers.FloatField()
    player_development_overall = serializers.FloatField()
    overall = serializers.FloatField()

    class Meta:
        model = Manager 
        fields = "__all__"
