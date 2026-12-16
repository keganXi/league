from django.contrib import admin

# models
from players.models import (
    AttributeRating,
    Player,
    PlayerSeasonStats,
    Shortlist,
    ShortlistRecommendation,
    ScoutingRun,
    Transfer,
)

# Register your models here.
admin.site.register(Player)
admin.site.register(AttributeRating)
admin.site.register(PlayerSeasonStats)
admin.site.register(Transfer)
admin.site.register(Shortlist)

admin.site.register(ShortlistRecommendation)
admin.site.register(ScoutingRun)
