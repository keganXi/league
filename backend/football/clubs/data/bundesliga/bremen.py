from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, BundesligaChoices, BundesligaStadiumChoices


_path = Path(
    "clubs/static/clubs/images/bundesliga_logos/"
)


CLUB = {
    "name": BundesligaChoices.WERDER_BREMEN,
    "stadium": BundesligaStadiumChoices.WERDER_BREMEN,
    "image": _path.joinpath("bremen.png"),
    "league": LeagueChoices.BUNDESLIGA,
    "country": CountryChoices.GERMANY,
    "influence": 3.5,

    # MARKET
    "transfer_budget": 15000000
}
