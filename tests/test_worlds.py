from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import ClassVar

import pytest

import bzw
from bzw.teams import COLOR_TEAMS
from tests.samples import STEEL
from tests.server import load

GATE = bzw.Teleporter(name="gate")
ROOM = bzw.GroupDefinition(name="room", members=(GATE, bzw.Base(team=bzw.Team.RED)))
HOUSE = bzw.GroupDefinition(
    name="house", members=(bzw.Group(definition=ROOM), bzw.Group(definition=ROOM, name="attic"))
)
CAPTURE_THE_FLAG = bzw.Options(game_mode=bzw.GameMode.CAPTURE_THE_FLAG)


def filled(*objects: bzw.WorldObject, options: bzw.Options | None = None) -> bzw.World:
    world = bzw.World(options=options)
    world.add(*objects)
    return world


def blocks(world: bzw.World) -> list[str]:
    return [block.splitlines()[0] for block in world.render().split("\n\n")]


def test_an_empty_world_is_complete() -> None:
    assert bzw.World().render() == "world\nend\n"


def test_settings_of_the_world_come_first() -> None:
    world = bzw.World(
        name="demo",
        size=200,
        flag_height=5,
        no_walls=True,
        free_ctf_spawns=True,
        options=bzw.Options(jumping=True),
        water_level=bzw.WaterLevel(height=2, surface=STEEL),
    )
    world.add(bzw.Box())

    assert world.render() == (
        "world\n  name demo\n  size 200\n  flagheight 5\n  nowalls\n  freectfspawns\nend\n\n"
        "options\n  -j\nend\n\n"
        "material\n  name steel\n  texture boxwall\nend\n\n"
        "box\nend\n\n"
        "waterLevel\n  height 2\n  matref steel\nend\n"
    )


def test_definitions_are_written_once_and_before_their_first_use() -> None:
    wood = bzw.Material(name="wood", base=STEEL)
    world = filled(bzw.Box(), bzw.Box(surface=wood), bzw.Cone(edge=STEEL), wood)

    assert blocks(world) == ["world", "box", "material", "material", "box", "cone"]
    assert world.render().index("name steel") < world.render().index("name wood")


def test_definitions_inside_of_groups_are_written_before_the_group() -> None:
    tower = bzw.GroupDefinition(name="tower", members=(bzw.Box(surface=STEEL), bzw.Group(definition=ROOM)))
    world = filled(bzw.Group(definition=tower))

    assert [block for block in blocks(world) if block not in {"base", "teleporter gate", "enddef"}] == [
        "world",
        "material",
        "define room",
        "define tower",
        "box",
        "group room",
        "group tower",
    ]


def test_unused_definitions_can_be_added() -> None:
    world = filled(bzw.Material(name=bzw.SceneryMaterial.GROUND, color=bzw.Color.GREEN))

    assert "material\n  name GroundMaterial\n  color green\nend" in world.render()


def test_equal_definitions_are_the_same_definition() -> None:
    world = filled(bzw.Box(surface=STEEL), bzw.Box(surface=replace(STEEL)))

    assert blocks(world) == ["world", "material", "box", "box"]


def test_different_definitions_cannot_share_a_name() -> None:
    world = filled(bzw.Box(surface=STEEL))

    with pytest.raises(bzw.DuplicateNameError, match="there is already another Material named steel"):
        world.add(bzw.Box(surface=replace(STEEL, no_radar=True)))


def test_different_kinds_of_definitions_can_share_a_name() -> None:
    world = filled(bzw.Box(surface=STEEL, physics=bzw.PhysicsDriver(name="steel", slide=1)))

    assert blocks(world) == ["world", "physics", "material", "box"]


def test_only_objects_can_be_added() -> None:
    with pytest.raises(bzw.InvalidValueError, match="Surface cannot be added to a world"):
        bzw.World().add(bzw.Surface())  # ty: ignore[invalid-argument-type]


def test_links_reach_teleporters_of_nested_groups() -> None:
    first = bzw.Group(definition=HOUSE, name="first")
    attic = bzw.Group(definition=ROOM, name="attic")
    world = filled(
        first,
        bzw.Group(definition=HOUSE),
        GATE,
        bzw.Link(source=GATE.front, destination=first.face(attic.face(GATE.back))),
        bzw.Link(source=bzw.TeleporterFace("/house/1:/room/0:gate:f"), destination=bzw.TeleporterFace("*:attic:*")),
        bzw.Link(source=bzw.TeleporterFace("*"), destination=bzw.TeleporterFace("gat?:b")),
    )

    assert "from gate:f\n  to first:attic:gate:b" in world.render()
    assert not load(world.render()).complaints


def test_links_without_a_teleporter_are_rejected() -> None:
    world = filled(GATE, bzw.Link(source=GATE.front, destination=bzw.TeleporterFace("gat:b")))

    with pytest.raises(bzw.BrokenLinkError, match="no teleporter of the world matches gat:b"):
        world.render()


def test_unnamed_groups_have_no_linkable_faces() -> None:
    with pytest.raises(bzw.InvalidValueError, match=r"Group\.name is needed to link to the teleporters"):
        bzw.Group(definition=ROOM).face(GATE.front)


def test_teleporters_need_different_names() -> None:
    with pytest.raises(bzw.DuplicateNameError, match="2 teleporters are named gate"):
        filled(GATE, GATE).render()


def test_capture_the_flag_needs_bases() -> None:
    world = filled(
        bzw.Group(definition=ROOM),
        bzw.Group(definition=ROOM, name="other", team=bzw.Team.BLUE),
        options=CAPTURE_THE_FLAG,
    )

    with pytest.raises(bzw.MissingBaseError, match="but these have none: green, purple"):
        world.render()


def test_capture_the_flag_needs_no_bases_for_empty_teams() -> None:
    sizes = bzw.TeamSizes(rogue=0, red=10, green=0, blue=10, purple=0)
    world = filled(
        bzw.Base(team=bzw.Team.RED), bzw.Base(team=bzw.Team.BLUE), options=replace(CAPTURE_THE_FLAG, team_sizes=sizes)
    )

    assert not load(world.render()).complaints


def test_included_files_can_provide_anything(tmp_path: Path) -> None:
    shared = tmp_path / "shared.bzw"
    shared.write_text(
        f"{STEEL.render()}\n\n{ROOM.render()}\n\n"
        + "\n\n".join(bzw.Base(team=team).render() for team in COLOR_TEAMS)
        + "\n\nteleporter far\nend\n",
        encoding="utf-8",
    )
    room = bzw.Group(definition=bzw.GroupDefinition(name="room", external=True), name="guest")
    world = filled(
        bzw.Include(str(shared)),
        bzw.Box(surface=bzw.Material(name="steel", external=True)),
        room,
        bzw.Link(source=bzw.TeleporterFace("far:f"), destination=room.face(GATE.back)),
        options=CAPTURE_THE_FLAG,
    )

    assert blocks(world) == ["world", "options", f"include {shared}", "box", "group room", "link"]
    assert not load(world.render()).complaints


def test_external_definitions_conflict_with_own_ones() -> None:
    with pytest.raises(bzw.DuplicateNameError):
        filled(bzw.Box(surface=STEEL), bzw.Box(surface=bzw.Material(name="steel", external=True)))


@dataclass(frozen=True, kw_only=True)
class FlagStayZone(bzw.PluginObject):
    keyword: ClassVar[str] = "flagstayzone"

    position: bzw.Vector3
    size: bzw.Vector3
    flags: tuple[bzw.Flag, ...] = field(metadata=bzw.parameter("flag"))
    message: bzw.Text | None = None


def test_plugins_can_bring_their_own_objects() -> None:
    zone = FlagStayZone(
        position=(0, 0, 0), size=(10, 10, 5), flags=(bzw.Flag.LASER, bzw.Flag.THIEF), message="It stays here"
    )
    world = filled(zone, options=bzw.Options(plugins=(bzw.Plugin(path="flagStay"),)))

    assert zone.render() == (
        'flagstayzone\n  position 0 0 0\n  size 10 10 5\n  flag L\n  flag TH\n  message "It stays here"\nend'
    )
    assert not load(world.render()).complaints
    with pytest.raises(bzw.InvalidValueError, match=r"FlagStayZone\.position"):
        FlagStayZone(position=(0, 0), size=(1, 1, 1), flags=())  # ty: ignore[invalid-argument-type]


def test_worlds_are_written_to_files(tmp_path: Path) -> None:
    world = filled(bzw.Comment("šumi"))
    path = world.write(tmp_path / "demo.bzw")

    assert path == tmp_path / "demo.bzw"
    assert path.read_bytes() == "world\nend\n\n# šumi\n".encode()


def test_files_are_only_replaced_on_request(tmp_path: Path) -> None:
    path = bzw.World().write(str(tmp_path / "demo.bzw"))

    with pytest.raises(FileExistsError):
        bzw.World(size=100).write(path)
    assert path.read_text(encoding="utf-8") == "world\nend\n"
    bzw.World(size=100).write(path, overwrite=True)
    assert path.read_text(encoding="utf-8") == "world\n  size 100\nend\n"


def test_files_need_the_suffix_of_worlds(tmp_path: Path) -> None:
    with pytest.raises(bzw.InvalidValueError, match=r"must end in \.bzw, unlike demo\.txt"):
        bzw.World().write(tmp_path / "demo.txt")


def test_a_broken_world_does_not_touch_its_file(tmp_path: Path) -> None:
    path = bzw.World().write(tmp_path / "demo.bzw")

    with pytest.raises(bzw.DuplicateNameError):
        filled(GATE, GATE).write(path, overwrite=True)
    assert path.read_text(encoding="utf-8") == "world\nend\n"
