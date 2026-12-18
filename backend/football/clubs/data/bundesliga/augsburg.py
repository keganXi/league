from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, BundesligaChoices, BundesligaStadiumChoices


_path = Path(
    "clubs/static/clubs/images/bundesliga_logos/"
)


CLUB = {
    "name": BundesligaChoices.AUGSBURG,
    "stadium": BundesligaStadiumChoices.AUGSBURG,
    "image": _path.joinpath("augsburg.png"),
    "league": LeagueChoices.BUNDESLIGA,
    "country": CountryChoices.GERMANY,
    "influence": 3.5,

    # MARKET
    "transfer_budget": 15000000
}
