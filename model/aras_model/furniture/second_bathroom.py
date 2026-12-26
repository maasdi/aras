"""The second bathroom, which both designs share."""

import math
from math import pi

from mathutils import Matrix

from ..geometry import box, cylinder, extrude, loft, path_through, revolve, rounded_rect, tube
from ..plan import plan_x, plan_y
from ..scene import add_collider, strip_light
from .main_bathroom import toilet

EAST = plan_x(1057)
SHOWER_WALL = plan_x(1030)
SHOWER_SCREEN = plan_y(1065)
HANDLE = plan_x(1043)
TOILET_Y = plan_y(1016)
BASIN_Y0 = plan_y(941)
BASIN_Y1 = BASIN_Y0 + 0.50
BASIN_Y = BASIN_Y0 + 0.25


def _vanity():
    y0, y1 = plan_y(948), plan_y(863)
    box(EAST - 0.48, y0, 0.76, EAST, y1, 0.85, "granite", 0.003)
    add_collider(EAST - 0.48, y0, EAST, y1)
    box(EAST - 0.46, y0 + 0.01, 0.47, EAST, y1, 0.49, "oaklight", 0.002)
    box(EAST - 0.46, y0 + 0.01, 0.49, EAST - 0.44, y1, 0.535, "oaklight", 0.002)
    box(EAST - 0.44, y0 + 0.01, 0.49, EAST, y0 + 0.03, 0.535, "oaklight", 0.002)


def _basin():
    x0, x1 = EAST - 0.43, EAST - 0.02

    def outline(inset, back_inset=0, radius=0.03):
        return rounded_rect(
            x0 + inset, BASIN_Y0 + inset, x1 - inset - back_inset, BASIN_Y1 - inset, radius
        )

    loft(
        [
            (outline(0.035), 0.85),
            (outline(0.012), 0.93),
            (outline(0), 0.985),
            (outline(0), 1.0),
            (outline(0.004), 1.004),
            (outline(0.014, 0.085), 1.004),
            (outline(0.02, 0.087, 0.028), 0.998),
            (outline(0.055, 0.1, 0.03), 0.93),
            (outline(0.085, 0.11, 0.03), 0.905),
        ],
        "ceramic",
        smooth=35,
    )
    cylinder((x0 + x1) / 2 - 0.03, BASIN_Y, 0.905, 0.909, 0.022, "chrome", 20)
    tap = EAST - 0.065
    box(
        tap - 0.022, BASIN_Y - 0.022, 1.004, tap + 0.022, BASIN_Y + 0.022, 1.115, "chrome", 0.008, 3
    )
    box(tap - 0.15, BASIN_Y - 0.016, 1.085, tap, BASIN_Y + 0.016, 1.107, "chrome", 0.006, 3)
    box(tap - 0.03, BASIN_Y - 0.008, 1.118, tap + 0.055, BASIN_Y + 0.008, 1.13, "chrome", 0.004)


def _mirror():
    y0, y1 = plan_y(1062), plan_y(865)
    box(EAST - 0.045, y0, 1.16, EAST - 0.02, y1, 2.14, "black", 0.002)
    box(EAST - 0.0465, y0 + 0.014, 1.174, EAST - 0.045, y1 - 0.014, 2.126, "mirror", 0, smooth=0)
    for z, turn in ((1.155, (0, 0, pi / 2)), (2.145, (pi, 0, pi / 2))):
        strip_light(
            (EAST - 0.022, (y0 + y1) / 2, z),
            y1 - y0 - 0.06,
            15 * (y1 - y0),
            rotation=turn,
            color=(1, 0.84, 0.62),
        )


def _toilet_and_spray():
    toilet(EAST, TOILET_Y, pi / 2)
    add_collider(EAST - 0.68, TOILET_Y - 0.2, EAST, TOILET_Y + 0.2)
    y = TOILET_Y + 0.27
    box(EAST - 0.012, y - 0.025, 0.6, EAST, y + 0.025, 0.65, "chrome", 0.004)
    tube([(EAST - 0.03, y, 0.56), (EAST - 0.03, y, 0.68)], 0.011, "chrome", 12)
    tube([(EAST - 0.03, y, 0.68), (EAST - 0.075, y, 0.7)], 0.013, "chrome", 12)
    tube(
        [(EAST - 0.03, y, 0.56)]
        + [
            (
                EAST - 0.03 - 0.02 * math.sin(t),
                y - 0.05 + 0.05 * math.cos(t),
                0.56 - 0.22 * math.sin(t),
            )
            for t in (0.5, 1, 1.57, 2.1, 2.7, 3.1)
        ]
        + [(EAST - 0.012, y - 0.1, 0.6)],
        0.005,
        "chrome",
    )


def _shower_screen():
    box(
        HANDLE - 0.065,
        SHOWER_SCREEN,
        0.93,
        HANDLE - 0.035,
        SHOWER_SCREEN + 0.008,
        0.96,
        "chrome",
        0.003,
    )
    tube(
        [
            (HANDLE - 0.05, SHOWER_SCREEN + 0.004, 0.945),
            (HANDLE - 0.05, SHOWER_SCREEN + 0.06, 0.945),
            (HANDLE + 0.09, SHOWER_SCREEN + 0.06, 0.945),
        ],
        0.008,
        "chrome",
        10,
    )
    box(
        plan_x(958),
        SHOWER_SCREEN - 0.005,
        0.004,
        SHOWER_WALL,
        SHOWER_SCREEN + 0.005,
        2.12,
        "glass",
        0,
        smooth=0,
    )
    add_collider(plan_x(958), SHOWER_SCREEN - 0.03, EAST, SHOWER_SCREEN + 0.03)
    for z in (0.45, 1.7):
        box(
            SHOWER_WALL - 0.035,
            SHOWER_SCREEN - 0.011,
            z,
            SHOWER_WALL,
            SHOWER_SCREEN + 0.011,
            z + 0.05,
            "chrome",
            0.003,
        )


def _shower_heater(y):
    extrude(
        [
            (px, y + py)
            for px, py in rounded_rect(SHOWER_WALL - 0.095, -0.1, SHOWER_WALL, 0.1, 0.035)
        ],
        1.34,
        1.74,
        "black",
        0.02,
        4,
    )
    revolve(
        [(0, 0.006), (0.03, 0.006), (0.032, 0)],
        (0, 0, 0),
        "steel",
        24,
        rotation=Matrix.Translation((SHOWER_WALL - 0.095, y, 1.45))
        @ Matrix.Rotation(-pi / 2, 4, "Y"),
    )
    box(SHOWER_WALL - 0.0965, y - 0.035, 1.66, SHOWER_WALL - 0.094, y + 0.035, 1.675, "steel", 0)


def _shower_rail(y, x):
    tube([(x, y, 1.2), (x, y, 1.92)], 0.011, "black", 14)
    for z in (1.21, 1.9):
        box(
            SHOWER_WALL - 0.066,
            y - 0.017,
            z - 0.02,
            SHOWER_WALL,
            y + 0.017,
            z + 0.02,
            "black",
            0.005,
        )
    box(x - 0.03, y - 0.022, 1.7, x + 0.02, y + 0.022, 1.76, "black", 0.006)
    tube([(x - 0.02, y, 1.66), (x - 0.055, y, 1.74), (x - 0.17, y, 1.86)], 0.013, "black", 14)
    revolve(
        [(0, 0.014), (0.04, 0.012), (0.056, 0.002), (0.056, -0.008), (0, -0.008)],
        (0, 0, 0),
        "black",
        28,
        rotation=Matrix.Translation((x - 0.185, y, 1.868)) @ Matrix.Rotation(-0.75, 4, "Y"),
    )


def _shower_hose(heater_y, rail_y, x):
    wall = SHOWER_WALL
    points = [
        (wall - 0.05, heater_y - 0.03, 1.34),
        (wall - 0.06, heater_y - 0.04, 1.15),
        (wall - 0.08, heater_y - 0.09, 0.98),
        (wall - 0.085, (heater_y + rail_y) / 2, 0.93),
        (wall - 0.085, rail_y + 0.06, 1.0),
        (wall - 0.085, rail_y + 0.01, 1.25),
        (wall - 0.08, rail_y, 1.5),
        (x - 0.02, rail_y, 1.66),
    ]
    tube(path_through(points), 0.0065, "black", 10)
    y = heater_y + 0.03
    tube([(wall, y, 0.92), (wall - 0.05, y, 0.92)], 0.014, "chrome", 14)
    box(wall - 0.075, y - 0.018, 0.905, wall - 0.05, y + 0.018, 0.935, "chrome", 0.006)
    tube([(wall - 0.03, y, 0.93), (wall - 0.04, y, 1.34)], 0.005, "chrome")


def _drain_and_hatch():
    x, y = plan_x(1005), SHOWER_SCREEN - 0.24
    extrude(rounded_rect(x - 0.06, y - 0.06, x + 0.06, y + 0.06, 0.004), 0, 0.003, "steel", 0)
    extrude(
        rounded_rect(x - 0.052, y - 0.052, x + 0.052, y + 0.052, 0.004),
        0.003,
        0.0036,
        "bathfloor",
        0,
    )
    x0, x1, y0, y1 = plan_x(975), plan_x(1050), plan_y(955), plan_y(885)
    for edge in (
        (x0, y0, x1, y0 + 0.004),
        (x0, y1 - 0.004, x1, y1),
        (x0, y0, x0 + 0.004, y1),
        (x1 - 0.004, y0, x1, y1),
    ):
        box(edge[0], edge[1], 2.498, edge[2], edge[3], 2.5, "steel", 0)


def second_bathroom():
    _vanity()
    _basin()
    _mirror()
    _toilet_and_spray()
    _shower_screen()
    heater_y, rail_y, rail_x = SHOWER_SCREEN - 0.2, SHOWER_SCREEN - 0.5, SHOWER_WALL - 0.055
    _shower_heater(heater_y)
    _shower_rail(rail_y, rail_x)
    _shower_hose(heater_y, rail_y, rail_x)
    _drain_and_hatch()


def second_bathroom_dressing():
    x, y = EAST - 0.065, BASIN_Y - 0.13
    revolve(
        [
            (0, 0),
            (0.029, 0),
            (0.031, 0.01),
            (0.031, 0.1),
            (0.012, 0.122),
            (0.012, 0.135),
            (0, 0.135),
        ],
        (x, y, 1.004),
        "white",
        24,
    )
    tube([(x, y, 1.135), (x, y, 1.165), (x - 0.045, y, 1.163)], 0.006, "white", 10)
    for q in (0.13, 0.215):
        a, b, d = EAST - 0.105, BASIN_Y + q, 0.076
        box(a, b, 1.004, a + d, b + d, 1.095, "khaki", 0.004, 3)
    revolve(
        [(0, 0), (0.028, 0.0), (0.032, 0.018), (0.02, 0.034), (0, 0.038)],
        (EAST - 0.067, BASIN_Y + 0.168, 1.092),
        "towel",
        16,
    )
    extrude(
        rounded_rect(EAST - 0.6, TOILET_Y - 0.15, EAST - 0.3, TOILET_Y + 0.15, 0.03),
        0.44,
        0.472,
        "towel",
        0.012,
        3,
    )
    extrude(
        rounded_rect(EAST - 0.595, TOILET_Y - 0.145, EAST - 0.31, TOILET_Y + 0.14, 0.03),
        0.47,
        0.498,
        "towel",
        0.012,
        3,
    )
    tube([(HANDLE + q, SHOWER_SCREEN + 0.06, 0.945) for q in (-0.035, 0.065)], 0.045, "white", 24)
