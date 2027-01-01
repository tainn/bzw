from dataclasses import replace

from hypothesis import given, reject
from hypothesis import strategies as st

import bzw
from bzw.teams import COLOR_TEAMS
from tests.server import load
from tests.strategies import strategy

BASES = tuple(bzw.Base(team=team, position=(100, 0, 0)) for team in COLOR_TEAMS)
NO_ROOM_FOR_FLAGS = "Unable to position flags on this world."


@given(
    objects=st.lists(strategy(bzw.WorldObject), max_size=4),
    metadata=strategy(bzw.Metadata | None),
    options=strategy(bzw.Options | None),
    water_level=strategy(bzw.WaterLevel | None),
)
def test_the_server_loads_random_worlds_without_complaints(
    objects: list[bzw.WorldObject],
    metadata: bzw.Metadata | None,
    options: bzw.Options | None,
    water_level: bzw.WaterLevel | None,
) -> None:
    if water_level and not (options and options.jumping):
        water_level = replace(water_level, height=0)
    try:
        world = bzw.World(metadata=metadata, options=options, water_level=water_level)
        world.add(*BASES, *objects)
        content = world.render()
    except bzw.DuplicateNameError:
        reject()

    assert set(load(content).complaints) <= {NO_ROOM_FOR_FLAGS}
