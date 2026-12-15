from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, PremierLeagueChoices, PremierLeagueStadiumChoices


_path = Path(
    "clubs/static/clubs/images/premier_league_logos/"
)


CLUB = {
    "name": PremierLeagueChoices.SHEFFIELD_UTD,
    "stadium": PremierLeagueStadiumChoices.SHEFFIELD_UTD,
    "image": _path.joinpath("sheffield-utd.png"),
    "league": LeagueChoices.CHAMPIONSHIP,
    "country": CountryChoices.ENGLAND,
    "influence": 2.5,

    # MARKET
    "transfer_budget": 27000000
}
