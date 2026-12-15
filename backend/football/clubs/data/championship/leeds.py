from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, ChampionshipChoices, ChampionshipStadiumChoices


_path = Path(
    "clubs/static/clubs/images/championship_logos/"
)


CLUB = {
    "name": ChampionshipChoices.LEEDS,
    "stadium": ChampionshipStadiumChoices.LEEDS,
    "image": _path.joinpath("leeds.png"),
    "league": LeagueChoices.PREMIER_LEAGUE,
    "country": CountryChoices.ENGLAND,
    "influence": 2.5,

    # MARKET
    "transfer_budget": 29000000
}
