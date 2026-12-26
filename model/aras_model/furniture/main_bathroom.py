"""The bathroom of the main bedroom, and the toilet, basin and shower shapes."""

import itertools
import math
from math import pi

import bmesh
from mathutils import Matrix

from ..geometry import add_mesh, box, extrude, extruded_mesh, revolve, rounded_rect, tube
from ..plan import plan_x, plan_y
from ..scene import add_collider, strip_light
from .decor import low_plant

SOUTH = plan_y(1181)


def toilet(x, wall_y, angle=0):
    """The tank stands against the wall at y, and the seat faces +y before turning."""
    matrix = Matrix.Translation((x, wall_y, 0)) @ Matrix.Rotation(angle, 4, "Z")

    def add_part(mesh, material, **k):
        return add_mesh(mesh, material, rotation=matrix, **k)

    add_part(
        extruded_mesh(rounded_rect(-0.19, 0.005, 0.19, 0.19, 0.04), 0.4, 0.78, 0.012, 3), "ceramic"
    )
    add_part(
        extruded_mesh(rounded_rect(-0.197, 0.0, 0.197, 0.198, 0.04), 0.78, 0.81, 0.01, 3), "ceramic"
    )
    add_part(
        extruded_mesh(rounded_rect(-0.035, 0.06, 0.035, 0.13, 0.034), 0.81, 0.816, 0.002), "chrome"
    )
    mesh = bmesh.new()
    rings = []
    for z, half_width, length, start in (
        (0, 0.12, 0.42, 0.02),
        (0.02, 0.125, 0.43, 0.02),
        (0.15, 0.13, 0.45, 0.02),
        (0.28, 0.165, 0.55, 0.02),
        (0.37, 0.185, 0.64, 0.02),
        (0.4, 0.187, 0.65, 0.02),
    ):
        ring = []
        for i in range(32):
            angle_around = 2 * pi * i / 32
            cos, sin = math.cos(angle_around), math.sin(angle_around)
            squareness = 2.6
            point_x = half_width * math.copysign(abs(cos) ** (2 / squareness), cos)
            point_y = length / 2 * math.copysign(abs(sin) ** (2 / squareness), sin)
            if sin > 0:
                point_x *= 1 - 0.18 * sin**2
            ring.append(mesh.verts.new((point_x, start + length / 2 + point_y, z)))
        rings.append(ring)
    for a, b in itertools.pairwise(rings):
        for i in range(32):
            mesh.faces.new((a[i], a[(i + 1) % 32], b[(i + 1) % 32], b[i]))
    mesh.faces.new(rings[-1])
    add_part(mesh, "ceramic", smooth=60)
    seat = [
        (
            math.copysign(abs(math.cos(angle_around)) ** 0.8, math.cos(angle_around))
            * 0.19
            * (1 - 0.15 * max(0, math.sin(angle_around)) ** 2),
            0.43 + 0.235 * math.sin(angle_around),
        )
        for angle_around in [2 * pi * i / 36 for i in range(36)]
    ]
    add_part(extruded_mesh(seat, 0.402, 0.425, 0.008, 2), "white")
    add_part(extruded_mesh(seat, 0.427, 0.447, 0.01, 3), "white")


def _washbasin(x, y, z):
    width, depth = 0.46, 0.34
    back = y - (depth / 2 - 0.05)
    extrude(
        rounded_rect(x - width / 2, y - depth / 2, x + width / 2, y + depth / 2, 0.05),
        z,
        z + 0.12,
        "ceramic",
        0.012,
        3,
    )
    extrude(
        rounded_rect(
            x - width / 2 + 0.02,
            y - depth / 2 + 0.02,
            x + width / 2 - 0.02,
            y + depth / 2 - 0.02,
            0.04,
        ),
        z + 0.1201,
        z + 0.1215,
        "trim",
        0,
    )
    tube([(x, back, z + 0.12), (x, back, z + 0.24)], 0.018, "chrome", 12)
    tube([(x, back, z + 0.225), (x, back + 0.13, z + 0.215)], 0.012, "chrome", 10)
    tube([(x, back, z + 0.24), (x, back - 0.05, z + 0.27)], 0.007, "chrome")


def _shower(x, y, z=2.05):
    pipe = y + 0.05
    tube(
        [(x, pipe, 0.95), (x, pipe, z)]
        + [
            (x, y + (0.05 + 0.12 * (1 - math.cos(t))), z + 0.12 * math.sin(t))
            for t in (0.4, 0.8, 1.2, 1.57)
        ]
        + [(x, y + 0.42, z + 0.12)],
        0.01,
        "chrome",
    )
    revolve(
        [(0, 0.02), (0.02, 0.02), (0.115, 0.004), (0.115, -0.004), (0, -0.004)],
        (x, y + 0.42, z + 0.08),
        "chrome",
        28,
    )
    tube([(x, pipe, 1.62), (x, y + 0.17, 1.72)], 0.012, "black")
    revolve([(0, 0.015), (0.05, 0.01), (0.05, -0.01), (0, -0.01)], (x, y + 0.18, 1.72), "black", 20)
    hose = [
        (x, y + (0.05 + 0.1 * math.sin(pi * i / 12)), 1.6 - 0.75 * math.sin(pi * i / 12 * 0.95))
        for i in range(13)
    ]
    tube(hose, 0.007, "black")
    tube([(x + 0.12, pipe, 1.0), (x - 0.12, pipe, 1.0)], 0.022, "chrome", 12)
    heater = x + 0.33
    extrude(
        [(heater + along, out) for along, out in rounded_rect(-0.09, y, 0.09, y + 0.09, 0.03)],
        1.18,
        1.55,
        "black",
        0.012,
        3,
    )


def _vanity():
    x0, x1 = plan_x(1080), plan_x(1184)
    box(x0, SOUTH, 0.78, x1, SOUTH + 0.5, 0.86, "granite", 0.004)
    box(x0, SOUTH, 0.52, x1, SOUTH + 0.47, 0.56, "oaklight", 0.004)
    box(x0, SOUTH, 0.56, x0 + 0.03, SOUTH + 0.47, 0.78, "oaklight", 0.003)
    box(x0 + 0.25, SOUTH, 0.58, x1 - 0.05, SOUTH + 0.4, 0.78, "oaklight", 0.003)
    add_collider(x0, SOUTH, x1, SOUTH + 0.5)
    _washbasin((x0 + x1) / 2 + 0.02, SOUTH + 0.26, 0.86)
    box(x0 + 0.05, SOUTH + 0.012, 1.1, x1 - 0.02, SOUTH + 0.03, 2.0, "bronze", 0.004)
    box(x0 + 0.08, SOUTH + 0.03, 1.13, x1 - 0.05, SOUTH + 0.034, 1.97, "mirror", 0, smooth=0)
    box(x0 + 0.09, SOUTH + 0.004, 1.085, x1 - 0.06, SOUTH + 0.012, 1.098, "led", 0)
    strip_light(((x0 + x1) / 2, SOUTH + 0.02, 1.07), x1 - x0 - 0.12, 9 * (x1 - x0 - 0.12))


def _shower_screen(x, y0, y1):
    box(x - 0.005, y0, 0.01, x + 0.005, y0 + 0.62, 2.05, "glass", 0, smooth=0)
    box(x - 0.015, y0, 2.05, x + 0.015, y1, 2.085, "chrome", 0.003)
    add_collider(x - 0.03, y0, x + 0.03, y0 + 0.62)
    box(
        0,
        -0.005,
        0.02,
        0.66,
        0.005,
        2.04,
        "glass",
        0,
        smooth=0,
        rotation=pi * 0.82,
        position=(x, y1 - 0.02, 0),
    )
    box(x - 0.02, y0, 0, x + 0.02, y1, 0.012, "palefloor", 0.004)


def main_bathroom():
    _vanity()
    x = plan_x(1247)
    toilet(x, SOUTH)
    add_collider(x - 0.2, SOUTH, x + 0.2, SOUTH + 0.68)
    shower_wall = plan_y(1142)
    _shower_screen(plan_x(1304), shower_wall, plan_y(966))
    x = plan_x(1360)
    extrude(
        rounded_rect(x - 0.06, shower_wall + 0.3, x + 0.06, shower_wall + 0.42, 0.01),
        0,
        0.003,
        "steel",
        0,
    )
    _shower(plan_x(1345), shower_wall)
    tube([(plan_x(1300), SOUTH + 0.1, 0.7), (plan_x(1290), SOUTH + 0.1, 0.7)], 0.012, "chrome")


def main_bathroom_dressing():
    x = plan_x(1080)
    extrude(
        rounded_rect(x + 0.54, SOUTH + 0.05, x + 0.77, SOUTH + 0.2, 0.01),
        0.86,
        0.868,
        "gold",
        0.002,
    )
    tube([(x + 0.55, SOUTH + 0.1, 0.905), (x + 0.76, SOUTH + 0.1, 0.905)], 0.036, "towel", 14)
    low_plant(x + 0.1, SOUTH + 0.13, 0.86, 0.9)
    x = plan_x(1247)
    extrude(
        rounded_rect(x - 0.17, SOUTH + 0.25, x + 0.17, SOUTH + 0.5, 0.03),
        0.447,
        0.49,
        "towel",
        0.018,
        3,
    )
