from dataclasses import dataclass
from typing import ClassVar

from bzw.elements import NamedBlock
from bzw.materials import Material, Surface
from bzw.values import NonNegative


@dataclass(frozen=True, kw_only=True)
class WaterLevel(NamedBlock):
    """Water that covers the whole world. Tanks that touch it are destroyed."""

    keyword: ClassVar[str] = "waterLevel"

    height: NonNegative
    """Height of the water. Above 0, it covers the ground, and the world needs `Options.jumping`."""
    surface: Surface | Material | None = None
    """Look of the water."""
