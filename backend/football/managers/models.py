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
    full_name = models.CharField(max_length=100, choices=ManagerChoices.choices)
    image = models.ImageField(upload_to="upload/managers/", default=None)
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
        return round(
            statistics.mean(
                [
                    self.man_management.overall(),
                    self.game_management.overall(),
                    self.player_development.overall(),
                    self.tactical_awareness.overall(),
                    self.recruitment.overall(),
                ]
            ),
            1,
        )

    def __str__(self):
        return f"{self.full_name}"
