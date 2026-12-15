from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, PremierLeagueChoices, PremierLeagueStadiumChoices



_path = Path(
    "clubs/static/clubs/images/premier_league_logos/"
)


CLUB = {
    "name": PremierLeagueChoices.TOTTS,
    "stadium": PremierLeagueStadiumChoices.TOTTS,
    "image":_path.joinpath("tottenham.png"),
    "league": LeagueChoices.PREMIER_LEAGUE,
    "country": CountryChoices.ENGLAND,
    "influence": 4.5,
    
    # MARKET
    "transfer_budget": 85000000 
}