from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, BundesligaChoices, BundesligaStadiumChoices


_path = Path(
    "clubs/static/clubs/images/bundesliga_logos/"
)


CLUB = {
    "name": BundesligaChoices.LEIPZIG,
    "stadium": BundesligaStadiumChoices.LEIPZIG,
    "image": _path.joinpath("leipzig.png"),
    "league": LeagueChoices.BUNDESLIGA,
    "country": CountryChoices.GERMANY,
    "influence": 4.0,

    # MARKET
    "transfer_budget": 60000000
}
