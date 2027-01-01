from collections.abc import Callable
from dataclasses import dataclass
from typing import Annotated, Any, TypeAlias

from bzw.colors import Color

EPSILON = 1e-6
FULL_TURN = 360


@dataclass(frozen=True)
class Unit:
    description: str


@dataclass(frozen=True)
class Constraint:
    description: str
    accepts: Callable[[Any], bool]


def at_least(minimum: float) -> Constraint:
    return Constraint(f"{minimum} or more", lambda value: value >= minimum)


def between(minimum: float, maximum: float) -> Constraint:
    return Constraint(f"from {minimum} to {maximum}", lambda value: minimum <= value <= maximum)


def _is_word(value: str) -> bool:
    return bool(value) and value.isprintable() and " " not in value


def _is_name(value: str) -> bool:
    return _is_word(value) and (value[0].isalpha() or value[0] == "_") and not set(value) & set(":*?")


def _is_text(value: str) -> bool:
    return value.isprintable() and '"' not in value


def _is_url(value: str) -> bool:
    return _is_word(value) and value.startswith(("http://", "ftp://"))


Index: TypeAlias = Annotated[int, at_least(0)]
"""Whole number from 0."""
Count: TypeAlias = Annotated[int, at_least(1)]
"""Whole number from 1."""
NonNegative: TypeAlias = Annotated[float, at_least(0)]
"""Number from 0."""
Positive: TypeAlias = Annotated[float, at_least(EPSILON)]
"""Number above 0."""
NonZero: TypeAlias = Annotated[float, Constraint("other than 0", lambda value: abs(value) >= EPSILON)]
Fraction: TypeAlias = Annotated[float, between(0, 1)]
"""Number from 0 to 1."""
PositiveFraction: TypeAlias = Annotated[float, between(EPSILON, 1)]

Degrees: TypeAlias = Annotated[float, Unit("in degrees")]
"""Angle in degrees."""
DegreesPerSecond: TypeAlias = Annotated[float, Unit("in degrees per second")]
TurnsPerSecond: TypeAlias = Annotated[float, Unit("in turns per second")]
CyclesPerSecond: TypeAlias = Annotated[float, Unit("in cycles per second")]
SweepAngle: TypeAlias = Annotated[
    Degrees, Constraint("from -360 to 360 and not 0", lambda value: EPSILON <= abs(value) <= FULL_TURN)
]
Seconds: TypeAlias = Annotated[NonNegative, Unit("in seconds")]
"""Time in seconds, from 0."""
WholeSeconds: TypeAlias = Annotated[Index, Unit("in seconds")]
Milliseconds: TypeAlias = Annotated[Index, Unit("in milliseconds")]
ColorPeriod: TypeAlias = Annotated[float, at_least(0.01), Unit("in seconds")]
ShotDelay: TypeAlias = Annotated[float, at_least(0.1), Unit("in seconds")]

Name: TypeAlias = Annotated[
    str, Constraint("a letter or underscore followed by printable characters except spaces, ':', '*' and '?'", _is_name)
]
"""Name that starts with a letter or an underscore, without spaces, `:`, `*` and `?`."""
Word: TypeAlias = Annotated[str, Constraint("one or more printable characters without spaces", _is_word)]
"""Text without spaces."""
Text: TypeAlias = Annotated[str, Constraint("a single line without double quotes", _is_text)]
"""Single line of text without double quotes."""
Url: TypeAlias = Annotated[str, Constraint("a URL that starts with http:// or ftp://", _is_url)]

Vector2: TypeAlias = tuple[float, float]
"""Two numbers, for x and y."""
Vector3: TypeAlias = tuple[float, float, float]
"""Three numbers, for x, y and z."""
Size: TypeAlias = tuple[NonNegative, NonNegative, NonNegative]
"""Half of the width (x), half of the depth (y) and the full height (z)."""
Radii: TypeAlias = tuple[Positive, Positive, Positive]
Scale3: TypeAlias = tuple[NonZero, NonZero, NonZero]
TextureSize: TypeAlias = tuple[NonZero, NonZero]

Rgb: TypeAlias = tuple[Fraction, Fraction, Fraction]
"""Red, green and blue, each from 0 to 1."""
Rgba: TypeAlias = tuple[Fraction, Fraction, Fraction, Fraction]
"""Red, green, blue and opacity, each from 0 to 1."""
ColorValue: TypeAlias = Color | tuple[Color, Fraction] | Rgb | Rgba
"""A `Color`, a `Color` with its opacity, or three or four numbers from 0 to 1."""
