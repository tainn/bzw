from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Annotated, ClassVar, TypeAlias

from bzw.compatibility import override
from bzw.elements import Definition, Row, parameter
from bzw.values import Constraint, Positive, TurnsPerSecond, Vector2, Vector3

LONGEST_MESSAGE = 256


def _is_message(value: str) -> bool:
    return value.isprintable() and bool(value.strip()) and len(value.encode()) <= LONGEST_MESSAGE


DeathMessage: TypeAlias = Annotated[str, Constraint(f"a single line of up to {LONGEST_MESSAGE} bytes", _is_message)]


@dataclass(frozen=True, kw_only=True)
class AngularVelocity(Row):
    """Speed at which a surface turns."""

    speed: TurnsPerSecond
    """Turns per second. Positive ones are counterclockwise when seen from above."""
    center: Vector2 = (0, 0)
    """Point of the world that the surface turns around, as x and y."""


@dataclass(frozen=True, kw_only=True)
class PhysicsDriver(Definition):
    """What a surface does to the tanks on it."""

    keyword: ClassVar[str] = "physics"
    reference: ClassVar[str] = "phydrv"

    linear: Vector3 | None = None
    """Speed along x, y and z at which the surface carries tanks, like a conveyor belt."""
    angular: AngularVelocity | None = None
    """Turning that carries tanks around a point, like a carousel."""
    slide: Positive | None = None
    """Seconds that tanks need to change their speed on the surface, as if on ice."""
    death: DeathMessage | None = field(default=None, metadata=parameter(hidden=True))
    """Message about a tank that touches the surface, which destroys it, e.g. `fell into lava`."""

    @override
    def lines(self) -> Iterator[str]:
        yield from super().lines()
        if self.death is not None:
            yield f"death {self.death.strip()}"
