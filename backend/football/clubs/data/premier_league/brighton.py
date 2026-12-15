from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, PremierLeagueChoices, PremierLeagueStadiumChoices


_path = Path(
    "clubs/static/clubs/images/premier_league_logos/"
)


CLUB = {
    "name": PremierLeagueChoices.BRIGHTON,
    "stadium": PremierLeagueStadiumChoices.BRIGHTON,
    "image": _path.joinpath("brighton.png"),
    "league": LeagueChoices.PREMIER_LEAGUE,
    "country": CountryChoices.ENGLAND,
    "influence": 3.5,
    
    # MARKET
    "transfer_budget": 62000000 
}