from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, PremierLeagueChoices, PremierLeagueStadiumChoices



_path = Path(
    "clubs/static/clubs/images/premier_league_logos/"
)

CLUB = {
    "name": PremierLeagueChoices.MAN_CITY,
    "stadium": PremierLeagueStadiumChoices.MAN_CITY,
    "image": _path.joinpath("manchester-city.png"),
    "league": LeagueChoices.PREMIER_LEAGUE,
    "country": CountryChoices.ENGLAND,
    "influence": 5.0,
    
    # MARKET
    "transfer_budget": 160000000 
}