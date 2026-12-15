from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, ChampionshipChoices, ChampionshipStadiumChoices


_path = Path(
    "clubs/static/clubs/images/championship_logos/"
)


CLUB = {
    "name": ChampionshipChoices.IPSWICH_TOWN,
    "stadium": ChampionshipStadiumChoices.IPSWICH_TOWN,
    "image": _path.joinpath("ipswich.png"),
    "league": LeagueChoices.PREMIER_LEAGUE,
    "country": CountryChoices.ENGLAND,
    "influence": 2.5,

    # MARKET
    "transfer_budget": 15000000
}
