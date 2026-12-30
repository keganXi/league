from dataclasses import dataclass

def _position(player):
    value = getattr(player, "match_position", None) or getattr(player, "position", "")
    return str(getattr(value, "value", value) or "").upper()


@dataclass
class MatchForm:
    """Position-aware, deliberately restrained live match-rating adjustments."""

    player_a: object
    player_b: object

    CENTRE_BACKS = {"CB", "LCB", "RCB"}
    FULLBACKS = {"LB", "RB", "LWB", "RWB"}
    HOLDING_MIDS = {"CDM", "LCDM", "RCDM"}
    MIDFIELDERS = {"CM", "LCM", "RCM", "CAM", "LAM", "RAM", "LM", "RM"}
    WIDE_ATTACKERS = {"LW", "RW", "LM", "RM"}
    FORWARDS = {"ST", "LS", "RS", "LW", "RW"}

    @staticmethod
    def _set_form(player, value):
        """Keep match ratings inside the 0.0–10.0 range without losing small events."""
        player.__dict__["form_stat"] = round(max(0.0, min(10.0, float(value))), 3)

    @classmethod
    def _adjust_form(cls, player, change):
        cls._set_form(player, float(getattr(player, "form_stat", 6.5) or 0.0) + change)

    @classmethod
    def _pass_reward(cls, player):
        position = _position(player)
        if position in cls.CENTRE_BACKS:
            return 0.009
        if position in cls.FULLBACKS or position in cls.HOLDING_MIDS:
            return 0.008
        if position in cls.MIDFIELDERS:
            return 0.006
        if position in cls.WIDE_ATTACKERS:
            return 0.005
        if position in cls.FORWARDS:
            return 0.003
        return 0.005

    @classmethod
    def _key_pass_reward(cls, player):
        position = _position(player)
        if position in cls.MIDFIELDERS or position in cls.WIDE_ATTACKERS:
            return 0.045
        if position in cls.FORWARDS:
            return 0.035
        if position in cls.CENTRE_BACKS or position in cls.FULLBACKS:
            return 0.025
        return 0.015

    @classmethod
    def _interception_reward(cls, player):
        position = _position(player)
        if position in cls.CENTRE_BACKS:
            return 0.075
        if position in cls.HOLDING_MIDS:
            return 0.070
        if position in cls.FULLBACKS:
            return 0.055
        if position in cls.MIDFIELDERS:
            return 0.040
        if position in cls.WIDE_ATTACKERS or position in cls.FORWARDS:
            return 0.015
        return 0.025

    @classmethod
    def _tackle_reward(cls, player):
        position = _position(player)
        if position in cls.CENTRE_BACKS:
            return 0.070
        if position in cls.HOLDING_MIDS:
            return 0.060
        if position in cls.FULLBACKS:
            return 0.055
        if position in cls.MIDFIELDERS:
            return 0.035
        if position in cls.WIDE_ATTACKERS:
            return 0.020
        if position in cls.FORWARDS:
            return 0.012
        return 0.020

    @classmethod
    def _dribble_reward(cls, player):
        position = _position(player)
        if position in cls.WIDE_ATTACKERS:
            return 0.035
        if position in cls.FORWARDS:
            return 0.030
        if position in {"CAM", "LAM", "RAM"}:
            return 0.025
        if position in cls.MIDFIELDERS:
            return 0.020
        if position in cls.CENTRE_BACKS or position in cls.FULLBACKS or position in cls.HOLDING_MIDS:
            return 0.012
        return 0.005

    def passed(self):
        self._adjust_form(self.player_a, self._pass_reward(self.player_a))

    def key_pass(self):
        self._adjust_form(self.player_a, self._key_pass_reward(self.player_a))

    def intercepted(self):
        self.reward_interception(self.player_b)
        self._adjust_form(self.player_a, -0.025)

    def dribbling(self):
        self._adjust_form(self.player_a, self._dribble_reward(self.player_a))
        self._adjust_form(self.player_b, -0.015)

    def tackling(self):
        self.reward_tackle(self.player_b)
        self._adjust_form(self.player_a, -0.025)

    def scored(self):
        self._adjust_form(self.player_a, 0.45)
        self._adjust_form(self.player_b, -0.12)

    def saved(self):
        self._adjust_form(self.player_b, 0.07)
        self._adjust_form(self.player_a, -0.010)

    def shot_on_target(self):
        position = _position(self.player_a)
        reward = 0.025 if position in self.FORWARDS or position in self.WIDE_ATTACKERS else 0.015
        self._adjust_form(self.player_a, reward)

    def shot_missed(self):
        self._adjust_form(self.player_a, -0.025)

    def assist(self, assist):
        self._adjust_form(assist, 0.28)

    @classmethod
    def reward_tackle(cls, player):
        cls._adjust_form(player, cls._tackle_reward(player))

    @classmethod
    def reward_interception(cls, player):
        cls._adjust_form(player, cls._interception_reward(player))

    @classmethod
    def reward_recovery(cls, player):
        cls._adjust_form(player, 0.015)
