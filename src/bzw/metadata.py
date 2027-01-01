import re
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date
from typing import Annotated, ClassVar, TypeAlias

from bzw.compatibility import override
from bzw.elements import Block
from bzw.values import Constraint, Word

FIRST_DAY = "-01-01"
DATE_LENGTH = 10


def _is_fact(value: str) -> bool:
    return value.isprintable() and bool(value.strip())


def _is_description(value: str) -> bool:
    return bool(value.strip()) and all(text.isprintable() for text in value.splitlines())


def _is_partial_date(value: str) -> bool:
    if not re.fullmatch(r"[0-9]{4}(-[0-9]{2}){0,2}", value):
        return False
    try:
        date.fromisoformat(f"{value}{FIRST_DAY}"[:DATE_LENGTH])
    except ValueError:
        return False
    return True


def _is_web_address(value: str) -> bool:
    return value.startswith(("http://", "https://"))


Fact: TypeAlias = Annotated[str, Constraint("a single line of text", _is_fact)]
Description: TypeAlias = Annotated[str, Constraint("one or more lines of printable characters", _is_description)]
PartialDate: TypeAlias = Annotated[str, Constraint("a date like 2009-01-12, 2009-01 or 2009", _is_partial_date)]
WebAddress: TypeAlias = Annotated[Word, Constraint("a URL that starts with http:// or https://", _is_web_address)]


@dataclass(frozen=True, kw_only=True)
class Metadata(Block):
    """Title, authors, license and other facts about a map.

    The format is a proposal that bzo already reads and shows to players. BZFlag does not know it yet: its server loads
    the world as if the metadata was not there, and logs a warning for each line of it.
    """

    keyword: ClassVar[str] = "metadata"
    closing: ClassVar[str] = "endmetadata"

    title: Fact | None = None
    """Name of the map, as players should see it."""
    version: Fact | None = None
    """Version of the map, in any format."""
    authors: tuple[Fact, ...] = ()
    """People who made the map."""
    created: PartialDate | None = None
    """Date on which the map was made, as much of it as is known: `2009-01-12`, `2009-01` or `2009`."""
    source_url: WebAddress | None = None
    """Address of the page where the map is published."""
    licenses: tuple[Fact, ...] = ()
    """Licenses of the map, preferably as SPDX identifiers such as `CC-BY-SA-4.0`."""
    description: Description | None = None
    """Text of one or more lines about the map. The file does not keep their indentation."""

    @override
    def problems(self) -> Iterator[str]:
        if next(self.lines(), None) is None:
            yield "at least one parameter is needed"

    @override
    def lines(self) -> Iterator[str]:
        facts = (
            ("title", self.title),
            ("version", self.version),
            *(("author", author) for author in self.authors),
            ("created", self.created),
            ("sourceurl", self.source_url),
            *(("license", identifier) for identifier in self.licenses),
            *(("description", text) for text in (self.description or "").strip().splitlines()),
        )
        yield from (f"{keyword} {value.strip()}".rstrip() for keyword, value in facts if value is not None)
