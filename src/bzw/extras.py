from dataclasses import dataclass
from typing import Annotated, TypeAlias

from bzw.compatibility import override
from bzw.elements import Element, GroupMember, line
from bzw.values import Constraint, Word


def _is_world_file(value: str) -> bool:
    return value.lower().endswith(".bzw")


def _is_comment(value: str) -> bool:
    return all(text.isprintable() for text in value.splitlines())


WorldFile: TypeAlias = Annotated[Word, Constraint("the path or URL of a .bzw file", _is_world_file)]
CommentText: TypeAlias = Annotated[str, Constraint("lines of printable characters", _is_comment)]


@dataclass(frozen=True)
class Comment(Element, GroupMember):
    """Comment in the file, which the server ignores."""

    text: CommentText
    """Text of one or more lines."""

    @override
    def render(self) -> str:
        return "\n".join(f"# {text}".rstrip() for text in self.text.splitlines() or [""])


@dataclass(frozen=True)
class Include(Element, GroupMember):
    """Another world file, whose objects become part of this one."""

    path: WorldFile
    """Path or URL of the file. The server resolves paths from the directory that it is started in."""

    @override
    def render(self) -> str:
        return line("include", self.path)
