from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import ClassVar, TypeAlias

from bzw.compatibility import override
from bzw.elements import Definition, Row, parameter
from bzw.values import EPSILON, Degrees, Scale3, Vector3


@dataclass(frozen=True)
class Shift(Row):
    """Moves an object."""

    keyword: ClassVar[str] = "shift"

    offset: Vector3
    """Distance along x, y and z."""


@dataclass(frozen=True)
class Scale(Row):
    """Stretches an object."""

    keyword: ClassVar[str] = "scale"

    factors: Scale3
    """Factors along x, y and z. Negative ones mirror the object."""


@dataclass(frozen=True)
class Shear(Row):
    """Slants an object."""

    keyword: ClassVar[str] = "shear"

    factors: Vector3
    """Distance that x and y move per unit of z, and that z moves per unit of x."""

    @override
    def problems(self) -> Iterator[str]:
        x, _, z = self.factors
        if abs(1 - x * z) < EPSILON:
            yield "x and z factors with a product of 1 would flatten the object"


@dataclass(frozen=True, kw_only=True)
class Spin(Row):
    """Turns an object around an axis through the origin."""

    keyword: ClassVar[str] = "spin"

    angle: Degrees
    """Angle in degrees."""
    axis: Vector3 = (0, 0, 1)
    """Direction of the axis, which points straight up by default."""

    @override
    def problems(self) -> Iterator[str]:
        if not any(self.axis):
            yield "the axis needs a direction"


@dataclass(frozen=True, kw_only=True)
class Transform(Definition):
    """Several transformations under one name."""

    keyword: ClassVar[str] = "transform"
    reference: ClassVar[str] = "xform"

    steps: tuple["Transformation", ...] = field(default=(), metadata=parameter())
    """Transformations, which apply in their order."""


Transformation: TypeAlias = Shift | Scale | Shear | Spin | Transform
"""A single transformation, or a `Transform` with several."""
