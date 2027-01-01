from enum import Enum
from typing import Literal, TypeAlias


class Team(Enum):
    """Teams of a game. The players of `ROGUE` are on their own."""

    ROGUE = 0
    RED = 1
    GREEN = 2
    BLUE = 3
    PURPLE = 4


ColorTeam: TypeAlias = Literal[Team.RED, Team.GREEN, Team.BLUE, Team.PURPLE]
"""Any team except the rogues."""

COLOR_TEAMS: tuple[ColorTeam, ...] = (Team.RED, Team.GREEN, Team.BLUE, Team.PURPLE)
