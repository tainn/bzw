from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import ClassVar

from bzw.compatibility import override
from bzw.elements import Section, parameter
from bzw.obstacles.drawing import DrawInfo
from bzw.obstacles.geometry import face_problem
from bzw.obstacles.placement import Coated, Obstacle, Passable, Placed, Transformed
from bzw.values import Index, Scale3, Vector2, Vector3

FEWEST_VERTICES = 3


@dataclass(frozen=True, kw_only=True)
class MeshFace(Coated, Passable, Section):
    """Face of a `Mesh`, which has to be flat and convex."""

    closing: ClassVar[str] = "endface"

    vertices: tuple[Index, ...]
    """Indices of the corners in `Mesh.vertices`, counterclockwise when seen from outside."""
    normals: tuple[Index, ...] = ()
    """Indices in `Mesh.normals`, one for each corner. They make flat faces look round."""
    texture_coordinates: tuple[Index, ...] = field(default=(), metadata=parameter("texcoords"))
    """Indices in `Mesh.texture_coordinates`, one for each corner."""
    smooth_bounce: bool = False
    """Whether shots bounce according to the normals, instead of off the flat face."""
    no_clusters: bool = False
    """Whether to draw the face on its own, instead of together with others."""

    @override
    def problems(self) -> Iterator[str]:
        if len(set(self.vertices)) < max(FEWEST_VERTICES, len(self.vertices)):
            yield f"vertices must be at least {FEWEST_VERTICES} different ones"
        for name, indices in (("normals", self.normals), ("texture_coordinates", self.texture_coordinates)):
            if indices and len(indices) != len(self.vertices):
                yield f"{name} must be as many as the {len(self.vertices)} vertices"


@dataclass(frozen=True, kw_only=True)
class Mesh(Coated, Passable, Transformed, Placed, Obstacle):
    """Free shape, built from corners and the faces between them."""

    keyword: ClassVar[str] = "mesh"

    size: Scale3 = (1, 1, 1)
    """Factors along x, y and z."""
    smooth_bounce: bool = False
    """Whether shots bounce according to the normals of the faces, instead of off the flat faces."""
    no_clusters: bool = False
    """Whether to draw each face on its own, instead of together with others."""
    decorative: bool = False
    """Whether the mesh is only there to be seen."""
    inside_points: tuple[Vector3, ...] = field(default=(), metadata=parameter("inside"))
    """Points within the shape. They let BZFlag tell whether something is inside of it."""
    outside_points: tuple[Vector3, ...] = field(default=(), metadata=parameter("outside"))
    """Points outside of the shape. They let BZFlag tell whether something is inside of it."""
    vertices: tuple[Vector3, ...] = field(metadata=parameter("vertex"))
    """Corners, which the faces refer to by their index, from 0."""
    normals: tuple[Vector3, ...] = field(default=(), metadata=parameter("normal"))
    """Directions for the light, which the faces refer to by their index, from 0."""
    texture_coordinates: tuple[Vector2, ...] = field(default=(), metadata=parameter("texcoord"))
    """Points of the texture, which the faces refer to by their index, from 0."""
    faces: tuple[MeshFace, ...] = field(default=(), metadata=parameter("face"))
    """Faces, which make up the shape that tanks and shots collide with."""
    draw_info: DrawInfo | None = field(default=None, metadata=parameter("drawInfo"))
    """Look of the mesh that the game draws instead of the faces."""

    @override
    def problems(self) -> Iterator[str]:
        if not self.faces and not self.draw_info:
            yield "a mesh needs faces or draw_info"
        if self.decorative and not self.draw_info:
            yield "decorative only has an effect next to draw_info"
        if self.decorative and self.faces and not (self.drive_through and self.shoot_through):
            yield "the faces of a decorative mesh must be drive_through and shoot_through"
        yield from self._face_problems()
        if self.draw_info:
            yield from self._corner_problems(self.draw_info)

    def _face_problems(self) -> Iterator[str]:
        for position, face in enumerate(self.faces):
            yield from _missing(f"faces[{position}]", "vertices", max(face.vertices), len(self.vertices))
            yield from _missing(f"faces[{position}]", "normals", max(face.normals, default=-1), len(self.normals))
            yield from _missing(
                f"faces[{position}]",
                "texture_coordinates",
                max(face.texture_coordinates, default=-1),
                len(self.texture_coordinates),
            )
            problem = face_problem([self.vertices[index] for index in face.vertices])
            if problem is not None:
                yield f"faces[{position}] {problem}, so the server would drop it"

    def _corner_problems(self, draw_info: DrawInfo) -> Iterator[str]:
        source = draw_info if draw_info.vertices else self
        for position, corner in enumerate(draw_info.corners):
            owner = f"draw_info.corners[{position}]"
            yield from _missing(owner, "vertices", corner.vertex, len(source.vertices))
            yield from _missing(owner, "normals", corner.normal, len(source.normals))
            yield from _missing(
                owner, "texture_coordinates", corner.texture_coordinate, len(source.texture_coordinates)
            )


def _missing(owner: str, name: str, highest: int, available: int) -> Iterator[str]:
    if highest >= available:
        yield f"{owner} refers to {name}[{highest}], but there are only {available}"
