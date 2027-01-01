from collections.abc import Mapping
from dataclasses import MISSING, fields
from datetime import time
from enum import Enum
from math import ceil, cos, floor, pi, sin
from string import ascii_letters, digits, punctuation
from types import NoneType
from typing import Any, Literal, TypeAlias, get_args, get_origin, get_type_hints

from hypothesis import strategies as st

import bzw
from bzw import extras, flags, materials, metadata, options, physics, values
from bzw.elements import Element
from tests.samples import TETRA_VERTICES

Strategy: TypeAlias = st.SearchStrategy[Any]


def numbers(minimum: float, maximum: float) -> Strategy:
    return st.integers(ceil(minimum), floor(maximum)) | st.floats(minimum, maximum, width=32)


def either_sign(strategy: Strategy) -> Strategy:
    return st.tuples(strategy, st.sampled_from((1, -1))).map(lambda pair: pair[0] * pair[1])


TEXT = st.text(f"{ascii_letters}{digits}{punctuation} šž".replace('"', ""), max_size=30)
NAMES = st.from_regex(r"[A-Za-z_][A-Za-z0-9_.#/-]{0,20}", fullmatch=True)

STRATEGIES: dict[object, Strategy] = {
    bool: st.booleans(),
    float: numbers(-200, 200),
    NoneType: st.none(),
    values.Index: st.integers(0, 1000),
    values.Count: st.integers(1, 20),
    values.NonNegative: numbers(0, 200),
    values.Positive: numbers(0.5, 50),
    values.NonZero: either_sign(numbers(0.5, 5)),
    values.Fraction: numbers(0, 1),
    values.PositiveFraction: numbers(0.125, 1),
    values.Degrees: numbers(-200, 200),
    values.DegreesPerSecond: numbers(-200, 200),
    values.TurnsPerSecond: numbers(-200, 200),
    values.CyclesPerSecond: numbers(-200, 200),
    values.Seconds: numbers(0, 200),
    values.WholeSeconds: st.integers(0, 1000),
    values.Milliseconds: st.integers(0, 1000),
    values.SweepAngle: either_sign(numbers(5, 360)),
    values.ColorPeriod: numbers(0.5, 20),
    values.ShotDelay: numbers(0.5, 20),
    values.Name: NAMES,
    values.Word: NAMES,
    values.Text: TEXT,
    values.Url: st.just("http://example.com/texture.png"),
    values.Size: st.tuples(*[numbers(0.5, 50)] * 3),
    materials.Shininess: numbers(0, 128),
    materials.PulseScale: numbers(1, 5),
    options.PlayerCount: st.integers(1, 200),
    options.TeamSize: st.integers(0, 200),
    options.ShotCount: st.integers(1, 20),
    options.ShakeSeconds: numbers(0.5, 300),
    options.ShakeWins: st.integers(1, 20),
    options.Percentage: numbers(0, 100),
    options.WholePercentage: st.integers(1, 100),
    options.PerMille: st.integers(1, 1000),
    options.SpeedFactor: numbers(1, 5),
    options.ShortCount: st.integers(0, 2**16 - 1),
    options.ShortSeconds: st.integers(0, 2**16 - 1),
    options.ShortMinutes: st.integers(0, 2**16 - 1),
    options.EndTime: st.times(max_value=time(23, 59)).map(lambda value: value.replace(microsecond=0)),
    options.Title: TEXT.filter(bool),
    options.GroupName: st.just("SAMPLE.GROUP"),
    options.PluginPath: st.just("flagStay"),
    flags.Abbreviation: st.sampled_from(("ZZ", "9")),
    metadata.Fact: TEXT.filter(lambda text: bool(text.strip())),
    metadata.Description: st.lists(TEXT, max_size=3).map("\n".join).filter(lambda text: bool(text.strip())),
    metadata.PartialDate: st.dates().map(str) | st.sampled_from(("2009", "2009-01")),
    metadata.WebAddress: st.just("https://example.com/map"),
    physics.DeathMessage: TEXT.filter(lambda text: bool(text.strip())),
    extras.CommentText: st.lists(TEXT, max_size=3).map("\n".join),
}


def build(owner: type[Element], **overrides: Strategy) -> Strategy:
    hints = get_type_hints(owner, include_extras=True)
    required: dict[str, Strategy] = {}
    optional: dict[str, Strategy] = {}
    for spec in fields(owner):
        if spec.init and spec.name not in {"external", *overrides}:
            has_default = spec.default is not MISSING or spec.default_factory is not MISSING
            (optional if has_default else required)[spec.name] = strategy(hints[spec.name])

    def attempt(parameters: dict[str, Any]) -> Element | None:
        try:
            return owner(**parameters)
        except bzw.InvalidValueError:
            return None

    return (
        st
        .fixed_dictionaries(required | overrides, optional=optional)
        .map(attempt)
        .filter(lambda item: item is not None)
    )


@st.composite
def strategy(draw: st.DrawFn, hint: object) -> Any:  # ruff: ignore[any-type]
    if hint not in STRATEGIES:
        STRATEGIES[hint] = derive(hint)
    return draw(STRATEGIES[hint])


def derive(hint: object) -> Strategy:
    if isinstance(hint, type) and issubclass(hint, Enum):
        return st.sampled_from(hint)
    if isinstance(hint, type) and issubclass(hint, Element):
        return build(hint)
    return derive_composite(get_origin(hint), get_args(hint))


def derive_composite(origin: object, arguments: tuple[Any, ...]) -> Strategy:
    if origin is Mapping:
        return st.just({})
    if origin is Literal:
        return st.sampled_from(arguments)
    if origin is tuple and arguments[-1] is not ...:
        return st.tuples(*map(strategy, arguments))
    if origin is tuple:
        return st.lists(strategy(arguments[0]), max_size=3).map(tuple)
    return st.one_of(*map(strategy, arguments))


def channel() -> Strategy:
    limits = st.tuples(strategy(values.Fraction), strategy(values.Fraction)).map(sorted).map(tuple)
    return build(bzw.Channel, limits=limits)


def extents() -> Strategy:
    return st.tuples(strategy(values.Vector3), strategy(values.Size)).map(
        lambda pair: bzw.Extents(
            minimum=pair[0], maximum=tuple(low + length for low, length in zip(*pair, strict=True))
        )
    )


@st.composite
def tetras(draw: st.DrawFn) -> bzw.Tetra:
    size = draw(numbers(0.5, 20))
    vertices = tuple(
        draw(build(bzw.TetraVertex, position=st.just(tuple(size * value for value in vertex.position))))
        for vertex in TETRA_VERTICES
    )
    return draw(build(bzw.Tetra, vertices=st.just(vertices)))


@st.composite
def draw_commands(draw: st.DrawFn) -> bzw.DrawCommand:
    shapes = draw(st.integers(1, 3))
    return bzw.DrawCommand(mode=draw(strategy(bzw.DrawMode)), corners=(0, 1, 2, 3, 2, 1, 0, 3, 2, 1, 0, 3) * shapes)


@st.composite
def draw_infos(draw: st.DrawFn) -> bzw.DrawInfo:
    amount = draw(st.integers(4, 8))
    index = st.integers(0, amount - 1)
    corners = st.lists(
        st.builds(bzw.Corner, vertex=index, normal=index, texture_coordinate=index), min_size=4, max_size=8
    ).map(tuple)
    lists = {
        name: st.just(tuple(draw(strategy(hint)) for _ in range(amount)))
        for name, hint in (
            ("vertices", values.Vector3),
            ("normals", values.Vector3),
            ("texture_coordinates", values.Vector2),
        )
    }
    return draw(build(bzw.DrawInfo, corners=corners, **lists))


@st.composite
def meshes(draw: st.DrawFn) -> bzw.Mesh:
    sides = draw(st.integers(3, 8))
    radius, height = draw(numbers(1, 50)), draw(numbers(1, 50))
    circle = [(radius * cos(2 * pi * side / sides), radius * sin(2 * pi * side / sides)) for side in range(sides)]
    bottom, top = tuple(range(sides))[::-1], tuple(range(sides, 2 * sides))
    walls = [(side, (side + 1) % sides, (side + 1) % sides + sides, side + sides) for side in range(sides)]
    faces = tuple(
        draw(
            build(
                bzw.MeshFace,
                vertices=st.just(indices),
                normals=st.just(indices) | st.just(()),
                texture_coordinates=st.just(indices) | st.just(()),
            )
        )
        for indices in (bottom, top, *walls)
    )
    return draw(
        build(
            bzw.Mesh,
            vertices=st.just(tuple((x, y, z) for z in (0, height) for x, y in circle)),
            normals=st.just(tuple((x, y, 1) for _ in range(2) for x, y in circle)),
            texture_coordinates=st.just(tuple(point for _ in range(2) for point in circle)),
            faces=st.just(faces),
        )
    )


MEMBERS = (
    bzw.Arc,
    bzw.Base,
    bzw.Box,
    bzw.Comment,
    bzw.Cone,
    bzw.Group,
    bzw.Mesh,
    bzw.MeshBox,
    bzw.MeshPyramid,
    bzw.Pyramid,
    bzw.Sphere,
    bzw.Teleporter,
    bzw.Tetra,
)
OBJECTS = (
    *MEMBERS,
    bzw.CaptureWeapon,
    bzw.DynamicColor,
    bzw.GroupDefinition,
    bzw.Material,
    bzw.PhysicsDriver,
    bzw.TextureMatrix,
    bzw.TimedWeapon,
    bzw.Transform,
    bzw.Zone,
)

STRATEGIES |= {
    bzw.Channel: channel(),
    bzw.CustomFlag: st.nothing(),
    bzw.DrawCommand: draw_commands(),
    bzw.DrawInfo: draw_infos(),
    bzw.Extents: extents(),
    bzw.GroupMember: st.one_of(*map(strategy, MEMBERS)),
    bzw.Mesh: meshes(),
    bzw.Shear: st.tuples(*[numbers(-0.5, 0.5)] * 3).map(bzw.Shear),
    bzw.Options: build(
        bzw.Options, plugins=st.sampled_from(((), (bzw.Plugin(path="flagStay"),))), variables_file=st.none()
    ),
    bzw.Tetra: tetras(),
    bzw.WorldObject: st.one_of(*map(strategy, OBJECTS)),
}
