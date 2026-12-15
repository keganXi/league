from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, PremierLeagueChoices, PremierLeagueStadiumChoices



_path = Path(
    "clubs/static/clubs/images/premier_league_logos/"
)


CLUB = {
    "name": PremierLeagueChoices.MAN_UTD,
    "stadium": PremierLeagueStadiumChoices.MAN_UTD,
    "image": _path.joinpath("man-utd.png"),
    "league": LeagueChoices.PREMIER_LEAGUE,
    "country": CountryChoices.ENGLAND,
    "influence": 5.0,
    
    # MARKET
    "transfer_budget": 120000000 
}