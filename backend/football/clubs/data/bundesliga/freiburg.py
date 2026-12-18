from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, BundesligaChoices, BundesligaStadiumChoices


_path = Path(
    "clubs/static/clubs/images/bundesliga_logos/"
)


CLUB = {
    "name": BundesligaChoices.FREIBURG,
    "stadium": BundesligaStadiumChoices.FREIBURG,
    "image": _path.joinpath("freiburg.png"),
    "league": LeagueChoices.BUNDESLIGA,
    "country": CountryChoices.GERMANY,
    "influence": 3.5,

    # MARKET
    "transfer_budget": 45000000
}
