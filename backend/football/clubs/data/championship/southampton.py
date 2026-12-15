from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, ChampionshipChoices, ChampionshipStadiumChoices


_path = Path(
    "clubs/static/clubs/images/championship_logos/"
)


CLUB = {
    "name": ChampionshipChoices.SOUTHAMPTON,
    "stadium": ChampionshipStadiumChoices.SOUTHAMPTON,
    "image": _path.joinpath("southampton.png"),
    "league": LeagueChoices.CHAMPIONSHIP,
    "country": CountryChoices.ENGLAND,
    "influence": 2.5,

    # MARKET
    "transfer_budget": 34000000
}
