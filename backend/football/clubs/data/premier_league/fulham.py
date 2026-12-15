from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, PremierLeagueChoices, PremierLeagueStadiumChoices


_path = Path(
    "clubs/static/clubs/images/premier_league_logos/"
)


CLUB = {
    "name": PremierLeagueChoices.FULHAM,
    "stadium": PremierLeagueStadiumChoices.FULHAM,
    "image": _path.joinpath("fulham.png"),
    "league": LeagueChoices.PREMIER_LEAGUE,
    "country": CountryChoices.ENGLAND,
    "influence": 3.0,
    
    # MARKET
    "transfer_budget": 50000000 
}