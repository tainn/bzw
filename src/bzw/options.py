from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field
from datetime import time
from enum import Enum
from typing import Annotated, ClassVar, TypeAlias

from bzw.compatibility import override
from bzw.elements import Block, Element, Row, line, parameter, tokens
from bzw.flags import Flag, FlagCount, FlagGroup, SuperFlag
from bzw.teams import COLOR_TEAMS, Team
from bzw.values import (
    Constraint,
    Count,
    Index,
    Milliseconds,
    NonNegative,
    Positive,
    Text,
    Unit,
    WholeSeconds,
    Word,
    at_least,
    between,
)
from bzw.variables import Variable

LONGEST_LINE = 1020
MOST_PLAYERS = 200
LONGEST_TITLE = 127

PlayerCount: TypeAlias = Annotated[int, between(1, MOST_PLAYERS)]
TeamSize: TypeAlias = Annotated[int, between(0, MOST_PLAYERS)]
ShotCount: TypeAlias = Annotated[int, between(0, 20)]
ShakeSeconds: TypeAlias = Annotated[float, between(0.1, 300), Unit("in seconds")]
ShakeWins: TypeAlias = Annotated[int, between(1, 20)]
Percentage: TypeAlias = Annotated[float, between(0, 100)]
WholePercentage: TypeAlias = Annotated[int, between(1, 100)]
PerMille: TypeAlias = Annotated[int, between(1, 1000)]
SpeedFactor: TypeAlias = Annotated[float, at_least(1)]
ShortCount: TypeAlias = Annotated[int, between(0, 2**16 - 1)]
ShortSeconds: TypeAlias = Annotated[ShortCount, Unit("in seconds")]
ShortMinutes: TypeAlias = Annotated[ShortCount, Unit("in minutes")]
EndTime: TypeAlias = Annotated[
    time, Constraint("in whole seconds and without a time zone", lambda value: not (value.microsecond or value.tzinfo))
]
Title: TypeAlias = Annotated[
    Text, Constraint(f"1 to {LONGEST_TITLE} bytes", lambda value: 0 < len(value.encode()) <= LONGEST_TITLE)
]
GroupName: TypeAlias = Annotated[Word, Constraint("free of commas", lambda value: "," not in value)]
PluginPath: TypeAlias = Annotated[
    Text, Constraint("a path without commas", lambda value: bool(value) and "," not in value)
]


class GameMode(Enum):
    """Rules of the game."""

    TEAM_FREE_FOR_ALL = ""
    """Teams fight each other, without flags to capture."""
    OPEN_FREE_FOR_ALL = "offa"
    """Everyone fights everyone, teammates included."""
    CAPTURE_THE_FLAG = "c"
    """Teams capture the flags of the others by taking them to their own base."""
    RABBIT_CHASE_BY_SCORE = "rabbit score"
    """Everyone hunts the rabbit. The player with the best score becomes the next one."""
    RABBIT_CHASE_BY_KILLER = "rabbit killer"
    """Everyone hunts the rabbit. The player who destroys it becomes the next one."""
    RABBIT_CHASE_AT_RANDOM = "rabbit random"
    """Everyone hunts the rabbit. A random player becomes the next one."""


VariableValue: TypeAlias = bool | float | Text
"""Value of a variable of the server."""


RABBIT_CHASES = {GameMode.RABBIT_CHASE_BY_SCORE, GameMode.RABBIT_CHASE_BY_KILLER, GameMode.RABBIT_CHASE_AT_RANDOM}


@dataclass(frozen=True, kw_only=True)
class TeamSizes(Row):
    """Largest number of players of each team. 0 closes a team."""

    rogue: TeamSize
    """Places for rogues."""
    red: TeamSize
    """Places in the red team."""
    green: TeamSize
    """Places in the green team."""
    blue: TeamSize
    """Places in the blue team."""
    purple: TeamSize
    """Places in the purple team."""
    observer: TeamSize = 5
    """Places for observers, who only watch."""

    @override
    def problems(self) -> Iterator[str]:
        if not any((self.rogue, self.red, self.green, self.blue, self.purple)):
            yield "at least one team needs room for players"

    def of(self, team: Team) -> int:
        """Return the places of a team."""
        return {
            Team.ROGUE: self.rogue,
            Team.RED: self.red,
            Team.GREEN: self.green,
            Team.BLUE: self.blue,
            Team.PURPLE: self.purple,
        }[team]


@dataclass(frozen=True, kw_only=True)
class RandomFlags(Element):
    """Flags of random kinds."""

    count: Count = 16
    """Largest number of random flags at once."""
    always_present: bool = False
    """Whether the world always has the full number of them, instead of up to it."""

    @override
    def lines(self) -> Iterator[str]:
        yield line("+s" if self.always_present else "-s", self.count)


@dataclass(frozen=True, kw_only=True)
class ShotLimit(Row):
    """Number of shots after which a flag is used up."""

    flag: SuperFlag
    """Flag to limit."""
    shots: Count
    """Shots that a player has with the flag."""


@dataclass(frozen=True, kw_only=True)
class PollSettings(Element):
    """Rules for the polls that players can start, such as about kicking someone."""

    vote_time: ShortSeconds = field(default=60, metadata=parameter("voteTime"))
    """Seconds that players have to vote."""
    veto_time: ShortSeconds = field(default=2, metadata=parameter("vetoTime"))
    """Seconds that authorized players have to cancel a poll."""
    votes_required: ShortCount = field(default=2, metadata=parameter("votesRequired"))
    """Votes that a poll needs to be valid, without the one of the player who started it."""
    vote_percentage: Percentage = field(default=50.1, metadata=parameter("votePercentage"))
    """Percentage of votes in favor that a poll needs to succeed."""
    vote_repeat_time: ShortSeconds = field(default=300, metadata=parameter("voteRepeatTime"))
    """Seconds until the same player can start another poll."""
    ban_time: ShortMinutes = field(default=300, metadata=parameter("banTime"))
    """Minutes that a player is banned for after a successful poll about it."""

    @override
    def lines(self) -> Iterator[str]:
        yield from (f"-poll {text.replace(' ', '=')}" for text in super().lines())


@dataclass(frozen=True, kw_only=True)
class Plugin(Element):
    """Plugin that the server loads."""

    path: PluginPath
    """Path of the plugin, or its name if it is installed with the server."""
    arguments: Text = ""
    """Text that the plugin gets when it is loaded."""

    @override
    def lines(self) -> Iterator[str]:
        yield line("-loadplugin", f"{self.path},{self.arguments}" if self.arguments else self.path)


@dataclass(frozen=True, kw_only=True)
class Options(Block):
    """Options of the server that a world file can set."""

    keyword: ClassVar[str] = "options"

    game_mode: GameMode = field(default=GameMode.TEAM_FREE_FOR_ALL, metadata=parameter(hidden=True))
    """Rules of the game."""
    jumping: bool = field(default=False, metadata=parameter("-j"))
    """Whether all tanks can jump."""
    ricochet: bool = field(default=False, metadata=parameter("+r"))
    """Whether all shots bounce off walls."""
    shots: ShotCount = field(default=1, metadata=parameter("-ms"))
    """Shots that a player can have in the air at once."""
    handicap: bool = field(default=False, metadata=parameter("-handicap"))
    """Whether weaker players get advantages, such as more speed."""
    no_radar: bool = field(default=False, metadata=parameter("-noradar"))
    """Whether nobody has a radar."""
    acceleration_limits: tuple[NonNegative, NonNegative] | None = field(default=None, metadata=parameter("-a"))
    """Highest acceleration for driving and for turning. 0 means no limit."""

    time_limit: Positive | EndTime | None = field(default=None, metadata=parameter("-time"))
    """Seconds that a game lasts, or the time of day at which it ends."""
    manual_start: bool = field(default=False, metadata=parameter("-timemanual"))
    """Whether a game with a time limit waits for the command `/countdown`."""
    max_player_score: Count | None = field(default=None, metadata=parameter("-mps"))
    """Score of a player that ends the game."""
    max_team_score: Count | None = field(default=None, metadata=parameter("-mts"))
    """Score of a team that ends the game."""
    single_game: bool = field(default=False, metadata=parameter("-g"))
    """Whether the server stops after one game."""

    max_players: PlayerCount | None = field(default=None, metadata=parameter("-mp"))
    """Largest number of players in total."""
    team_sizes: TeamSizes | None = field(default=None, metadata=parameter(hidden=True))
    """Largest number of players of each team."""
    auto_team: bool = field(default=False, metadata=parameter("-autoTeam"))
    """Whether the server picks the team of players who join."""
    no_bots: bool = field(default=False, metadata=parameter("-disableBots"))
    """Whether to forbid robots and the autopilot."""
    max_idle: WholeSeconds | None = field(default=None, metadata=parameter("-maxidle"))
    """Seconds after which idle players are kicked."""
    respawn_on_buildings: bool = field(default=False, metadata=parameter("-sb"))
    """Whether tanks can also appear on top of buildings."""

    no_team_kills: bool = field(default=False, metadata=parameter("-noTeamKills"))
    """Whether shots pass teammates without any harm. Rogues are not protected."""
    team_killers_survive: bool = field(default=False, metadata=parameter("-tk"))
    """Whether players survive destroying a teammate, instead of being destroyed as well."""
    team_kill_kick_percentage: WholePercentage | None = field(default=None, metadata=parameter("-tkkr"))
    """Percentage of destroyed teammates, relative to wins, from which on a player is kicked."""
    announce_team_kills: bool = field(default=False, metadata=parameter("-tkannounce"))
    """Whether administrators are told about destroyed teammates."""

    required_flags: tuple[FlagCount, ...] = field(default=(), metadata=parameter(hidden=True))
    """Flags that the world always has."""
    random_flags: RandomFlags | None = None
    """Flags of random kinds, in addition to the required ones."""
    disallowed_flags: tuple[SuperFlag | FlagGroup, ...] = field(default=(), metadata=parameter("-f"))
    """Flags that never appear at random."""
    shot_limits: tuple[ShotLimit, ...] = field(default=(), metadata=parameter("-sl"))
    """Limits for the shots with a flag."""
    flags_on_buildings: bool = field(default=False, metadata=parameter("-fb"))
    """Whether flags can lie on buildings, which needs `jumping`."""
    antidote_flags: bool = field(default=False, metadata=parameter("-sa"))
    """Whether players with a bad flag get an antidote flag to drive to, which frees them of it."""
    shake_time: ShakeSeconds | None = field(default=None, metadata=parameter("-st"))
    """Seconds after which players lose a bad flag."""
    shake_wins: ShakeWins | None = field(default=None, metadata=parameter("-sw"))
    """Number of wins after which players lose a bad flag."""
    team_flag_timeout: WholeSeconds = field(default=30, metadata=parameter("-tftimeout"))
    """Seconds after which the flag of a team without players disappears."""

    welcome_messages: tuple[Text, ...] = field(default=(), metadata=parameter("-srvmsg"))
    """Lines that players see when they join."""
    repeated_messages: tuple[Text, ...] = field(default=(), metadata=parameter("-admsg"))
    """Lines that all players see every 15 minutes."""
    public_title: Title | None = field(default=None, metadata=parameter("-publictitle"))
    """Description in the public list of servers."""
    public_groups: tuple[GroupName, ...] = field(default=(), metadata=parameter(hidden=True))
    """Groups of players who see the server in the public list."""

    lag_warning: Milliseconds | None = field(default=None, metadata=parameter("-lagwarn"))
    """Lag in milliseconds from which on players are warned."""
    lag_warnings_until_kick: Index | None = field(default=None, metadata=parameter("-lagdrop"))
    """Warnings about lag after which players are kicked."""
    lag_announcement: Milliseconds | None = field(default=None, metadata=parameter("-lagannounce"))
    """Lag in milliseconds from which on all players are told about it."""
    lag_admin_announcement: Milliseconds | None = field(default=None, metadata=parameter("-adminlagannounce"))
    """Lag in milliseconds from which on administrators are told about it."""
    jitter_warning: Milliseconds | None = field(default=None, metadata=parameter("-jitterwarn"))
    """Variation of the lag in milliseconds from which on players are warned."""
    jitter_warnings_until_kick: Index | None = field(default=None, metadata=parameter("-jitterdrop"))
    """Warnings about jitter after which players are kicked."""
    packet_loss_warning: PerMille | None = field(default=None, metadata=parameter("-packetlosswarn"))
    """Lost packets, in tenths of a percent, from which on players are warned."""
    packet_loss_warnings_until_kick: Index | None = field(default=None, metadata=parameter("-packetlossdrop"))
    """Warnings about lost packets after which players are kicked."""
    spam_time: WholeSeconds | None = field(default=None, metadata=parameter("-spamtime"))
    """Seconds within which the same message counts as spam."""
    spam_warnings_until_kick: Index | None = field(default=None, metadata=parameter("-spamwarn"))
    """Warnings about spam after which players are kicked."""
    speed_tolerance: SpeedFactor | None = field(default=None, metadata=parameter("-speedtol"))
    """Factor of the normal speed from which on players are kicked for cheating."""

    polls: PollSettings | None = None
    """Rules for the polls that players can start."""
    sync_time: bool = field(default=False, metadata=parameter("-synctime"))
    """Whether all players see the same time of day."""
    sync_location: bool = field(default=False, metadata=parameter("-synclocation"))
    """Whether all players see the sky from the same place on earth."""
    plugins: tuple[Plugin, ...] = ()
    """Plugins that the server loads."""
    variables: Mapping[Variable, VariableValue] = field(default_factory=dict, metadata=parameter(hidden=True))
    """Values of variables that the server knows."""
    custom_variables: Mapping[Word, VariableValue] = field(default_factory=dict, metadata=parameter(hidden=True))
    """Values of variables that plugins add, under their full name."""
    variables_file: Text | None = field(default=None, metadata=parameter("-vars"))
    """Path of a file with the values of more variables."""

    @override
    def lines(self) -> Iterator[str]:
        if self.game_mode is not GameMode.TEAM_FREE_FOR_ALL:
            yield f"-{self.game_mode.value}"
        yield from super().lines()
        if self.team_sizes:
            yield f"-mp {','.join(tokens(self.team_sizes))}"
        if self.public_groups:
            yield f"-advertise {','.join(self.public_groups)}"
        for flag in self.required_flags:
            yield f"+f {line(flag.flag)}{{{flag.count}}}"
        for name, value in (*self.variables.items(), *self.custom_variables.items()):
            yield line("-set", name, value)

    @override
    def problems(self) -> Iterator[str]:
        required = {flag.flag for flag in self.required_flags}
        if self.flags_on_buildings and not self.jumping:
            yield "flags_on_buildings needs jumping, or the server refuses to start"
        if self.team_sizes and self.game_mode in RABBIT_CHASES and any(map(self.team_sizes.of, COLOR_TEAMS)):
            yield "only rogues can play a rabbit chase, so the other teams need a size of 0"
        if self.no_team_kills and self.game_mode is GameMode.OPEN_FREE_FOR_ALL:
            yield "no_team_kills has no effect in an open free-for-all"
        if self.jumping and Flag.JUMPING in required:
            yield "jumping flags cannot be required while everyone can jump"
        if self.ricochet and Flag.RICOCHET in required:
            yield "ricochet flags cannot be required while all shots ricochet"
        if any(len(text.encode()) > LONGEST_LINE for text in self.lines()):
            yield f"the server cannot read an option of more than {LONGEST_LINE} bytes"
