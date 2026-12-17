from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, BundesligaChoices, BundesligaStadiumChoices


_path = Path(
    "clubs/static/clubs/images/bundesliga_logos/"
)


CLUB = {
    "name": BundesligaChoices.BAYERN,
    "stadium": BundesligaStadiumChoices.BAYERN,
    "image": _path.joinpath("bayern.png"),
    "league": LeagueChoices.BUNDESLIGA,
    "country": CountryChoices.GERMANY,
    "influence": 5.0,

    # MARKET
    "transfer_budget": 150000000
}
