from dataclasses import dataclass, field
from typing import ClassVar

from bzw.elements import parameter
from bzw.flags import SuperFlag
from bzw.obstacles.placement import Obstacle, Sized
from bzw.teams import ColorTeam


@dataclass(frozen=True, kw_only=True)
class Base(Sized, Obstacle):
    """Home of a team in capture the flag. Its own flag starts here, and the flags of others are captured here."""

    keyword: ClassVar[str] = "base"

    team: ColorTeam = field(metadata=parameter("color"))
    """Team that the base belongs to."""
    ricochet: bool = False
    """Whether shots bounce off it."""
    shot_on_capture: SuperFlag | None = field(default=None, metadata=parameter("oncap"))
    """Kind of shot that the base fires when the flag of its team is captured."""
