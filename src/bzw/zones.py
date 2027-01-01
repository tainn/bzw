from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import ClassVar

from bzw.compatibility import override
from bzw.elements import NamedBlock, WorldObject, parameter
from bzw.flags import FlagCount, FlagGroup, SuperFlag
from bzw.obstacles.placement import Placed
from bzw.teams import ColorTeam, Team
from bzw.values import Size


@dataclass(frozen=True, kw_only=True)
class Zone(Placed, NamedBlock, WorldObject):
    """Area in which tanks or flags appear. It is invisible, and needs at least one of its lists."""

    keyword: ClassVar[str] = "zone"

    size: Size = (1, 1, 1)
    """Half of the width, half of the depth and the full height."""
    spawn_teams: tuple[Team, ...] = field(default=(), metadata=parameter("team"))
    """Teams whose tanks appear in the zone."""
    safe_teams: tuple[ColorTeam, ...] = field(default=(), metadata=parameter("safety"))
    """Teams whose flag moves to the closest one of their safe zones when it cannot stay where it is dropped."""
    spawn_flags: tuple[SuperFlag | FlagGroup, ...] = field(default=(), metadata=parameter("flag"))
    """Flags that appear in the zone, out of those that the world has anyway."""
    required_flags: tuple[FlagCount, ...] = field(default=(), metadata=parameter("zoneflag"))
    """Flags that the world gets in addition, and that always appear in the zone."""

    @override
    def problems(self) -> Iterator[str]:
        if not (self.spawn_teams or self.safe_teams or self.spawn_flags or self.required_flags):
            yield "a zone needs teams or flags to have an effect"
