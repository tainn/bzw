from textwrap import dedent

import pytest

import bzw
from tests.samples import GATE, STEEL, TETRA_VERTICES

ICE = bzw.PhysicsDriver(name="ice", slide=2.5)
FLOW = bzw.TextureMatrix(name="flow", shift=(0.5, 0))
PULSE = bzw.DynamicColor(name="pulse", red=bzw.Channel(limits=(0.5, 1)))
BEND = bzw.Transform(name="bend", steps=(bzw.Shift((1, 2, 3)),))
TOWER = bzw.GroupDefinition(name="tower", members=(bzw.Box(name="floor"), GATE))

OBJECTS: list[tuple[bzw.WorldObject, str]] = [
    (
        bzw.Box(
            name="house",
            position=(1, 2.5, -3),
            rotation=45,
            size=(10, 20, 30),
            transforms=(
                bzw.Shift((1, 2, 3)),
                bzw.Scale((1, 2, 3)),
                bzw.Shear((0.5, 0, 0)),
                bzw.Spin(angle=90),
                BEND,
            ),
            drive_through=True,
            shoot_through=True,
            ricochet=True,
            physics=ICE,
            surface=STEEL,
            texture_size=(1, 2),
            texture_offset=(0.5, 0),
            top=bzw.Side(ricochet=True, texture_size=(3, 4), surface=STEEL),
            bottom=bzw.Side(drive_through=True),
            sides=bzw.Side(shoot_through=True),
            positive_x=bzw.Side(physics=ICE),
            negative_x=bzw.Side(texture_offset=(1, 1)),
            positive_y=bzw.Side(surface=bzw.Surface(color=bzw.Color.RED)),
            negative_y=bzw.Side(surface=bzw.Surface(no_radar=True)),
        ),
        """
        box
          name house
          position 1 2.5 -3
          rotation 45
          size 10 20 30
          shift 1 2 3
          scale 1 2 3
          shear 0.5 0 0
          spin 90 0 0 1
          xform bend
          drivethrough
          shootthrough
          ricochet
          phydrv ice
          matref steel
          texsize 1 2
          texoffset 0.5 0
          sides shootthrough
          x+ phydrv ice
          x- texoffset 1 1
          y+ color red
          y- noradar
          bottom drivethrough
          top ricochet
          top matref steel
          top texsize 3 4
        end
        """,
    ),
    (bzw.Pyramid(flip_z=True, bottom=bzw.Side(ricochet=True)), "pyramid\n  bottom ricochet\n  flipz\nend"),
    (
        bzw.Arc(
            size=(5, 6, 7),
            angle=90,
            divisions=8,
            ratio=0.5,
            smooth_bounce=True,
            flat_shading=True,
            texture_size=(1, 2, 3, 4),
            top=STEEL,
            bottom=STEEL,
            inside=STEEL,
            outside=STEEL,
            start_side=STEEL,
            end_side=bzw.Surface(texture=bzw.Texture.ROOF),
        ),
        """
        arc
          size 5 6 7
          divisions 8
          smoothbounce
          angle 90
          bottom matref steel
          startside matref steel
          endside texture roof
          ratio 0.5
          texsize 1 2 3 4
          top matref steel
          inside matref steel
          outside matref steel
          flatshading
        end
        """,
    ),
    (bzw.MeshBox(size=(1, 2, 3), divisions=6), "meshbox\n  size 1 2 3\n  divisions 6\nend"),
    (bzw.Cone(edge=STEEL, texture_size=(1, 2)), "cone\n  texsize 1 2\n  edge matref steel\nend"),
    (bzw.MeshPyramid(flip_z=True), "meshpyr\n  flipz\nend"),
    (
        bzw.Sphere(position=(0, 0, 0), size=(3, 3, 3), divisions=5, hemisphere=True, edge=STEEL, bottom=STEEL),
        """
        sphere
          position 0 0 0
          size 3 3 3
          divisions 5
          hemisphere
          edge matref steel
          bottom matref steel
        end
        """,
    ),
    (
        bzw.Tetra(
            surface=STEEL,
            vertices=(
                bzw.TetraVertex(
                    position=(0, 0, 0),
                    normals=((1, 0, 0), (0, 1, 0), (0, 0, 1)),
                    texture_coordinates=((0, 0), (1, 0), (1, 1)),
                    surface=bzw.Surface(color=bzw.Color.BLUE),
                ),
                *TETRA_VERTICES[1:],
            ),
        ),
        """
        tetra
          matref steel
          vertex 0 0 0
          normals 1 0 0 0 1 0 0 0 1
          texcoords 0 0 1 0 1 1
          color blue
          vertex 5 0 0
          vertex 0 5 0
          vertex 0 0 5
        end
        """,
    ),
    (
        bzw.Mesh(
            size=(2, 2, 2),
            no_clusters=True,
            decorative=True,
            drive_through=True,
            shoot_through=True,
            inside_points=((1, 1, 1),),
            outside_points=((9, 9, 9),),
            vertices=((0, 0, 0), (1, 0, 0), (1, 1, 0)),
            normals=((0, 0, 1),),
            texture_coordinates=((0, 0), (1, 0), (1, 1)),
            faces=(
                bzw.MeshFace(
                    vertices=(0, 1, 2), normals=(0, 0, 0), texture_coordinates=(0, 1, 2), surface=STEEL, ricochet=True
                ),
            ),
            draw_info=bzw.DrawInfo(
                display_list=True,
                angular_velocity=90,
                extents=bzw.Extents(minimum=(0, 0, 0), maximum=(1, 1, 1)),
                sphere=bzw.BoundingSphere(center=(0, 0, 0), squared_radius=4),
                corners=tuple(bzw.Corner(vertex=index, normal=0, texture_coordinate=index) for index in range(3)),
                levels=(
                    bzw.LevelOfDetail(
                        length_per_pixel=0.5,
                        sets=(
                            bzw.DrawSet(
                                material=STEEL,
                                display_list=True,
                                sphere=bzw.BoundingSphere(center=(1, 1, 1), squared_radius=9),
                                commands=(bzw.DrawCommand(mode=bzw.DrawMode.TRIANGLES, corners=(0, 1, 2)),),
                            ),
                        ),
                    ),
                ),
                radar_levels=(bzw.LevelOfDetail(length_per_pixel=0, sets=(bzw.DrawSet(material=STEEL, commands=()),)),),
            ),
        ),
        """
        mesh
          drivethrough
          shootthrough
          size 2 2 2
          noclusters
          decorative
          inside 1 1 1
          outside 9 9 9
          vertex 0 0 0
          vertex 1 0 0
          vertex 1 1 0
          normal 0 0 1
          texcoord 0 0
          texcoord 1 0
          texcoord 1 1
          face
            ricochet
            matref steel
            vertices 0 1 2
            normals 0 0 0
            texcoords 0 1 2
          endface
          drawInfo
            dlist
            angvel 90
            extents 0 0 0 1 1 1
            sphere 0 0 0 4
            corner 0 0 0
            corner 1 0 1
            corner 2 0 2
            lod
              lengthPerPixel 0.5
              matref steel
                dlist
                sphere 1 1 1 9
                tris 0 1 2
              end
            end
            radarlod
              lengthPerPixel 0
              matref steel
              end
            end
          end
        end
        """,
    ),
    (
        bzw.Base(team=bzw.Team.BLUE, size=(30, 30, 1), ricochet=True, shot_on_capture=bzw.Flag.SHOCK_WAVE),
        "base\n  size 30 30 1\n  color 3\n  ricochet\n  oncap SW\nend",
    ),
    (
        bzw.Teleporter(name="west", position=(1, 2, 3), size=(1, 5, 10), border=2),
        "teleporter west\n  position 1 2 3\n  size 1 5 10\n  border 2\nend",
    ),
    (bzw.Link(source=GATE.front, destination=GATE.back), "link\n  from gate:f\n  to gate:b\nend"),
    (
        TOWER,
        """
        define tower

        box
          name floor
        end

        teleporter gate
          position 70 70 0
        end

        enddef
        """,
    ),
    (
        bzw.Group(
            definition=TOWER,
            name="first",
            size=(2, 2, 2),
            team=bzw.Team.RED,
            tint=(1, 0.5, 0, 0.25),
            physics=ICE,
            material_swaps=(bzw.MaterialSwap(old=STEEL, new=bzw.Material(name="wood")),),
        ),
        """
        group tower
          name first
          size 2 2 2
          team 1
          tint 1 0.5 0 0.25
          phydrv ice
          matswap steel wood
        end
        """,
    ),
    (bzw.Group(definition=TOWER, material=STEEL), "group tower\n  matref steel\nend"),
    (
        bzw.Material(
            name="everything",
            base=STEEL,
            color=(bzw.Color.RED, 0.5),
            ambient=(0.25, 0.5, 0.75),
            specular=bzw.Color.ANTIQUE_WHITE_1,
            emission=(0, 0, 0, 1),
            shininess=40,
            dynamic_color=PULSE,
            texture="http://example.com/texture.png",
            texture_matrix=FLOW,
            no_texture_alpha=True,
            no_texture_color=True,
            sphere_map=True,
            alpha_threshold=0.5,
            no_culling=True,
            no_sorting=True,
            no_radar=True,
            no_shadow=True,
            no_lighting=True,
            occluder=True,
            group_alpha=True,
        ),
        """
        material
          name everything
          matref steel
          color red 0.5
          ambient 0.25 0.5 0.75
          specular AntiqueWhite1
          emission 0 0 0 1
          shininess 40
          dyncol pulse
          texture http://example.com/texture.png
          texmat flow
          notexalpha
          notexcolor
          spheremap
          alphathresh 0.5
          noculling
          nosorting
          noradar
          noshadow
          nolighting
          occluder
          groupalpha
        end
        """,
    ),
    (
        bzw.Box(surface=bzw.Surface(reset=True, color=bzw.Color.RED)),
        "box\n  resetmat\n  color red\nend",
    ),
    (bzw.Box(surface=bzw.Surface(no_textures=True)), "box\n  notextures\nend"),
    (
        bzw.DynamicColor(
            name="lights",
            red=bzw.Channel(limits=(0.25, 0.75), sinusoids=(bzw.Sinusoid(period=2, offset=1, weight=3),)),
            green=bzw.Channel(clamp_up=(bzw.Clamp(period=3, width=1),), clamp_down=(bzw.Clamp(period=4, width=2),)),
            blue=bzw.Channel(
                sequence=bzw.Sequence(
                    period=5,
                    offset=1,
                    states=(bzw.ChannelState.MINIMUM, bzw.ChannelState.UNCLAMPED, bzw.ChannelState.MAXIMUM),
                )
            ),
            alpha=bzw.Channel(limits=(0, 0.5)),
        ),
        """
        dynamicColor
          name lights
          red limits 0.25 0.75
          red sinusoid 2 1 3
          green clampup 3 0 1
          green clampdown 4 0 2
          blue sequence 5 1 0 1 2
          alpha limits 0 0.5
        end
        """,
    ),
    (
        bzw.TextureMatrix(
            name="water",
            shift=(1, 2),
            spin=3,
            scale=bzw.TexturePulse(frequency=(1, 2), scale=(3, 4)),
            center=(0, 0),
            fixed_shift=(5, 6),
            fixed_spin=45,
            fixed_scale=(2, 3),
            fixed_center=(1, 1),
        ),
        """
        textureMatrix
          name water
          shift 1 2
          spin 3
          scale 1 2 3 4
          center 0 0
          fixedshift 5 6
          fixedspin 45
          fixedscale 2 3
          fixedcenter 1 1
        end
        """,
    ),
    (
        bzw.PhysicsDriver(
            name="lava",
            linear=(1, 2, 3),
            angular=bzw.AngularVelocity(speed=0.5, center=(4, 5)),
            slide=6,
            death="fell into lava",
        ),
        "physics\n  name lava\n  linear 1 2 3\n  angular 0.5 4 5\n  slide 6\n  death fell into lava\nend",
    ),
    (BEND, "transform\n  name bend\n  shift 1 2 3\nend"),
    (
        bzw.TimedWeapon(
            flag=bzw.Flag.GUIDED_MISSILE,
            position=(1, 2, 3),
            rotation=90,
            tilt=10,
            team=bzw.Team.GREEN,
            initial_delay=5,
            delays=(1, 2.5),
        ),
        """
        weapon
          position 1 2 3
          rotation 90
          type GM
          tilt 10
          color 2
          initdelay 5
          delay 1 2.5
        end
        """,
    ),
    (
        bzw.CaptureWeapon(captured_team=bzw.Team.RED, flag=bzw.CustomFlag("ZZ")),
        "weapon\n  type ZZ\n  eventteam 1\n  trigger oncap\nend",
    ),
    (
        bzw.Zone(
            size=(5, 5, 0),
            spawn_teams=(bzw.Team.ROGUE, bzw.Team.RED),
            safe_teams=(bzw.Team.GREEN,),
            spawn_flags=(bzw.Flag.LASER, bzw.FlagGroup.GOOD),
            required_flags=(bzw.FlagCount(flag=bzw.TeamFlag.RED), bzw.FlagCount(flag=bzw.FlagGroup.BAD, count=2)),
        ),
        """
        zone
          size 5 5 0
          team 0
          team 1
          safety 2
          flag L
          flag good
          zoneflag R* 1
          zoneflag bad 2
        end
        """,
    ),
    (bzw.Comment("first\n\nsecond "), "# first\n#\n# second"),
    (bzw.Comment(""), "#"),
    (bzw.Include("maps/shared.bzw"), "include maps/shared.bzw"),
]


@pytest.mark.parametrize(
    ("item", "expected"), OBJECTS, ids=[f"{type(item).__name__}-{index}" for index, (item, _) in enumerate(OBJECTS)]
)
def test_objects_are_rendered_as_bzw(item: bzw.WorldObject, expected: str) -> None:
    assert item.render() == dedent(expected).strip()


@pytest.mark.parametrize(
    ("value", "expected"),
    [(0.1, "0.1"), (2.0, "2"), (-1.5, "-1.5"), (1e-7, "1e-07"), (1e20, "1e+20"), (123456789, "123456789")],
)
def test_numbers_are_exact_and_short(value: float, expected: str) -> None:
    assert bzw.Box(rotation=value).render() == f"box\n  rotation {expected}\nend"
