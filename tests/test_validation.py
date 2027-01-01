from collections.abc import Callable
from dataclasses import replace
from datetime import UTC, time
from typing import Any

import pytest

import bzw
from tests.samples import CORNERS, DRAW_INFO, DRAW_SET, FACE, LEVEL, MESH, STEEL, TETRA_VERTICES, TOWER

TEAM_SIZES = bzw.TeamSizes(rogue=10, red=0, green=0, blue=0, purple=0)

VALUES: list[tuple[type, dict[str, Any], str]] = [
    (bzw.Box, {"rotation": "north"}, "Box.rotation must be float (in degrees), not 'north'"),
    (bzw.Box, {"rotation": True}, "Box.rotation must be float (in degrees), not True"),
    (bzw.Box, {"rotation": float("nan")}, "Box.rotation must be float (in degrees), not nan"),
    (bzw.Box, {"rotation": 1e31}, "Box.rotation must be float (in degrees), not 1e+31"),
    (bzw.Box, {"position": [0, 0, 0]}, "Box.position must be a tuple of (float, float, float), not [0, 0, 0]"),
    (bzw.Box, {"position": (0, 0)}, "Box.position must be a tuple of (float, float, float), not (0, 0)"),
    (bzw.Box, {"ricochet": 1}, "Box.ricochet must be bool, not 1"),
    (bzw.Box, {"top": STEEL}, "Box.top must be Side or None, not "),
    (bzw.Box, {"name": "two words"}, "Box.name must be str (a letter or underscore followed by"),
    (bzw.Box, {"name": "1st"}, "Box.name must be str "),
    (bzw.Box, {"name": "a:b"}, "Box.name must be str "),
    (bzw.Box, {"name": ""}, "Box.name must be str "),
    (bzw.Arc, {"divisions": 0}, "Arc.divisions must be int (1 or more), not 0"),
    (bzw.Arc, {"divisions": 4.0}, "Arc.divisions must be int (1 or more), not 4.0"),
    (bzw.Arc, {"divisions": 2**31}, "Arc.divisions must be int (1 or more), not 2147483648"),
    (bzw.Arc, {"ratio": 1.5}, "Arc.ratio must be float (from 1e-06 to 1), not 1.5"),
    (bzw.Arc, {"angle": 0}, "Arc.angle must be float (in degrees, from -360 to 360 and not 0), not 0"),
    (bzw.Arc, {"divisions": 2}, "Arc: an angle of 360 needs at least 3 divisions"),
    (bzw.Arc, {"divisions": 1, "angle": 180}, "Arc: an angle of 180 needs at least 2 divisions"),
    (bzw.Sphere, {"size": (1, 1, 0)}, "Sphere.size must be a tuple of (float (1e-06 or more), "),
    (bzw.Scale, {"factors": (1, 0, 1)}, "Scale.factors must be a tuple of (float (other than 0), "),
    (bzw.Shear, {"factors": (2, 0, 0.5)}, "Shear: x and z factors with a product of 1 would flatten the object"),
    (bzw.Spin, {"angle": 1, "axis": (0, 0, 0)}, "Spin: the axis needs a direction"),
    (
        bzw.Base,
        {"team": bzw.Team.ROGUE},
        "Base.team must be one of Team.RED, Team.GREEN, Team.BLUE, Team.PURPLE, not ",
    ),
    (
        bzw.Surface,
        {"color": (0, 0, 2)},
        "Surface.color must be Color or a tuple of (Color, float (from 0 to 1)) or ",
    ),
    (bzw.Surface, {"texture": "https://example.com/a.png"}, "a URL that starts with http:// or ftp://"),
    (
        bzw.Surface,
        {"texture": bzw.Texture.ROOF, "no_textures": True},
        "Surface: texture and no_textures exclude each other",
    ),
    (bzw.Surface, {"base": STEEL, "reset": True}, "Surface: a base replaces everything, so reset has no effect"),
    (bzw.Surface, {"reset": True, "sphere_map": True}, "Surface: there is no texture"),
    (bzw.Surface, {"no_textures": True, "sphere_map": True}, "Surface: there is no texture"),
    (bzw.Material, {"name": "a", "sphere_map": True}, "Material: there is no texture"),
    (bzw.Material, {"name": "a", "external": True, "no_radar": True}, "Material: an external definition only has a"),
    (bzw.Channel, {"limits": (1, 0)}, "Channel: the first of the limits must not be above the second"),
    (
        bzw.Channel,
        {
            "clamp_up": (bzw.Clamp(period=1, width=1),),
            "sequence": bzw.Sequence(period=1, states=(bzw.ChannelState.MAXIMUM,)),
        },
        "Channel: clamps have no effect next to a sequence",
    ),
    (bzw.Sequence, {"period": 1, "states": ()}, "Sequence: states must not be empty"),
    (bzw.PhysicsDriver, {"name": "a", "death": " "}, "a single line of up to 256 bytes"),
    (bzw.PhysicsDriver, {"name": "a", "death": "š" * 129}, "a single line of up to 256 bytes"),
    (bzw.GroupDefinition, {"name": "a"}, "GroupDefinition: members must not be empty"),
    (
        bzw.GroupDefinition,
        {"name": "a", "members": (bzw.Zone(spawn_teams=(bzw.Team.RED,)),)},
        "GroupDefinition.members must be a tuple of (GroupMember, ...), not ",
    ),
    (
        bzw.Group,
        {"definition": TOWER, "material": STEEL, "material_swaps": (bzw.MaterialSwap(old=STEEL, new=STEEL),)},
        "Group: a material replaces every other one",
    ),
    (bzw.TimedWeapon, {"delays": ()}, "TimedWeapon: delays must not be empty"),
    (bzw.TimedWeapon, {"delays": (0,)}, "delays must be a tuple of (float (0.1 or more, in seconds), ...)"),
    (bzw.Zone, {}, "Zone: a zone needs teams or flags to have an effect"),
    (
        bzw.Zone,
        {"spawn_flags": (bzw.TeamFlag.RED,)},
        "spawn_flags must be a tuple of (Flag or CustomFlag or FlagGroup, ...)",
    ),
    (bzw.CustomFlag, {"abbreviation": "abc"}, "1 or 2 uppercase letters or digits"),
    (bzw.Comment, {"text": "bell \a"}, "lines of printable characters"),
    (bzw.Include, {"path": "map.txt"}, "the path or URL of a .bzw file"),
    (bzw.Plugin, {"path": "a,b"}, "a path without commas"),
    (
        bzw.TeamSizes,
        dict.fromkeys(("rogue", "red", "green", "blue", "purple"), 0),
        "TeamSizes: at least one team needs",
    ),
    (bzw.Options, {"time_limit": time(20, 30, tzinfo=UTC)}, "in whole seconds and without a time zone"),
    (bzw.Options, {"time_limit": time(20, 30, 0, 5)}, "in whole seconds and without a time zone"),
    (bzw.Options, {"welcome_messages": ('"',)}, "a single line without double quotes"),
    (bzw.Options, {"welcome_messages": ("a" * 1020,)}, "Options: the server cannot read an option of more than 1020"),
    (bzw.Options, {"public_title": "a" * 128}, "1 to 127 bytes"),
    (bzw.Options, {"public_groups": ("A,B",)}, "free of commas"),
    (bzw.Options, {"variables": {"_tankSpeed": 1}}, "Options.variables must be "),
    (bzw.Options, {"variables": {bzw.Variable.TANK_SPEED: None}}, "Options.variables must be "),
    (bzw.Options, {"flags_on_buildings": True}, "Options: flags_on_buildings needs jumping"),
    (
        bzw.Options,
        {"no_team_kills": True, "game_mode": bzw.GameMode.OPEN_FREE_FOR_ALL},
        "Options: no_team_kills has no effect in an open free-for-all",
    ),
    (
        bzw.Options,
        {"team_sizes": replace(TEAM_SIZES, red=1), "game_mode": bzw.GameMode.RABBIT_CHASE_BY_SCORE},
        "Options: only rogues can play a rabbit chase",
    ),
    (
        bzw.Options,
        {"jumping": True, "required_flags": (bzw.FlagCount(flag=bzw.Flag.JUMPING),)},
        "Options: jumping flags cannot be required",
    ),
    (
        bzw.Options,
        {"ricochet": True, "required_flags": (bzw.FlagCount(flag=bzw.Flag.RICOCHET),)},
        "Options: ricochet flags cannot be required",
    ),
    (bzw.Metadata, {}, "Metadata: at least one parameter is needed"),
    (bzw.Metadata, {"title": " "}, "Metadata.title must be str (a single line of text) or None, not ' '"),
    (bzw.Metadata, {"title": "two\nlines"}, "a single line of text"),
    (bzw.Metadata, {"authors": "One Author"}, "Metadata.authors must be a tuple of (str (a single line of text), ...)"),
    (bzw.Metadata, {"created": "12.1.2009"}, "a date like 2009-01-12, 2009-01 or 2009"),
    (bzw.Metadata, {"created": "2009-02-30"}, "a date like 2009-01-12, 2009-01 or 2009"),
    (bzw.Metadata, {"source_url": "example.com"}, "a URL that starts with http:// or https://"),
    (bzw.Metadata, {"description": "\n"}, "one or more lines of printable characters"),
    (bzw.Metadata, {"description": "bell \a"}, "one or more lines of printable characters"),
    (bzw.World, {"size": 0}, "World.size must be float (1e-06 or more), not 0"),
    (bzw.World, {"water_level": bzw.WaterLevel(height=1)}, "World: a water level above 0 needs options with jumping"),
    (bzw.Tetra, {"vertices": TETRA_VERTICES[:3]}, "Tetra.vertices must be a tuple of (TetraVertex, TetraVertex, "),
    (
        bzw.Tetra,
        {"vertices": (TETRA_VERTICES[0], *TETRA_VERTICES[:3])},
        "Tetra: the vertices must not lie in one plane",
    ),
    (bzw.Extents, {"minimum": (0, 0, 1), "maximum": (1, 1, 0)}, "Extents: the minimum must not be above the maximum"),
    (
        bzw.DrawCommand,
        {"mode": bzw.DrawMode.POLYGON, "corners": (0, 1)},
        "DrawCommand: polygon needs at least 3 corners",
    ),
    (
        bzw.DrawCommand,
        {"mode": bzw.DrawMode.QUADS, "corners": (0, 1, 2, 3, 4)},
        "DrawCommand: quads needs at least 4 corners and a multiple of 4",
    ),
    (bzw.LevelOfDetail, {"length_per_pixel": 0, "sets": ()}, "LevelOfDetail: sets must not be empty"),
    (bzw.DrawInfo, {"corners": CORNERS, "levels": ()}, "DrawInfo: levels must not be empty"),
    (bzw.DrawInfo, {"corners": CORNERS[:2], "levels": (LEVEL,)}, "DrawInfo: a draw command refers to a corner beyond"),
    (
        bzw.DrawInfo,
        {"corners": CORNERS, "levels": (LEVEL,), "normals": ((0, 0, 1),)},
        "DrawInfo: normals and texture_coordinates need vertices of their own",
    ),
    (bzw.MeshFace, {"vertices": (0, 1)}, "MeshFace: vertices must be at least 3 different ones"),
    (bzw.MeshFace, {"vertices": (0, 1, 1)}, "MeshFace: vertices must be at least 3 different ones"),
    (bzw.MeshFace, {"vertices": (0, 1, 2), "normals": (0,)}, "MeshFace: normals must be as many as the 3 vertices"),
]


@pytest.mark.parametrize(
    ("owner", "parameters", "message"), VALUES, ids=[f"{owner.__name__}-{n}" for n, (owner, _, _) in enumerate(VALUES)]
)
def test_invalid_values_are_rejected(owner: type, parameters: dict[str, Any], message: str) -> None:
    with pytest.raises(bzw.InvalidValueError) as caught:
        owner(**parameters)

    assert message in str(caught.value)


def with_square(*points: tuple[float, float, float]) -> Callable[[], bzw.Mesh]:
    return lambda: bzw.Mesh(vertices=points, faces=(FACE,))


MESHES: list[tuple[Callable[[], bzw.Mesh], str]] = [
    (lambda: replace(MESH, faces=()), "Mesh: a mesh needs faces or draw_info"),
    (lambda: replace(MESH, decorative=True), "Mesh: decorative only has an effect next to draw_info"),
    (
        lambda: replace(MESH, decorative=True, draw_info=DRAW_INFO),
        "Mesh: the faces of a decorative mesh must be drive_through and shoot_through",
    ),
    (lambda: replace(MESH, vertices=MESH.vertices[:3]), "Mesh: faces[0] refers to vertices[3], but there are only 3"),
    (
        lambda: replace(MESH, faces=(FACE, replace(FACE, normals=(4, 4, 4, 4)))),
        "Mesh: faces[1] refers to normals[4], but there are only 4",
    ),
    (
        lambda: replace(MESH, faces=(replace(FACE, texture_coordinates=(0, 1, 2, 9)),)),
        "Mesh: faces[0] refers to texture_coordinates[9], but there are only 4",
    ),
    (
        lambda: replace(
            MESH,
            draw_info=bzw.DrawInfo(
                corners=(*CORNERS, bzw.Corner(vertex=8, normal=0, texture_coordinate=0)),
                levels=(replace(LEVEL, sets=(DRAW_SET,)),),
            ),
        ),
        "Mesh: draw_info.corners[4] refers to vertices[8], but there are only 4",
    ),
    (with_square((0, 0, 0), (1, 0, 0), (2, 0, 0), (3, 0, 0)), "Mesh: faces[0] has no area"),
    (with_square((0, 0, 0), (1, 0, 0), (1, 1, 1), (0, 1, 0)), "Mesh: faces[0] is not flat"),
    (with_square((0, 0, 0), (9, 0, 0), (1, 1, 0), (0, 9, 0)), "Mesh: faces[0] is not convex"),
    (with_square((0, 0, 0), (1, 0, 0), (2, 0, 0), (0, 1, 0)), "Mesh: faces[0] is not convex, or has more than two"),
]


@pytest.mark.parametrize(("build", "message"), MESHES, ids=[str(n) for n in range(len(MESHES))])
def test_meshes_that_the_server_would_damage_are_rejected(build: Callable[[], bzw.Mesh], message: str) -> None:
    with pytest.raises(bzw.InvalidValueError) as caught:
        build()

    assert str(caught.value).startswith(message)


def test_objects_are_immutable_but_can_be_copied_with_changes() -> None:
    box = bzw.Box(name="first", position=(1, 2, 3))

    with pytest.raises(AttributeError):
        box.name = "second"  # ty: ignore[invalid-assignment]
    assert replace(box, name="second") == bzw.Box(name="second", position=(1, 2, 3))
    with pytest.raises(bzw.InvalidValueError):
        replace(box, name="not valid")
