from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, ChampionshipChoices, ChampionshipStadiumChoices, PremierLeagueChoices


_path = Path(
    "clubs/static/clubs/images/championship_logos/"
)


CLUB = {
    "name": ChampionshipChoices.SUNDERLAND,
    "stadium": ChampionshipStadiumChoices.SUNDERLAND,
    "image": _path.joinpath("sunderland.png"),
    "league": LeagueChoices.PREMIER_LEAGUE,
    "country": CountryChoices.ENGLAND,
    "influence": 2.0,

    # MARKET
    "transfer_budget": 12000000
}
