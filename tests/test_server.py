import pytest

from tests.server import load

PROBLEMS = {
    "box\n  wobble 3\nend": "unknown object parameter",
    "box\n  matref nothing\nend": "couldn't find reference material",
    "box\n  color nonsense\nend": "bad color specification",
    "link\n  from a:f\n  to b:b\nend": "broken link",
    "group nothing\nend": 'group definition "nothing" is missing',
    "zone\n  flag nonsense\nend": "bad flag type",
    "options\n  -nonsense\nend": "bzfs exited with 1",
    "castle\nend": "castle",
}


@pytest.mark.parametrize(
    ("content", "complaint"), PROBLEMS.items(), ids=[content.split()[0] + str(n) for n, content in enumerate(PROBLEMS)]
)
def test_problems_of_a_world_are_noticed(content: str, complaint: str) -> None:
    assert any(complaint in line for line in load(f"world\nend\n\n{content}\n").complaints)
