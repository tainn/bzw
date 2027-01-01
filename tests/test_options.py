from datetime import time
from typing import Any

import pytest

import bzw
from bzw.teams import COLOR_TEAMS
from tests.server import load

OPTIONS: list[tuple[dict[str, Any], list[str]]] = [
    ({}, []),
    ({"game_mode": bzw.GameMode.OPEN_FREE_FOR_ALL}, ["-offa"]),
    ({"game_mode": bzw.GameMode.CAPTURE_THE_FLAG}, ["-c"]),
    ({"game_mode": bzw.GameMode.RABBIT_CHASE_BY_KILLER}, ["-rabbit killer"]),
    ({"jumping": True}, ["-j"]),
    ({"ricochet": True}, ["+r"]),
    ({"shots": 5}, ["-ms 5"]),
    ({"handicap": True}, ["-handicap"]),
    ({"no_radar": True}, ["-noradar"]),
    ({"acceleration_limits": (50, 38.5)}, ["-a 50 38.5"]),
    ({"time_limit": 300}, ["-time 300"]),
    ({"time_limit": time(20, 30)}, ["-time 20:30:00"]),
    ({"manual_start": True}, ["-timemanual"]),
    ({"max_player_score": 10}, ["-mps 10"]),
    ({"max_team_score": 20}, ["-mts 20"]),
    ({"single_game": True}, ["-g"]),
    ({"max_players": 30}, ["-mp 30"]),
    ({"team_sizes": bzw.TeamSizes(rogue=1, red=2, green=3, blue=4, purple=5, observer=6)}, ["-mp 1,2,3,4,5,6"]),
    ({"auto_team": True}, ["-autoTeam"]),
    ({"no_bots": True}, ["-disableBots"]),
    ({"max_idle": 120}, ["-maxidle 120"]),
    ({"respawn_on_buildings": True}, ["-sb"]),
    ({"no_team_kills": True}, ["-noTeamKills"]),
    ({"team_killers_survive": True}, ["-tk"]),
    ({"team_kill_kick_percentage": 50}, ["-tkkr 50"]),
    ({"announce_team_kills": True}, ["-tkannounce"]),
    (
        {"required_flags": (bzw.FlagCount(flag=bzw.Flag.LASER), bzw.FlagCount(flag=bzw.FlagGroup.BAD, count=2))},
        ["+f L{1}", "+f bad{2}"],
    ),
    ({"random_flags": bzw.RandomFlags(count=20)}, ["-s 20"]),
    ({"random_flags": bzw.RandomFlags(always_present=True)}, ["+s 16"]),
    ({"disallowed_flags": (bzw.Flag.GENOCIDE, bzw.FlagGroup.BAD)}, ["-f G", "-f bad"]),
    ({"shot_limits": (bzw.ShotLimit(flag=bzw.Flag.LASER, shots=3),)}, ["-sl L 3"]),
    ({"jumping": True, "flags_on_buildings": True}, ["-j", "-fb"]),
    ({"antidote_flags": True}, ["-sa"]),
    ({"shake_time": 0.5}, ["-st 0.5"]),
    ({"shake_wins": 3}, ["-sw 3"]),
    ({"team_flag_timeout": 60}, ["-tftimeout 60"]),
    (
        {"welcome_messages": ("welcome, all", "", "#rules")},
        ['-srvmsg "welcome, all"', '-srvmsg ""', '-srvmsg "#rules"'],
    ),
    ({"repeated_messages": ("hi",)}, ["-admsg hi"]),
    ({"public_title": "my server"}, ['-publictitle "my server"']),
    ({"public_groups": ("EVERYONE", "LOCAL.ADMIN")}, ["-advertise EVERYONE,LOCAL.ADMIN"]),
    ({"lag_warning": 300, "lag_warnings_until_kick": 4}, ["-lagwarn 300", "-lagdrop 4"]),
    ({"lag_announcement": 200, "lag_admin_announcement": 100}, ["-lagannounce 200", "-adminlagannounce 100"]),
    ({"jitter_warning": 50, "jitter_warnings_until_kick": 3}, ["-jitterwarn 50", "-jitterdrop 3"]),
    ({"packet_loss_warning": 20, "packet_loss_warnings_until_kick": 3}, ["-packetlosswarn 20", "-packetlossdrop 3"]),
    ({"spam_time": 5, "spam_warnings_until_kick": 2}, ["-spamtime 5", "-spamwarn 2"]),
    ({"speed_tolerance": 1.5}, ["-speedtol 1.5"]),
    (
        {
            "polls": bzw.PollSettings(
                vote_time=30, veto_time=5, votes_required=3, vote_percentage=60.5, vote_repeat_time=90, ban_time=10
            )
        },
        [
            "-poll voteTime=30",
            "-poll vetoTime=5",
            "-poll votesRequired=3",
            "-poll votePercentage=60.5",
            "-poll voteRepeatTime=90",
            "-poll banTime=10",
        ],
    ),
    ({"sync_time": True}, ["-synctime"]),
    ({"sync_location": True}, ["-synclocation"]),
    (
        {"plugins": (bzw.Plugin(path="flagStay"), bzw.Plugin(path="killall", arguments="a b"))},
        ["-loadplugin flagStay", '-loadplugin "killall,a b"'],
    ),
    (
        {
            "variables": {
                bzw.Variable.TANK_SPEED: 30,
                bzw.Variable.FOG_COLOR: "1 0 0",
                bzw.Variable.DISABLE_BOTS: True,
            }
        },
        ["-set _tankSpeed 30", '-set _fogColor "1 0 0"', "-set _disableBots 1"],
    ),
]


@pytest.mark.parametrize(
    ("parameters", "expected"),
    OPTIONS,
    ids=["+".join(parameters) + str(n) for n, (parameters, _) in enumerate(OPTIONS)],
)
def test_options_are_rendered_and_accepted(parameters: dict[str, Any], expected: list[str]) -> None:
    options = bzw.Options(**parameters)
    world = bzw.World(options=options)
    world.add(*(bzw.Base(team=team) for team in COLOR_TEAMS))

    assert list(options.lines()) == expected
    assert not load(world.render()).complaints


def test_files_and_custom_names_are_rendered() -> None:
    options = bzw.Options(custom_variables={"_mine": 1.5}, variables_file="my vars.cfg")

    assert list(options.lines()) == ['-vars "my vars.cfg"', "-set _mine 1.5"]


def test_the_server_knows_every_variable() -> None:
    values: dict[bzw.Variable, bzw.VariableValue] = dict.fromkeys(bzw.Variable, 1)
    report = load(bzw.World(options=bzw.Options(variables=values)).render())

    assert not [line for line in report.complaints if "Unknown" in line]
    assert report.database


def test_the_server_knows_every_flag() -> None:
    options = bzw.Options(
        disallowed_flags=(*bzw.Flag, *bzw.FlagGroup),
        shot_limits=tuple(bzw.ShotLimit(flag=flag, shots=1) for flag in bzw.Flag),
        required_flags=tuple(bzw.FlagCount(flag=flag) for flag in bzw.TeamFlag),
    )

    assert not load(bzw.World(options=options).render()).complaints


def test_the_server_knows_every_color() -> None:
    world = bzw.World()
    world.add(*(bzw.Box(surface=bzw.Surface(color=color)) for color in bzw.Color))

    assert not load(world.render()).complaints
