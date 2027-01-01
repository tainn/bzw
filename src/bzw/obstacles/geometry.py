from collections.abc import Sequence
from itertools import pairwise, starmap
from math import hypot

from bzw.values import Vector3

SMALLEST_AREA = 1e-10
PLANE_TOLERANCE = 1e-3


def subtract(a: Vector3, b: Vector3) -> Vector3:
    return a[0] - b[0], a[1] - b[1], a[2] - b[2]


def cross(a: Vector3, b: Vector3) -> Vector3:
    return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]


def dot(a: Vector3, b: Vector3) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def face_problem(points: Sequence[Vector3]) -> str | None:
    offsets = [subtract(point, points[0]) for point in points]
    parts = list(starmap(cross, pairwise(offsets)))
    area = (sum(part[0] for part in parts), sum(part[1] for part in parts), sum(part[2] for part in parts))
    length = hypot(*area)
    if length < SMALLEST_AREA:
        return "has no area"
    normal = (area[0] / length, area[1] / length, area[2] / length)
    if any(abs(dot(offset, normal)) > PLANE_TOLERANCE for offset in offsets):
        return "is not flat"
    edges = [subtract(b, a) for a, b in pairwise([*offsets, *offsets[:2]])]
    if any(dot(cross(a, b), normal) <= 0 for a, b in pairwise(edges)):
        return "is not convex, or has more than two vertices on one line"
    return None


def volume(a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> float:
    return abs(dot(subtract(b, a), cross(subtract(c, a), subtract(d, a)))) / 6
