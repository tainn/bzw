from dataclasses import dataclass, field
from typing import ClassVar

from bzw.elements import parameter
from bzw.obstacles.placement import Coated, Obstacle, Passable, Sized, Transformed
from bzw.values import TextureSize, Vector2


@dataclass(frozen=True, kw_only=True)
class SideProperties(Coated, Passable):
    texture_size: TextureSize | None = field(default=None, metadata=parameter("texsize"))
    """Size of the texture along the width and the height.

    Positive numbers are repetitions of it, and negative ones the units that each repetition covers.
    """
    texture_offset: Vector2 | None = field(default=None, metadata=parameter("texoffset"))
    """Shift of the texture along the width and the height, as fractions of the side."""


@dataclass(frozen=True, kw_only=True)
class Side(SideProperties):
    """Parameters of single sides of a `Box` or `Pyramid`, which differ from those of the whole object."""


@dataclass(frozen=True, kw_only=True)
class SidedObstacle(SideProperties, Transformed, Sized, Obstacle):
    sides: Side | None = field(default=None, metadata=parameter(prefixes=True))
    """Parameters of all four walls."""
    positive_x: Side | None = field(default=None, metadata=parameter("x+", prefixes=True))
    """Parameters of the wall toward positive x, before any rotation."""
    negative_x: Side | None = field(default=None, metadata=parameter("x-", prefixes=True))
    """Parameters of the wall toward negative x, before any rotation."""
    positive_y: Side | None = field(default=None, metadata=parameter("y+", prefixes=True))
    """Parameters of the wall toward positive y, before any rotation."""
    negative_y: Side | None = field(default=None, metadata=parameter("y-", prefixes=True))
    """Parameters of the wall toward negative y, before any rotation."""
    bottom: Side | None = field(default=None, metadata=parameter(prefixes=True))
    """Parameters of the bottom."""


@dataclass(frozen=True, kw_only=True)
class Box(SidedObstacle):
    """Box, the classic building of BZFlag. For hollow or open ones, see `MeshBox`."""

    keyword: ClassVar[str] = "box"

    top: Side | None = field(default=None, metadata=parameter(prefixes=True))
    """Parameters of the top."""


@dataclass(frozen=True, kw_only=True)
class Pyramid(SidedObstacle):
    """Pyramid with four walls, the other classic building of BZFlag. For more walls, see `MeshPyramid`."""

    keyword: ClassVar[str] = "pyramid"

    flip_z: bool = False
    """Whether the pyramid stands on its tip."""
