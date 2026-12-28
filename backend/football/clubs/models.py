from django.db import models
from django.db.models import Case, F, IntegerField, Q, Sum, Value, When

# querysets.
from clubs.model_querysets.queryset import SeasonFixtureQuerySet

# Create your models here.


class TransferWindowChoices(models.TextChoices):
    NONE = "No new business this window."
    ACTIVE = "Productive transfer window."
    GOOD = "Good transfer business this window."
    GREAT = "Great transfer business this window."
    EXCELLENT = "Excellent transfer business this window."


class ResultChoices(models.TextChoices):
    WIN = "W"
    LOSE = "L"
    DRAW = "D"


class UCLChoices(models.TextChoices):
    GROUP_STAGE = "Group Stage"
    ROUND_OF_16 = "Round Of 16"
    QUATER_FINALS = "Quater Finals"
    SEMI_FINALS = "Semi-Finals"
    FINAL = "Final"


class PremierLeagueChoices(models.TextChoices):
    MAN_UTD = "Manchester United"
    CHELSEA = "Chelsea"
    LIVERPOOL = "Liverpool"
    MAN_CITY = "Manchester City"
    ARSENAL = "Arsenal"
    TOTTS = "Tottenham"
    NEWCASTLE = "Newcastle United"
    BRENTFORD = "Brentford"
    EVERTON = "Everton"
    WEST_HAM = "West Ham"
    ASTON_VILLA = "Aston Villa"
    WOLVES = "Wolverhampton"
    FULHAM = "Fulham"
    BRIGHTON = "Brighton"
    CRYSTAL_PALACE = "Crystal Palace"
    BOURNEMOUTH = "Bournemouth"
    NOTTINGHAM_FOREST = "Nottingham Forest"
    BURNLEY = "Burnley"
    SHEFFIELD_UTD = "Sheffield United"
    LUTON_TOWN = "Luton Town"


class ChampionshipChoices(models.TextChoices):
    LEICESTER = "Leicester City"
    SOUTHAMPTON = "Southampton"
    LEEDS = "Leeds"
    MIDDLESBROUGH = "Middlesbrough"
    BLACKBURN = "Blackburn Rovers"
    MILLWALL = "Millwall"
    NORWICH = "Norwich City"
    COVENTRY = "Coventry City"
    WEST_BROM = "West Brom"
    WATFORD = "Watford"
    SUNDERLAND = "Sunderland"
    PRESTON = "Preston"
    STOKE_CITY = "Stoke City"
    BRISTOL_CITY = "Bristol City"
    HULL_CITY = "Hull City"
    SWANSEA = "Swansea"
    QPR = "Queens Park Rangers"
    CARDIFF = "Cardiff"
    SHEFFIELD_WEDNESDAY = "Sheffield Wednesday"
    PORTSMOUTH = "Portsmouth"
    OXFORD = "Oxford United"
    DERBY = "Derby"
    IPSWICH_TOWN = "Ipswich"
    PLYMOUTH = "Plymouth"


class LaLigaChoices(models.TextChoices):
    REAL_MADRID = "Real Madrid"
    BARCA = "Barcelona"
    ATLETICO = "Atletico Madrid"
    SEVILLA = "Sevilla"
    VALENCIA = "Valencia"
    BETIS = "Real Betis"
    SOCIEDAD = "Real Sociedad"
    ATHLETIC_CLUB = "Athletic Club"
    VILLARREAL = "Villarreal"
    RAYO = "Rayo Vallecano"
    OSASUNA = "Osasuna"
    CELTA_VIGO = "Celta Vigo"
    MALLORCA = "Mallorca"
    GIRONA = "Girona"
    GETAFE = "Getafe"
    CADIZ = "Cadiz"
    VALLADOLID = "Real Valladolid"
    ESPANYOL = "Espanyol"
    ALMERIA = "Almeria"
    ELCHE = "Elche"


class Ligue1Choices(models.TextChoices):
    PSG = "PSG"
    MONACO = "AS Monaco"
    LILLE = "LOSC Lille"
    LYON = "Lyon"
    NICE = "OGC Nice"
    MARSEILLE = "Marseille"
    LENS = "RC Lens"
    AC_AJACCIO = "AC Ajaccio"
    AJ_AUXERRE = "AJ Auxerre"
    ANGERS = "Angers"
    CLERMONT_FOOT_63 = "Clermont Foot 63"
    ESTAC_TROYES = "ESTAC Troyes"
    TOULOUSE = "Toulouse"
    LORIENT = "Lorient"
    MONTPELLIER = "Montpellier HSC"
    NANTES = "Nantes"
    BREST = "Stade Brest 29"
    REIMS = "Reims"
    RENNES = "Stade Rennes"
    STRASBOURG = "Strasbourg Alsace"


class BundesligaChoices(models.TextChoices):
    ELVERSBERG = "SV Elverberg"
    PADERBORN = "Paderborn"
    HAMBURGER = "Hamburger SV"
    BAYERN = "Bayern Munich"
    DORTMUND = "Borussia Dortmund"
    LEIPZIG = "RB Leipzig"
    WOLFSBURG = "VFL Wolfsburg"
    LEVERKUSEN = "Bayer 04 Leverkusen"
    FRANKFURT = "Eintracht Frankfurt"
    UNION_BERLIN = "FC Union Berlin"
    GLADBACH = "Borussia M'gladbach"
    STUTTGART = "VfB Stuttgart"
    FREIBURG = "SC Freiburg"
    HOFFENHEIM = "TSG Hoffenheim"
    MAINZ = "FSV Mainz 05"
    AUGSBURG = "FC Augsburg"
    HERTHA_BERLIN = "Hertha Berlin"
    SCHALKE = "FC Schalke 04"
    KOLN = "FC Koln"
    BOCHUM = "VfL Bochum 1848"
    WERDER_BREMEN = "SV Werder Bremen"


class ScottishPremiershipChoices(models.TextChoices):
    RANGERS = "Rangers"
    CELTIC = "Celtic"
    MOTHERWELL = "Motherwell"
    HIBERNIAN = "Hibernian"
    ST_MIRREN = "st. Mirren"
    ST_JOHNSTONE = "st. Johnstone"
    ROSS_COUNTY = "Ross County"
    LIVINGSTON = "Livingston"
    KILMARNOCK = "Kilmarnock"
    DUNDEE_UNITED = "Dundee United"
    ABERDEEN = "Aberdeen"
    HEART_OF_MIDLOTHIAN = "Heart of Midlothian"


class SuperLigChoices(models.TextChoices):
    FENERBAHCE = "Fenerbahce"
    BESIKTAS = "Besiktas JK"
    GALATASARAY = "Galatasaray"
    TRABZONSPOR = "Trabzonspor"


class RussianPremierLeagueChoices(models.TextChoices):
    DYNAMO_MOSCOW = "Dynamo Moscow"
    CSKA_MOSCOW = "CSKA Moscow"
    SHAKHTAR_DONETSK = "Shakhtar Donetsk"
    SPARTAK_MOSCOW = "Spartak Moscow"
    DYNAMO_KYIV = "Dynamo Kyiv"
    ZENIT = "Zenit St.Petersburg"


class LigaPortugalChoices(models.TextChoices):
    SPORTING = "Sporting SCP"
    BENFICA = "SL Benfica"
    PORTO = "FC Porto"
    BRAGA = "SC Braga"
    RIO_AVE = "Rio Ave FC"
    GD_CHAVES = "GD Chaves"
    VIZELA = "FC Vizela"
    AROUCA = "FC Arouca"
    PACOS_DE_FERREIRA = "FC Paços de Ferreira"
    CASA_PIA_AC = "Casa Pia AC"
    CS_MARITIMO = "CS Marítimo"
    PORTIMONENSE = "Portimonense SC"
    BOAVISTA = "Boavista FC"
    GD_ESTORIL_PRAIA = "GD Estoril Praia"
    CD_SANTA_CLARA = "CD Santa Clara"
    GIL_VICENTE = "Gil Vicente FC"
    FAMALICAO = "FC Famalicão"
    VITORIA_GUIMARAES_SC = "Vitória Guimarães SC"


class LigaPortugalStadiumChoices(models.TextChoices):
    SPORTING = "Estádio Jose Alvalade"
    BENFICA = "Benfica Estádio"
    PORTO = "Porto Estádio"
    BRAGA = "Braga Estádio"
    RIO_AVE = "Estádio dos Arcos"
    GD_CHAVES = "GD Chaves Estádio"
    VIZELA = "FC Vizela Estádio"
    AROUCA = "FC Arouca Estádio"
    PACOS_DE_FERREIRA = "FC Paços de Ferreira Estádio"
    CASA_PIA_AC = "Casa Pia AC Estádio"
    CS_MARITIMO = "CS Marítimo Estádio"
    PORTIMONENSE = "Portimonense SC Estádio"
    BOAVISTA = "Boavista FC Estádio"
    GD_ESTORIL_PRAIA = "GD Estoril Praia Estádio"
    CD_SANTA_CLARA = "CD Santa Clara Estádio"
    GIL_VICENTE = "Gil Vicente FC Estádio"
    FAMALICAO = "FC Famalicão Estádio"
    VITORIA_GUIMARAES_SC = "Vitória Guimarães SC Estádio"


class EredivisieChoices(models.TextChoices):
    AJAX = "Ajax"
    AZ = "AZ"
    EXCELSIOR = "Excelsior Rotterdam"
    EMMEN = "FC Emmen"
    GRONINGEN = "FC Groningen"
    TWENTE = "FC Twente"
    UTRECHT = "FC Utrecht"
    VOLENDAM = "FC Volendam"
    FEYENOORD = "Feyenoord"
    FORTUNA = "Fortuna Sittard"
    EAGLES = "Go Ahead Eagles"
    NIJMEGEN = "N.E.C Nijmegen"
    PSV = "PSV Eindoven"
    WAALWIJK = "RKC Waalwijk"
    CAMBUUR = "SC Cambuur"
    HEERENVEEN = "SC Heerenveen"
    SPARTA = "Sparta Rotterdam"
    VITESSE = "Vitesse"


class SerieAChoices(models.TextChoices):
    INTER_MILAN = "Inter Milan"
    AC_MILAN = "AC Milan"
    JUVE = "Juventus"
    ROMA = "AS Roma"
    NAPOLI = "Napoli"
    FIORENTINA = "Fiorentina"
    TORINO = "Torino F.C"
    LAZIO = "Lazio"
    ATALANTA = "Atalanta"
    BOLOGNA = "Bologna"
    FC_EMPOLI = "FC Empoli"
    SASSUOLO = "Sassuolo"
    SPEZIA = "Spezia"
    UC_SAMPDORIA = "US Sampdoria"
    UDINESE = "Udinese"
    US_CREMONESE = "US Cremonese"
    US_LECCE = "US Lecce"
    US_SALERNITINA = "US Salernitina"
    VERONA = "Verona"
    MONZA = "AC Monza"


class SerieAStadiumChoices(models.TextChoices):
    INTER_MILAN = "San Siro, Milan"
    JUVE = "Allianz Arena"
    ROMA = "Olimpico"
    NAPOLI = "San Paolo"
    FIONRENTINA = "Artemio Franchi"
    TORINO = "Stadio Olimpico Grande"


class SuperLigStadiumChoices(models.TextChoices):
    FENERBAHCE = "Fenerbahce Stadium"
    BESIKTAS = "Besiktas JK Stadium"
    GALATASARAY = "Galatasaray Stadium"
    TRABZONSPOR = "Trabzonspor Stadium"


class EredivisieStadiumChoices(models.TextChoices):
    AJAX = "Johan Cruijff Arena"
    AZ = "AFAS Stadion"
    EXCELSIOR = "Van Donge & De Roo Stadion"
    EMMEN = "De Oude Meerdijk"
    GRONINGEN = "Euroborg"
    TWENTE = "De Grolsch Veste"
    UTRECHT = "Stadion Galgenwaard"
    VOLENDAM = "Kras Stadion"
    FEYENOORD = "Stadion Feijenoord"
    FORTUNA = "Fortuna Sittard Stadion"
    EAGLES = "De Adelaarshorst"
    NIJMEGEN = "Goffertstadion"
    PSV = "Philips Stadion"
    WAALWIJK = "MandeMakers Stadion"
    CAMBUUR = "Cambuur Stadion"
    HEERENVEEN = "ABE Lenstra Stadion"
    SPARTA = "Sparta-Stadion Het Kasteel"
    VITESSE = "Gelredome"


class ScottishPremiershipStadiumChoices(models.TextChoices):
    RANGERS = "Ibrox Stadium"
    CELTIC = "Celtic Park"
    HIBERNIAN = "Easter Road Stadium"
    ST_JOHNSTONE = "McDiarmid Park"
    ROSS_COUNTY = "Global Energy Stadium"
    KILMARNOCK = "Rugby Park"


class BundesligaStadiumChoices(models.TextChoices):
    BAYERN = "Allianz Arena"
    DORTMUND = "SIGNAL IDUNA PARK"
    LEIPZIG = "Red Bull Arena"
    WOLFSBURG = "Volkswagen Arena"
    LEVERKUSEN = "BayArena"
    FRANKFURT = "Deutsche Bank Park"
    UNION_BERLIN = "An de Alten Forsterei"
    GLADBACH = "BORUSSIA-PARK"
    STUTTGART = "Mercedes-Benz Arena"
    FREIBURG = "Europa-Park Stadion"
    HOFFENHEIM = "PreZero Arena"
    MAINZ = "MEWA ARENA"
    AUGSBURG = "WWK ARENA"
    HERTHA_BERLIN = "Olympiastadion"
    SCHALKE = "VELTINS-Arena"
    KOLN = "RheinEnergieSTADION"
    BOCHUM = "Vonovia Ruhrstadion"
    WERDER_BREMEN = "wohninvest WESERSTADION"


class PremierLeagueStadiumChoices(models.TextChoices):
    MAN_UTD = "Old Trafford"
    CHELSEA = "Stamford Bridge"
    LIVERPOOL = "Anfield"
    MAN_CITY = "Etihad Stadium"
    ARSENAL = "The Emirates"
    TOTTS = "Tottenham Hotspur"
    NEWCASTLE = "St. James Park"
    BRENTFORD = "Gtech Community"
    EVERTON = "Goodison Park"
    WEST_HAM = "London Stadium"
    ASTON_VILLA = "Villa Park"
    WOLVES = "Molineux"
    BURNLEY = "Turf Moor"
    SHEFFIELD_UTD = "Bramall Lane"
    LUTON_TOWN = "Kenilworth Road"
    FULHAM = "Craven Cottage"
    BRIGHTON = "American Express Community"
    CRYSTAL_PALACE = "Selhurst Park"
    BOURNEMOUTH = "Vitality"
    NOTTINGHAM_FOREST = "City Ground"


class ChampionshipStadiumChoices(models.TextChoices):
    SOUTHAMPTON = "Saint Mary's"
    LEEDS = "Elland Road"
    LEICESTER = "The King Power"
    SUNDERLAND = "Stadium of Light"
    SHEFFIELD_UTD = "Bramall Lane"
    SHEFFIELD_WED = "Hillsborough"
    MIDDLESBROUGH = "Riverside Stadium"
    STOKE = "bet365 Stadium"
    COVENTRY = "Coventry Building Society Arena"
    NORWICH = "Carrow Road"
    WEST_BROM = "The Hawthorns"
    BLACKBURN = "Ewood Park"
    BRISTOL_CITY = "Ashton Gate"
    HULL = "MKM Stadium"
    PRESTON = "Deepdale"
    QPR = "Loftus Road"
    CARDIFF = "Cardiff City Stadium"
    MILLWALL = "The Den"
    SWANSEA = "Swansea.com Stadium"
    WATFORD = "Vicarage Road"
    LUTON = "Kenilworth Road"
    OXFORD = "Kassam Stadium"
    DERBY = "Pride Park Stadium"
    PLYMOUTH = "Home Park"
    IPSWICH_TOWN = "Portman Road"


class LaLigaStadiumChoices(models.TextChoices):
    REAL_MADRID = "Santiago Bernabeu"
    BARCA = "Camp Nou"
    BETIS = "Benito Villamarin"
    VALENCIA = "Mestalla"
    SEVILLA = "Ramon Sanchez-Plzjuan"
    SOCIEDAD = "Reale Arena"
    ATLETICO = "Wanda Metropolitano"
    ATHLETIC_CLUB = "San Mames Barria"


class Ligue1StadiumChoices(models.TextChoices):
    PSG = "Le Parc des Princes"
    MONACO = "Louis II Stadium"
    LILLE = "Stade Pierre Mauroy"
    LYON = "Groupama Stadium"
    NICE = "Allianz Riviera"
    MARSEILLE = "Stade Vélodrome"
    LENS = "Estadio Bollaert-Delelis"
    AC_AJACCIO = "Estadio François-Coty"
    AJ_AUXERRE = "Stade Abbe Deschamps"
    ANGERS = "Raymond Kopa"
    CLERMONT_FOOT_63 = "Gabriel Montpied"
    ESTAC_TROYES = "Stade de l'Aube"
    TOULOUSE = "de Toulouse"
    LORIENT = "Stade du Moustoir"
    MONTPELLIER = "Stade de la Mosson"
    NANTES = "Beaujoire"
    BREST = "Stade Francis Le Blé"
    REIMS = "Stade Auguste Delaune"
    RENNES = "Roazhon Park"
    STRASBOURG = "Stade de la Meinau Strasbourg"


class CountryChoices(models.TextChoices):
    ENGLAND = "England"
    SPAIN = "Spain"
    FRANCE = "France"
    GERMANY = "Germany"
    BELGIUM = "Belgium"
    TURKEY = "Turkey"
    ITALY = "Italy"
    PORTUGAL = "Portugal"
    RUSSIA = "Russia"
    UKRAINE = "Ukraine"
    NETHERLANDS = "Netherlands"
    AUSTRIA = "Austria"
    DENMARK = "Denmark"
    SCOTLAND = "Scotland"
    CZECH = "Czech Republic"


class LeagueChoices(models.TextChoices):
    FRIENDLY = "Friendly"
    PRE_SEASON_CUP = "Pre-Season Cup"
    UCL = "UEFA Champions League"
    PREMIER_LEAGUE = "Premier League"
    LA_LIGA = "La Liga"
    LIGUE_1 = "Ligue 1"
    BUNDESLIGA = "Bundesliga"
    PRO_LEAGUE = "Belgian Pro League"
    SUPER_LIG = "Super Lig"
    SERIE_A = "Serie A"
    LIGA_PORTUGAL = "Liga Portugal"
    RUSSIAN_PREMIER_LEAGUE = "Russian Premier League"
    UKRAINIAN_PREMIER_LEAGUE = "Ukrainian Premier League"
    EREDIVISIE = "Eredivisie"
    AUSTRIAN_FOOTBALL_BUNDESLIGA = "Austrian Football Bundesliga"
    SUPERLIGA = "Superliga"
    SCOTTISH_PREMIERSHIP = "Scottish Premiership"
    CZECH_FIRST_LEAGUE = "Czech First League"
    CHAMPIONSHIP = "English Championship League"


ALL_CLUBS = (
    PremierLeagueChoices.choices
    + LaLigaChoices.choices
    + ChampionshipChoices.choices
    + BundesligaChoices.choices
    + Ligue1Choices.choices
    + SerieAChoices.choices
    + LigaPortugalChoices.choices
    + EredivisieChoices.choices
    + ScottishPremiershipChoices.choices
    + RussianPremierLeagueChoices.choices
    + SuperLigChoices.choices
)


ALL_STADIUMS = (
    PremierLeagueStadiumChoices.choices
    + LaLigaStadiumChoices.choices
    + ChampionshipStadiumChoices.choices
    + BundesligaStadiumChoices.choices
    + Ligue1StadiumChoices.choices
    + SerieAStadiumChoices.choices
    + LigaPortugalStadiumChoices.choices
    + EredivisieStadiumChoices.choices
    + ScottishPremiershipStadiumChoices.choices
)


class SeasonTimeStamp(models.Model):
    start = models.IntegerField(null=True)
    end = models.IntegerField(null=True)
    real_date = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

    def __str__(self):
        return f"{self.start}/{self.end}"


class SeasonExpectancy(SeasonTimeStamp):
    expectancy = models.IntegerField()
    finished = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.expectancy}"


class Club(models.Model):
    slug = models.SlugField(null=True)
    name = models.CharField(max_length=100, choices=ALL_CLUBS)
    image = models.ImageField(upload_to="upload/clubs/", default=None)
    stadium = models.CharField(
        max_length=100, choices=ALL_STADIUMS, default="Mercedes Stadium"
    )
    country = models.CharField(max_length=100, choices=CountryChoices.choices)
    league = models.CharField(max_length=100, choices=LeagueChoices.choices)
    objective = models.ManyToManyField(to=SeasonExpectancy)
    influence = models.FloatField()
    transfer_budget = models.IntegerField()

    def __str__(self):
        return f"{self.name}"

    def save(self, *args, **kwargs):
        self.slug = f"{self.league}".replace(" ", "-").lower()
        super(Club, self).save(*args, **kwargs)

    def form(self):
        ts = SeasonFixture.objects.all().order_by("-end")[0]
        home_qs = (
            SeasonFixture.objects.filter(home=self, played=True, end=ts.end, league=self.league, cup__isnull=True)
            .annotate(
                form=Case(
                    When(home_score__gt=F("away_score"), then=Value("W")),
                    When(home_score__lt=F("away_score"), then=Value("L")),
                    When(home_score=F("away_score"), then=Value("D")),
                )
            )
            .order_by("-gw")
        )
        away_qs = (
            SeasonFixture.objects.filter(away=self, played=True, end=ts.end, league=self.league, cup__isnull=True)
            .annotate(
                form=Case(
                    When(away_score__gt=F("home_score"), then=Value("W")),
                    When(away_score__lt=F("home_score"), then=Value("L")),
                    When(away_score=F("home_score"), then=Value("D")),
                )
            )
            .order_by("-gw")
        )

        form = [{"gw": item.gw, "form": item.form} for item in home_qs] + [
            {"gw": item.gw, "form": item.form} for item in away_qs
        ]

        # Sort gameweeks.
        return {
            "form": sorted(form, key=lambda x: x["gw"], reverse=False),
            "home_form": home_qs.values("form", "gw"),
            "away_form": away_qs.values("form", "gw"),
        }

    def table(self):
        ts = SeasonFixture.objects.all().order_by("-end")[0]
        home = SeasonFixture.objects.filter(home=self, played=True, end=ts.end, league=self.league, cup__isnull=True)
        away = SeasonFixture.objects.filter(away=self, played=True, end=ts.end, league=self.league, cup__isnull=True)

        # Calculate points for home games
        home_pts = (
            home.aggregate(
                pts=Sum(
                    Case(
                        When(home_score__gt=F("away_score"), then=Value(3)),
                        When(home_score=F("away_score"), then=Value(1)),
                        default=Value(0),
                        output_field=IntegerField(),
                    )
                )
            )["pts"]
            or 0
        )

        # Calculate points for away games
        away_pts = (
            away.aggregate(
                pts=Sum(
                    Case(
                        When(away_score__gt=F("home_score"), then=Value(3)),
                        When(away_score=F("home_score"), then=Value(1)),
                        default=Value(0),
                        output_field=IntegerField(),
                    )
                )
            )["pts"]
            or 0
        )

        # Home goals for.
        gf = (home.aggregate(gf=Sum(F("home_score")))["gf"] or 0) + (
            away.aggregate(gf=Sum(F("away_score")))["gf"] or 0
        )
        ga = (home.aggregate(ga=Sum(F("away_score")))["ga"] or 0) + (
            away.aggregate(ga=Sum(F("home_score")))["ga"] or 0
        )

        # Home games results
        home_wins = home.filter(home_score__gt=F("away_score")).count()
        home_loses = home.filter(home_score__lt=F("away_score")).count()
        home_draws = home.filter(home_score=F("away_score")).count()

        # Away games results
        away_wins = away.filter(away_score__gt=F("home_score")).count()
        away_loses = away.filter(away_score__lt=F("home_score")).count()
        away_draws = away.filter(away_score=F("home_score")).count()

        points_deduction = 0
        if ts.start is not None:
            from managers.models import ClubFinancialSeason
            points_deduction = ClubFinancialSeason.objects.filter(
                club_id=self.pk, season_start=int(ts.start) - 1
            ).values_list("points_deduction", flat=True).first() or 0

        table = {
            "pts": home_pts + away_pts - points_deduction,
            "gp": home.count() + away.count(),
            "gf": gf,
            "ga": ga,
            "gd": gf - ga,
            "wins": home_wins + away_wins,
            "loses": home_loses + away_loses,
            "draws": home_draws + away_draws,
            "points_deduction": points_deduction,
        }

        return table


class WatchToken(models.Model):
    token = models.CharField(max_length=20, null=True)
    expired = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.token}"


class FootballWorldCalendar(models.Model):
    """One shared in-game date for the entire football world."""
    current_date = models.DateField(db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Football world date: {self.current_date}"


class SeasonFixture(SeasonTimeStamp):
    slug = models.SlugField(null=True)
    watch_token = models.ForeignKey(
        to=WatchToken,
        on_delete=models.CASCADE,
        related_name="season_fixture_wt",
        default="",
    )
    gw = models.IntegerField(default=0)
    league = models.CharField(max_length=50, choices=LeagueChoices.choices)
    home = models.ForeignKey(
        to=Club, on_delete=models.CASCADE, related_name="season_fixture_home"
    )
    away = models.ForeignKey(
        to=Club, on_delete=models.CASCADE, related_name="season_fixture_away"
    )
    home_score = models.IntegerField(default=0)
    away_score = models.IntegerField(default=0)
    played = models.BooleanField(default=False)
    live_match_data = models.JSONField(default=dict, blank=True)
    live_match_status = models.CharField(max_length=16, default="ready")
    live_match_minute = models.FloatField(default=0.0)
    live_match_career_id = models.PositiveIntegerField(null=True, blank=True)
    cup = models.ForeignKey("PreSeasonCup", on_delete=models.CASCADE, null=True, blank=True, related_name="fixtures")
    cup_round = models.CharField(max_length=24, blank=True, default="")
    cup_winner = models.ForeignKey("Club", on_delete=models.SET_NULL, null=True, blank=True, related_name="decided_cup_fixtures")
    scheduled_date = models.DateField(null=True, blank=True, db_index=True)

    def __str__(self):
        return f"{self.league} {self.gw} | {self.home} v {self.away} | {self.start}/{self.end}"

    objects = SeasonFixtureQuerySet.as_manager()

    def save(self, *args, **kwargs):
        self.slug = f"{self.league}".replace(" ", "-").lower()
        if self.played is True:
            self.watch_token.expired = True
            self.watch_token.save()
        super(SeasonFixture, self).save(*args, **kwargs)


class LeagueTrophyChoices(models.TextChoices):
    UCL = "UEFA Champions League", "Champions League"
    PREMIER_LEAGUE = "Premier League"
    LA_LIGA = "La Liga"
    BUNDESLIGA = "Bundesliga"
    CHAMPIONSHIP = "English Championship League", "Championship"


class LeagueTrophy(models.Model):
    """A league title awarded once all fixtures in a season are complete."""

    league = models.CharField(max_length=50, choices=LeagueTrophyChoices.choices)
    club = models.ForeignKey(
        Club, on_delete=models.CASCADE, related_name="league_trophies"
    )
    manager = models.ForeignKey(
        "managers.Manager",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="league_trophies",
    )
    season_start = models.IntegerField()
    season_end = models.IntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("league", "season_start"),
                name="unique_league_title_per_season",
            )
        ]
        ordering = ("-season_start", "league")

    def __str__(self):
        return f"{self.league} - {self.club.name} ({self.season_start}/{self.season_end})"


class PreSeasonCup(models.Model):
    """A short, annual 16-team pre-season knockout competition."""
    name = models.CharField(max_length=80)
    season_start = models.IntegerField()
    season_end = models.IntegerField()
    prize_pool = models.PositiveBigIntegerField(default=35000000)
    participants = models.ManyToManyField(Club, related_name="pre_season_cups", blank=True)
    winner = models.ForeignKey(Club, on_delete=models.SET_NULL, null=True, blank=True, related_name="pre_season_cup_wins")
    runner_up = models.ForeignKey(Club, on_delete=models.SET_NULL, null=True, blank=True, related_name="pre_season_cup_runner_ups")
    is_complete = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("name", "season_start"), name="uniq_preseason_cup_name_season")
        ]
        ordering = ("season_start", "name")

    def __str__(self):
        return f"{self.name} ({self.season_start}/{self.season_end})"


class PreSeasonCupHonour(models.Model):
    """Permanent club and manager record for a pre-season cup finish."""
    PLACEMENT_CHOICES = [("winner", "Winner"), ("runner_up", "Runner-up")]
    cup = models.ForeignKey(PreSeasonCup, on_delete=models.CASCADE, related_name="honours")
    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="pre_season_cup_honours")
    manager = models.ForeignKey("managers.Manager", on_delete=models.SET_NULL, null=True, blank=True, related_name="pre_season_cup_honours")
    placement = models.CharField(max_length=12, choices=PLACEMENT_CHOICES)
    season_start = models.IntegerField()
    season_end = models.IntegerField()
    medal_awarded = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("cup", "placement"), name="uniq_preseason_cup_placement"),
            models.UniqueConstraint(fields=("cup", "club"), name="uniq_preseason_cup_club_honour"),
        ]
        ordering = ("-season_start", "cup__name")

    def __str__(self):
        return f"{self.club.name} - {self.get_placement_display()} ({self.cup.name})"


class PreSeasonCupPrize(models.Model):
    """Idempotent record of a club's payment at each cup stage."""
    cup = models.ForeignKey(PreSeasonCup, on_delete=models.CASCADE, related_name="prizes")
    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name="pre_season_cup_prizes")
    stage = models.CharField(max_length=24)
    amount = models.PositiveBigIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("cup", "club", "stage"), name="uniq_preseason_cup_prize_stage")
        ]
        ordering = ("created_at",)

