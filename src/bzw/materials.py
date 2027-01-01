from collections.abc import Iterator
from dataclasses import dataclass, field
from enum import Enum, StrEnum
from typing import Annotated, ClassVar, TypeAlias

from bzw.compatibility import override
from bzw.elements import Definition, Element, Row, parameter
from bzw.textures import Texture
from bzw.values import (
    ColorPeriod,
    ColorValue,
    CyclesPerSecond,
    Degrees,
    Fraction,
    Positive,
    TurnsPerSecond,
    Url,
    Vector2,
    at_least,
    between,
)

TextureSource: TypeAlias = Texture | Url
"""A `Texture` of the game, or the URL of a PNG image, which starts with `http://` or `ftp://`."""
Shininess: TypeAlias = Annotated[float, between(0, 128)]
PulseScale: TypeAlias = Annotated[float, at_least(1)]


class SceneryMaterial(StrEnum):
    """Names of the materials of the ground and the sky.

    Add a `Material` with one of them to a world to change that part of its scenery.
    """

    GROUND = "GroundMaterial"
    LEFT_SKYBOX = "LeftSkyboxMaterial"
    FRONT_SKYBOX = "FrontSkyboxMaterial"
    RIGHT_SKYBOX = "RightSkyboxMaterial"
    BACK_SKYBOX = "BackSkyboxMaterial"
    TOP_SKYBOX = "TopSkyboxMaterial"
    BOTTOM_SKYBOX = "BottomSkyboxMaterial"


class ChannelState(Enum):
    """States of a `Channel` in a `Sequence`."""

    MINIMUM = 0
    """The lower limit."""
    UNCLAMPED = 1
    """The value of the sinusoids, or the upper limit if there are none."""
    MAXIMUM = 2
    """The upper limit."""


@dataclass(frozen=True, kw_only=True)
class Sinusoid(Row):
    """Wave that a channel follows, starting from its upper limit. Several of them add up."""

    period: ColorPeriod
    """Seconds that a cycle takes."""
    offset: float = 0
    """Seconds by which the wave is delayed."""
    weight: Positive = 1
    """Height of the wave. 1 reaches from one limit to the other."""


@dataclass(frozen=True, kw_only=True)
class Clamp(Row):
    """Time in which a channel stays at a limit, once per period."""

    period: ColorPeriod
    """Seconds from one start of the clamp to the next."""
    offset: float = 0
    """Seconds by which the clamp is delayed."""
    width: Positive
    """Seconds that the clamp lasts."""


@dataclass(frozen=True, kw_only=True)
class Sequence(Row):
    """States that a channel goes through again and again."""

    period: ColorPeriod
    """Seconds that each state lasts."""
    offset: float = 0
    """Seconds by which the sequence is delayed."""
    states: tuple[ChannelState, ...]
    """States in their order."""

    @override
    def problems(self) -> Iterator[str]:
        if not self.states:
            yield "states must not be empty"


@dataclass(frozen=True, kw_only=True)
class Channel(Element):
    """One part of a `DynamicColor`. Without any animation, it stays at its upper limit."""

    limits: tuple[Fraction, Fraction] = (0, 1)
    """Lowest and highest value, each from 0 to 1."""
    sinusoids: tuple[Sinusoid, ...] = field(default=(), metadata=parameter("sinusoid"))
    """Waves that the channel follows between its limits."""
    clamp_up: tuple[Clamp, ...] = ()
    """Times in which the channel stays at its upper limit."""
    clamp_down: tuple[Clamp, ...] = ()
    """Times in which the channel stays at its lower limit. Where both clamps overlap, it is halfway."""
    sequence: Sequence | None = None
    """States that the channel goes through. They replace the clamps."""

    @override
    def problems(self) -> Iterator[str]:
        minimum, maximum = self.limits
        if minimum > maximum:
            yield "the first of the limits must not be above the second"
        if self.sequence and (self.clamp_up or self.clamp_down):
            yield "clamps have no effect next to a sequence"


@dataclass(frozen=True, kw_only=True)
class DynamicColor(Definition):
    """Color that changes over time."""

    keyword: ClassVar[str] = "dynamicColor"
    reference: ClassVar[str] = "dyncol"

    red: Channel | None = field(default=None, metadata=parameter(prefixes=True))
    """Red over time, which is at its maximum by default."""
    green: Channel | None = field(default=None, metadata=parameter(prefixes=True))
    """Green over time, which is at its maximum by default."""
    blue: Channel | None = field(default=None, metadata=parameter(prefixes=True))
    """Blue over time, which is at its maximum by default."""
    alpha: Channel | None = field(default=None, metadata=parameter(prefixes=True))
    """Opacity over time, which is at its maximum by default."""


@dataclass(frozen=True, kw_only=True)
class TexturePulse(Row):
    """Growing and shrinking of a texture."""

    frequency: tuple[CyclesPerSecond, CyclesPerSecond]
    """Cycles per second along the width and the height of the texture."""
    scale: tuple[PulseScale, PulseScale]
    """Largest size along the width and the height, as factors from 1."""


@dataclass(frozen=True, kw_only=True)
class TextureMatrix(Definition):
    """Movement of a texture on its surface."""

    keyword: ClassVar[str] = "textureMatrix"
    reference: ClassVar[str] = "texmat"

    shift: tuple[CyclesPerSecond, CyclesPerSecond] = (0, 0)
    """Repetitions of the texture that pass per second, along its width and height."""
    spin: TurnsPerSecond = 0
    """Turns per second."""
    scale: TexturePulse | None = None
    """Growing and shrinking of the texture."""
    center: Vector2 = (0.5, 0.5)
    """Point of the texture that `spin` and `scale` leave in place. `(0.5, 0.5)` is its center."""
    fixed_shift: Vector2 = (0, 0)
    """Constant shift, in repetitions of the texture along its width and height."""
    fixed_spin: Degrees = 0
    """Constant angle in degrees."""
    fixed_scale: tuple[Positive, Positive] = (1, 1)
    """Constant factors for the width and the height."""
    fixed_center: Vector2 = (0.5, 0.5)
    """Point of the texture that `fixed_spin` and `fixed_scale` leave in place."""


@dataclass(frozen=True, kw_only=True)
class SurfaceProperties(Element):
    base: "Material | None" = None
    """Material to start from, which the other parameters change."""
    color: ColorValue | None = None
    """Main color, which also tints the texture."""
    ambient: ColorValue | None = None
    """Color under indirect light, which reaches all sides alike."""
    specular: ColorValue | None = None
    """Color of the highlights."""
    emission: ColorValue | None = None
    """Color that the surface has even without any light."""
    shininess: Shininess | None = None
    """Sharpness of the highlights, from 0 to 128."""
    dynamic_color: DynamicColor | None = None
    """Color over time, which takes the place of `color`."""
    texture: TextureSource | None = None
    """Texture of the game, or the URL of a PNG image."""
    no_textures: bool = False
    """Whether to show only the color."""
    texture_matrix: TextureMatrix | None = None
    """Movement of the texture."""
    no_texture_alpha: bool = field(default=False, metadata=parameter("notexalpha"))
    """Whether to ignore the transparency of the texture."""
    no_texture_color: bool = field(default=False, metadata=parameter("notexcolor"))
    """Whether to keep `color` from tinting the texture."""
    sphere_map: bool = False
    """Whether to show the texture like a reflection of the surroundings."""
    alpha_threshold: Fraction | None = field(default=None, metadata=parameter("alphathresh"))
    """Opacity from which on a pixel is drawn at all."""
    no_culling: bool = False
    """Whether to draw both sides of a face, instead of only its front."""
    no_sorting: bool = False
    """Whether to draw translucent faces without sorting them by their distance."""
    no_radar: bool = False
    """Whether to leave the surface out of the radar."""
    no_shadow: bool = False
    """Whether to draw no shadow."""
    no_lighting: bool = False
    """Whether to draw the surface without any influence of light."""
    occluder: bool = False
    """Whether the game can skip what the surface hides, in order to draw faster."""
    group_alpha: bool = False
    """Whether to sort translucent faces as a group, instead of one by one."""

    @override
    def problems(self) -> Iterator[str]:
        yield from super().problems()
        if self.no_textures and self.texture is not None:
            yield "texture and no_textures exclude each other"
        if self._adjusts_texture() and not self._may_have_texture():
            yield "there is no texture that the other texture parameters could apply to"

    def _adjusts_texture(self) -> bool:
        return bool(self.texture_matrix or self.no_texture_alpha or self.no_texture_color or self.sphere_map)

    def _may_have_texture(self) -> bool:
        return self.texture is not None or not self.no_textures


@dataclass(frozen=True, kw_only=True)
class Surface(SurfaceProperties):
    """Look of a single object or side.

    It keeps what it does not mention: from its `base`, or else from the default look of the object.
    """

    reset: bool = field(default=False, metadata=parameter(hidden=True))
    """Whether to start from a plain white look without a texture, instead of the default one of the object."""

    @override
    def problems(self) -> Iterator[str]:
        yield from super().problems()
        if self.reset and self.base:
            yield "a base replaces everything, so reset has no effect"

    @override
    def lines(self) -> Iterator[str]:
        if self.reset:
            yield "resetmat"
        yield from super().lines()

    @override
    def _may_have_texture(self) -> bool:
        return super()._may_have_texture() and not (self.reset and self.texture is None)


@dataclass(frozen=True, kw_only=True)
class Material(SurfaceProperties, Definition):
    """Look with a name, which many objects can share.

    It replaces the whole default look of an object, including its texture. To change only a part of that, use a
    `Surface`.
    """

    keyword: ClassVar[str] = "material"
    reference: ClassVar[str] = "matref"

    @override
    def _may_have_texture(self) -> bool:
        return self.texture is not None or (self.base is not None and not self.no_textures)
