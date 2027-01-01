from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import ClassVar

from bzw.compatibility import override
from bzw.elements import parameter
from bzw.materials import Material, Surface
from bzw.obstacles.placement import Coated, Obstacle, Passable, Sized, Transformed
from bzw.values import Count, NonZero, PositiveFraction, Radii, SweepAngle, TextureSize, Vector3

HALF_TURN = 180
ROUNDING_TOLERANCE = 0.001


@dataclass(frozen=True, kw_only=True)
class CurvedObstacle(Coated, Passable, Transformed, Sized, Obstacle):
    divisions: Count
    """Number of flat walls around the full angle. More of them look rounder."""
    smooth_bounce: bool = False
    """Whether shots bounce off it as if it were round, instead of off its flat walls."""


@dataclass(frozen=True, kw_only=True)
class SweptObstacle(CurvedObstacle):
    angle: SweepAngle = 360
    """Angle in degrees that the object covers. Less than 360 cuts it open, like a cake without some slices."""
    bottom: Surface | Material | None = field(default=None, metadata=parameter(prefixes=True))
    """Look of the bottom."""
    start_side: Surface | Material | None = field(default=None, metadata=parameter(prefixes=True))
    """Look of the cut at the start of the angle."""
    end_side: Surface | Material | None = field(default=None, metadata=parameter(prefixes=True))
    """Look of the cut at the end of the angle."""

    @override
    def problems(self) -> Iterator[str]:
        fewest = int((abs(self.angle) + ROUNDING_TOLERANCE) / HALF_TURN) + 1
        if self.divisions < fewest:
            yield f"an angle of {self.angle} needs at least {fewest} divisions"


@dataclass(frozen=True, kw_only=True)
class RingObstacle(SweptObstacle):
    ratio: PositiveFraction = 1
    """Thickness of the wall as a fraction of the radius. With 1, the object is solid."""
    texture_size: tuple[NonZero, NonZero, NonZero, NonZero] | None = field(default=None, metadata=parameter("texsize"))
    """Size of the texture around the walls, along their height, and across the top along x and y.

    Positive numbers are repetitions of it, and negative ones the units that each repetition covers.
    """
    top: Surface | Material | None = field(default=None, metadata=parameter(prefixes=True))
    """Look of the top."""
    inside: Surface | Material | None = field(default=None, metadata=parameter(prefixes=True))
    """Look of the inner wall, which exists with a `ratio` below 1."""
    outside: Surface | Material | None = field(default=None, metadata=parameter(prefixes=True))
    """Look of the outer wall."""


@dataclass(frozen=True, kw_only=True)
class Arc(RingObstacle):
    """Cylinder, pipe or curved wall."""

    keyword: ClassVar[str] = "arc"

    size: Radii = (10, 10, 10)
    """Radius along x, radius along y and the height."""
    divisions: Count = 16
    """Number of flat walls around the full angle. More of them look rounder."""
    flat_shading: bool = False
    """Whether light shows the single flat walls, instead of making them look round."""


@dataclass(frozen=True, kw_only=True)
class MeshBox(RingObstacle):
    """Box that can also be hollow, be open or have another number of walls."""

    keyword: ClassVar[str] = "meshbox"

    size: Radii | None = None
    """Half of the width, half of the depth and the height. Without it, the server takes its default size of a box."""
    divisions: Count = 4
    """Number of walls around the full angle."""


@dataclass(frozen=True, kw_only=True)
class ConicalObstacle(SweptObstacle):
    texture_size: TextureSize | None = field(default=None, metadata=parameter("texsize"))
    """Size of the texture around the walls and along their height.

    Positive numbers are repetitions of it, and negative ones the units that each repetition covers.
    """
    edge: Surface | Material | None = field(default=None, metadata=parameter(prefixes=True))
    """Look of the walls."""


@dataclass(frozen=True, kw_only=True)
class Cone(ConicalObstacle):
    """Cone, or a slice of one."""

    keyword: ClassVar[str] = "cone"

    size: Radii = (10, 10, 10)
    """Radius along x, radius along y and the height."""
    divisions: Count = 16
    """Number of flat walls around the full angle. More of them look rounder."""
    flat_shading: bool = False
    """Whether light shows the single flat walls, instead of making them look round."""


@dataclass(frozen=True, kw_only=True)
class MeshPyramid(ConicalObstacle):
    """Pyramid that can also be open or have another number of walls."""

    keyword: ClassVar[str] = "meshpyr"

    size: Radii | None = None
    """Half of the width, half of the depth and the height.

    Without it, the server takes its default size of a pyramid.
    """
    divisions: Count = 4
    """Number of walls around the full angle."""
    flip_z: bool = False
    """Whether the pyramid stands on its tip."""


@dataclass(frozen=True, kw_only=True)
class Sphere(CurvedObstacle):
    """Sphere, dome or ellipsoid."""

    keyword: ClassVar[str] = "sphere"

    position: Vector3 = (0, 0, 10)
    """Position of the center, as x, y and z."""
    size: Radii = (10, 10, 10)
    """Radii along x, y and z."""
    divisions: Count = 4
    """Number of flat parts per quarter of a turn. More of them look rounder."""
    hemisphere: bool = False
    """Whether to leave out the lower half."""
    flat_shading: bool = False
    """Whether light shows the single flat parts, instead of making them look round."""
    texture_size: TextureSize | None = field(default=None, metadata=parameter("texsize"))
    """Size of the texture around the sphere and along its height.

    Positive numbers are repetitions of it, and negative ones the units that each repetition covers.
    """
    edge: Surface | Material | None = field(default=None, metadata=parameter(prefixes=True))
    """Look of the round part."""
    bottom: Surface | Material | None = field(default=None, metadata=parameter(prefixes=True))
    """Look of the flat bottom of a hemisphere."""
