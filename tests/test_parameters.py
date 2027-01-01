from collections.abc import Callable
from dataclasses import fields, replace
from typing import Any, TypeAlias, get_type_hints

import pytest

import bzw
from bzw.elements import Element
from tests.samples import (
    CORNERS,
    DRAW_INFO,
    DRAW_SET,
    FACE,
    GATE,
    LEVEL,
    MESH,
    SQUARE,
    STEEL,
    TETRA_VERTICES,
    TOWER,
    sample,
)
from tests.server import load

Host: TypeAlias = Callable[[Any], bzw.WorldObject]


def on_box(**parameters: Any) -> bzw.Box:  # ruff: ignore[any-type]
    return bzw.Box(**parameters)


def drawn(draw_info: bzw.DrawInfo) -> bzw.Mesh:
    return replace(MESH, draw_info=draw_info)


def drawn_level(level: bzw.LevelOfDetail) -> bzw.Mesh:
    return drawn(replace(DRAW_INFO, levels=(level,)))


def drawn_set(draw_set: bzw.DrawSet) -> bzw.Mesh:
    return drawn_level(replace(LEVEL, sets=(draw_set,)))


def colored(channel: bzw.Channel) -> bzw.Box:
    return on_box(surface=bzw.Surface(dynamic_color=bzw.DynamicColor(name="pulse", red=channel)))


def textured(matrix: bzw.TextureMatrix) -> bzw.Box:
    return on_box(surface=bzw.Surface(texture_matrix=matrix))


def itself(item: bzw.WorldObject) -> bzw.WorldObject:
    return item


SEQUENCE = bzw.Sequence(period=1, states=(bzw.ChannelState.MINIMUM, bzw.ChannelState.MAXIMUM))

CASES: list[tuple[Element, Host]] = [
    (bzw.Arc(), itself),
    (bzw.AngularVelocity(speed=1), lambda angular: on_box(physics=bzw.PhysicsDriver(name="spin", angular=angular))),
    (bzw.Base(team=bzw.Team.RED), itself),
    (
        bzw.BoundingSphere(center=(0, 0, 0), squared_radius=100),
        lambda sphere: drawn(replace(DRAW_INFO, sphere=sphere)),
    ),
    (bzw.Box(), itself),
    (bzw.Channel(), colored),
    (bzw.Clamp(period=1, width=0.5), lambda clamp: colored(bzw.Channel(clamp_up=(clamp,)))),
    (bzw.Cone(), itself),
    (CORNERS[0], lambda corner: drawn(replace(DRAW_INFO, corners=(corner, *CORNERS)))),
    (DRAW_INFO, drawn),
    (DRAW_SET, drawn_set),
    (DRAW_SET.commands[0], lambda command: drawn_set(replace(DRAW_SET, commands=(command,)))),
    (bzw.DynamicColor(name="pulse"), lambda color: on_box(surface=bzw.Surface(dynamic_color=color))),
    (
        bzw.Extents(minimum=(0, 0, 0), maximum=(9, 9, 9)),
        lambda extents: drawn(replace(DRAW_INFO, extents=extents)),
    ),
    (bzw.Group(definition=TOWER), itself),
    (LEVEL, drawn_level),
    (bzw.Material(name="paint", texture=bzw.Texture.ROOF), lambda material: on_box(surface=material)),
    (
        bzw.MaterialSwap(old=STEEL, new=bzw.Material(name="paint", color=bzw.Color.RED)),
        lambda swap: bzw.Group(definition=TOWER, material_swaps=(swap,)),
    ),
    (MESH, itself),
    (bzw.MeshBox(), itself),
    (FACE, lambda face: replace(MESH, faces=(face,))),
    (bzw.MeshPyramid(), itself),
    (bzw.PhysicsDriver(name="driver"), lambda driver: on_box(physics=driver)),
    (bzw.Pyramid(), itself),
    (bzw.Scale((1, 1, 2)), lambda scale: on_box(transforms=(scale,))),
    (SEQUENCE, lambda sequence: colored(bzw.Channel(sequence=sequence))),
    (bzw.Shear((1, 0, 0)), lambda shear: on_box(transforms=(shear,))),
    (bzw.Shift((1, 0, 0)), lambda shift: on_box(transforms=(shift,))),
    (bzw.Side(), lambda side: on_box(top=side)),
    (bzw.Sinusoid(period=1), lambda sinusoid: colored(bzw.Channel(sinusoids=(sinusoid,)))),
    (bzw.Sphere(), itself),
    (bzw.Spin(angle=10), lambda spin: on_box(transforms=(spin,))),
    (bzw.Surface(), lambda surface: on_box(surface=surface)),
    (GATE, itself),
    (bzw.Tetra(vertices=TETRA_VERTICES), itself),
    (TETRA_VERTICES[0], lambda vertex: bzw.Tetra(vertices=(vertex, *TETRA_VERTICES[1:]))),
    (bzw.TextureMatrix(name="flow"), textured),
    (
        bzw.TexturePulse(frequency=(1, 1), scale=(1, 1)),
        lambda pulse: textured(bzw.TextureMatrix(name="flow", scale=pulse)),
    ),
    (bzw.TimedWeapon(), itself),
    (bzw.Transform(name="bend"), lambda transform: on_box(transforms=(transform,))),
    (bzw.Zone(spawn_teams=(bzw.Team.RED,)), itself),
]

VALUES: dict[str, object] = {
    "DrawCommand.corners": (0, 1, 3),
    "DrawInfo.corners": CORNERS[::-1],
    "DrawInfo.normals": DRAW_INFO.normals[::-1],
    "DrawInfo.texture_coordinates": DRAW_INFO.texture_coordinates[::-1],
    "DrawInfo.vertices": SQUARE[::-1],
    "DrawSet.material": bzw.Material(name="wood", color=bzw.Color.BROWN),
    "Group.definition": bzw.GroupDefinition(name="house", members=(bzw.Pyramid(),)),
    "LevelOfDetail.sets": (DRAW_SET, DRAW_SET),
    "MaterialSwap.old": bzw.Material(name="wood", color=bzw.Color.BROWN),
    "Mesh.faces": (FACE, FACE),
    "Mesh.normals": MESH.normals[::-1],
    "Mesh.texture_coordinates": MESH.texture_coordinates[::-1],
    "Mesh.vertices": SQUARE[::-1],
    "MeshFace.normals": (3, 2, 1, 0),
    "MeshFace.texture_coordinates": (3, 2, 1, 0),
    "MeshFace.vertices": (0, 1, 2),
    "Tetra.vertices": TETRA_VERTICES[::-1],
    "Zone.required_flags": (bzw.FlagCount(flag=bzw.Flag.LASER, count=2),),
}

CONTEXTS: dict[str, dict[str, object]] = {
    "Material.no_textures": {"texture": None, "base": STEEL},
    "Mesh.decorative": {"draw_info": DRAW_INFO, "drive_through": True, "shoot_through": True},
    "TextureMatrix.center": {"spin": 1},
    "TextureMatrix.fixed_center": {"fixed_spin": 30},
}

KEPT_BY_THE_SERVER = {"Base.shot_on_capture", "TimedWeapon.team", "TimedWeapon.tilt", "Zone.required_flags"}
USED_NAMES = {"Group", "Teleporter"}

PARAMETERS = [
    pytest.param(element, host, spec.name, id=f"{type(element).__name__}.{spec.name}")
    for element, host in CASES
    for spec in fields(element)
    if spec.name != "external"
]


@pytest.mark.parametrize(("element", "host", "name"), PARAMETERS)
def test_reaches_the_server(element: Element, host: Host, name: str) -> None:
    owner = type(element).__name__
    parameter = f"{owner}.{name}"
    hint = get_type_hints(type(element), include_extras=True)[name]
    original = replace(element, **CONTEXTS.get(parameter, {}))
    changed = replace(original, **{name: VALUES[parameter] if parameter in VALUES else sample(hint)})
    before, after = (load(render(host(item))) for item in (original, changed))

    assert not before.complaints
    assert not after.complaints
    is_label = name == "name" and not isinstance(element, bzw.Definition) and owner not in USED_NAMES
    is_sent = before.database != after.database
    assert is_sent is not (is_label or parameter in KEPT_BY_THE_SERVER)


def render(item: bzw.WorldObject) -> str:
    world = bzw.World()
    world.add(item)
    return world.render()
