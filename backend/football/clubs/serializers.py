from rest_framework import serializers

# models
from clubs.models import Club, LeagueTrophy, SeasonFixture, WatchToken

# serializers
from players.serializers import PlayerSerializer, PlayerTableSerializer

# Create serializers below.






class LeagueTrophySerializer(serializers.ModelSerializer):
    trophy_name = serializers.SerializerMethodField()
    club_name = serializers.CharField(source="club.name", read_only=True)
    manager_name = serializers.CharField(source="manager.full_name", read_only=True, allow_null=True)

    def get_trophy_name(self, obj):
        return {
            "UEFA Champions League": "Champions League",
            "Premier League": "Premier League",
            "La Liga": "La Liga",
            "Bundesliga": "Bundesliga",
            "English Championship League": "Championship",
        }.get(obj.league, obj.league)

    class Meta:
        model = LeagueTrophy
        fields = ("id", "league", "trophy_name", "club_name", "manager_name", "season_start", "season_end")


class ClubSerializer(serializers.ModelSerializer):
    player_club = PlayerSerializer(required=False, read_only=True, many=True)
    league_trophies = LeagueTrophySerializer(many=True, read_only=True)
    
    class Meta:
        model = Club
        fields = "__all__"



class WatchTokenSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = WatchToken
        fields = "__all__"



class LeagueTableSerializer(serializers.Serializer):
    pts = serializers.IntegerField()
    gp = serializers.IntegerField()
    gf = serializers.IntegerField()
    ga = serializers.IntegerField()
    gd = serializers.IntegerField()
    wins = serializers.IntegerField()
    loses = serializers.IntegerField()
    draws = serializers.IntegerField()
    image = serializers.SlugField()
    club = serializers.CharField(max_length=50)



class SeasonFixtureSerializer(serializers.ModelSerializer):
    home_image = serializers.SlugField()
    away_image = serializers.SlugField()
    home = serializers.SlugField()
    away = serializers.SlugField()
    watch_token = WatchTokenSerializer(read_only=True)
    cup_name = serializers.CharField(source="cup.name", read_only=True, allow_null=True)
    
    class Meta:
        model = SeasonFixture
        exclude = (
            "live_match_data",
            "live_match_status",
            "live_match_minute",
            "live_match_career_id",
        )