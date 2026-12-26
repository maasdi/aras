"""The wall beside the main door and the shoe cabinet."""

import math
from math import pi

from mathutils import Matrix

from ..geometry import add_mesh, box, extrude, extruded_mesh, revolve, rounded_rect
from ..plan import plan_x, plan_y
from ..scene import add_collider, point_light
from .decor import branches, wall_panel

WEST = plan_x(301)
DOOR_WALL = plan_y(1408)
PANEL_TOP = 2.88
KICK_HEIGHT = 0.09
CUT_HEIGHTS = (2.505, 2.515)


def _door_wall(kick=0):
    """Panels around the main door; `kick` is the height of the dark strip at the floor."""
    left, right, east, depth = plan_x(320) - 0.05, plan_x(450) + 0.05, plan_x(514), 0.014
    turn = Matrix(((-1, 0, 0, 0), (0, 0, 1, DOOR_WALL), (0, 1, 0, 0), (0, 0, 0, 1)))
    outline = (
        (WEST, kick),
        (left, kick),
        (left, 2.2),
        (right, 2.2),
        (right, kick),
        (east, kick),
        (east, PANEL_TOP),
        (WEST, PANEL_TOP),
    )
    add_mesh(extruded_mesh([(-x, z) for x, z in outline], 0, depth, 0), "cream", rotation=turn)
    if kick:
        for x0, x1 in ((WEST, left), (right, east)):
            box(x0, DOOR_WALL, 0, x1, DOOR_WALL + depth, kick, "kick", 0)
    box(WEST, DOOR_WALL, CUT_HEIGHTS[0], east, DOOR_WALL + depth, CUT_HEIGHTS[1], "cap", 0)


def _column_outline(top, bottom, top_radius, bottom_radius, depth):
    north, south = plan_y(top), plan_y(bottom)

    def corner(radius, y, start):
        return [
            (
                WEST + depth - radius + radius * math.cos(start + pi / 2 * i / 8),
                y + radius * math.sin(start + pi / 2 * i / 8),
            )
            for i in range(9)
        ]

    return [
        (WEST, south),
        *corner(bottom_radius, south + bottom_radius, -pi / 2),
        *corner(top_radius, north - top_radius, 0),
        (WEST, north),
    ]


def show_unit_wall():
    depth, thin = 0.11, 0.024
    start, bend, flat = plan_y(703), plan_y(768), plan_y(805)
    swell = (
        [(WEST, start), (WEST + depth - 0.004, start), (WEST + depth, start - 0.004)]
        + [
            (
                WEST + thin + (depth - thin) * (1 + math.cos(pi * i / 20)) / 2,
                bend + (flat - bend) * i / 20,
            )
            for i in range(21)
        ]
        + [(WEST + thin, DOOR_WALL), (WEST, DOOR_WALL)]
    )
    box(WEST, plan_y(706), 0, WEST + 0.002, plan_y(697), PANEL_TOP, "black", 0)
    for outline in (
        swell,
        _column_outline(626, 702.2, 0.05, 0.004, depth),
        _column_outline(352, 418, 0.004, 0.05, depth),
    ):
        extrude(outline, 0, KICK_HEIGHT, "kick", 0, smooth=50)
        extrude(outline, KICK_HEIGHT, PANEL_TOP, "cream", 0, smooth=50)
        extrude(outline, *CUT_HEIGHTS, "cap", 0)
    _door_wall(KICK_HEIGHT)
    box(WEST, plan_y(626), 0, WEST + 0.037, plan_y(418), KICK_HEIGHT, "kick", 0.001)
    add_collider(WEST, flat, WEST + depth + 0.01, plan_y(352))
    box(WEST, plan_y(626), 0, WEST + 0.035, plan_y(418), PANEL_TOP, "oak", 0.002)
    add_collider(WEST, plan_y(1330), WEST + 0.1, plan_y(352))


def walnut_wall():
    y0, y1 = plan_y(1416), plan_y(352)
    box(WEST, y0, 0, WEST + 0.002, y1, PANEL_TOP, "bronze", 0)
    outline = [
        (x + 0.007 * (y < y0 + 0.06), y)
        for x, y in rounded_rect(WEST - 0.1, y0, WEST + 0.09, y1, 0.05)
    ]
    extrude([(max(x, WEST), y) for x, y in outline], 0, PANEL_TOP, "cream", 0, smooth=50)
    _door_wall()
    for top, bottom in (
        (352, 418),
        (626, 700),
        (703, 900),
        (903, 1100),
        (1103, 1330),
        (1330, 1408),
    ):
        box(
            WEST,
            plan_y(bottom),
            CUT_HEIGHTS[0],
            WEST + 0.085,
            plan_y(top),
            CUT_HEIGHTS[1],
            "cap",
            0,
        )
    add_collider(WEST, plan_y(1330), WEST + 0.1, plan_y(352))


def _shoe_cabinet(wall, y0, y1, front, height):
    material = "smokedoak"
    box(wall + 0.02, y0 + 0.05, 0, front - 0.05, y1 - 0.05, 0.1, "black", 0.002)
    box(wall, y0, 0.1, front - 0.018, y1, height - 0.022, material, 0.004)
    width = (y1 - y0 - 0.02) / 4
    for i in range(4):
        box(
            front - 0.017,
            y0 + 0.01 + i * width + 0.002,
            0.112,
            front,
            y0 + 0.01 + (i + 1) * width - 0.002,
            height - 0.026,
            material,
            0.0015,
            1,
        )
    box(wall, y0, height - 0.022, front + 0.002, y1, height, material, 0.002)
    add_collider(wall - 0.1, y0, front, y1)


def _entry_mirror(wall):
    y0, y1, z0, z1, rim = 2.08, 3.18, 1.0, 2.02, 0.014
    wall_panel(
        rounded_rect(y0 - rim, z0 - rim, y1 + rim, z1 + rim, 0.15 + rim, 12),
        wall,
        1,
        0,
        0.026,
        "black",
        0.003,
    )
    wall_panel(rounded_rect(y0, z0, y1, z1, 0.15, 12), wall, 1, 0.026, 0.03, "mirror", 0, smooth=0)


def shoe_cabinet():
    wall = WEST + 0.092
    y0, y1, height = 1.84, 3.36, 0.82
    _shoe_cabinet(wall, y0, y1, wall + 0.34, height)
    _entry_mirror(wall)
    x = wall + 0.17
    lamp = y0 + 0.22
    revolve(
        [(0, 0), (0.075, 0), (0.075, 0.012), (0.01, 0.018), (0.01, 0.3), (0, 0.3)],
        (x, lamp, height),
        "gold",
        28,
    )
    revolve(
        [
            (0, 0.43),
            (0.05, 0.425),
            (0.1, 0.39),
            (0.13, 0.33),
            (0.135, 0.29),
            (0.127, 0.29),
            (0.095, 0.375),
            (0, 0.41),
        ],
        (x, lamp, height),
        "cream",
        36,
    )
    revolve([(0, 0.3), (0.025, 0.31), (0.03, 0.345), (0, 0.37)], (x, lamp, height), "lampshade", 16)
    point_light((x, lamp, height + 0.285), 0.04, 7, (1, 0.74, 0.46))
    revolve(
        [(0, 0), (0.036, 0), (0.036, 0.085), (0, 0.02)],
        (x + 0.03, lamp + 0.25, height),
        "amberd",
        22,
    )
    revolve(
        [(0, 0), (0.028, 0), (0.028, 0.045), (0, 0.045)],
        (x + 0.03, lamp + 0.25, height + 0.004),
        "lampshade",
        16,
    )
    y = lamp + 0.53
    revolve(
        [
            (0, 0),
            (0.045, 0),
            (0.095, 0.04),
            (0.112, 0.062),
            (0.103, 0.062),
            (0.05, 0.016),
            (0, 0.014),
        ],
        (x, y, height),
        "walnutw",
        34,
    )
    for i in range(5):
        angle = i * 1.3
        revolve(
            [(0.028 * math.sin(pi * j / 8), -0.028 * math.cos(pi * j / 8)) for j in range(9)],
            (x + 0.045 * math.cos(angle), y + 0.045 * math.sin(angle), height + 0.055),
            "umber" if i % 2 else "taupe",
            14,
        )
    y = lamp + 0.86
    extrude(
        rounded_rect(x - 0.1, y - 0.13, x + 0.09, y + 0.13, 0.004),
        height,
        height + 0.026,
        "book",
        0.002,
    )
    extrude(
        rounded_rect(x - 0.09, y - 0.12, x + 0.08, y + 0.12, 0.004),
        height + 0.026,
        height + 0.05,
        "canvas",
        0.002,
    )
    box(x - 0.06, y - 0.085, height + 0.05, x + 0.05, y + 0.085, height + 0.075, "walnutw", 0.004)
    y = y1 - 0.17
    revolve(
        [(0, 0), (0.05, 0), (0.052, 0.27), (0.046, 0.27), (0.044, 0.02), (0, 0.015)],
        (x - 0.02, y, height),
        "amberd",
        28,
    )
    branches(x + 0.01, y - 0.01, height + 0.22, 0.34, 8, 0.15, 0.05, 30)
