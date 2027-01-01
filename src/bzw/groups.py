from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import ClassVar

from bzw.compatibility import override
from bzw.elements import Definition, GroupMember, Row, line, parameter
from bzw.errors import InvalidValueError
from bzw.materials import Material
from bzw.obstacles.placement import Obstacle, Passable, Placed, Transformed
from bzw.obstacles.teleporters import TeleporterFace
from bzw.physics import PhysicsDriver
from bzw.teams import ColorTeam
from bzw.values import ColorValue, Scale3


@dataclass(frozen=True, kw_only=True)
class GroupDefinition(Definition):
    """Set of objects, arranged around an origin of its own. Each `Group` places a copy of it."""

    keyword: ClassVar[str] = "define"
    reference: ClassVar[str] = "group"
    closing: ClassVar[str] = "enddef"

    members: tuple[GroupMember, ...] = field(default=(), metadata=parameter(hidden=True))
    """Objects of the group, which can include other groups."""

    @override
    def problems(self) -> Iterator[str]:
        yield from super().problems()
        if not self.external and not self.members:
            yield "members must not be empty"

    @override
    def render(self) -> str:
        return "\n\n".join([line(self.keyword, self.name), *(member.render() for member in self.members), self.closing])


@dataclass(frozen=True, kw_only=True)
class MaterialSwap(Row):
    """Replacement of one material in a `Group`."""

    old: Material
    """Material that the objects of the group use."""
    new: Material
    """Material that they get instead."""


@dataclass(frozen=True, kw_only=True)
class Group(Passable, Transformed, Placed, Obstacle):
    """Copy of a `GroupDefinition`.

    Its materials and its tint only apply to objects that the server builds as meshes, which a `Box` or `Pyramid`
    with nothing but a position, rotation and size is not.
    """

    keyword: ClassVar[str] = "group"

    definition: GroupDefinition = field(metadata=parameter(hidden=True))
    """Group to copy."""
    size: Scale3 = (1, 1, 1)
    """Factors along x, y and z for the whole copy."""
    team: ColorTeam | None = None
    """Team that all bases of the copy get."""
    tint: ColorValue | None = None
    """Color that all colors of the copy are multiplied with."""
    physics: PhysicsDriver | None = None
    """Driver that replaces those of the copy. Surfaces without any stay without one."""
    material: Material | None = None
    """Material that replaces all others of the copy."""
    material_swaps: tuple[MaterialSwap, ...] = field(default=(), metadata=parameter("matswap"))
    """Replacements of single materials of the copy."""

    @override
    def problems(self) -> Iterator[str]:
        if self.material and self.material_swaps:
            yield "a material replaces every other one, so material_swaps have no effect"

    @override
    def opening(self) -> str:
        return line(self.keyword, self.definition)

    def face(self, face: TeleporterFace) -> TeleporterFace:
        """Return a face of a teleporter inside of the group, for a `Link`.

        Args:
            face: Face of the teleporter within the definition of the group, such as `gate.front`.

        Returns:
            The same face of the teleporter in this copy.

        Raises:
            InvalidValueError: If the group has no name.
        """
        if self.name is None:
            message = "Group.name is needed to link to the teleporters inside of the group"
            raise InvalidValueError(message)
        return TeleporterFace(f"{self.name}:{face.pattern}")
