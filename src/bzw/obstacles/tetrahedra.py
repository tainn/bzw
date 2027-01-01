from collections.abc import Iterator
from dataclasses import dataclass
from typing import ClassVar

from bzw.compatibility import override
from bzw.elements import Element, line, parameter_lines
from bzw.materials import Material, Surface
from bzw.obstacles.geometry import volume
from bzw.obstacles.placement import Obstacle, Passable, Transformed
from bzw.values import EPSILON, Vector2, Vector3


@dataclass(frozen=True, kw_only=True)
class TetraVertex(Element):
    """Corner of a `Tetra`, together with the look of one of its sides.

    The first corner describes the side between corners 1, 2 and 3, the second between 1, 2 and 4, the third between
    2, 3 and 4, and the fourth between 3, 1 and 4.
    """

    position: Vector3
    """Position as x, y and z."""
    normals: tuple[Vector3, Vector3, Vector3] | None = None
    """Directions that the three corners of the side face when it is lit."""
    texture_coordinates: tuple[Vector2, Vector2, Vector2] | None = None
    """Points of the texture at the three corners of the side."""
    surface: Surface | Material | None = None
    """Look of the side."""

    @override
    def lines(self) -> Iterator[str]:
        yield line("vertex", self.position)
        if self.normals:
            yield line("normals", self.normals)
        if self.texture_coordinates:
            yield line("texcoords", self.texture_coordinates)
        if self.surface:
            yield from parameter_lines("surface", self.surface)


@dataclass(frozen=True, kw_only=True)
class Tetra(Passable, Transformed, Obstacle):
    """Tetrahedron, a solid with four corners and four triangular sides."""

    keyword: ClassVar[str] = "tetra"

    surface: Surface | Material | None = None
    """Look of all sides that have none of their own."""
    vertices: tuple[TetraVertex, TetraVertex, TetraVertex, TetraVertex]
    """The four corners."""

    @override
    def problems(self) -> Iterator[str]:
        if volume(*(vertex.position for vertex in self.vertices)) < EPSILON:
            yield "the vertices must not lie in one plane"
