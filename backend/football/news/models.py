from django.db import models

# Create your models here.


class News(models.Model):
    NEWS_TYPES = [
        ("TRANSFERS", "Transfers"),
        ("SACKING", "Sacking"),
        ("GENERAL", "General"),
        ("AWARDS", "Awards"),
        ("SCOUTING", "Scouting"),
    ]

    title = models.CharField(max_length=255)
    content = models.TextField()
    news_type = models.CharField(max_length=20, choices=NEWS_TYPES, default="GENERAL")
    season = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
