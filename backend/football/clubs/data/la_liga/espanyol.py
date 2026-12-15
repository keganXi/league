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
    "name": LaLigaChoices.ESPANYOL,
    "stadium": LaLigaStadiumChoices.VALENCIA,
    "image": _path.joinpath("espanyol.png"),
    "league": LeagueChoices.LA_LIGA,
    "country": CountryChoices.SPAIN,
    "influence": 5.0,
    # MARKET
    "transfer_budget": 100000000,
}
