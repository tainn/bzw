from dataclasses import is_dataclass
from importlib.resources import files
from typing import assert_type

import pytest

import bzw
from tests.samples import GATE, STEEL, TETRA_VERTICES, TOWER


def test_wrong_calls_fail_for_type_checkers_and_at_runtime() -> None:
    with pytest.raises(TypeError):
        bzw.Box(sise=(1, 1, 1))  # ty: ignore[unknown-argument]
    with pytest.raises(TypeError):
        bzw.Box((0, 0, 0))  # ty: ignore[too-many-positional-arguments]
    with pytest.raises(TypeError):
        bzw.Base()  # ty: ignore[missing-argument]
    with pytest.raises(TypeError):
        bzw.Pyramid(top=bzw.Side())  # ty: ignore[unknown-argument]
    with pytest.raises(bzw.InvalidValueError):
        bzw.Box(position=(0, 0))  # ty: ignore[invalid-argument-type]
    with pytest.raises(bzw.InvalidValueError):
        bzw.Box(rotation="45")  # ty: ignore[invalid-argument-type]
    with pytest.raises(bzw.InvalidValueError):
        bzw.Box(surface="steel")  # ty: ignore[invalid-argument-type]
    with pytest.raises(bzw.InvalidValueError):
        bzw.Box(physics=STEEL)  # ty: ignore[invalid-argument-type]
    with pytest.raises(bzw.InvalidValueError):
        bzw.Base(team=bzw.Team.ROGUE)  # ty: ignore[invalid-argument-type]
    with pytest.raises(bzw.InvalidValueError):
        bzw.Tetra(vertices=TETRA_VERTICES[:3])  # ty: ignore[invalid-argument-type]
    with pytest.raises(bzw.InvalidValueError):
        bzw.Group(definition="tower")  # ty: ignore[invalid-argument-type]
    with pytest.raises(bzw.InvalidValueError):
        bzw.Link(source=GATE, destination=GATE.back)  # ty: ignore[invalid-argument-type]
    with pytest.raises(bzw.InvalidValueError):
        bzw.GroupDefinition(name="a", members=(STEEL,))  # ty: ignore[invalid-argument-type]
    with pytest.raises(bzw.InvalidValueError):
        bzw.World(options=bzw.Box())  # ty: ignore[invalid-argument-type]


def test_types_are_inferred() -> None:
    assert_type(GATE.front, bzw.TeleporterFace)
    assert_type(bzw.Group(definition=TOWER, name="a").face(GATE.back), bzw.TeleporterFace)
    assert_type(bzw.Box().rotation, float)
    assert_type(bzw.Box().top, bzw.Side | None)
    assert_type(bzw.World().render(), str)


def test_everything_public_is_exported() -> None:
    assert sorted(bzw.__all__) == list(bzw.__all__)
    assert all(hasattr(bzw, name) for name in bzw.__all__)
    assert all(is_dataclass(item) for item in bzw.WorldObject.__subclasses__() if item is not bzw.GroupMember)
    assert files(bzw).joinpath("py.typed").is_file()
