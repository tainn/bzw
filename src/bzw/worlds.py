from collections.abc import Iterator
from dataclasses import dataclass, field
from os import PathLike
from pathlib import Path
from typing import ClassVar

from bzw.compatibility import override
from bzw.contents import Contents
from bzw.elements import NamedBlock, WorldObject, parameter
from bzw.errors import InvalidValueError
from bzw.metadata import Metadata
from bzw.options import Options
from bzw.values import NonNegative, Positive
from bzw.verification import verify
from bzw.water import WaterLevel

SUFFIX = ".bzw"


@dataclass(frozen=True, kw_only=True)
class World(NamedBlock):
    """World of BZFlag, and the content of its file.

    Add objects with `add`, and create the file with `write`.
    """

    keyword: ClassVar[str] = "world"

    size: Positive = 400
    """Distance from the center to each wall, which makes the world twice as wide."""
    flag_height: NonNegative = 10
    """Height of flags. They only land where nothing is in the way up to this height."""
    no_walls: bool = False
    """Whether to leave out the walls around the world."""
    free_ctf_spawns: bool = False
    """Whether players of capture the flag join anywhere, instead of on a base of their team."""
    metadata: Metadata | None = field(default=None, metadata=parameter(hidden=True))
    """Title, authors, license and other facts about the map, which do not change the world itself."""
    options: Options | None = field(default=None, metadata=parameter(hidden=True))
    """Options of the server, such as the mode of the game."""
    water_level: WaterLevel | None = field(default=None, metadata=parameter(hidden=True))
    """Water that covers the ground."""
    _contents: Contents = field(default_factory=Contents, init=False, repr=False, metadata=parameter(hidden=True))

    def __post_init__(self) -> None:
        super().__post_init__()
        self._contents.define(self.water_level)

    @override
    def problems(self) -> Iterator[str]:
        jumping = self.options is not None and self.options.jumping
        if self.water_level and self.water_level.height > 0 and not jumping:
            yield "a water level above 0 needs options with jumping, or the server refuses to start"

    def add(self, *objects: WorldObject) -> None:
        """Add objects, which keep their order in the file.

        The definitions that they use, such as materials, come along on their own.

        Args:
            *objects: Objects to add.

        Raises:
            InvalidValueError: If something cannot be part of a world.
            DuplicateNameError: If a different definition of the same kind already has the name of a new one.
        """  # ruff: ignore[extraneous-docstring-exception]
        for item in objects:
            self._contents.add(item)

    @override
    def render(self) -> str:
        """Return the content of the file.

        Returns:
            The whole world in the BZW format.

        Raises:
            DuplicateNameError: If two teleporters share a name.
            BrokenLinkError: If a link leads from or to a teleporter that does not exist.
            MissingBaseError: If a team has players but no base in capture the flag.
        """  # ruff: ignore[extraneous-docstring-exception]
        verify(self._contents.objects, self.options)
        blocks = [self.metadata.render()] if self.metadata else []
        blocks.append(super().render())
        if self.options:
            blocks.append(self.options.render())
        blocks.extend(self._contents.render())
        if self.water_level:
            blocks.append(self.water_level.render())
        return "\n\n".join(blocks) + "\n"

    def write(self, path: str | PathLike[str], *, overwrite: bool = False) -> Path:
        """Write the world to a file.

        Args:
            path: Path of the file, which must end in `.bzw`.
            overwrite: Whether to replace the file if it exists.

        Returns:
            The path of the file.

        Raises:
            InvalidValueError: If the path does not end in `.bzw`.
            FileExistsError: If the file exists and `overwrite` is not set.
            DuplicateNameError: If two teleporters share a name.
            BrokenLinkError: If a link leads from or to a teleporter that does not exist.
            MissingBaseError: If a team has players but no base in capture the flag.
        """  # ruff: ignore[extraneous-docstring-exception]
        target = Path(path)
        if target.suffix != SUFFIX:
            message = f"the name of a world file must end in {SUFFIX}, unlike {target.name}"
            raise InvalidValueError(message)
        content = self.render()
        with target.open("w" if overwrite else "x", encoding="utf-8", newline="\n") as file:
            file.write(content)
        return target
