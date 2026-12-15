from pathlib import Path

# models
from clubs.models import (
    CountryChoices,
    LaLigaChoices,
    LaLigaStadiumChoices,
    LeagueChoices,
)

_path = Path("clubs/static/clubs/images/la_liga_logos/")


CLUB = {
    "name": LaLigaChoices.CELTA_VIGO,
    "stadium": LaLigaStadiumChoices.SEVILLA,
    "image": _path.joinpath("celta-vigo.png"),
    "league": LeagueChoices.LA_LIGA,
    "country": CountryChoices.SPAIN,
    "influence": 5.0,
    # MARKET
    "transfer_budget": 100000000,
}
