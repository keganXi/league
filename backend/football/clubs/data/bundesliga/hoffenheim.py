from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, BundesligaChoices, BundesligaStadiumChoices


_path = Path(
    "clubs/static/clubs/images/bundesliga_logos/"
)


CLUB = {
    "name": BundesligaChoices.HOFFENHEIM,
    "stadium": BundesligaStadiumChoices.HOFFENHEIM,
    "image": _path.joinpath("hoffenheim.png"),
    "league": LeagueChoices.BUNDESLIGA,
    "country": CountryChoices.GERMANY,
    "influence": 4.0,

    # MARKET
    "transfer_budget": 68000000
}
