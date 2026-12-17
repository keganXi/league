from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, BundesligaChoices, BundesligaStadiumChoices


_path = Path(
    "clubs/static/clubs/images/bundesliga_logos/"
)


CLUB = {
    "name": BundesligaChoices.SCHALKE,
    "stadium": BundesligaStadiumChoices.SCHALKE,
    "image": _path.joinpath("schalke.png"),
    "league": LeagueChoices.BUNDESLIGA,
    "country": CountryChoices.GERMANY,
    "influence": 3.0,

    # MARKET
    "transfer_budget": 5000000
}
