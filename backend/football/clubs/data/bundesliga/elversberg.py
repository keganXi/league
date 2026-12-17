from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, BundesligaChoices, BundesligaStadiumChoices


_path = Path(
    "clubs/static/clubs/images/bundesliga_logos/"
)


CLUB = {
    "name": BundesligaChoices.ELVERSBERG,
    "stadium": BundesligaStadiumChoices.WOLFSBURG,
    "image": _path.joinpath("elversberg.webp"),
    "league": LeagueChoices.BUNDESLIGA,
    "country": CountryChoices.GERMANY,
    "influence": 3.0,

    # MARKET
    "transfer_budget": 12000000
}
