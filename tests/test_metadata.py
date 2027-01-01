from dataclasses import fields, replace

import pytest

import bzw
from tests.server import load

METADATA = bzw.Metadata(
    title='The "Old" Tower',
    version="1.2b",
    authors=("First Author", "Second Author <second@example.com>"),
    created="2009-01",
    source_url="https://example.com/tower",
    licenses=("CC-BY-SA-4.0", "MIT"),
    description="""
        A tower for two teams.

        Jump to get up.
    """,
)


def world(metadata: bzw.Metadata | None) -> bzw.World:
    result = bzw.World(metadata=metadata)
    result.add(bzw.Box())
    return result


def test_metadata_comes_first_with_one_fact_per_line() -> None:
    assert world(METADATA).render() == (
        "metadata\n"
        '  title The "Old" Tower\n'
        "  version 1.2b\n"
        "  author First Author\n"
        "  author Second Author <second@example.com>\n"
        "  created 2009-01\n"
        "  sourceurl https://example.com/tower\n"
        "  license CC-BY-SA-4.0\n"
        "  license MIT\n"
        "  description A tower for two teams.\n"
        "  description\n"
        "  description Jump to get up.\n"
        "endmetadata\n\n"
        "world\nend\n\n"
        "box\nend\n"
    )


def test_the_server_loads_the_same_world_with_metadata() -> None:
    with_metadata, without = load(world(METADATA).render()), load(world(None).render())

    assert not with_metadata.complaints
    assert with_metadata.database == without.database


@pytest.mark.parametrize("name", [spec.name for spec in fields(bzw.Metadata)])
def test_every_parameter_is_written(name: str) -> None:
    default = () if name in {"authors", "licenses"} else None

    assert world(replace(METADATA, **{name: default})).render() != world(METADATA).render()


@pytest.mark.parametrize("word", ["end", "box", "define", "endmetadata", "group", "include", "options", "world", "#"])
def test_texts_cannot_be_mistaken_for_objects(word: str) -> None:
    text = f"{word} of the line"
    metadata = bzw.Metadata(title=text, authors=(text,), licenses=(text,), description=f"{word}\n{text}")
    report = load(world(metadata).render())

    assert not report.complaints
    assert report.database == load(world(None).render()).database
