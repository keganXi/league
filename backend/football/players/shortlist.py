"""
NOTE:
    Shortlist criteria:
        - Lack of depth, each position within a squad should have 2 players or more.
        - Lack of quality, some teams require players of a higher quality e.g. Manchester United LW position requires an overall of 7.9 and up (depending on age) and Crystal Palace requires a player's overall to be higher than 7.5.
        - Aging factor, players that are over the age of 31 tend to decline in quality to so they need replacement, that can allow for a prospect with potential to fill the role.
"""

from clubs.models import Club
from game.squad.overall import overall
from utilities.utils import season_year

from .models import Player, Shortlist

POSITION_LIMIT = 2
AGE_LIMIT = 31  # In rare cases it can be over.

# Player overall limit (based on club influence)
TOP_CLUB_PLAYER_OVERALL = 7.8  # e.g. Manchester United
AVG_CLUB_PLAYER_OVERALL = 7.4  # e.g.Brighton
BOTTOM_CLUB_PLAYER_OVERALL = 6.9  # e.g. Burnley

POSITION_GROUPS = {
    "GK": ["GK"],
    "LB": ["LB", "LWB"],
    "RB": ["RB", "RWB"],
    "CB": ["CB", "LCB", "RCB"],
    "CDM": ["CDM", "LCDM", "RCDM"],
    "CM": ["CM", "LCM", "RCM"],
    "CAM": ["CAM", "LAM", "RAM"],
    "LW": ["LW", "LM"],
    "RW": ["RW", "RM"],
    "ST": ["ST", "LS", "RS"],
}


class ShortlistPlayers:
    def __init__(self):
        # Player ID's
        self.top_scout_id = []
        self.avg_scout_id = []
        self.bottom_scout_id = []
        self.generic_scout_id = []
        # Club by influence (objects)
        self.top_club_influence = []
        self.avg_club_influence = []
        self.bottom_club_influence = []
        self.generic_club_influence = []
        # Clubs in market
        self.top_clubs_in_market = {}
        self.avg_clubs_in_market = {}
        self.bottom_clubs_in_market = {}
        self.generic_clubs_in_market = {}

    def scout(self):
        age = (
            season_year()["start"] - AGE_LIMIT
        )  # get age limit year relative to the current season.
        players = Player.objects.filter(age__gte=age).overall()  # dict
        for p in players:
            overall = p["overall"]
            id = p["id"]
            if overall >= TOP_CLUB_PLAYER_OVERALL:
                self.top_scout_id.append(id)
            elif overall >= AVG_CLUB_PLAYER_OVERALL:
                self.avg_scout_id.append(id)
            elif overall >= BOTTOM_CLUB_PLAYER_OVERALL:
                self.bottom_scout_id.append(id)
            elif overall < BOTTOM_CLUB_PLAYER_OVERALL:
                self.generic_scout_id.append(id)

    def group_club_by_influence(self):
        clubs = Club.objects.all()
        for c in clubs:
            influence = c.influence
            if influence >= 4.5:
                self.top_club_influence.append(c)
            elif influence >= 4.0:
                self.avg_club_influence.append(c)
            elif influence >= 3.5:
                self.bottom_club_influence.append(c)
            elif influence < 3.5:
                self.generic_club_influence.append(c)

    def _clubs_shortlisted(self, club_obj, overall_limit, club_level):
        missing = []
        players = list(club_obj.player_club.all())  # list of all players

        for group_name, positions in POSITION_GROUPS.items():
            qualified = [
                player
                for player in players
                if player.position in positions
                and overall(**player.as_dict()) >= overall_limit
            ]

            if len(qualified) < POSITION_LIMIT:
                missing.append(group_name)

        if missing:
            if club_level == "TOP":
                self.top_clubs_in_market[club_obj.name] = (
                    missing  # club=Club obj, missing=list of positions
                )
            elif club_level == "AVG":
                self.avg_clubs_in_market[club_obj.name] = (
                    missing  # club=Club obj, missing=list of positions
                )
            elif club_level == "BOTTOM":
                self.bottom_clubs_in_market[club_obj.name] = (
                    missing  # club=Club obj, missing=list of positions
                )
            elif club_level == "GENERIC":
                self.generic_clubs_in_market[club_obj.name] = (
                    missing  # club=Club obj, missing=list of positions
                )

    def club_by_position_depth(self):
        # Top club.
        for obj in self.top_club_influence:
            self._clubs_shortlisted(obj, TOP_CLUB_PLAYER_OVERALL, "TOP")
        # Avg club.
        for obj in self.avg_club_influence:
            self._clubs_shortlisted(obj, AVG_CLUB_PLAYER_OVERALL, "AVG")
        # Bottom club.
        for obj in self.bottom_club_influence:
            self._clubs_shortlisted(obj, BOTTOM_CLUB_PLAYER_OVERALL, "BOTTOM")
        # Generic club.
        for obj in self.generic_club_influence:
            self._clubs_shortlisted(
                obj, BOTTOM_CLUB_PLAYER_OVERALL, "GENERIC"
            )  # TODO: Shouldn't be the same as bottom_club_influence.

    def get_clubs_in_market(self):
        return [
            self.top_clubs_in_market,
            self.avg_clubs_in_market,
            self.bottom_clubs_in_market,
            self.generic_clubs_in_market,
        ]

    def _save_to_shortlist(self, clubs_in_market, scout_id):
        clubs = {
            c.name: c for c in Club.objects.filter(name__in=clubs_in_market.keys())
        }
        for c_name, pos_list in self.top_clubs_in_market.items():
            club_obj = clubs.get(c_name)
            if not club_obj:
                continue

            p = Player.objects.filter(pk__in=scout_id, position__in=pos_list).exclude(
                club=club_obj
            )

            shortlist, _ = Shortlist.objects.get_or_create(club=club_obj)

            shortlist.players.add(*p)

    def set_shortlist(self):
        self._save_to_shortlist(self.top_clubs_in_market, self.top_scout_id)
        self._save_to_shortlist(self.avg_clubs_in_market, self.avg_scout_id)
        self._save_to_shortlist(self.bottom_clubs_in_market, self.bottom_scout_id)
        self._save_to_shortlist(self.generic_clubs_in_market, self.generic_scout_id)
