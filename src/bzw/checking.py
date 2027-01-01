from collections.abc import Callable, Mapping
from functools import cache
from operator import contains
from reprlib import repr as shorten
from types import NoneType, UnionType
from typing import Annotated, Any, Literal, Union, get_args, get_origin, get_type_hints

from bzw.errors import InvalidValueError
from bzw.values import Constraint, Unit

LARGEST_FLOAT = 1e30
LARGEST_INT = 2**31 - 1


@cache
def _hints(owner: type) -> dict[str, Any]:
    return get_type_hints(owner, include_extras=True)


def accepts(hint: object, value: object) -> bool:
    accepts_composite = COMPOSITES.get(get_origin(hint))
    return accepts_composite(get_args(hint), value) if accepts_composite else _accepts_plain(hint, value)


def _accepts_plain(hint: object, value: object) -> bool:
    if hint is float:
        return isinstance(value, int | float) and not isinstance(value, bool) and abs(value) <= LARGEST_FLOAT
    if hint is int:
        return isinstance(value, int) and not isinstance(value, bool) and abs(value) <= LARGEST_INT
    return isinstance(hint, type) and isinstance(value, hint)


def _accepts_annotated(arguments: tuple[object, ...], value: object) -> bool:
    base, *constraints = arguments
    return accepts(base, value) and all(
        constraint.accepts(value) for constraint in constraints if isinstance(constraint, Constraint)
    )


def _accepts_union(options: tuple[object, ...], value: object) -> bool:
    return any(accepts(option, value) for option in options)


def _accepts_tuple(items: tuple[object, ...], value: object) -> bool:
    if not isinstance(value, tuple):
        return False
    if items[-1] is ...:
        return all(accepts(items[0], item) for item in value)
    return len(items) == len(value) and all(map(accepts, items, value))


def _accepts_mapping(hints: tuple[object, ...], value: object) -> bool:
    return isinstance(value, Mapping) and all(
        accepts(hint, part) for item in value.items() for hint, part in zip(hints, item, strict=True)
    )


COMPOSITES: dict[object, Callable[[tuple[object, ...], object], bool]] = {
    Annotated: _accepts_annotated,
    Union: _accepts_union,
    UnionType: _accepts_union,
    Literal: contains,
    tuple: _accepts_tuple,
    Mapping: _accepts_mapping,
}


def describe(hint: object) -> str:
    origin, arguments = get_origin(hint), get_args(hint)
    if origin is Annotated:
        return _describe_annotated(*arguments)
    if origin in {Union, UnionType}:
        return " or ".join(describe(option) for option in arguments)
    if origin is tuple:
        return f"a tuple of ({', '.join('...' if item is ... else describe(item) for item in arguments)})"
    if origin is Literal:
        return f"one of {', '.join(map(str, arguments))}"
    if hint is NoneType:
        return "None"
    return hint.__name__ if isinstance(hint, type) else str(hint)


def _describe_annotated(base: object, *notes: object) -> str:
    return f"{describe(base)} ({', '.join(note.description for note in notes if isinstance(note, Constraint | Unit))})"


def check(owner: type, name: str, value: object) -> None:
    hint = _hints(owner)[name]
    if not accepts(hint, value):
        message = f"{owner.__name__}.{name} must be {describe(hint)}, not {shorten(value)}"
        raise InvalidValueError(message)
