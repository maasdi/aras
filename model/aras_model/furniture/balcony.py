"""The balcony, its sliding door and the outdoor air conditioning units."""

import itertools
import math
from math import pi

import bmesh
from mathutils import Matrix

from ..geometry import add_mesh, box, cylinder, revolve, tube
from ..plan import plan_x, plan_y
from ..scene import Door, add_collider, home

UNIT_BOTTOMS = (0.085, 0.80, 1.515)
UNIT_DEPTH, UNIT_WIDTH, UNIT_HEIGHT = 0.273, 0.658, 0.55
FAN_RADIUS = 0.222
WALL = plan_x(719)
SOUTH = plan_y(304)
UNIT_Y = (SOUTH + plan_y(214)) / 2
UNIT_BACK = WALL - 0.115


def sliding_door():
    x0, x1 = plan_x(307), plan_x(550)
    y0, y1 = plan_y(323), plan_y(304)
    middle = (y0 + y1) / 2
    box(x0, y0, 2.33, x1, y1, 2.4, "frame")
    box(x0, y0, 0, x0 + 0.04, y1, 2.33, "frame")
    box(x1 - 0.04, y0, 0, x1, y1, 2.33, "frame")
    box(x0, y0 + 0.01, 0, x1, y1 - 0.01, 0.012, "frame", 0.002)
    _glass_panel(x0 + 0.04, x0 + 0.62, middle - 0.035)
    _glass_panel(x1 - 0.64, x1 - 0.04, middle)
    left, right, y = x1 - 0.68, x1 - 0.07, middle + 0.04
    slide = x0 + 0.62 - left
    open_box = (left, y - 0.03, right, y + 0.03)
    closed_box = (left + slide, y - 0.03, right + slide, y + 0.03)
    with home.moving(Door("balcony", open_box, closed_box, slide=(slide, 0))):
        _glass_panel(left, right, y)


def _glass_panel(left, right, y):
    for bar in (
        (left, 0.012, left + 0.05, 2.33),
        (right - 0.05, 0.012, right, 2.33),
        (left + 0.05, 0.012, right - 0.05, 0.07),
        (left + 0.05, 2.27, right - 0.05, 2.33),
    ):
        box(bar[0], y - 0.016, bar[1], bar[2], y + 0.016, bar[3], "frame", 0.003, 1)
    box(left + 0.05, y - 0.003, 0.07, right - 0.05, y + 0.003, 2.27, "glass", 0, smooth=0)
    add_collider(left, y - 0.03, right, y + 0.03)


def railing_and_louvres():
    y = plan_y(210)
    x0, x1 = plan_x(301), plan_x(541)
    box(x0, y - 0.025, 1.16, x1, y + 0.025, 1.2, "frame")
    box(x0, y - 0.02, 0.06, x1, y + 0.02, 0.09, "frame")
    count = 17
    for i in range(1, count):
        x = x0 + (x1 - x0) * i / count
        box(x - 0.007, y - 0.007, 0.09, x + 0.007, y + 0.007, 1.16, "frame", 0, 1)
    add_collider(x0, y - 0.06, x1, y + 0.06)
    for i in range(22):
        box(
            plan_x(561),
            plan_y(214),
            0.1 + i * 0.12,
            plan_x(719),
            plan_y(214) + 0.02,
            0.17 + i * 0.12,
            "frame",
            0.003,
            1,
        )
    for i in range(8):
        box(
            plan_x(561) - 0.012,
            plan_y(304) + i * 0.075,
            0,
            plan_x(561),
            plan_y(304) + i * 0.075 + 0.045,
            2.8,
            "frame",
            0.003,
            1,
        )


def _casing(front, y0, y1, z):
    back, top = UNIT_BACK, z + UNIT_HEIGHT
    box(front, y0, z + 0.012, back, y1, top - 0.012, "acbody", 0.012, 3)
    box(front - 0.005, y0 - 0.004, top - 0.03, back + 0.004, y1 + 0.004, top, "acbody", 0.006, 3)
    box(front + 0.004, y0 + 0.006, z, back - 0.004, y1 - 0.006, z + 0.02, "acbase", 0.003)
    for y in (y0 + 0.09, y1 - 0.09):
        box(
            front - 0.012, y - 0.025, z - 0.012, back + 0.012, y + 0.025, z + 0.004, "acbase", 0.003
        )
    fins = 20
    for i in range(fins):
        y = y0 + 0.05 + (UNIT_WIDTH - 0.14) * i / (fins - 1)
        box(back - 0.001, y, z + 0.05, back + 0.003, y + 0.01, top - 0.05, "acdark", 0)


def _fan(facing):
    """`facing` gives the position and direction of the fan, some distance in front of the unit."""
    radius, front = FAN_RADIUS, facing(0)
    revolve(
        [
            (radius - 0.012, -0.002),
            (radius + 0.016, -0.002),
            (radius + 0.012, 0.01),
            (radius, 0.016),
            (radius - 0.01, 0.012),
        ],
        (0, 0, 0),
        "acbody",
        56,
        rotation=front,
    )
    revolve(
        [(0, 0), (radius - 0.004, 0), (radius - 0.004, 0.0015), (0, 0.0015)],
        (0, 0, 0),
        "acdark",
        48,
        rotation=front,
    )
    for blade in range(3):
        mesh = bmesh.new()
        rows = []
        for i in range(9):
            t = i / 8
            r = 0.045 + (radius - 0.062) * t
            row = []
            for j in range(9):
                u = j / 8
                angle = blade * 2 * pi / 3 + 0.55 * t + (0.55 + 0.75 * t) * u
                row.append(
                    mesh.verts.new(
                        (
                            r * math.cos(angle),
                            r * math.sin(angle),
                            0.003 + 0.01 * (1 - u) + 0.002 * math.sin(pi * u),
                        )
                    )
                )
            rows.append(row)
        for inner, outer in itertools.pairwise(rows):
            for j in range(8):
                mesh.faces.new((inner[j], outer[j], outer[j + 1], inner[j + 1]))
        add_mesh(mesh, "acblade", smooth=60, rotation=front)
    revolve(
        [(0, 0.016), (0.03, 0.015), (0.046, 0.008), (0.048, 0.002), (0, 0.002)],
        (0, 0, 0),
        "acblade",
        28,
        rotation=front,
    )
    revolve(
        [(0, 0.0055), (0.026, 0.005), (0.034, 0.001), (0.034, 0), (0, 0)],
        (0, 0, 0),
        "acbody",
        28,
        rotation=facing(0.02),
    )


def _grille(front, centre_y, centre_z):
    radius, x = FAN_RADIUS, front - 0.021

    def point(depth, distance, angle):
        return (depth, centre_y + distance * math.cos(angle), centre_z + distance * math.sin(angle))

    for i in range(1, 12):
        r = 0.034 + (radius - 0.03) * i / 11
        tube(
            [point(x - 0.004 * (1 - (r / radius) ** 2), r, 2 * pi * j / 40) for j in range(41)],
            0.0016,
            "acwire",
            4,
        )
    for i in range(12):
        angle = 2 * pi * i / 12 + 0.13
        tube(
            [
                point(x - 0.0035, 0.03, angle),
                point(x - 0.002, 0.13, angle),
                point(front - 0.014, radius + 0.004, angle),
            ],
            0.0022,
            "acwire",
            5,
        )


def _service_panel(front, y0, y1, z):
    seam, top = y0 + 0.505, z + UNIT_HEIGHT
    box(front - 0.0012, seam, z + 0.03, front + 0.001, seam + 0.0025, top - 0.035, "acdark", 0)
    for i in range(7):
        box(
            front - 0.0014,
            seam + 0.028,
            z + 0.36 + i * 0.018,
            front + 0.001,
            y1 - 0.024,
            z + 0.366 + i * 0.018,
            "acdark",
            0,
        )
    box(front - 0.0016, seam + 0.024, z + 0.2, front + 0.001, y1 - 0.022, z + 0.3, "white", 0)
    box(front - 0.002, seam + 0.03, z + 0.27, front, y1 - 0.028, z + 0.292, "acblue", 0)
    for i in range(4):
        box(
            front - 0.002,
            seam + 0.03,
            z + 0.212 + i * 0.013,
            front,
            y1 - 0.04 - 0.012 * (i % 2),
            z + 0.216 + i * 0.013,
            "acdark",
            0,
        )
    for y, height in (
        (seam + 0.012, z + 0.05),
        (y1 - 0.014, z + 0.05),
        (seam + 0.012, top - 0.05),
        (y1 - 0.014, top - 0.05),
    ):
        cylinder(
            0,
            0,
            0,
            0.0025,
            0.0042,
            "steel",
            10,
            rotation=Matrix.Translation((front, y, height)) @ Matrix.Rotation(-pi / 2, 4, "Y"),
        )


def _outdoor_unit(z):
    front = UNIT_BACK - UNIT_DEPTH
    y0, y1 = UNIT_Y - UNIT_WIDTH / 2, UNIT_Y + UNIT_WIDTH / 2
    fan_y, fan_z = y0 + 0.255, z + 0.272

    def facing(distance):
        return Matrix.Translation((front - distance, fan_y, fan_z)) @ Matrix.Rotation(
            -pi / 2, 4, "Y"
        )

    _casing(front, y0, y1, z)
    _fan(facing)
    _grille(front, fan_y, fan_z)
    _service_panel(front, y0, y1, z)


def _brackets():
    wall, back, centre = WALL, UNIT_BACK, UNIT_Y
    for y in (centre - 0.24, centre + 0.24):
        box(back - 0.3, y - 0.045, 0, back + 0.03, y + 0.045, 0.045, "acrubber", 0.006)
        box(back - 0.27, y - 0.03, 0.045, back, y + 0.03, 0.073, "acrubber", 0.004)
    for z in (bottom - 0.012 for bottom in UNIT_BOTTOMS[1:]):
        for y in (centre - 0.24, centre + 0.24):
            box(back - 0.31, y - 0.02, z - 0.04, wall, y + 0.02, z - 0.036, "steel", 0.001)
            box(back - 0.31, y - 0.02, z - 0.04, wall, y - 0.016, z, "steel", 0.001)
            box(back - 0.31, y - 0.02, z - 0.004, wall, y + 0.022, z, "steel", 0.001)
            box(wall - 0.005, y - 0.022, z - 0.3, wall, y + 0.022, z + 0.02, "steel", 0.001)
            tube([(wall - 0.006, y, z - 0.25), (back - 0.12, y, z - 0.03)], 0.011, "steel", 10)
            for height in (z - 0.25, z - 0.12):
                cylinder(
                    0,
                    0,
                    0,
                    0.007,
                    0.01,
                    "steel",
                    6,
                    rotation=Matrix.Translation((wall - 0.005, y, height))
                    @ Matrix.Rotation(-pi / 2, 4, "Y"),
                )
            for x in (back - 0.24, back - 0.03):
                cylinder(x, y, z, z + 0.022, 0.008, "steel", 8)


def _pipes():
    wall, back, centre, south, bottoms = WALL, UNIT_BACK, UNIT_Y, SOUTH, UNIT_BOTTOMS
    trunk = wall - 0.045
    box(wall - 0.075, south + 0.02, 0.62, wall - 0.001, south + 0.095, 2.8, "white", 0.006)
    for bottom in bottoms:
        height = bottom + 0.13
        for pipe, (rise, radius) in enumerate(((0, 0.013), (0.055, 0.01))):
            tube(
                [
                    (back - 0.03, centre - 0.329, height + rise),
                    (back + 0.005, centre - 0.337 + 0.004 * pipe, height + rise + 0.01),
                    (back + 0.045, south + 0.05, height + rise + 0.05),
                    (trunk, south + 0.055, height + rise + 0.16),
                    (trunk, south + 0.055, max(0.64, height + rise + 0.26)),
                ],
                radius,
                "acpipe",
                10,
            )
            cylinder(
                back - 0.045,
                centre - 0.331,
                height + rise - 0.012,
                height + rise + 0.012,
                0.012,
                "gold",
                8,
            )
    for pipe, bottom in enumerate(bottoms[1:]):
        tube(
            [
                (back - 0.14, centre + 0.1, bottom - 0.005),
                (back - 0.14, centre + 0.1, bottom - 0.05),
                (back - 0.05, centre + 0.2, bottom - 0.07),
                (wall - 0.03, centre + 0.3 - 0.02 * pipe, bottom - 0.1),
                (wall - 0.03, centre + 0.3 - 0.02 * pipe, 0.06),
                (wall - 0.07, centre + 0.28 - 0.02 * pipe, 0.012),
            ],
            0.008,
            "acpipe",
            8,
        )


def outdoor_units():
    _brackets()
    for bottom in UNIT_BOTTOMS:
        _outdoor_unit(bottom)
    _pipes()
    add_collider(plan_x(561) - 0.02, plan_y(304), plan_x(719), plan_y(220))
