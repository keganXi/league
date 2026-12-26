"""football URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from players.admin_views import quick_add_player
from django.conf.urls.static import static
from football import settings

# API's
CLUBS_API = "api/clubs/"
PLAYERS_API = "api/players/"
MANAGERS_API = "api/managers/"
NEWS_API = "api/news/"


urlpatterns = [
    path("admin/quick-add-player/", admin.site.admin_view(quick_add_player), name="quick_add_player"),
    path(CLUBS_API, include("clubs.urls")),
    path(PLAYERS_API, include("players.urls")),
    path(MANAGERS_API, include("managers.urls")),
    path(NEWS_API, include("news.urls")),
    path('admin/', admin.site.urls),
]


if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
