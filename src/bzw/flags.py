from dataclasses import dataclass
from enum import Enum
from typing import Annotated, TypeAlias

from bzw.elements import Row
from bzw.values import Constraint, Count


class Flag(Enum):
    """Flags that tanks can carry, except those of the teams. Weapons use them to name their kind of shot."""

    HIGH_SPEED = "V"
    """Drives faster."""
    QUICK_TURN = "QT"
    """Turns faster."""
    OSCILLATION_OVERTHRUSTER = "OO"
    """Drives through buildings, but cannot reverse or shoot inside of them."""
    RAPID_FIRE = "F"
    """Shoots more often, with faster shots that do not get as far."""
    MACHINE_GUN = "MG"
    """Reloads very fast, with a very short range."""
    GUIDED_MISSILE = "GM"
    """Fires missiles that follow their target."""
    LASER = "L"
    """Fires beams that hit at once and at any distance, but reloads slowly."""
    RICOCHET = "R"
    """Fires shots that bounce off walls."""
    SUPER_BULLET = "SB"
    """Fires shots that go through buildings, and that hit zoned tanks too."""
    INVISIBLE_BULLET = "IB"
    """Fires shots that the radar of others does not show."""
    STEALTH = "ST"
    """Hides the tank on radar."""
    TINY = "T"
    """Makes the tank small."""
    NARROW = "N"
    """Makes the tank very thin."""
    SHIELD = "SH"
    """Survives a hit, which only costs the flag."""
    STEAMROLLER = "SR"
    """Destroys tanks by touching them."""
    SHOCK_WAVE = "SW"
    """Destroys all tanks nearby, teammates included, instead of firing shots."""
    PHANTOM_ZONE = "PZ"
    """Turns into a zoned tank by teleporting. It drives through buildings, and most shots miss it."""
    GENOCIDE = "G"
    """Destroys the whole team of a tank that it hits."""
    JUMPING = "JP"
    """Can jump."""
    IDENTIFY = "ID"
    """Tells the type of the nearest flag."""
    CLOAKING = "CL"
    """Hides the tank everywhere except on radar."""
    USELESS = "US"
    """Does nothing."""
    MASQUERADE = "MQ"
    """Looks like a teammate to opponents."""
    SEER = "SE"
    """Sees hidden and masquerading tanks as they are."""
    THIEF = "TH"
    """Steals the flags of others, and is small and fast, but cannot destroy tanks."""
    BURROW = "BU"
    """Sinks into the ground, where normal shots miss it but any tank can run it over."""
    WINGS = "WG"
    """Can steer in the air."""
    AGILITY = "A"
    """Is quick and nimble, which makes it easier to dodge."""
    REVERSE_CONTROLS = "RC"
    """Reverses the controls of the tank."""
    COLORBLINDNESS = "CB"
    """Hides which team other tanks belong to."""
    OBESITY = "O"
    """Makes the tank very large, too large for teleporters."""
    LEFT_TURN_ONLY = "LT"
    """Cannot turn right."""
    RIGHT_TURN_ONLY = "RT"
    """Cannot turn left."""
    FORWARD_ONLY = "FO"
    """Cannot drive in reverse."""
    REVERSE_ONLY = "RO"
    """Cannot drive forward."""
    MOMENTUM = "M"
    """Speeds up and slows down sluggishly."""
    BLINDNESS = "B"
    """Hides the view, but not the radar."""
    JAMMING = "JM"
    """Hides the radar, but not the view."""
    WIDE_ANGLE = "WA"
    """Distorts the view like a fish-eye lens."""
    NO_JUMPING = "NJ"
    """Cannot jump."""
    TRIGGER_HAPPY = "TR"
    """Cannot stop shooting."""
    BOUNCY = "BY"
    """Cannot stop bouncing."""


class TeamFlag(Enum):
    """Flags of the teams in capture the flag."""

    RED = "R*"
    GREEN = "G*"
    BLUE = "B*"
    PURPLE = "P*"


class FlagGroup(Enum):
    """Several flags at once, without those of the teams."""

    GOOD = "good"
    """All flags that help the tank."""
    BAD = "bad"
    """All flags that hinder the tank."""


def _is_abbreviation(value: str) -> bool:
    return len(value) in {1, 2} and value.isascii() and value.isalnum() and value == value.upper()


Abbreviation: TypeAlias = Annotated[str, Constraint("1 or 2 uppercase letters or digits", _is_abbreviation)]


@dataclass(frozen=True)
class CustomFlag(Row):
    """Flag that a plugin adds to the game."""

    abbreviation: Abbreviation
    """One or two uppercase letters or digits, as the plugin defines them."""


SuperFlag: TypeAlias = Flag | CustomFlag
"""Any flag that does not belong to a team."""
AnyFlag: TypeAlias = SuperFlag | TeamFlag | FlagGroup
"""Any flag, or a group of them."""


@dataclass(frozen=True, kw_only=True)
class FlagCount(Row):
    """Number of flags of one kind."""

    flag: AnyFlag
    """Flag to count. For a group, the number applies to each of its flags."""
    count: Count = 1
    """Number of these flags."""
