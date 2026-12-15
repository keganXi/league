from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, ChampionshipChoices, ChampionshipStadiumChoices


_path = Path(
    "clubs/static/clubs/images/championship_logos/"
)


CLUB = {
    "name": ChampionshipChoices.BRISTOL_CITY,
    "stadium": ChampionshipStadiumChoices.BRISTOL_CITY,
    "image": _path.joinpath("bristol.png"),
    "league": LeagueChoices.CHAMPIONSHIP,
    "country": CountryChoices.ENGLAND,
    "influence": 2.0,

    # MARKET
    "transfer_budget": 5000000
}
