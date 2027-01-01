from collections.abc import Iterator
from dataclasses import dataclass, field
from enum import Enum

from bzw.compatibility import override
from bzw.elements import Element, Row, Section, line, parameter
from bzw.materials import Material
from bzw.values import DegreesPerSecond, Index, NonNegative, Vector2, Vector3


class DrawMode(Enum):
    """Ways in which a `DrawCommand` connects its corners. They are those of OpenGL."""

    POINTS = "points"
    """Each corner is a point."""
    LINES = "lines"
    """Each two corners are a line."""
    LINE_LOOP = "lineloop"
    """All corners form a closed line."""
    LINE_STRIP = "linestrip"
    """All corners form an open line."""
    TRIANGLES = "tris"
    """Each three corners are a triangle."""
    TRIANGLE_STRIP = "tristrip"
    """Each corner forms a triangle with the two before it."""
    TRIANGLE_FAN = "trifan"
    """Each corner forms a triangle with the first one and the one before it."""
    QUADS = "quads"
    """Each four corners are a quadrilateral."""
    QUAD_STRIP = "quadstrip"
    """Each two corners form a quadrilateral with the two before them."""
    POLYGON = "polygon"
    """All corners form a single convex polygon."""


FEWEST_CORNERS = {
    DrawMode.POINTS: 1,
    DrawMode.LINES: 2,
    DrawMode.LINE_LOOP: 2,
    DrawMode.LINE_STRIP: 2,
    DrawMode.TRIANGLES: 3,
    DrawMode.TRIANGLE_STRIP: 3,
    DrawMode.TRIANGLE_FAN: 3,
    DrawMode.QUADS: 4,
    DrawMode.QUAD_STRIP: 4,
    DrawMode.POLYGON: 3,
}

CORNERS_PER_SHAPE = {DrawMode.LINES: 2, DrawMode.TRIANGLES: 3, DrawMode.QUADS: 4, DrawMode.QUAD_STRIP: 2}


@dataclass(frozen=True, kw_only=True)
class Corner(Row):
    """Combination of a position, a direction for the light and a point of the texture."""

    vertex: Index
    """Index of the position in the vertices."""
    normal: Index
    """Index of the direction in the normals."""
    texture_coordinate: Index
    """Index of the point in the texture coordinates."""


@dataclass(frozen=True, kw_only=True)
class BoundingSphere(Row):
    """Sphere around everything that is drawn. It lets the game skip what is out of sight."""

    center: Vector3
    """Center as x, y and z."""
    squared_radius: NonNegative
    """Radius, multiplied by itself."""


@dataclass(frozen=True, kw_only=True)
class Extents(Row):
    """Box around everything that is drawn. It lets the game skip what is out of sight."""

    minimum: Vector3
    """Lowest x, y and z."""
    maximum: Vector3
    """Highest x, y and z."""

    @override
    def problems(self) -> Iterator[str]:
        if any(low > high for low, high in zip(self.minimum, self.maximum, strict=True)):
            yield "the minimum must not be above the maximum"


@dataclass(frozen=True, kw_only=True)
class DrawCommand(Element):
    """Points, lines or faces between corners."""

    mode: DrawMode
    """How to connect the corners."""
    corners: tuple[Index, ...]
    """Indices of the corners in `DrawInfo.corners`."""

    @override
    def lines(self) -> Iterator[str]:
        yield line(self.mode, self.corners)

    @override
    def problems(self) -> Iterator[str]:
        fewest, step = FEWEST_CORNERS[self.mode], CORNERS_PER_SHAPE.get(self.mode, 1)
        if len(self.corners) < fewest or len(self.corners) % step:
            multiple = f" and a multiple of {step}" if step > 1 else ""
            yield f"{self.mode.value} needs at least {fewest} corners{multiple}"


@dataclass(frozen=True, kw_only=True)
class DrawSet(Section):
    """Drawing with a single material."""

    material: Material = field(metadata=parameter(hidden=True))
    """Look of everything in the set."""
    display_list: bool = field(default=False, metadata=parameter("dlist"))
    """Whether the graphics card keeps the set, in order to draw it faster."""
    sphere: BoundingSphere | None = None
    """Sphere around the set."""
    commands: tuple[DrawCommand, ...]
    """What to draw."""

    @override
    def section(self, opening: str) -> Iterator[str]:
        yield from super().section(line(opening, self.material))


@dataclass(frozen=True, kw_only=True)
class LevelOfDetail(Section):
    """Drawing for a range of distances."""

    length_per_pixel: NonNegative = field(metadata=parameter("lengthPerPixel"))
    """Units of the world per pixel from which on the level is used. 0 is the closest level."""
    sets: tuple[DrawSet, ...] = field(metadata=parameter("matref"))
    """What to draw, with one set for each material."""

    @override
    def problems(self) -> Iterator[str]:
        if not self.sets:
            yield "sets must not be empty"

    def corners(self) -> Iterator[int]:
        """Yield the indices of all corners that the level uses."""
        for draw_set in self.sets:
            for command in draw_set.commands:
                yield from command.corners


@dataclass(frozen=True, kw_only=True)
class DrawInfo(Section):
    """Look of a `Mesh` that is separate from its faces.

    It can be finer than the shape that tanks and shots collide with, move, and get simpler with the distance.
    """

    display_list: bool = field(default=False, metadata=parameter("dlist"))
    """Whether the graphics card keeps the drawing, in order to draw it faster."""
    angular_velocity: DegreesPerSecond | None = field(default=None, metadata=parameter("angvel"))
    """Degrees per second by which the drawing turns around its vertical axis."""
    extents: Extents | None = None
    """Box around the drawing."""
    sphere: BoundingSphere | None = None
    """Sphere around the drawing."""
    vertices: tuple[Vector3, ...] = field(default=(), metadata=parameter("vertex"))
    """Positions for the corners. Without them, the corners refer to the lists of the mesh."""
    normals: tuple[Vector3, ...] = field(default=(), metadata=parameter("normal"))
    """Directions for the light, for the corners."""
    texture_coordinates: tuple[Vector2, ...] = field(default=(), metadata=parameter("texcoord"))
    """Points of the texture, for the corners."""
    corners: tuple[Corner, ...] = field(metadata=parameter("corner"))
    """Corners, which the draw commands refer to by their index, from 0."""
    levels: tuple[LevelOfDetail, ...] = field(metadata=parameter("lod"))
    """Drawings for different distances."""
    radar_levels: tuple[LevelOfDetail, ...] = field(default=(), metadata=parameter("radarlod"))
    """Drawings for the radar. Without them, it shows the normal ones."""

    @override
    def problems(self) -> Iterator[str]:
        if not self.levels:
            yield "levels must not be empty"
        if any(corner >= len(self.corners) for level in self.levels + self.radar_levels for corner in level.corners()):
            yield f"a draw command refers to a corner beyond the {len(self.corners)} that exist"
        if not self.vertices and (self.normals or self.texture_coordinates):
            yield "normals and texture_coordinates need vertices of their own next to them"
