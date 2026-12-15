import random

from django.db import models
from django.db.models import Case, F, Q, When
from django.db.models.functions import Round
from utilities.utils import season_year

# Create model querysets below.


class PlayerTraitQuerySet(models.QuerySet):
    def trait_get_or_create(self, trait: str):
        """
        NOTE:
            check if trait exists if not then the
            traits will be created.

        @return
            - instance (PlayerTrait)
        """
        if not self.filter(title=trait).exists():
            self.create(title=trait)

        return self.get(title=trait)


class PlayerQuerySet(models.QuerySet):
    def overall(self):

        qs = (
            self.annotate(
                dob=season_year()["start"] - F("age"),
                # control_improved=Round(F("control__improved"), 1),
                positioning_improved=Round(F("positioning__improved"), 1),
                passing_improved=Round(F("passing__improved"), 1),
                vision_improved=Round(F("vision__improved"), 1),
                fitness_improved=Round(F("fitness__improved"), 1),
                stamina_improved=Round(F("stamina__improved"), 1),
                shooting_improved=Round(F("shooting__improved"), 1),
                dribbling_improved=Round(F("dribbling__improved"), 1),
                speed_improved=Round(F("speed__improved"), 1),
                crossing_improved=Round(F("crossing__improved"), 1),
                finishing_improved=Round(F("finishing__improved"), 1),
                # heading_improved=Round(F("heading__improved"), 1),
                tackling_improved=Round(F("tackling__improved"), 1),
                interceptions_improved=Round(F("interceptions__improved"), 1),
                gk_improved=Round(F("gk__improved"), 1),
                physicality_improved=Round(F("physicality__improved"), 1),
                positioning_overall=Round(
                    F("positioning__rating") + F("positioning__improved"),
                    1,
                ),
                passing_overall=Round(
                    F("passing__rating") + F("passing__improved"),
                    1,
                ),
                # control_overall=Round(
                #     random.uniform(F("control__rating") - 0.4, F("control__rating"))
                #     + F("control__improved"),
                #     1,
                # ),
                vision_overall=Round(
                    F("vision__rating") + F("vision__improved"),
                    1,
                ),
                fitness_overall=Round(
                    F("fitness__rating") + F("fitness__improved"),
                    1,
                ),
                stamina_overall=Round(
                    F("stamina__rating") + F("stamina__improved"),
                    1,
                ),
                shooting_overall=Round(
                    F("shooting__rating") + F("shooting__improved"),
                    1,
                ),
                dribbling_overall=Round(
                    F("dribbling__rating") + F("dribbling__improved"),
                    1,
                ),
                speed_overall=Round(
                    F("speed__rating") + F("speed__improved"),
                    1,
                ),
                crossing_overall=Round(
                    F("crossing__rating") + F("crossing__improved"),
                    1,
                ),
                finishing_overall=Round(
                    F("finishing__rating") + F("finishing__improved"),
                    1,
                ),
                # heading_overall=Round(
                #     random.uniform(F("heading__rating") - 0.4, F("heading__rating"))
                #     + F("heading__improved"),
                #     1,
                # ),
                tackling_overall=Round(
                    F("tackling__rating") + F("tackling__improved"),
                    1,
                ),
                interceptions_overall=Round(
                    F("interceptions__rating") + F("interceptions__improved"),
                    1,
                ),
                gk_overall=Round(
                    F("gk__rating") + F("gk__improved"),
                    1,
                ),
                physicality_overall=Round(
                    F("physicality__rating") + F("physicality__improved"),
                    1,
                ),
            )
            .annotate(
                overall=Case(
                    When(
                        position="CB",
                        then=Round(
                            (
                                F("positioning_overall")
                                + F("tackling_overall")
                                + F("interceptions_overall")
                                + F("physicality_overall")
                                # + F("heading_overall")
                            )
                            / 4,
                            1,
                        ),
                    ),
                    When(
                        position="RB",
                        then=Round(
                            (
                                F("positioning_overall")
                                + F("tackling_overall")
                                + F("interceptions_overall")
                                + F("crossing_overall")
                                + F("passing_overall")
                                + F("speed_overall")
                                # + F("control_overall")
                            )
                            / 6,
                            1,
                        ),
                    ),
                    When(
                        position="LB",
                        then=Round(
                            (
                                F("positioning_overall")
                                + F("tackling_overall")
                                + F("interceptions_overall")
                                + F("crossing_overall")
                                + F("passing_overall")
                                + F("speed_overall")
                                # + F("control_overall")
                            )
                            / 6,
                            1,
                        ),
                    ),
                    When(
                        position="LW",
                        then=Round(
                            (
                                F("positioning_overall")
                                + F("shooting_overall")
                                + F("dribbling_overall")
                                + F("crossing_overall")
                                + F("passing_overall")
                                + F("speed_overall")
                                # + F("control_overall")
                            )
                            / 6,
                            1,
                        ),
                    ),
                    When(
                        position="RW",
                        then=Round(
                            (
                                F("positioning_overall")
                                + F("shooting_overall")
                                + F("dribbling_overall")
                                + F("crossing_overall")
                                + F("passing_overall")
                                + F("speed_overall")
                                # + F("control_overall")
                            )
                            / 6,
                            1,
                        ),
                    ),
                    When(
                        position="LM",
                        then=Round(
                            (
                                F("positioning_overall")
                                + F("shooting_overall")
                                + F("dribbling_overall")
                                + F("crossing_overall")
                                + F("passing_overall")
                                + F("speed_overall")
                                # + F("control_overall")
                            )
                            / 6,
                            1,
                        ),
                    ),
                    When(
                        position="RM",
                        then=Round(
                            (
                                F("positioning_overall")
                                + F("shooting_overall")
                                + F("dribbling_overall")
                                + F("crossing_overall")
                                + F("passing_overall")
                                + F("speed_overall")
                                # + F("control_overall")
                            )
                            / 6,
                            1,
                        ),
                    ),
                    When(
                        position="CDM",
                        then=Round(
                            (
                                F("positioning_overall")
                                + F("interceptions_overall")
                                + F("physicality_overall")
                                + F("passing_overall")
                                # + F("heading_overall")
                            )
                            / 4,
                            1,
                        ),
                    ),
                    When(
                        position="CM",
                        then=Round(
                            (
                                F("positioning_overall")
                                + F("vision_overall")
                                + F("passing_overall")
                                # + F("control_overall")
                            )
                            / 3,
                            1,
                        ),
                    ),
                    When(
                        position="CAM",
                        then=Round(
                            (
                                F("positioning_overall")
                                + F("vision_overall")
                                + F("passing_overall")
                                # + F("control_overall")
                            )
                            / 3,
                            1,
                        ),
                    ),
                    When(
                        position="ST",
                        then=Round(
                            (
                                F("positioning_overall")
                                + F("finishing_overall")
                                + F("shooting_overall")
                                # + F("heading_overall")
                            )
                            / 3,
                            1,
                        ),
                    ),
                    When(
                        position="GK",
                        then=Round((F("positioning_overall") + F("gk_overall")) / 2, 1),
                    ),
                )
            )
            .values()
        )
        return qs


class PositionQuerySet(models.QuerySet):
    def position_get_or_create(self, position: str):
        """
        NOTE:
            check if position exists if not then the
            position will be created.

        @return
            - instance (Position)
        """
        if not self.filter(title=position).exists():
            self.create(title=position)

        return self.get(title=position)
