from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, ChampionshipChoices, ChampionshipStadiumChoices


_path = Path(
    "clubs/static/clubs/images/championship_logos/"
)


CLUB = {
    "name": ChampionshipChoices.OXFORD,
    "stadium": ChampionshipStadiumChoices.OXFORD,
    "image": _path.joinpath("oxford.png"),
    "league": LeagueChoices.CHAMPIONSHIP,
    "country": CountryChoices.ENGLAND,
    "influence": 2.0,

    # MARKET
    "transfer_budget": 7000000
}
