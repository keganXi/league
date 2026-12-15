from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, PremierLeagueChoices, PremierLeagueStadiumChoices


_path = Path(
    "clubs/static/clubs/images/premier_league_logos/"
)


CLUB = {
    "name": PremierLeagueChoices.WOLVES,
    "stadium": PremierLeagueStadiumChoices.WOLVES,
    "image": _path.joinpath("wolverhampton.png"),
    "league": LeagueChoices.CHAMPIONSHIP,
    "country": CountryChoices.ENGLAND,
    "influence": 3.0,

    # MARKET
    "transfer_budget": 57000000
}
