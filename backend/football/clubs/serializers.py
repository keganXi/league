from rest_framework import serializers

# models
from clubs.models import Club, SeasonFixture, WatchToken

# serializers
from players.serializers import PlayerSerializer, PlayerTableSerializer

# Create serializers below.



class ClubSerializer(serializers.ModelSerializer):
    player_club = PlayerSerializer(required=False, read_only=True, many=True)
    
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
    
    class Meta:
        model = SeasonFixture
        fields = "__all__"