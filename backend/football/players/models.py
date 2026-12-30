import statistics
import random

from clubs.models import Club, LeagueChoices, SeasonTimeStamp
from django.db import models
from django.db.models import Case, F, Q, When
from django.db.models.functions import Round
from utilities.utils import season_year
from players.style_badges import build_style_badges

# querysets.
from players.model_querysets.queryset import (
    PlayerQuerySet,
    PlayerTraitQuerySet,
    PositionQuerySet,
)

# Create your models here.


class FootChoices(models.TextChoices):
    RIGHT = "Right"
    LEFT = "Left"


class PositionChoices(models.TextChoices):
    ST = "ST"
    LS = "LS"
    RS = "RS"
    LW = "LW"
    RW = "RW"
    LM = "LM"
    RM = "RM"
    CAM = "CAM"
    CM = "CM"
    RCM = "RCM"
    LCM = "LCM"
    CDM = "CDM"
    LAM = "LAM"
    RAM = "RAM"
    RCDM = "RCDM"
    LCDM = "LCDM"
    CB = "CB"
    RCB = "RCB"
    LCB = "LCB"
    RB = "RB"
    RWB = "RWB"
    LWB = "LWB"
    LB = "LB"
    GK = "GK"


class SquadStatusChoices(models.TextChoices):
    STAR = "Star"
    IMPORTANT = "Important"
    SQUAD = "Squad"
    ROTATIONAL = "Rotational"
    SPORADIC = "Sporadic"


class TraitChoices(models.TextChoices):
    CREATIVE_MACHINE = "Creative Machine"
    GOAL_MACHINE = "Goal Machine"
    DRIBBLER = "Dribbler"


class TransferStatusChoices(models.TextChoices):
    NOT_FOR_SALE = "Not For Sale"
    TRANSFER_LISTED = "Transfer Listed"
    LOAN_LISTED = "Loan Listed"
    FREE_AGENT = "Free Agent"


class MoraleChoices(models.TextChoices):
    GOOD = "Good"
    CONTENT = "Content"
    VERY_HAPPY = "Very Happy"
    UNHAPPY = "Unhappy"
    EXPLORING_OPTIONS = "Exploring Options"


class PremierLeagueAwardChoices(models.TextChoices):
    PTOM = "Premier League PTOM"
    CHAMPIONSHIP_PTOM = "Championship Player of the Month"
    LA_LIGA_PTOM = "La Liga Player of the Month"
    BUNDESLIGA_PTOM = "Bundesliga Player of the Month"
    POTS = "Premier League Player Of The Season"
    YPOTS = "Premier League Young Player Of The Season"
    GOLDEN_BOOT = "Premier League Golden Boot"
    GOLDEN_GLOVE = "Premier League Golden Glove"


class TransferStatus(models.TextChoices):
    LOAN = "Loan"
    PERMANENT = "Permanent"


class AttributeRating(models.Model):
    rating = models.FloatField(default=0.0)
    improved = models.FloatField(default=0.0)

    def __str__(self):
        return f"{self.rating} | +{self.improved}"

    def overall(self):
        return self.rating + self.improved


class PlayerTrait(models.Model):
    title = models.CharField(max_length=20, choices=TraitChoices.choices)

    def __str__(self):
        return f"{self.title}"

    objects = PlayerTraitQuerySet.as_manager()


class PlayerForm(SeasonTimeStamp):
    form = models.FloatField(default=0.0)
    gw = models.IntegerField(default=0)

    def save(self, *args, **kwargs):
        self.form = round(max(0.0, min(10.0, float(self.form))), 2)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.form} | gw {self.gw}"


class PlayerAwards(SeasonTimeStamp):
    title = models.CharField(max_length=100, choices=PremierLeagueAwardChoices.choices)
    month = models.CharField(max_length=12, null=True, blank=True)
    gameweek = models.IntegerField(null=True, blank=True)
    contenders = models.JSONField(default=list, blank=True)
    assessment_gameweeks = models.JSONField(default=list, blank=True)

    def __str__(self):
        return f"{self.title}"


class Position(models.Model):
    title = models.CharField(max_length=10, choices=PositionChoices.choices)

    def __str__(self):
        return f"{self.title}"

    objects = PositionQuerySet.as_manager()


class PlayerSeasonStats(SeasonTimeStamp):
    goals = models.IntegerField(default=0)
    assists = models.IntegerField(default=0)
    apps = models.IntegerField(default=0)
    shots = models.IntegerField(default=0)
    tackles = models.IntegerField(default=0)
    tackles_complete = models.IntegerField(default=0)
    dribbles = models.IntegerField(default=0)
    dribbles_complete = models.IntegerField(default=0)
    interceptions = models.IntegerField(default=0)
    interceptions_complete = models.IntegerField(default=0)
    passes = models.IntegerField(default=0)
    passes_complete = models.IntegerField(default=0)
    chance_creation = models.IntegerField(default=0)

    def __str__(self):
        return f"apps: {self.apps} | goals: {self.goals} | assists: {self.assists}"


class Player(models.Model):
    slug = models.SlugField(null=True)
    full_name = models.CharField(max_length=100)
    image = models.ImageField(upload_to="upload/players/", default=None)
    age = models.IntegerField()
    height = models.IntegerField()
    strong_foot = models.CharField(max_length=10, choices=FootChoices.choices)
    morale = models.CharField(max_length=20, choices=MoraleChoices.choices)
    club = models.ForeignKey(
        to=Club, on_delete=models.CASCADE, null=True, related_name="player_club"
    )
    awards = models.ManyToManyField(to=PlayerAwards, blank=True)
    position = models.CharField(max_length=5, choices=PositionChoices.choices)
    alt_position = models.ManyToManyField(to=Position, blank=True)
    xg = models.FloatField(default=0.0)
    career_stats = models.ManyToManyField(to=PlayerSeasonStats, blank=True)
    squad_status = models.CharField(max_length=20, choices=SquadStatusChoices.choices)
    gk = models.ForeignKey(
        to=AttributeRating,
        on_delete=models.CASCADE,
        null=True,
        related_name="player_gk",
    )
    passing = models.ForeignKey(
        to=AttributeRating,
        on_delete=models.CASCADE,
        null=True,
        related_name="player_passing",
    )
    control = models.ForeignKey(
        to=AttributeRating,
        on_delete=models.CASCADE,
        null=True,
        related_name="player_control",
    )
    vision = models.ForeignKey(
        to=AttributeRating,
        on_delete=models.CASCADE,
        null=True,
        related_name="player_vision",
    )
    positioning = models.ForeignKey(
        to=AttributeRating,
        on_delete=models.CASCADE,
        null=True,
        related_name="player_positioning",
    )
    dribbling = models.ForeignKey(
        to=AttributeRating,
        on_delete=models.CASCADE,
        null=True,
        related_name="player_dribbling",
    )
    shooting = models.ForeignKey(
        to=AttributeRating,
        on_delete=models.CASCADE,
        null=True,
        related_name="player_shooting",
    )
    finishing = models.ForeignKey(
        to=AttributeRating,
        on_delete=models.CASCADE,
        null=True,
        related_name="player_finishing",
    )
    heading = models.ForeignKey(
        to=AttributeRating,
        on_delete=models.CASCADE,
        null=True,
        related_name="player_heading",
    )
    interceptions = models.ForeignKey(
        to=AttributeRating,
        on_delete=models.CASCADE,
        null=True,
        related_name="player_interceptions",
    )
    tackling = models.ForeignKey(
        to=AttributeRating,
        on_delete=models.CASCADE,
        null=True,
        related_name="player_tackling",
    )
    speed = models.ForeignKey(
        to=AttributeRating,
        on_delete=models.CASCADE,
        null=True,
        related_name="player_speed",
    )
    fitness = models.ForeignKey(
        to=AttributeRating,
        on_delete=models.CASCADE,
        null=True,
        related_name="player_fitness",
    )
    stamina = models.ForeignKey(
        to=AttributeRating,
        on_delete=models.CASCADE,
        null=True,
        related_name="player_stamina",
    )
    crossing = models.ForeignKey(
        to=AttributeRating,
        on_delete=models.CASCADE,
        null=True,
        related_name="player_crossing",
    )
    physicality = models.ForeignKey(
        to=AttributeRating,
        on_delete=models.CASCADE,
        null=True,
        related_name="player_physicality",
    )
    traits = models.ManyToManyField(to=PlayerTrait, blank=True)
    form = models.ManyToManyField(to=PlayerForm, blank=True)
    value = models.IntegerField()
    transfer_status = models.CharField(
        max_length=50, choices=TransferStatusChoices.choices
    )
    suspended_matches = models.PositiveSmallIntegerField(default=0)
    potential = models.FloatField(default=0.0)

    objects = PlayerQuerySet.as_manager()

    def __str__(self):
        return f"{self.full_name}"

    def _mip(self):
        # Manager Impact On Player (MIP)
        manager_ovr = self.club.manager_club.first().manager_overall()
        weights = [0, 0.1, 0.2, 0.3]
        probabilities = [1, 1, 1, 1]
        if manager_ovr >= 9.0:
            probabilities = [0.5, 1.5, 2.5, 5.5]
        elif manager_ovr >= 8.8:
            probabilities = [0.5, 2.5, 4, 3]
        elif manager_ovr >= 8.4:
            probabilities = [1.5, 5.5, 2, 1]
        elif manager_ovr >= 8.0:
            probabilities = [4, 4.5, 1, 0.5]
        elif manager_ovr >= 7.6:
            probabilities = [5, 4, 0.5, 0.5]
        elif manager_ovr >= 7.2:
            probabilities = [6, 3, 0.5, 0.5]
        elif manager_ovr >= 6.8:
            probabilities = [7, 2, 0.5, 0.5]
        elif manager_ovr >= 6.4:
            probabilities = [7.5, 1.5, 0.5, 0.5]
        else:
            probabilities = [8, 1, 0.5 ,0.5]

        return random.choices(weights, weights=probabilities, k=1)[0]

    def _form_attribute_impact(self, forms=None):
        """Return the form-only attribute modifier, excluding manager influence."""
        if forms is None:
            forms = list(self.form.all().order_by("-gw")[:5])
        else:
            forms = list(forms)[:5]
        ratings = [
            float(item.form if hasattr(item, "form") else item)
            for item in forms
        ]
        if not ratings:
            return 0.0

        avg_form = statistics.mean(ratings)
        if avg_form >= 8.4:
            return 0.15
        if avg_form >= 7.7:
            return 0.08
        if avg_form <= 6.0:
            return -0.20
        if avg_form < 6.8:
            return -0.10
        return 0.0

    def _form_impact(self):
        if not self.form.exists():
            return 0.0
        # Manager influence remains separate from the form-only modifier.
        return self._form_attribute_impact() + self._mip()

    def as_dict(self):
        impact = self._form_impact()
        return {
            "full_name": self.full_name,
            "id": self.id,
            "player_id": self.id,
            "image": self.image.url if self.image else "",
            "age": self.dob(),
            "player_age": self.age,
            "height": self.height,
            "strong_foot": self.strong_foot,
            "morale": self.morale,
            "club": self.club.name,
            "awards": [item.title for item in self.awards.all()],
            "position": self.position,
            "alt_position": [item.title for item in self.alt_position.all()],
            "xg": self.xg,
            "squad_status": self.squad_status,
            "gk": self.gk.overall(),
            "control": self.control.overall() + impact,
            "passing": self.passing.overall() + impact,
            "vision": self.vision.overall() + impact,
            "positioning": self.positioning.overall() + impact,
            "dribbling": self.dribbling.overall() + impact,
            "shooting": self.shooting.overall() + impact,
            "finishing": self.finishing.overall() + impact,
            "heading": self.heading.overall() + impact,
            "interceptions": self.interceptions.overall() + impact,
            "tackling": self.tackling.overall() + impact,
            "speed": self.speed.overall() + impact,
            "crossing": self.crossing.overall() + impact,
            "physicality": self.physicality.overall() + impact,
            "fitness": self.fitness.overall() + impact,
            "stamina": self.stamina.overall() + impact,
            "style_badges": build_style_badges(
                speed=self.speed.overall(),
                dribbling=self.dribbling.overall(),
                vision=self.vision.overall(),
                passing=self.passing.overall(),
                positioning=self.positioning.overall(),
                interceptions=self.interceptions.overall(),
                tackling=self.tackling.overall(),
                physicality=self.physicality.overall(),
                position=self.position,
            ),
            "traits": [item.title for item in self.traits.all()],
            "form": [item.form for item in self.form.all()],
            "value": self.value,
            "transfer_status": self.transfer_status,
        }

    def save(self, *args, **kwargs):
        self.slug = f"{self.full_name}".replace(" ", "-").lower()
        super(Player, self).save(*args, **kwargs)

    def update_career_goals(self):
        if self.career_stats.filter(start=season_year()["start"]).exists():
            career_stats = self.career_stats.filter(
                start=season_year()["start"]
            ).first()
            career_stats.goals = career_stats.goals + 1
            career_stats.save()
        else:
            self.career_stats.create(
                start=season_year()["start"], end=season_year()["end"], goals=1
            )

    def update_career_assists(self):
        if self.career_stats.filter(start=season_year()["start"]).exists():
            career_stats = self.career_stats.filter(
                start=season_year()["start"]
            ).first()
            career_stats.assists = career_stats.assists + 1
            career_stats.save()
        else:
            self.career_stats.create(
                start=season_year()["start"], end=season_year()["end"], assists=1
            )

    def update_shots(self, shots):
        if self.career_stats.filter(start=season_year()["start"]).exists():
            career_stats = self.career_stats.filter(
                start=season_year()["start"]
            ).first()
            career_stats.shots = career_stats.shots + shots
            career_stats.save()
        else:
            self.career_stats.create(
                start=season_year()["start"], end=season_year()["end"], shots=1
            )

    def update_dribbles(self, dribbles):
        if self.career_stats.filter(start=season_year()["start"]).exists():
            career_stats = self.career_stats.filter(
                start=season_year()["start"]
            ).first()
            career_stats.dribbles = career_stats.dribbles + dribbles
            career_stats.save()
        else:
            self.career_stats.create(
                start=season_year()["start"], end=season_year()["end"], dribbles=1
            )

    def update_dribbles_complete(self, dribbles_complete):
        if self.career_stats.filter(start=season_year()["start"]).exists():
            career_stats = self.career_stats.filter(
                start=season_year()["start"]
            ).first()
            career_stats.dribbles_complete = career_stats.dribbles_complete + dribbles_complete
            career_stats.save()
        else:
            self.career_stats.create(
                start=season_year()["start"], end=season_year()["end"], dribbles_complete=1
            )

    def update_career_apps(self):
        if self.career_stats.filter(start=season_year()["start"]).exists():
            career_stats = self.career_stats.filter(
                start=season_year()["start"]
            ).first()
            career_stats.apps = career_stats.apps + 1
            career_stats.save()
        else:
            self.career_stats.create(
                start=season_year()["start"], end=season_year()["end"], apps=1
            )

    def update_stamina(self, stamina):
        # Stamina is current energy, not a permanent attribute upgrade.
        rating_cap = max(0.0, 10.0 - float(self.stamina.improved or 0.0))
        self.stamina.rating = min(rating_cap, max(0.0, float(stamina or 0.0)))
        self.stamina.save()

    def recover_stamina(self):
        # Post-match recovery is capped against the effective 10.0 maximum.
        rating_cap = max(0.0, 10.0 - float(self.stamina.improved or 0.0))
        self.stamina.rating = min(
            rating_cap, max(0.0, float(self.stamina.rating or 0.0)) + 0.8
        )
        self.stamina.save()

    def overall(self):
        return self.overall()

    def dob(self):
        return season_year()["start"] - self.age

    def development_overall(self):
        """Return the position-weighted rating used to enforce a player's potential."""
        position_attributes = {
            "GK": ("positioning", "gk"),
            "CB": ("positioning", "tackling", "interceptions", "physicality"),
            "RCB": ("positioning", "tackling", "interceptions", "physicality"),
            "LCB": ("positioning", "tackling", "interceptions", "physicality"),
            "RB": ("positioning", "tackling", "interceptions", "crossing", "passing", "speed"),
            "LB": ("positioning", "tackling", "interceptions", "crossing", "passing", "speed"),
            "CDM": ("positioning", "interceptions", "physicality", "passing"),
            "CM": ("positioning", "vision", "passing"),
            "CAM": ("positioning", "vision", "passing"),
            "LW": ("positioning", "shooting", "dribbling", "crossing", "passing", "speed"),
            "RW": ("positioning", "shooting", "dribbling", "crossing", "passing", "speed"),
            "ST": ("positioning", "finishing", "shooting"),
        }
        ratings = [
            getattr(self, name).overall()
            for name in position_attributes.get(self.position, ())
            if getattr(self, name, None) is not None
        ]
        return statistics.mean(ratings) if ratings else 0.0

    def update_attributes(self, rating):
        # Academy graduates retain their generated ceiling throughout development.
        if self.potential > 0:
            remaining_growth = max(0.0, self.potential - self.development_overall())
            rating = min(float(rating), remaining_growth)
        if rating <= 0:
            return
        if self.position in [PositionChoices.LW, PositionChoices.RW]:
            self.passing.improved = self.passing.improved + rating
            self.passing.save()

            self.positioning.improved = self.positioning.improved + rating
            self.positioning.save()

            self.crossing.improved = self.crossing.improved + rating
            self.crossing.save()

            self.dribbling.improved = self.dribbling.improved + rating
            self.dribbling.save()

        elif self.position in [PositionChoices.ST]:
            self.positioning.improved = self.positioning.improved + rating
            self.positioning.save()

            self.finishing.improved = self.finishing.improved + rating
            self.finishing.save()

            self.shooting.improved = self.shooting.improved + rating
            self.shooting.save()

        elif self.position in [PositionChoices.CAM]:
            self.passing.improved = self.passing.improved + rating
            self.passing.save()

            self.positioning.improved = self.positioning.improved + rating
            self.positioning.save()

            self.vision.improved = self.vision.improved + rating
            self.vision.save()

            self.crossing.improved = self.crossing.improved + rating
            self.crossing.save()

            self.dribbling.improved = self.dribbling.improved + rating
            self.dribbling.save()

        elif self.position in [PositionChoices.CM]:
            self.passing.improved = self.passing.improved + rating
            self.passing.save()

            self.positioning.improved = self.positioning.improved + rating
            self.positioning.save()

            self.vision.improved = self.vision.improved + rating
            self.vision.save()

            self.interceptions.improved = self.interceptions.improved + rating
            self.interceptions.save()

        elif self.position in [PositionChoices.CDM]:
            self.passing.improved = self.passing.improved + rating
            self.passing.save()

            self.positioning.improved = self.positioning.improved + rating
            self.positioning.save()

            self.tackling.improved = self.tackling.improved + rating
            self.tackling.save()

            self.interceptions.improved = self.interceptions.improved + rating
            self.interceptions.save()

            self.physicality.improved = self.physicality.improved + rating
            self.physicality.save()

        elif self.position in [PositionChoices.CB]:
            self.passing.improved = self.passing.improved + rating
            self.passing.save()

            self.positioning.improved = self.positioning.improved + rating
            self.positioning.save()

            self.tackling.improved = self.tackling.improved + rating
            self.tackling.save()

            self.interceptions.improved = self.interceptions.improved + rating
            self.interceptions.save()

            self.physicality.improved = self.physicality.improved + rating
            self.physicality.save()

        elif self.position in [PositionChoices.RB, PositionChoices.LB]:
            self.passing.improved = self.passing.improved + rating
            self.passing.save()

            self.positioning.improved = self.positioning.improved + rating
            self.positioning.save()

            self.tackling.improved = self.tackling.improved + rating
            self.tackling.save()

            self.interceptions.improved = self.interceptions.improved + rating
            self.interceptions.save()

            self.crossing.improved = self.crossing.improved + rating
            self.crossing.save()

            self.dribbling.improved = self.dribbling.improved + rating
            self.dribbling.save()

        elif self.position in [PositionChoices.GK]:
            self.passing.improved = self.passing.improved + rating
            self.passing.save()

            self.positioning.improved = self.positioning.improved + rating
            self.positioning.save()

            self.gk.improved = self.gk.improved + rating
            self.gk.save()

    def average_season(self):
        self.update_attributes(0.1)

    def good_season(self):
        self.update_attributes(0.1)

    def very_good_season(self):
        self.update_attributes(0.2)

    def excellent_season(self):
        if self.club.league == LeagueChoices.PREMIER_LEAGUE:
            self.update_attributes(0.3)
        else:
            self.update_attributes(0.2)

    def world_class_season(self):
        if self.club.league == LeagueChoices.PREMIER_LEAGUE:
            self.update_attributes(0.4)
        else:
            self.update_attributes(0.2)

    def update_goalscorers(self, rating):
        finishing_overall = self.finishing.rating + self.finishing.improved
        if finishing_overall + rating > 9.4 and finishing_overall < 94:
            self.finishing.improved = self.finishing.improved + 0.1
            self.finishing.save()

        elif finishing_overall + rating < 9.4:
            self.finishing.improved = self.finishing.improved + rating
            self.finishing.save()

        shooting_overall = self.shooting.rating + self.shooting.improved
        if shooting_overall + rating > 9.4 and shooting_overall < 94:
            self.shooting.improved = self.shooting.improved + 0.1
            self.shooting.save()

        elif shooting_overall + rating < 9.4:
            self.shooting.improved = self.shooting.improved + rating
            self.shooting.save()

        if self.position in [PositionChoices.ST]:
            positioning_overall = self.positioning.rating + self.positioning.improved

            if positioning_overall + rating > 9.4 and positioning_overall < 94:
                self.positioning.improved = self.positioning.improved + 0.1
                self.positioning.save()

            elif positioning_overall + rating < 9.4:
                self.positioning.improved = self.positioning.improved + rating
                self.positioning.save()


class Transfer(SeasonTimeStamp):
    slug = models.SlugField(null=True)
    player = models.ForeignKey(
        to=Player, on_delete=models.CASCADE, related_name="transfer_player", default=""
    )
    club_in = models.ForeignKey(
        to=Club, on_delete=models.CASCADE, related_name="transfer_club_in", default=""
    )
    club_out = models.ForeignKey(
        to=Club, on_delete=models.CASCADE, related_name="transfer_club_out", default=""
    )
    cost = models.IntegerField()
    upfront_paid = models.PositiveBigIntegerField(default=0)
    outstanding_amount = models.PositiveBigIntegerField(default=0)
    instalment_due_season = models.IntegerField(null=True, blank=True)
    instalment_paid_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(
        max_length=100, choices=TransferStatus.choices, default=TransferStatus.PERMANENT
    )

    def __str__(self):
        return f"{self.status} | {self.player.full_name} - IN {self.club_in.name}, OUT {self.club_out.name} - {self.cost}"

    def save(self, *args, **kwargs):
        self.slug = f"transfer {self.player.full_name} {self.status}".replace(
            " ", "-"
        ).lower()
        super(Transfer, self).save(*args, **kwargs)


class Shortlist(models.Model):
    slug = models.SlugField(null=True)
    club = models.ForeignKey(
        to=Club, on_delete=models.CASCADE, related_name="shortlist_club", default=""
    )
    players = models.ManyToManyField(to=Player)

    def save(self, *args, **kwargs):
        self.slug = f"{self.club.name} shortlist".replace(" ", "-").lower()
        super(Shortlist, self).save(*args, **kwargs)


class ShortlistRecommendation(models.Model):
    WINDOW_CHOICES = [
        ("JANUARY", "January window"),
        ("SUMMER", "Summer window"),
    ]
    PRIORITY_CHOICES = [
        ("CRITICAL", "Critical"),
        ("HIGH", "High"),
        ("MEDIUM", "Medium"),
        ("LOW", "Low"),
    ]

    shortlist = models.ForeignKey(
        to=Shortlist, on_delete=models.CASCADE, related_name="recommendations"
    )
    player = models.ForeignKey(
        to=Player, on_delete=models.CASCADE, related_name="shortlist_recommendations"
    )
    target_position = models.CharField(max_length=30)
    window = models.CharField(max_length=10, choices=WINDOW_CHOICES)
    season_start = models.IntegerField(default=0)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default="MEDIUM")
    fit_score = models.FloatField(default=0.0)
    current_overall = models.FloatField(default=0.0)
    projected_ceiling = models.FloatField(default=0.0)
    estimated_fee = models.BigIntegerField(default=0)
    estimated_upfront = models.BigIntegerField(default=0)
    market_value = models.BigIntegerField(default=0)
    value_change_amount = models.BigIntegerField(default=0)
    value_change_percent = models.FloatField(default=0.0)
    reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-fit_score", "estimated_fee")
        unique_together = ("shortlist", "player", "window", "season_start")

    def __str__(self):
        return f"{self.player} - {self.target_position} ({self.window})"


class ScoutingRun(models.Model):
    league = models.CharField(max_length=50)
    season_start = models.IntegerField()
    gameweek = models.IntegerField()
    window = models.CharField(max_length=10, choices=ShortlistRecommendation.WINDOW_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("league", "season_start", "gameweek")

    def __str__(self):
        return f"{self.league} GW{self.gameweek} {self.window}"


class PlayerMatchPerformance(SeasonTimeStamp):
    """Player contribution snapshot for one completed fixture in any competition."""
    fixture = models.ForeignKey("clubs.SeasonFixture", on_delete=models.CASCADE, related_name="player_performances")
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="match_performances")
    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="player_match_performances")
    gw = models.PositiveIntegerField()
    match_rating = models.FloatField(default=0.0)
    goals = models.PositiveIntegerField(default=0)
    assists = models.PositiveIntegerField(default=0)
    shots = models.PositiveIntegerField(default=0)
    shots_on_target = models.PositiveIntegerField(default=0)
    xg = models.FloatField(default=0.0)
    xa = models.FloatField(default=0.0)
    dribbles = models.PositiveIntegerField(default=0)
    dribbles_complete = models.PositiveIntegerField(default=0)
    progressive_carries = models.PositiveIntegerField(default=0)
    progressive_passes = models.PositiveIntegerField(default=0)
    progressive_carry_attempts = models.PositiveIntegerField(default=0)
    progressive_pass_attempts = models.PositiveIntegerField(default=0)
    interceptions = models.PositiveIntegerField(default=0)
    tackles = models.PositiveIntegerField(default=0)
    crosses = models.PositiveIntegerField(default=0)
    crosses_complete = models.PositiveIntegerField(default=0)
    passes = models.PositiveIntegerField(default=0)
    passes_complete = models.PositiveIntegerField(default=0)
    chance_creation = models.PositiveIntegerField(default=0)
    chance_creation_complete = models.PositiveIntegerField(default=0)
    saves = models.PositiveIntegerField(default=0)
    minutes_played = models.FloatField(default=0.0)
    match_position = models.CharField(max_length=5, choices=PositionChoices.choices, blank=True, default="")
    appeared = models.BooleanField(default=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=("fixture", "player"), name="uniq_player_fixture_performance")]
        ordering = ("-gw", "player__full_name")

    def save(self, *args, **kwargs):
        self.match_rating = round(max(0.0, min(10.0, float(self.match_rating or 0.0))), 2)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.player} | GW {self.gw} | {self.match_rating}"
