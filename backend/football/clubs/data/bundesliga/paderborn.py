from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, BundesligaChoices, BundesligaStadiumChoices


_path = Path(
    "clubs/static/clubs/images/bundesliga_logos/"
)


CLUB = {
    "name": BundesligaChoices.PADERBORN,
    "stadium": BundesligaStadiumChoices.HERTHA_BERLIN,
    "image": _path.joinpath("paderborn.webp"),
    "league": LeagueChoices.BUNDESLIGA,
    "country": CountryChoices.GERMANY,
    "influence": 3.0,

    # MARKET
    "transfer_budget": 8000000
}
