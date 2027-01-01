from dataclasses import dataclass

from bzw.elements import Block, Element, GroupMember, NamedBlock
from bzw.materials import Material, Surface
from bzw.physics import PhysicsDriver
from bzw.transforms import Transformation
from bzw.values import Degrees, Size, Vector3


@dataclass(frozen=True, kw_only=True)
class Placed(Block):
    position: Vector3 = (0, 0, 0)
    """Position as x, y and z. For most objects, it is the center of their bottom."""
    rotation: Degrees = 0
    """Angle in degrees, counterclockwise when seen from above."""


@dataclass(frozen=True, kw_only=True)
class Sized(Placed):
    size: Size | None = None
    """Half of the width, half of the depth and the full height. Without it, the server takes its default."""


@dataclass(frozen=True, kw_only=True)
class Transformed(Block):
    transforms: tuple[Transformation, ...] = ()
    """Transformations, which apply in their order after the size, rotation and position."""


@dataclass(frozen=True, kw_only=True)
class Passable(Element):
    drive_through: bool = False
    """Whether tanks can drive through it."""
    shoot_through: bool = False
    """Whether shots fly through it."""
    ricochet: bool = False
    """Whether shots bounce off it."""


@dataclass(frozen=True, kw_only=True)
class Coated(Element):
    physics: PhysicsDriver | None = None
    """What it does to the tanks on it."""
    surface: Surface | Material | None = None
    """Look: a `Surface` changes parts of the default one, and a `Material` replaces all of it."""


@dataclass(frozen=True, kw_only=True)
class Obstacle(NamedBlock, GroupMember):
    """Object that stands in the world, and that can be part of a group."""
