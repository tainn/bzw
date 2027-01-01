import re
from dataclasses import dataclass, field
from typing import Annotated, ClassVar, TypeAlias

from bzw.compatibility import override
from bzw.elements import GroupMember, NamedBlock, Row, WorldObject, line, parameter
from bzw.obstacles.placement import Passable, Sized
from bzw.values import Constraint, Name, NonNegative, Word


def _is_pattern(value: str) -> bool:
    return not value[0].isdigit()


FacePattern: TypeAlias = Annotated[Word, Constraint("a pattern like 'name:f', 'name:*' or '*'", _is_pattern)]


@dataclass(frozen=True)
class TeleporterFace(Row):
    """Side of one or more teleporters, for the ends of a `Link`.

    `Teleporter.front`, `Teleporter.back` and `Group.face` return the one of a single teleporter.
    """

    pattern: FacePattern
    """Name of the teleporter with `:f` for its front or `:b` for its back.

    `*` stands for any text, and `?` for any character.
    """

    def matches(self, face: str) -> bool:
        """Return whether the pattern covers the full name of a face, such as `gate:f`."""
        pattern = re.escape(self.pattern).replace(r"\*", ".*").replace(r"\?", ".")
        return re.fullmatch(pattern, face) is not None


@dataclass(frozen=True, kw_only=True)
class Teleporter(Passable, Sized, GroupMember):
    """Gate that takes tanks and shots to another one.

    The `Link`s of its faces decide where they lead. A face without any leads straight through.
    """

    keyword: ClassVar[str] = "teleporter"

    name: Name = field(metadata=parameter(hidden=True))
    """Name, which has to be unique in the world or group."""
    border: NonNegative | None = None
    """Width of the frame."""

    @override
    def opening(self) -> str:
        return line(self.keyword, self.name)

    @property
    def front(self) -> TeleporterFace:
        """The face toward positive x, before any rotation."""
        return TeleporterFace(f"{self.name}:f")

    @property
    def back(self) -> TeleporterFace:
        """The face toward negative x, before any rotation."""
        return TeleporterFace(f"{self.name}:b")


@dataclass(frozen=True, kw_only=True)
class Link(NamedBlock, WorldObject):
    """Way from one face of a teleporter to another.

    It leads in one direction only. With several destinations, each passage takes a random one.
    """

    keyword: ClassVar[str] = "link"

    source: TeleporterFace = field(metadata=parameter("from"))
    """Face that tanks and shots enter."""
    destination: TeleporterFace = field(metadata=parameter("to"))
    """Face that they come out of."""
