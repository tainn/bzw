from collections.abc import Iterator
from dataclasses import fields

from bzw.elements import Definition, Element, WorldObject
from bzw.errors import DuplicateNameError, InvalidValueError


def parts_of(value: object) -> tuple[object, ...]:
    if isinstance(value, Element):
        return tuple(getattr(value, spec.name) for spec in fields(value))
    return value if isinstance(value, tuple) else ()


class Contents:
    def __init__(self) -> None:
        self.objects: list[WorldObject] = []
        self._blocks: list[WorldObject] = []
        self._definitions: dict[tuple[type[Definition], str], Definition] = {}

    def add(self, item: WorldObject) -> None:
        if not isinstance(item, WorldObject):
            message = f"{type(item).__name__} cannot be added to a world"
            raise InvalidValueError(message)
        self.define(item)
        self.objects.append(item)
        if not isinstance(item, Definition):
            self._blocks.append(item)

    def define(self, value: object) -> None:
        if isinstance(value, Definition) and self._known(value) is value:
            return
        for part in parts_of(value):
            self.define(part)
        if isinstance(value, Definition):
            self._introduce(value)

    def _known(self, definition: Definition) -> Definition | None:
        return self._definitions.get((type(definition), definition.name))

    def _introduce(self, definition: Definition) -> None:
        known = self._known(definition)
        if known is None:
            self._definitions[type(definition), definition.name] = definition
            self._blocks.extend([] if definition.external else [definition])
        elif known != definition:
            message = f"there is already another {type(definition).__name__} named {definition.name}"
            raise DuplicateNameError(message)

    def render(self) -> Iterator[str]:
        for block in self._blocks:
            yield block.render()
