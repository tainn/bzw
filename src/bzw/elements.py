from abc import ABC, abstractmethod
from collections.abc import Iterator
from dataclasses import dataclass, field, fields
from enum import Enum
from typing import ClassVar

from bzw.checking import check
from bzw.compatibility import override
from bzw.errors import InvalidValueError
from bzw.values import Name


@dataclass(frozen=True)
class Parameter:
    keyword: str | None = None
    prefixes: bool = False
    hidden: bool = False


def parameter(keyword: str | None = None, *, prefixes: bool = False, hidden: bool = False) -> dict[str, Parameter]:
    """Describe how a field of a `PluginObject` is written to the file.

    Args:
        keyword: Word that the line starts with. It defaults to the name of the field without underscores.
        prefixes: Whether the keyword stands in front of every line of the value, if that has several ones.
        hidden: Whether the field is left out of the file.

    Returns:
        The `metadata` for `dataclasses.field`.
    """
    return {"parameter": Parameter(keyword, prefixes, hidden)}


@dataclass(frozen=True, kw_only=True)
class Element:
    """Base of everything that has parameters. They are checked when an object is created, which is immutable."""

    def __post_init__(self) -> None:
        for spec in fields(self):
            check(type(self), spec.name, getattr(self, spec.name))
        problem = next(self.problems(), None)
        if problem is not None:
            message = f"{type(self).__name__}: {problem}"
            raise InvalidValueError(message)

    def problems(self) -> Iterator[str]:  # ruff: ignore[unused-self]
        """Yield what is wrong with the combination of parameters. The first problem becomes an `InvalidValueError`."""
        yield from ()

    def lines(self) -> Iterator[str]:
        """Yield the lines of all parameters that differ from their default."""
        for spec in fields(self):
            value = getattr(self, spec.name)
            options = spec.metadata.get("parameter", Parameter())
            if options.hidden or value == spec.default:
                continue
            keyword = options.keyword or spec.name.replace("_", "")
            prefix = f"{keyword} " if options.prefixes else ""
            yield from (prefix + text for text in parameter_lines(keyword, value))


@dataclass(frozen=True, kw_only=True)
class Row(Element):
    keyword: ClassVar[str] = ""


@dataclass(frozen=True, kw_only=True)
class Section(Element):
    closing: ClassVar[str] = "end"
    """Line that ends the object in the file."""

    def section(self, opening: str) -> Iterator[str]:
        """Yield all lines of the object, from the opening to the closing one."""
        yield opening
        yield from (f"  {text}" for text in self.lines())
        yield self.closing


class WorldObject(ABC):
    """Anything that can be added to a `World`."""

    @abstractmethod
    def render(self) -> str:
        """Return the text of the object in the file."""


class GroupMember(WorldObject):
    """Anything that can also be part of a `GroupDefinition`."""


@dataclass(frozen=True, kw_only=True)
class Block(Section):
    keyword: ClassVar[str]
    """Word that starts the object in the file."""

    def opening(self) -> str:
        """Return the line that starts the object in the file."""
        return self.keyword

    def render(self) -> str:
        """Return the text of the object in the file."""
        return "\n".join(self.section(self.opening()))


@dataclass(frozen=True, kw_only=True)
class NamedBlock(Block):
    name: Name | None = None
    """Label of the object. Only the one of a `Group` has a purpose: links use it to find the teleporters inside."""


@dataclass(frozen=True, kw_only=True)
class PluginObject(Block, WorldObject):
    """Base of the objects that plugins of the server add to the format.

    Subclass it as a frozen dataclass with parameters by name, and set its `keyword`. Each field is written under
    its name without underscores, or as `parameter` describes it.
    """


@dataclass(frozen=True, kw_only=True)
class Definition(Block, WorldObject):
    """Something with a name that other objects refer to.

    The first object that uses it brings it into the file, so only definitions that no object uses have to be added to
    a world.
    """

    reference: ClassVar[str]
    """Word that refers to the definition in the file."""

    name: Name
    """Name, which is unique among the definitions of the same class."""
    external: bool = field(default=False, metadata=parameter(hidden=True))
    """Whether an included file contains the definition, so that it only needs a name here."""

    @override
    def problems(self) -> Iterator[str]:
        others = (spec for spec in fields(self) if spec.name not in {"name", "external"})
        if self.external and any(getattr(self, spec.name) != spec.default for spec in others):
            yield "an external definition only has a name, since an included file defines the rest"


def tokens(value: object) -> Iterator[str]:
    match value:
        case Enum():
            yield str(value.value)
        case Definition():
            yield value.name
        case Element():
            for spec in fields(value):
                yield from tokens(getattr(value, spec.name))
        case tuple():
            for item in value:
                yield from tokens(item)
        case int():
            yield str(int(value))
        case float():
            yield str(float(value)).removesuffix(".0")
        case _:
            yield quoted(str(value))


def quoted(text: str) -> str:
    return f'"{text}"' if not text or " " in text or text.startswith("#") else text


def line(*values: object) -> str:
    return " ".join(token for value in values for token in tokens(value))


def parameter_lines(keyword: str, value: object) -> Iterator[str]:
    match value:
        case True:
            yield keyword
        case Definition():
            yield line(value.reference, value)
        case Row():
            yield line(value.keyword or keyword, value)
        case Section():
            yield from value.section(keyword)
        case Element():
            yield from value.lines()
        case tuple() if not any(isinstance(item, int | float) for item in value):
            for item in value:
                yield from parameter_lines(keyword, item)
        case _:
            yield line(keyword, value)
