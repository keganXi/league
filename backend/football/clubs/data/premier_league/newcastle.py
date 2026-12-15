from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, PremierLeagueChoices, PremierLeagueStadiumChoices



_path = Path(
    "clubs/static/clubs/images/premier_league_logos/"
)


CLUB = {
    "name": PremierLeagueChoices.NEWCASTLE,
    "stadium": PremierLeagueStadiumChoices.NEWCASTLE,
    "image": _path.joinpath("newcastle.png"),
    "league": LeagueChoices.PREMIER_LEAGUE,
    "country": CountryChoices.ENGLAND,
    "influence": 4.5,
    
    # MARKET
    "transfer_budget": 100000000 
}