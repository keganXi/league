from rest_framework import serializers

# models
from news.models import (
    News
)

# create serializers below.


class NewsSerializer(serializers.ModelSerializer):
    class Meta:
        model = News
        fields = "__all__"
