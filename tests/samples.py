from datetime import time
from types import NoneType
from typing import Any, get_args, get_origin

import bzw
from bzw import materials, options, physics, values

STEEL = bzw.Material(name="steel", texture=bzw.Texture.BOXWALL)
GATE = bzw.Teleporter(name="gate", position=(70, 70, 0))
SQUARE = ((0, 0, 0), (5, 0, 0), (5, 5, 0), (0, 5, 0))
CORNERS = tuple(bzw.Corner(vertex=index, normal=0, texture_coordinate=0) for index in range(4))
DRAW_SET = bzw.DrawSet(material=STEEL, commands=(bzw.DrawCommand(mode=bzw.DrawMode.TRIANGLES, corners=(0, 1, 2)),))
LEVEL = bzw.LevelOfDetail(length_per_pixel=0, sets=(DRAW_SET,))
NORMALS = ((0, 0, 1), (1, 0, 0), (0, 1, 0), (0, 0, -1))
TEXTURE_COORDINATES = ((0, 0), (1, 0), (1, 1), (0, 1))
DRAW_INFO = bzw.DrawInfo(
    vertices=SQUARE, normals=NORMALS, texture_coordinates=TEXTURE_COORDINATES, corners=CORNERS, levels=(LEVEL,)
)
FACE = bzw.MeshFace(vertices=(0, 1, 2, 3))
MESH = bzw.Mesh(vertices=SQUARE, normals=NORMALS, texture_coordinates=TEXTURE_COORDINATES, faces=(FACE,))
TETRA_VERTICES = (
    bzw.TetraVertex(position=(0, 0, 0)),
    bzw.TetraVertex(position=(5, 0, 0)),
    bzw.TetraVertex(position=(0, 5, 0)),
    bzw.TetraVertex(position=(0, 0, 5)),
)
TOWER = bzw.GroupDefinition(name="tower", members=(bzw.Box(surface=STEEL), bzw.Base(team=bzw.Team.RED)))

SAMPLES: dict[object, object] = {
    bool: True,
    float: 0.75,
    str: "sample",
    values.Count: 7,
    values.Index: 1,
    values.NonNegative: 3.5,
    values.Positive: 2.5,
    values.Fraction: 0.25,
    values.PositiveFraction: 0.5,
    values.NonZero: 1.75,
    values.Degrees: 30,
    values.DegreesPerSecond: 30,
    values.TurnsPerSecond: 0.5,
    values.CyclesPerSecond: 0.5,
    values.Seconds: 4,
    values.WholeSeconds: 4,
    values.Milliseconds: 4,
    values.SweepAngle: 100,
    values.ColorPeriod: 3,
    values.ShotDelay: 4,
    values.Name: "sample",
    values.Word: "sample",
    values.Text: "a # sample",
    values.Vector2: (1.5, 2.5),
    values.Vector3: (1.5, 2.5, 3.5),
    values.ColorValue | None: (0.25, 0.5, 0.75, 0.5),
    materials.Shininess: 20,
    materials.PulseScale: 2,
    options.PlayerCount: 20,
    options.ShotCount: 5,
    options.ShakeSeconds: 20,
    options.ShakeWins: 2,
    options.Percentage: 75.5,
    options.WholePercentage: 50,
    options.PerMille: 30,
    options.SpeedFactor: 1.5,
    options.ShortCount: 12,
    options.ShortSeconds: 12,
    options.ShortMinutes: 12,
    options.EndTime: time(20, 30),
    options.Title: "A sample title",
    options.GroupName: "SAMPLE.GROUP",
    physics.DeathMessage: "was hit by a sample",
    bzw.Flag: bzw.Flag.LASER,
    bzw.FlagGroup: bzw.FlagGroup.BAD,
    bzw.GameMode: bzw.GameMode.RABBIT_CHASE_AT_RANDOM,
    bzw.Team: bzw.Team.GREEN,
    bzw.ColorTeam: bzw.Team.BLUE,
    bzw.Texture: bzw.Texture.CAUTION,
    bzw.DrawMode: bzw.DrawMode.TRIANGLE_FAN,
    bzw.ChannelState: bzw.ChannelState.MAXIMUM,
    bzw.AngularVelocity: bzw.AngularVelocity(speed=1),
    bzw.BoundingSphere: bzw.BoundingSphere(center=(1, 2, 3), squared_radius=100),
    bzw.Channel: bzw.Channel(limits=(0.25, 0.75)),
    bzw.Clamp: bzw.Clamp(period=3, width=0.5),
    bzw.DrawCommand: bzw.DrawCommand(mode=bzw.DrawMode.POINTS, corners=(0,)),
    bzw.DrawInfo: DRAW_INFO,
    bzw.DynamicColor: bzw.DynamicColor(name="pulse", red=bzw.Channel(limits=(0.25, 0.75))),
    bzw.Extents: bzw.Extents(minimum=(1, 2, 3), maximum=(4, 5, 6)),
    bzw.LevelOfDetail: bzw.LevelOfDetail(length_per_pixel=5, sets=(DRAW_SET,)),
    bzw.Material: STEEL,
    bzw.MaterialSwap: bzw.MaterialSwap(old=STEEL, new=bzw.Material(name="wood", color=bzw.Color.BROWN)),
    bzw.PhysicsDriver: bzw.PhysicsDriver(name="belt", linear=(1, 2, 3)),
    bzw.Sequence: bzw.Sequence(period=3, states=(bzw.ChannelState.MINIMUM, bzw.ChannelState.MAXIMUM)),
    bzw.Side: bzw.Side(ricochet=True),
    bzw.Sinusoid: bzw.Sinusoid(period=3),
    bzw.Surface: bzw.Surface(color=bzw.Color.RED),
    bzw.TextureMatrix: bzw.TextureMatrix(name="flow", shift=(0.5, 0.25)),
    bzw.Shift: bzw.Shift((1, 2, 3)),
    bzw.TexturePulse: bzw.TexturePulse(frequency=(0.5, 0.25), scale=(2, 3)),
}


def sample(hint: object) -> Any:  # ruff: ignore[any-type]
    if hint in SAMPLES:
        return SAMPLES[hint]
    arguments = [argument for argument in get_args(hint) if argument is not NoneType and argument is not ...]
    return tuple(map(sample, arguments)) if get_origin(hint) is tuple else sample(arguments[0])
