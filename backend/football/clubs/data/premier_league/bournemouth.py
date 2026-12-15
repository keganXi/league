from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, PremierLeagueChoices, PremierLeagueStadiumChoices


_path = Path(
    "clubs/static/clubs/images/premier_league_logos/"
)


CLUB = {
    "name": PremierLeagueChoices.BOURNEMOUTH,
    "stadium": PremierLeagueStadiumChoices.BOURNEMOUTH,
    "image": _path.joinpath("bournemouth.png"),
    "league": LeagueChoices.PREMIER_LEAGUE,
    "country": CountryChoices.ENGLAND,
    "influence": 3.0,
    
    # MARKET
    "transfer_budget": 45000000 
}