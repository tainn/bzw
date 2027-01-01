import re
from pathlib import Path

import pytest

import bzw
from tests.server import load

README = Path(__file__).parents[1] / "readme.md"
EXAMPLES = re.findall(r"^```py\n(.*?)^```$", README.read_text(encoding="utf-8"), re.DOTALL | re.MULTILINE)


@pytest.mark.parametrize("example", EXAMPLES, ids=[f"example-{number}" for number in range(len(EXAMPLES))])
def test_the_server_loads_the_examples(example: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    namespace: dict[str, object] = {"__name__": "example"}
    exec(example, namespace)  # ruff: ignore[exec]
    world = namespace["world"]

    assert isinstance(world, bzw.World)
    assert not load(world.render()).complaints


def test_the_readme_covers_every_kind_of_object() -> None:
    text = README.read_text(encoding="utf-8")
    kinds = {
        name
        for name in bzw.__all__
        if isinstance(item := getattr(bzw, name), type) and issubclass(item, bzw.WorldObject)
    }

    assert not {
        name for name in kinds - {"Definition", "GroupMember", "Obstacle", "WorldObject"} if f"`{name}`" not in text
    }
