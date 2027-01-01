from collections import Counter
from collections.abc import Iterable, Iterator, Sequence

from bzw.elements import WorldObject
from bzw.errors import BrokenLinkError, DuplicateNameError, MissingBaseError
from bzw.extras import Include
from bzw.groups import Group
from bzw.obstacles.bases import Base
from bzw.obstacles.teleporters import Link, Teleporter
from bzw.options import GameMode, Options
from bzw.teams import COLOR_TEAMS, ColorTeam


def has_unknown_parts(objects: Iterable[WorldObject]) -> bool:
    return any(
        isinstance(item, Include)
        or (isinstance(item, Group) and (item.definition.external or has_unknown_parts(item.definition.members)))
        for item in objects
    )


def teleporter_names(objects: Iterable[WorldObject], prefix: str = "") -> Iterator[str]:
    earlier: Counter[str] = Counter()
    for item in objects:
        if isinstance(item, Teleporter):
            yield f"{prefix}{item.name}"
        if isinstance(item, Group):
            definition = item.definition.name
            name = item.name or f"/{definition}/{earlier[definition]}"
            earlier[definition] += 1
            yield from teleporter_names(item.definition.members, f"{prefix}{name}:")


def teams_with_bases(objects: Iterable[WorldObject]) -> Iterator[ColorTeam]:
    for item in objects:
        if isinstance(item, Base):
            yield item.team
        if isinstance(item, Group):
            teams = teams_with_bases(item.definition.members)
            yield from (item.team or team for team in teams)


def verify_links(objects: Sequence[WorldObject]) -> None:
    names = Counter(teleporter_names(objects))
    for name, count in names.items():
        if count > 1:
            message = f"{count} teleporters are named {name}, so links cannot tell them apart"
            raise DuplicateNameError(message)
    faces = [f"{name}:{side}" for name in names for side in "fb"]
    ends = (end for item in objects if isinstance(item, Link) for end in (item.source, item.destination))
    for end in ends:
        if not any(end.matches(face) for face in faces):
            message = f"no teleporter of the world matches {end.pattern}"
            raise BrokenLinkError(message)


def verify_bases(objects: Iterable[WorldObject], options: Options | None) -> None:
    if options is None or options.game_mode is not GameMode.CAPTURE_THE_FLAG:
        return
    sizes = options.team_sizes
    playing = {team for team in COLOR_TEAMS if sizes is None or sizes.of(team) > 0}
    missing = playing.difference(teams_with_bases(objects))
    if missing:
        teams = ", ".join(sorted(team.name.lower() for team in missing))
        message = f"capture the flag needs a base for every team, or a team size of 0, but these have none: {teams}"
        raise MissingBaseError(message)


def verify(objects: Sequence[WorldObject], options: Options | None) -> None:
    if has_unknown_parts(objects):
        return
    verify_links(objects)
    verify_bases(objects, options)
