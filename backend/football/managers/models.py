import statistics

from django.db import models

# models
from clubs.models import Club
from players.models import AttributeRating

# Create your models here.


class ManagerChoices(models.TextChoices):
    HURZELER = "Fabian Hürzeler"
    ENZOMARESCA = "Enzo Maresca"
    ERIKTENHAG = "Erik ten Hag"
    ARNESLOT = "Arne Slot"
    EDINTERZIC = "Edin Terzic"
    GARYONEIL = "Gary O'Neil"
    MARCOSILVA = "Marco Silva"
    STEVECOOPER = "Steve Cooper"
    NATHANJONES = "Nathan Jones"
    RALPHHASENHUTTL = "Ralph Hasenhuttl"
    JULENLOPETEGUI = "Julen Lopetegui"
    MIKELARTETA = "Mikel Arteta"
    UNAIEMERY = "Unai Emery"
    STEVENGERRARD = "Steven Gerrard"
    SCOTTPARKER = "Scott Parker"
    THOMASFRANK = "Thomas Frank"
    GRAHAMPOTTER = "Graham Potter"
    THOMASTUCHEL = "Thomas Tuchel"
    PATRICKVIERA = "Patrick Viera"
    SEANDYCHE = "Sean Dyche"
    FRANKLAMPARD = "Frank Lampard"
    WAYNEROONEY = "Wayne Rooney"
    JESSEMARSCH = "Jesse Marsch"
    BRENDANRODGERS = "Brendan Rodgers"
    JURGENKLOPP = "Jurgen Klopp"
    PEPGUARDIOLA = "Pep Guardiola"
    EDDIEHOWE = "Eddie Howe"
    ANTONIOCONTE = "Antonio Conte"
    DAVIDMOYES = "David Moyes"
    MAURICIOPOCHETTINO = "Mauricio Pochettino"
    CARLOANCELOTTI = "Carlo Ancelotti"
    JOSEMOURINHO = "Jose Mourinho"
    XAVI = "Xavi"
    DIEGOSIMEONE = "Diego Simeone"
    LUISENRIQUE = "Luis Enrique"
    SOLSKJAER = "Ole Gunnar Solskjaer"
    ZINEDINEZIDANE = "Zinedine Zidane"
    HANSIFLICK = "Hansi Flick"
    JULIANNAGELSMANN = "Julian Nagelsmann"
    ROBERTODEZERBI = "Roberto De Zerbi"
    RUUDVANNISTELROOY = "Ruud Van Nistelrooy"
    STEVEBRUCE = "Steve Bruce"
    THIERRYHENRY = "Thierry Henry"
    STEFANOPIOLI = "Stefano Pioli"
    SIMONEINZAGHI = "Simone Inzaghi"
    RYANMASON = "Ryan Mason"
    RUBENAMORIM = "Ruben Amorim"
    LAURENTBLANC = "Laurent Blanc"
    LOUISVANGAAL = "Louis Van Gaal"
    ROBERTOMANCINI = "Roberto Mancini"
    MICHAELCARRICK = "Michael Carrick"
    VINCENTKOMPANY = "Vincent Kompany"
    KOLOTOURE = "Kolo Touré"
    DAVIDWAGNER = "David Wagner"
    WILLSTILL = "Will Still"
    JULIENSTEPHAN = "Julien Stéphan"
    MARCOROSE = "Marco Rose"
    MATTHIASJAISSLE = "Matthias Jaissle"
    ANGEPOSTECOGLOU = "Ange Postecoglou"
    XABIALONSO = "Xabi Alonso"
    KIERANMCKENNA = "Kieran McKenna"
    CLAUDIORANIERI = "Claudio Ranieri"
    MANUELPELLEGRINI = "Manuel Pellegrini"
    RAFAELBENITEZ = "Rafael Benítez"
    MAURIZIOSARRI = "Maurizio Sarri"
    RUDIGARCIA = "Rudi Garcia"
    MARCELINO = "Marcelino"
    ROBEDWARDS = "Rob Edwards"
    HECKINGBOTTOM = "Paul Heckingbottom"
    # Added Championship managers (2024–25 season)
    RUSSELL_MARTIN = "Russell Martin"
    VALERIEN_ISMAEL = "Valerien Ismael"
    NEIL_HARRIS = "Neil Harris"
    CARLOS_CORBERAN = "Carlos Corberan"
    REGIS_LE_BRIS = "Regis Le Bris"
    STEVEN_SCHUMACHER = "Steven Schumacher"
    LIAM_MANNING = "Liam Manning"
    RUBEN_SELLES = "Ruben Selles"
    LUKE_WILLIAMS = "Luke Williams"
    MARTI_CIFUENTES = "Marti Cifuentes"
    EROL_BULUT = "Erol Bulut"
    DANNY_ROHL = "Danny Rohl"
    JOHN_EUSTACE = "John Eustace"
    DES_BUCKINGHAM = "Des Buckingham"
    PAUL_WARNE = "Paul Warne"
    # === NEW LA LIGA MANAGERS (2025/26 Season) ===
    LUIS_GARCIA_PLAZA = "Luis García Plaza"
    CLAUDIO_GIRALDEZ = "Claudio Giraldez"
    JOSE_BORDALAS = "José Bordalás"
    MICHEL = "Míchel"
    JAGOBA_ARRASATE = "Jagoba Arrasate"
    INIGO_PEREZ = "Iñigo Pérez"
    IMANOL_ALGUACIL = "Imanol Alguacil"
    ERNESTO_VALVERDE = "Ernesto Valverde"
    IMANOL_IDIAKEZ = "Imanol Idiakez"  # Cádiz
    EDER_SARABIA = "Eder Sarabia"  # Elche
    MANOLO_GONZALEZ = "Manolo González"  # Espanyol
    ALESSIO_LISCI = "Alessio Lisci"  # Osasuna
    FRAN_ESCRIBA = "Fran Escribá"  # Valladolid
    VINCENT_WAGNER = "Vincent Wagner"              # SV Elversberg
    RALF_KETTEMANN = "Ralf Kettemann"              # SC Paderborn
    MERLIN_POLZIN = "Merlin Polzin"                # Hamburger SV
    NIKO_KOVAC = "Niko Kovač"                      # Borussia Dortmund
    MARTIN_DEMICHELIS = "Martín Demichelis"        # RB Leipzig
    CARLES_MARTINEZ = "Carles Martínez"            # Bayer Leverkusen
    ADOLF_HUTTER = "Adolf Hütter"                  # Eintracht Frankfurt
    JESS_THORUP = "Jess Thorup"                    # Union Berlin
    ALEXANDER_BLESSIN = "Alexander Blessin"        # Borussia M'gladbach
    SEBASTIAN_HOENESS = "Sebastian Hoeneß"         # VfB Stuttgart
    JULIAN_SCHUSTER = "Julian Schuster"            # SC Freiburg
    CHRISTIAN_ILZER = "Christian Ilzer"            # TSG Hoffenheim
    URS_FISCHER = "Urs Fischer"                    # Mainz 05
    MANUEL_BAUM = "Manuel Baum"                    # FC Augsburg
    MIRON_MUSLIC = "Miron Muslić"                  # Schalke 04
    RENE_WAGNER = "René Wagner"                    # 1. FC Köln
    DANIEL_THIOUNE = "Daniel Thioune"


class Manager(models.Model):
    slug = models.SlugField(null=True)
    full_name = models.CharField(max_length=100)
    image = models.ImageField(upload_to="upload/managers/", default=None, blank=True, null=True)
    age = models.PositiveSmallIntegerField(default=38)
    club = models.ForeignKey(
        to=Club, on_delete=models.CASCADE, null=True, related_name="manager_club"
    )
    man_management = models.ForeignKey(
        to=AttributeRating,
        on_delete=models.CASCADE,
        null=True,
        related_name="ar_man_management",
    )
    game_management = models.ForeignKey(
        to=AttributeRating,
        on_delete=models.CASCADE,
        null=True,
        related_name="ar_game_management",
    )
    player_development = models.ForeignKey(
        to=AttributeRating,
        on_delete=models.CASCADE,
        null=True,
        related_name="ar_player_development",
    )
    tactical_awareness = models.ForeignKey(
        to=AttributeRating,
        on_delete=models.CASCADE,
        null=True,
        related_name="ar_tactical_awareness",
    )
    recruitment = models.ForeignKey(
        to=AttributeRating,
        on_delete=models.CASCADE,
        null=True,
        related_name="ar_recruitment",
    )
    influence = models.ForeignKey(
        to=AttributeRating,
        on_delete=models.CASCADE,
        null=True,
        related_name="ar_influence",
    )
    formation = models.IntegerField(default=433)

    def manager_overall(self):
        ratings = [
            attribute.overall()
            for attribute in (
                self.man_management,
                self.game_management,
                self.player_development,
                self.tactical_awareness,
                self.recruitment,
                self.influence,
            )
            if attribute is not None
        ]
        return round(statistics.mean(ratings), 1) if ratings else 0.0

    def save(self, *args, **kwargs):
        self.slug = self.full_name.strip().replace(" ", "-").lower()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.full_name}"


class ManagerCareer(models.Model):
    """A manager's active career and the board's control of its transfer funds."""
    manager = models.OneToOneField(Manager, on_delete=models.CASCADE, related_name="career")
    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="manager_careers")
    board_trust = models.FloatField(default=25.0)
    budget_access_percentage = models.FloatField(default=100.0)
    last_reviewed_start = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def available_transfer_budget(self):
        return max(0, int(self.club.transfer_budget or 0))

    def review_season(self, final_position, season_start):
        if self.last_reviewed_start == season_start:
            return False
        objective = self.club.objective.filter(start=season_start).order_by("-real_date").first()
        if objective is None:
            return False
        difference = objective.expectancy - final_position
        if difference >= 3:
            change = 15.0
        elif difference >= 0:
            change = 8.0
        elif difference >= -2:
            change = -10.0
        else:
            change = -20.0
        self.board_trust = max(5.0, min(100.0, self.board_trust + change))
        self.budget_access_percentage = 100.0
        self.last_reviewed_start = season_start
        self.save(update_fields=("board_trust", "budget_access_percentage", "last_reviewed_start"))
        return True


class ManagerMatchResult(models.Model):
    """Captures the manager actually in charge when a fixture was played."""
    fixture = models.ForeignKey("clubs.SeasonFixture", on_delete=models.CASCADE, related_name="manager_results")
    manager = models.ForeignKey(Manager, on_delete=models.SET_NULL, null=True, blank=True, related_name="match_results")
    club = models.ForeignKey("clubs.Club", on_delete=models.CASCADE, related_name="manager_match_results")
    league = models.CharField(max_length=40)
    start = models.IntegerField()
    end = models.IntegerField()
    gw = models.PositiveIntegerField()
    goals_for = models.PositiveIntegerField(default=0)
    goals_against = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [models.UniqueConstraint(fields=("fixture", "club"), name="uniq_manager_fixture_club_result")]


class ManagerMonthlyAward(models.Model):
    manager = models.ForeignKey(Manager, on_delete=models.CASCADE, related_name="monthly_awards")
    club = models.ForeignKey("clubs.Club", on_delete=models.SET_NULL, null=True, related_name="manager_monthly_awards")
    league = models.CharField(max_length=40)
    start = models.IntegerField()
    end = models.IntegerField()
    month = models.CharField(max_length=16)
    gameweek = models.PositiveIntegerField()
    assessment_gameweeks = models.JSONField(default=list, blank=True)
    wins = models.PositiveIntegerField(default=0)
    draws = models.PositiveIntegerField(default=0)
    losses = models.PositiveIntegerField(default=0)
    points = models.PositiveIntegerField(default=0)
    goals_for = models.PositiveIntegerField(default=0)
    goals_against = models.PositiveIntegerField(default=0)
    contenders = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=("league", "start", "end", "gameweek"), name="uniq_manager_monthly_award_period")]
        ordering = ("-end", "-gameweek")

    @property
    def goal_difference(self):
        return self.goals_for - self.goals_against



class ClubFinancialSeason(models.Model):
    """Season-level transfer controls and any sanction deferred to next season."""
    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="financial_seasons")
    season_start = models.IntegerField()
    league = models.CharField(max_length=100, blank=True, default="")
    baseline_budget = models.PositiveBigIntegerField(default=1)
    transfer_spend = models.PositiveBigIntegerField(default=0)
    transfer_income = models.PositiveBigIntegerField(default=0)
    points_deduction = models.PositiveSmallIntegerField(default=0)
    assessed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("club", "season_start"), name="uniq_club_financial_season")
        ]
        ordering = ("-season_start", "club__name")

class ManagerTacticsDraft(models.Model):
    """The manager's editable first-team selection and tactical instructions."""
    career = models.OneToOneField(
        ManagerCareer, on_delete=models.CASCADE, related_name="tactics_draft"
    )
    formation = models.CharField(max_length=20, default="4-3-3")
    starting_xi = models.JSONField(default=list, blank=True)
    substitutes = models.JSONField(default=list, blank=True)
    tactics = models.JSONField(default=dict, blank=True)
    slots = models.JSONField(default=dict, blank=True)
    active_slot = models.CharField(max_length=1, default="A")
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.career.club.name} tactics draft"


class ManagerJobSecurity(models.Model):
    """Per-club, per-season board pressure and manager-review state."""
    STATUS_CHOICES = [
        ("secure", "Secure"), ("pressure", "Under pressure"),
        ("rumours", "Dismissal rumours"), ("critical", "Critical"),
        ("replaced", "Manager replaced"), ("vacant", "Manager position vacant"),
    ]
    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="manager_job_security")
    manager = models.ForeignKey(Manager, on_delete=models.SET_NULL, null=True, blank=True, related_name="job_security_records")
    season_start = models.IntegerField()
    board_pressure = models.FloatField(default=0.0)
    losing_streak = models.PositiveSmallIntegerField(default=0)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default="secure")
    last_processed_gw = models.PositiveSmallIntegerField(default=0)
    manager_since_gw = models.PositiveSmallIntegerField(default=1)
    midseason_reviewed = models.BooleanField(default=False)
    endseason_reviewed = models.BooleanField(default=False)

    class Meta:
        constraints = [models.UniqueConstraint(fields=("club", "season_start"), name="uniq_club_manager_job_season")]
        ordering = ("-season_start", "club__name")

    def __str__(self):
        return f"{self.club.name} manager security ({self.season_start})"


class CareerTransferOffer(models.Model):
    """An AI club's permanent bid for a player listed by a career manager."""
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("buyer_countered", "Buyer countered"),
        ("agreed", "Fee agreed"),
        ("accepted", "Accepted"),
        ("rejected", "Rejected"),
        ("manager_countered", "Manager countered"),
    ]
    player = models.ForeignKey("players.Player", on_delete=models.CASCADE, related_name="career_transfer_offers")
    seller_club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="career_player_sales")
    buyer_club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="career_player_purchases")
    asking_price = models.PositiveBigIntegerField()
    market_value = models.PositiveBigIntegerField(default=1)
    approach_type = models.CharField(max_length=16, choices=[("listed", "Listed"), ("unsolicited", "Unsolicited"), ("manager", "Manager-initiated")], default="listed")
    offer_amount = models.PositiveBigIntegerField()
    counter_amount = models.PositiveBigIntegerField(null=True, blank=True)
    buyer_counter_amount = models.PositiveBigIntegerField(null=True, blank=True)
    negotiation_rounds = models.PositiveSmallIntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)
    next_action_date = models.DateField(null=True, blank=True, db_index=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ("-created_at",)
        constraints = [
            models.UniqueConstraint(
                fields=("player", "buyer_club", "status"),
                condition=models.Q(status="pending"),
                name="uniq_pending_career_player_bid",
            )
        ]

    def __str__(self):
        return f"{self.buyer_club.name} bid for {self.player.full_name}"



class CareerTransferListing(models.Model):
    """A manager's active permanent-transfer listing and its gameweek timing."""
    career = models.ForeignKey(ManagerCareer, on_delete=models.CASCADE, related_name="transfer_listings")
    player = models.ForeignKey("players.Player", on_delete=models.CASCADE, related_name="career_transfer_listings")
    seller_club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="career_outgoing_transfer_listings")
    asking_price = models.PositiveBigIntegerField()
    season_start = models.IntegerField()
    listed_gameweek = models.PositiveSmallIntegerField(default=1)
    last_interest_gameweek = models.PositiveSmallIntegerField(default=0)
    status = models.CharField(max_length=12, choices=[("active", "Active"), ("completed", "Completed"), ("withdrawn", "Withdrawn")], default="active")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-created_at",)
        constraints = [
            models.UniqueConstraint(
                fields=("career", "player"),
                condition=models.Q(status="active"),
                name="uniq_active_career_transfer_listing",
            )
        ]


class CareerTransferMarketRun(models.Model):
    """Idempotency record for manager-club interest during a completed league round."""
    league = models.CharField(max_length=50)
    season_start = models.IntegerField()
    gameweek = models.PositiveSmallIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("league", "season_start", "gameweek"),
                name="uniq_career_transfer_market_round",
            )
        ]


class CareerLoanListing(models.Model):
    """A career manager's loan-market listing or approach to another club."""
    PLAYING_TIME_CHOICES = [
        ("prospect", "Develop as a prospect"),
        ("squad", "Squad player"),
        ("regular", "Regular starter"),
        ("important", "Important first-team player"),
    ]
    RECALL_CHOICES = [
        ("immediate", "Recall at any time"),
        ("window", "Recall during transfer windows only"),
        ("none", "No recall clause"),
    ]
    STATUS_CHOICES = [
        ("listed", "Listed for loan"),
        ("approached", "Unsolicited loan approach"),
        ("loaned", "Currently out on loan"),
        ("completed", "Loan completed"),
        ("withdrawn", "Withdrawn"),
    ]

    career = models.ForeignKey(ManagerCareer, on_delete=models.CASCADE, related_name="loan_listings")
    season_start = models.IntegerField()
    listed_gameweek = models.PositiveSmallIntegerField(default=1)
    last_interest_gameweek = models.PositiveSmallIntegerField(default=0)
    player = models.ForeignKey("players.Player", on_delete=models.CASCADE, related_name="career_loan_listings")
    parent_club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="career_outgoing_loan_listings")
    duration_gameweeks = models.PositiveSmallIntegerField(default=12)
    playing_time = models.CharField(max_length=12, choices=PLAYING_TIME_CHOICES, default="regular")
    wage_contribution_percent = models.PositiveSmallIntegerField(default=50)
    recall_terms = models.CharField(max_length=12, choices=RECALL_CHOICES, default="immediate")
    approach_type = models.CharField(max_length=16, choices=[("listed", "Listed"), ("unsolicited", "Unsolicited"), ("manager", "Manager-initiated")], default="listed")
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="listed")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-created_at",)
        constraints = [
            models.UniqueConstraint(
                fields=("career", "player"),
                condition=models.Q(status__in=("listed", "loaned")),
                name="uniq_active_career_loan_listing",
            )
        ]

    def __str__(self):
        return f"{self.player.full_name} loan listing ({self.parent_club.name})"


class CareerLoanOffer(models.Model):
    """A loan offer made by an AI club or a career manager."""
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("buyer_countered", "AI countered"),
        ("agreed", "Terms agreed"),
        ("accepted", "Accepted"),
        ("rejected", "Rejected"),
        ("manager_countered", "Manager countered"),
    ]
    listing = models.ForeignKey(CareerLoanListing, on_delete=models.CASCADE, related_name="offers")
    borrower_club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="career_incoming_loan_offers")
    duration_gameweeks = models.PositiveSmallIntegerField(default=12)
    playing_time = models.CharField(max_length=12, choices=CareerLoanListing.PLAYING_TIME_CHOICES, default="regular")
    wage_contribution_percent = models.PositiveSmallIntegerField(default=50)
    recall_terms = models.CharField(max_length=12, choices=CareerLoanListing.RECALL_CHOICES, default="window")
    negotiation_rounds = models.PositiveSmallIntegerField(default=0)
    loan_fee = models.PositiveBigIntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)
    next_action_date = models.DateField(null=True, blank=True, db_index=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ("-created_at",)
        constraints = [
            models.UniqueConstraint(
                fields=("listing", "borrower_club", "status"),
                condition=models.Q(status="pending"),
                name="uniq_pending_career_loan_offer",
            )
        ]

    def __str__(self):
        return f"{self.borrower_club.name} loan offer for {self.listing.player.full_name}"


class CareerLoanAgreement(models.Model):
    """An accepted loan registration, retaining the parent club and agreed terms."""
    STATUS_CHOICES = [
        ("active", "Active"),
        ("completed", "Completed"),
        ("recalled", "Recalled"),
    ]
    listing = models.OneToOneField(CareerLoanListing, on_delete=models.CASCADE, related_name="agreement")
    offer = models.OneToOneField(CareerLoanOffer, on_delete=models.CASCADE, related_name="agreement")
    player = models.ForeignKey("players.Player", on_delete=models.CASCADE, related_name="career_loan_agreements")
    parent_club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="career_parent_loan_agreements")
    borrower_club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="career_borrowed_loan_agreements")
    season_start = models.IntegerField()
    start_gameweek = models.PositiveSmallIntegerField()
    end_gameweek = models.PositiveSmallIntegerField()
    playing_time = models.CharField(max_length=12, choices=CareerLoanListing.PLAYING_TIME_CHOICES)
    wage_contribution_percent = models.PositiveSmallIntegerField(default=50)
    recall_terms = models.CharField(max_length=12, choices=CareerLoanListing.RECALL_CHOICES)
    loan_fee = models.PositiveBigIntegerField(default=0)
    overall_at_start = models.FloatField(default=0.0)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="active")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self):
        return f"{self.player.full_name} loaned to {self.borrower_club.name}"


class AIClubLoanListing(models.Model):
    """AI loan-market listing, reservation and registration for Career Mode."""
    STATUS_CHOICES = [
        ("listed", "Available"),
        ("negotiating", "Negotiation in progress"),
        ("active", "Currently loaned"),
        ("completed", "Completed"),
        ("withdrawn", "Withdrawn"),
    ]
    PLAYING_TIME_CHOICES = [
        ("prospect", "Develop as a prospect"),
        ("squad", "Squad player"),
        ("regular", "Regular starter"),
    ]
    player = models.ForeignKey("players.Player", on_delete=models.CASCADE, related_name="ai_loan_listings")
    parent_club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="ai_outgoing_loan_listings")
    borrower_club = models.ForeignKey(Club, on_delete=models.SET_NULL, null=True, blank=True, related_name="ai_incoming_loan_listings")
    season_start = models.IntegerField()
    listed_gameweek = models.PositiveSmallIntegerField()
    start_gameweek = models.PositiveSmallIntegerField(null=True, blank=True)
    end_gameweek = models.PositiveSmallIntegerField(null=True, blank=True)
    duration_gameweeks = models.PositiveSmallIntegerField(default=12)
    playing_time = models.CharField(max_length=12, choices=PLAYING_TIME_CHOICES, default="prospect")
    wage_contribution_percent = models.PositiveSmallIntegerField(default=50)
    recall_terms = models.CharField(max_length=12, choices=CareerLoanListing.RECALL_CHOICES, default="window")
    loan_fee = models.PositiveBigIntegerField(default=0)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="listed")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-created_at",)
        constraints = [
            models.UniqueConstraint(
                fields=("player",),
                condition=models.Q(status__in=("listed", "active")),
                name="uniq_active_ai_loan_listing",
            )
        ]

    def __str__(self):
        return f"{self.player.full_name} loan listed by {self.parent_club.name}"


class AIClubLoanNegotiation(models.Model):
    """A multi-day loan negotiation between an AI parent and borrower club."""
    STATUS_CHOICES = [
        ("pending", "Awaiting parent response"),
        ("completed", "Completed"),
        ("rejected", "Rejected"),
    ]
    listing = models.ForeignKey(
        AIClubLoanListing, on_delete=models.CASCADE, related_name="negotiations"
    )
    borrower_club = models.ForeignKey(
        Club, on_delete=models.CASCADE, related_name="ai_loan_negotiations"
    )
    proposed_fee = models.PositiveBigIntegerField(default=0)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="pending")
    next_action_date = models.DateField(db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ("next_action_date", "created_at")
        constraints = [
            models.UniqueConstraint(
                fields=("listing", "borrower_club"),
                condition=models.Q(status="pending"),
                name="uniq_pending_ai_loan_negotiation",
            )
        ]


class AIClubLoanMarketRun(models.Model):
    """Idempotency record for AI loan activity in one completed league round."""
    league = models.CharField(max_length=50)
    season_start = models.IntegerField()
    gameweek = models.PositiveSmallIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("league", "season_start", "gameweek"),
                name="uniq_ai_club_loan_market_round",
            )
        ]


class AIClubTransferListing(models.Model):
    """A non-user club's player listed for a permanent transfer in Career Mode."""
    STATUS_CHOICES = [
        ("active", "Available"),
        ("completed", "Transferred"),
        ("withdrawn", "Withdrawn"),
    ]
    player = models.ForeignKey("players.Player", on_delete=models.CASCADE, related_name="ai_transfer_listings")
    seller_club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="ai_outgoing_transfer_listings")
    buyer_club = models.ForeignKey(Club, on_delete=models.SET_NULL, null=True, blank=True, related_name="ai_incoming_transfer_listings")
    asking_price = models.PositiveBigIntegerField()
    season_start = models.IntegerField()
    listed_gameweek = models.PositiveSmallIntegerField()
    completed_gameweek = models.PositiveSmallIntegerField(null=True, blank=True)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="active")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-created_at",)
        constraints = [
            models.UniqueConstraint(
                fields=("player",),
                condition=models.Q(status="active"),
                name="uniq_active_ai_transfer_listing",
            )
        ]

    def __str__(self):
        return f"{self.player.full_name} listed by {self.seller_club.name}"


class AIClubTransferNegotiation(models.Model):
    """A multi-day permanent transfer negotiation between two AI clubs."""
    STATUS_CHOICES = [
        ("pending", "Awaiting seller response"),
        ("countered", "Seller countered"),
        ("completed", "Completed"),
        ("rejected", "Rejected"),
    ]
    listing = models.ForeignKey(
        AIClubTransferListing, on_delete=models.CASCADE, related_name="negotiations"
    )
    buyer_club = models.ForeignKey(
        Club, on_delete=models.CASCADE, related_name="ai_transfer_negotiations"
    )
    offered_fee = models.PositiveBigIntegerField()
    seller_counter_fee = models.PositiveBigIntegerField(default=0)
    agreed_fee = models.PositiveBigIntegerField(null=True, blank=True)
    negotiation_rounds = models.PositiveSmallIntegerField(default=0)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="pending")
    next_action_date = models.DateField(db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ("next_action_date", "created_at")
        constraints = [
            models.UniqueConstraint(
                fields=("listing", "buyer_club"),
                condition=models.Q(status__in=("pending", "countered")),
                name="uniq_pending_ai_transfer_negotiation",
            )
        ]


class AIClubMarketRun(models.Model):
    """Idempotency record for one AI transfer-market simulation per league round."""
    league = models.CharField(max_length=50)
    season_start = models.IntegerField()
    gameweek = models.PositiveSmallIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("league", "season_start", "gameweek"),
                name="uniq_ai_club_market_round",
            )
        ]

    def __str__(self):
        return f"{self.league} {self.season_start} GW{self.gameweek} transfer market"


class CareerInboxMessage(models.Model):
    """Persistent transfer and scouting correspondence for a manager career."""
    career = models.ForeignKey(ManagerCareer, on_delete=models.CASCADE, related_name="inbox_messages")
    event_key = models.CharField(max_length=180)
    category = models.CharField(max_length=24, default="transfer")
    sender = models.CharField(max_length=100, default="Transfer Desk")
    subject = models.CharField(max_length=180)
    body = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at", "-id")
        constraints = [
            models.UniqueConstraint(fields=("career", "event_key"), name="uniq_career_inbox_event")
        ]


class AcademyProspect(models.Model):
    """A generated youth player, kept separate from the senior Player squad."""
    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="academy_prospects")
    slot = models.PositiveSmallIntegerField()
    full_name = models.CharField(max_length=100)
    age = models.PositiveSmallIntegerField(default=15)
    position = models.CharField(max_length=5)
    overall = models.FloatField(default=5.5)
    potential = models.FloatField(default=7.0)
    attributes = models.JSONField(default=dict, blank=True)
    strong_foot = models.CharField(max_length=10, default="Right")
    height = models.PositiveSmallIntegerField(default=175)
    promoted_player = models.ForeignKey(
        "players.Player", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="academy_origin",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("slot",)
        constraints = [
            models.UniqueConstraint(fields=("club", "slot"), name="uniq_academy_club_slot")
        ]

    def __str__(self):
        return f"{self.full_name} ({self.position}) - {self.club.name}"
