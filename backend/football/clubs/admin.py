from django.contrib import admin

# models
from clubs.models import Club, LeagueTrophy, SeasonFixture, SeasonExpectancy, WatchToken

# Register your models here.


admin.site.register(Club)
admin.site.register(SeasonFixture)
admin.site.register(SeasonExpectancy)
admin.site.register(WatchToken)
admin.site.register(LeagueTrophy)
