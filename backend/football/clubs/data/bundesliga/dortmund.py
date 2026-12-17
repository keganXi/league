from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, BundesligaChoices, BundesligaStadiumChoices


_path = Path(
    "clubs/static/clubs/images/bundesliga_logos/"
)


CLUB = {
    "name": BundesligaChoices.DORTMUND,
    "stadium": BundesligaStadiumChoices.DORTMUND,
    "image": _path.joinpath("dortmund.png"),
    "league": LeagueChoices.BUNDESLIGA,
    "country": CountryChoices.GERMANY,
    "influence": 5.0,

    # MARKET
    "transfer_budget": 90000000
}
