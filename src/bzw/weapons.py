from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import ClassVar

from bzw.compatibility import override
from bzw.elements import NamedBlock, WorldObject, parameter
from bzw.flags import SuperFlag
from bzw.obstacles.placement import Placed
from bzw.teams import ColorTeam, Team
from bzw.values import Degrees, Seconds, ShotDelay


@dataclass(frozen=True, kw_only=True)
class WorldWeapon(Placed, NamedBlock, WorldObject):
    keyword: ClassVar[str] = "weapon"

    flag: SuperFlag | None = field(default=None, metadata=parameter("type"))
    """Flag whose kind of shot the weapon fires. Without it, the shots are normal ones."""
    tilt: Degrees = 0
    """Angle in degrees by which the weapon points upward."""


@dataclass(frozen=True, kw_only=True)
class TimedWeapon(WorldWeapon):
    """Weapon that the world fires again and again."""

    team: Team = field(default=Team.ROGUE, metadata=parameter("color"))
    """Team that the shots belong to."""
    initial_delay: Seconds = field(default=10, metadata=parameter("initdelay"))
    """Seconds until the first shot."""
    delays: tuple[ShotDelay, ...] = field(default=(10,), metadata=parameter("delay"))
    """Seconds between the shots. After the last delay, the first one follows again."""

    @override
    def problems(self) -> Iterator[str]:
        if not self.delays:
            yield "delays must not be empty"


@dataclass(frozen=True, kw_only=True)
class CaptureWeapon(WorldWeapon):
    """Weapon that the world fires when the flag of a team is captured."""

    captured_team: ColorTeam = field(metadata=parameter("eventteam"))
    """Team whose flag has to be captured."""

    @override
    def lines(self) -> Iterator[str]:
        yield from super().lines()
        yield "trigger oncap"
