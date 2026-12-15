from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, PremierLeagueChoices, PremierLeagueStadiumChoices


_path = Path(
    "clubs/static/clubs/images/premier_league_logos/"
)


CLUB = {
    "name": PremierLeagueChoices.WEST_HAM,
    "stadium": PremierLeagueStadiumChoices.WEST_HAM,
    "image": _path.joinpath("west-ham.png"),
    "league": LeagueChoices.CHAMPIONSHIP,
    "country": CountryChoices.ENGLAND,
    "influence": 3.5,

    # MARKET
    "transfer_budget": 60000000
}
