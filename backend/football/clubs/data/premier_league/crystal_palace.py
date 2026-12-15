from pathlib import Path

# models
from clubs.models import CountryChoices, LeagueChoices, PremierLeagueChoices, PremierLeagueStadiumChoices


_path = Path(
    "clubs/static/clubs/images/premier_league_logos/"
)


CLUB = {
    "name": PremierLeagueChoices.CRYSTAL_PALACE,
    "stadium": PremierLeagueStadiumChoices.CRYSTAL_PALACE,
    "image": _path.joinpath("crystal-palace.png"),
    "league": LeagueChoices.PREMIER_LEAGUE,
    "country": CountryChoices.ENGLAND,
    "influence": 3.0,
    
    # MARKET
    "transfer_budget": 52000000 
}