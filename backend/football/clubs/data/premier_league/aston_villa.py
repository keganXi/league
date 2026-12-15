from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, PremierLeagueChoices, PremierLeagueStadiumChoices


_path = Path(
    "clubs/static/clubs/images/premier_league_logos/"
)


CLUB = {
    "name": PremierLeagueChoices.ASTON_VILLA,
    "stadium": PremierLeagueStadiumChoices.ASTON_VILLA,
    "image": _path.joinpath("aston-villa.png"),
    "league": LeagueChoices.PREMIER_LEAGUE,
    "country": CountryChoices.ENGLAND,
    "influence": 4.0,
    
    # MARKET
    "transfer_budget": 70000000 
}