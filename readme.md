# bzw

Strictly typed creation of [BZFlag](https://www.bzflag.org) world files, the `.bzw` maps that its server loads

- every object of a map is a class of its own, with typed parameters that editors complete and type checkers verify
- every class and parameter has a description, which editors show while you type
- values are also checked when an object is created, so mistakes surface in your code and not in the log of a server
- definitions, such as materials, are ordinary objects that you pass around, and the file gets them in the right order
- made for BZFlag 2.4.32, whose server loads the worlds of the tests, without any dependencies

## Install

Requires Python 3.11 or newer. Add the package to a project via [uv](https://docs.astral.sh/uv):

```sh
uv add git+https://github.com/tainn/bzw.git --tag 0.4.1
```

Or install it into an existing environment:

```sh
uv pip install git+https://github.com/tainn/bzw.git@0.4.1
```

## Quick start

```py
from bzw import Box, Color, Flag, FlagCount, MeshBox, Options, Pyramid, Side, Surface, Texture, World, Zone

world = World(
    name="arena",
    size=200,
    options=Options(jumping=True, ricochet=True, shots=3, flags_on_buildings=True),
)

world.add(
    Box(
        position=(0, 0, 0),
        rotation=45,
        size=(20, 20, 10),
        surface=Surface(texture=Texture.BOXWALL),
        top=Side(surface=Surface(color=Color.GOLD)),
    ),
    Zone(position=(0, 0, 10), size=(5, 5, 0), required_flags=(FlagCount(flag=Flag.LASER),)),
)

for corner in ((-150, -150, 0), (-150, 150, 0), (150, -150, 0), (150, 150, 0)):
    world.add(Pyramid(position=corner, size=(15, 15, 30)))

for step in range(1, 6):
    world.add(MeshBox(position=(step * 15, 80, 0), size=(7, 7, step * 4), surface=Surface(color=(0.2, 0.2, 0.2, 0.9))))

world.write("arena.bzw", overwrite=True)
```

Start a server with the map, or look at the file:

```sh
bzfs -world arena.bzw
```

## Worlds

| Call                                | Result                                                                            |
| ----------------------------------- | --------------------------------------------------------------------------------- |
| `World(size=200, options=...)`      | a world with its settings, all of which are optional                              |
| `world.add(*objects)`               | adds any number of objects, which keep their order                                |
| `world.render()`                    | returns the content of the file                                                   |
| `world.write(path)`                 | writes the file, which must end in `.bzw` and not exist yet, and returns its path |
| `world.write(path, overwrite=True)` | the same, but replaces an existing file                                           |

`size` is the distance from the center to a wall, so the default of 400 makes a world of 800 by 800 units. Who made
the map, and under which license, belongs into its [metadata](#metadata).

## Objects

| Class                           | In the file                     | Purpose                                                   |
| ------------------------------- | ------------------------------- | --------------------------------------------------------- |
| `Box`, `Pyramid`                | `box`, `pyramid`                | classic buildings, with parameters per `Side`             |
| `MeshBox`, `MeshPyramid`        | `meshbox`, `meshpyr`            | the same shapes as meshes, also hollow or with more sides |
| `Arc`, `Cone`, `Sphere`         | `arc`, `cone`, `sphere`         | curved shapes, built from a number of `divisions`         |
| `Tetra`, `Mesh`                 | `tetra`, `mesh`                 | free shapes, built from vertices                          |
| `Base`                          | `base`                          | home of a team in capture the flag                        |
| `Teleporter`, `Link`            | `teleporter`, `link`            | teleporters, and which of their faces lead where          |
| `GroupDefinition`, `Group`      | `define`, `group`               | reusable groups of objects, and their copies in the world |
| `Zone`                          | `zone`                          | where tanks and flags appear, and where team flags return |
| `TimedWeapon`, `CaptureWeapon`  | `weapon`                        | shots from the world, in intervals or after a capture     |
| `Material`                      | `material`                      | reusable looks                                            |
| `DynamicColor`, `TextureMatrix` | `dynamicColor`, `textureMatrix` | animations of colors and textures                         |
| `PhysicsDriver`                 | `physics`                       | surfaces that move, slide or destroy tanks                |
| `Transform`                     | `transform`                     | reusable transformations                                  |
| `Include`, `Comment`            | `include`, `#`                  | content of other files, and comments                      |
| `PluginObject`                  | any                             | base class for the objects of server plugins              |

All of them follow the same rules:

- parameters are passed by name, except for the single one of `Comment`, `Include`, `CustomFlag`, `TeleporterFace`,
  `Shift`, `Scale` and `Shear`
- lists of values, such as positions or sides, are tuples
- a parameter that is left out, or that equals the default of the server, is not written to the file
- objects are immutable: `dataclasses.replace(box, rotation=90)` makes a changed copy
- angles are in degrees
- a size is half of the width, half of the depth and the full height, except for spheres, where it is the three radii

## Looks

`Surface` changes the look of a single object or side, and keeps everything else of its default look. `Material` is a
complete look with a name, which replaces the default one and can be shared. Every `surface` takes either of them:

```py
from bzw import Box, Channel, Color, DynamicColor, Material, SceneryMaterial, Side, Sinusoid, Surface, Texture, World

steel = Material(name="steel", color=(0.6, 0.6, 0.7), specular=Color.WHITE, shininess=60, texture=Texture.BOXWALL)
pulse = DynamicColor(name="pulse", alpha=Channel(limits=(0.3, 1), sinusoids=(Sinusoid(period=4),)))

world = World()
world.add(
    Box(size=(10, 10, 5), surface=steel, top=Side(surface=Surface(base=steel, color=Color.RED))),
    Box(position=(50, 0, 0), surface=Surface(dynamic_color=pulse, no_radar=True)),
    Material(name=SceneryMaterial.GROUND, texture="http://example.com/grass.png"),
)
```

Materials and other definitions don't have to be added: the first object that uses one brings it along. Two different
definitions of the same kind cannot share a name.

A color is a `Color`, such as `Color.DARK_GREEN`, a `Color` with its opacity, such as `(Color.RED, 0.5)`, or three or
four numbers from 0 to 1. A texture is one that comes with the game, from `Texture`, or a URL. The game only loads
`http://` and `ftp://` URLs, and only from hosts that the player allows.

## Movement and shapes

```py
from bzw import Arc, Box, PhysicsDriver, Scale, Shift, Spin, Transform, World

belt = PhysicsDriver(name="belt", linear=(0, 10, 0))
lava = PhysicsDriver(name="lava", death="fell into lava")
leaning = Transform(name="leaning", steps=(Spin(angle=15, axis=(1, 0, 0)), Shift((0, 0, 2))))

world = World()
world.add(
    Box(size=(5, 50, 1), physics=belt),
    Box(position=(50, 0, 0), size=(20, 20, 0.1), physics=lava, drive_through=True),
    Arc(position=(0, 100, 0), size=(30, 30, 10), angle=180, ratio=0.2, transforms=(leaning, Scale((1, 1, 2)))),
)
```

Transformations apply in their order, after the size, rotation and position of the object.

## Groups, teleporters and links

A `GroupDefinition` is a set of objects around its own origin, and each `Group` places a copy of it. A `Link` leads from
one face of a teleporter to another, and `Group.face` names the faces of teleporters inside of a group:

```py
from bzw import Group, GroupDefinition, Link, MeshBox, Teleporter, TeleporterFace, World

gate = Teleporter(name="gate", position=(0, 0, 10))
tower = GroupDefinition(name="tower", members=(MeshBox(size=(10, 10, 10)), gate))
west = Group(definition=tower, name="west", position=(-100, 0, 0))
east = Group(definition=tower, name="east", position=(100, 0, 0), rotation=180, tint=(1, 0.5, 0.5))

world = World()
world.add(
    west,
    east,
    Link(source=west.face(gate.front), destination=east.face(gate.back)),
    Link(source=TeleporterFace("east:*"), destination=west.face(gate.front)),
)
```

A `tint` or `material` of a group changes all of its objects except for a `Box` or `Pyramid` with nothing but a position,
rotation and size, which the game draws in its own way.

`TeleporterFace` takes patterns, in which `*` stands for any text and `?` for any character. A world with a link that
leads nowhere is not rendered.

## Game and server

`Options` holds the options of the server that a world file can set, from the game mode to messages:

```py
from bzw import (
    Base,
    Flag,
    FlagCount,
    FlagGroup,
    GameMode,
    Options,
    PollSettings,
    RandomFlags,
    Team,
    TeamSizes,
    Variable,
    WaterLevel,
    World,
    Zone,
)

world = World(
    options=Options(
        game_mode=GameMode.CAPTURE_THE_FLAG,
        team_sizes=TeamSizes(rogue=0, red=10, green=10, blue=0, purple=0),
        jumping=True,
        required_flags=(FlagCount(flag=Flag.GUIDED_MISSILE, count=2),),
        random_flags=RandomFlags(count=20),
        disallowed_flags=(FlagGroup.BAD, Flag.GENOCIDE),
        welcome_messages=("Welcome!", "Capture the flag of the other team"),
        polls=PollSettings(vote_time=30),
        variables={Variable.TANK_SPEED: 30, Variable.GRAVITY: -15},
    ),
    water_level=WaterLevel(height=0.5),
)
world.add(
    Base(team=Team.RED, position=(-300, 0, 0), size=(30, 30, 1), shot_on_capture=Flag.SHOCK_WAVE),
    Base(team=Team.GREEN, position=(300, 0, 0), size=(30, 30, 1)),
    Zone(position=(-300, 0, 1), size=(30, 30, 0), spawn_teams=(Team.RED,), safe_teams=(Team.RED,)),
)
```

Each variable of `Variable` is one that the server knows. `custom_variables` takes the names of those that plugins add.

## Metadata

`Metadata` tells who made a map, when and under which license, so that this stays with the file when it is passed on:

```py
from bzw import Box, Metadata, World

world = World(
    metadata=Metadata(
        title="Old Tower",
        version="1.2",
        authors=("First Author", "Second Author"),
        created="2009-01-12",
        source_url="https://example.com/old-tower",
        licenses=("CC-BY-SA-4.0",),
        description="""
            A tower for two teams.
            Jump to get to the top.
        """,
    ),
)
world.add(Box(size=(20, 20, 40)))
```

All of it is optional, but at least one parameter is needed:

| Parameter     | Content                                                                                        |
| ------------- | ---------------------------------------------------------------------------------------------- |
| `title`       | the name of the map, as players should see it                                                  |
| `version`     | the version of the map, in any format                                                          |
| `authors`     | the people who made it                                                                         |
| `created`     | the date on which it was made, or as much of it as is known: `2009-01-12`, `2009-01` or `2009` |
| `source_url`  | the page where it is published                                                                 |
| `licenses`    | its licenses, preferably as [SPDX identifiers](https://spdx.org/licenses)                      |
| `description` | one or more lines about it                                                                     |

The format is a [proposal for BZFlag](https://github.com/BZFlag-Dev/bzflag/issues/361), and may still change:

- [bzo](https://github.com/timriker/bzo/blob/main/docs/bzw.md#metadata), which plays BZFlag maps in the browser, already
  reads it and shows it to players. `created` and `source_url` are its additions to the proposal.
- The server of BZFlag 2.4 loads the same world with and without it, but logs a warning such as `invalid object type
  "title" - skipping` for each of its lines. They are harmless. Without `metadata`, there are none.
- A description is written as one `description` per line. The `metablock` of the proposal is left out, since a line in it
  that starts with a word such as `end` keeps the server of today from starting.

## Meshes

A `Mesh` has vertices, and faces that refer to them by their index, counterclockwise when seen from outside:

```py
from bzw import Color, Mesh, MeshFace, Surface, World

world = World()
world.add(
    Mesh(
        vertices=((-10, -10, 0), (10, -10, 0), (10, 10, 0), (-10, 10, 0), (0, 0, 20)),
        faces=(
            MeshFace(vertices=(3, 2, 1, 0)),
            MeshFace(vertices=(0, 1, 4)),
            MeshFace(vertices=(1, 2, 4)),
            MeshFace(vertices=(2, 3, 4)),
            MeshFace(vertices=(3, 0, 4), surface=Surface(color=Color.RED)),
        ),
    )
)
```

The server silently drops faces that are not flat or not convex, so a mesh with such a face cannot be created.
`draw_info` takes a `DrawInfo`, which gives a mesh a separate look with levels of detail.

## Included files and plugins

Definitions from an included file are used by their name, as `external` ones. Objects of plugins become classes, with
the same checks as all others:

```py
from dataclasses import dataclass, field
from typing import ClassVar

from bzw import Box, Flag, Material, Options, Plugin, PluginObject, Text, Vector3, World, parameter


@dataclass(frozen=True, kw_only=True)
class FlagStayZone(PluginObject):
    keyword: ClassVar[str] = "flagstayzone"

    position: Vector3
    size: Vector3
    flags: tuple[Flag, ...] = field(metadata=parameter("flag"))
    message: Text | None = None


world = World(options=Options(plugins=(Plugin(path="flagStay"),)))
world.add(
    FlagStayZone(position=(0, 0, 0), size=(20, 20, 10), flags=(Flag.LASER,), message="The laser stays here"),
)

shared_steel = Box(surface=Material(name="steel", external=True))
```

The server resolves the path of `Include("shared.bzw")` from the directory that it is started in. A world with an
`Include` or an external group is not checked for broken links and missing bases, since other files may contain them.

## Errors

All errors are a `BzwError` and a `ValueError`, and say what is wrong, e.g. `Box.position must be a tuple of (float,
float, float), not (0, 0)`:

| Error                | Raised when                                                                              |
| -------------------- | ---------------------------------------------------------------------------------------- |
| `InvalidValueError`  | a parameter has the wrong type or value, or contradicts another one                      |
| `DuplicateNameError` | two different definitions of a kind, or two teleporters, share a name                    |
| `BrokenLinkError`    | a link leads from or to a teleporter that does not exist                                 |
| `MissingBaseError`   | a team has players but no base in capture the flag, which keeps the server from starting |

## Names in the file

Parameters are written out, so a few differ from the [BZW format](https://wiki.bzflag.org/BZW):

| Parameter                                                             | In the file                                        |
| --------------------------------------------------------------------- | -------------------------------------------------- |
| `physics`, `surface` and `base`, `dynamic_color`, `texture_matrix`    | `phydrv`, `matref`, `dyncol`, `texmat`             |
| `transforms`                                                          | `shift`, `scale`, `shear`, `spin`, `xform`         |
| `positive_x`, `negative_x`, `positive_y`, `negative_y` of boxes       | `x+`, `x-`, `y+`, `y-`                             |
| `texture_size`, `texture_offset`                                      | `texsize`, `texoffset`                             |
| `team`, `shot_on_capture` of bases                                    | `color`, `oncap`                                   |
| `source`, `destination` of links                                      | `from`, `to`                                       |
| `material_swaps` of groups                                            | `matswap`                                          |
| `spawn_teams`, `safe_teams`, `spawn_flags`, `required_flags` of zones | `team`, `safety`, `flag`, `zoneflag`               |
| `flag`, `team`, `initial_delay`, `delays`, `captured_team` of weapons | `type`, `color`, `initdelay`, `delay`, `eventteam` |
| `authors`, `licenses`, `source_url` of metadata                       | `author`, `license`, `sourceurl`                   |

Some parts of the format are left out on purpose:

- **Synonyms**: `passable`, `pos`, `rot`, `diffuse`, `radius`, `hemi`, `-gndtex`, `-worldsize`
- **No effect in BZFlag 2.4**: `addtexture`, shaders, `radial` physics, `horizontal` teleporters, the `onspawn` and
  `ondie` triggers of weapons, `-ws`
- **Other metadata**: fields of your own, `metablock`, and what only the archive of bzo uses, such as `archived`
- **Random worlds**: `-b`, `-cr`, `-density`, `-h`, `-t`
- **Options that the server rejects in world files**, such as `-p` and `-passwd`, and `-setforced`

`packet_loss_warning` is in tenths of a percent. The help of the server says percent, but it counts in tenths.

## Development

Everything runs in containers, so the host needs only Docker and [just](https://just.systems). The image contains all
supported versions of Python and the BZFlag server, which the tests use to load the worlds that they create.

```sh
just fix      # just f: format the code and run all checks
just check    # just c: run all checks: lint, types, tests on every python and the smoke check of the wheel
just test     # just t: run only the tests, on the newest python
just run      # just r: open python with the module, or run a script with it
just build    # just b: build the wheel into dist
```
