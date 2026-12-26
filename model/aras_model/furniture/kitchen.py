"""Kitchen units, the island or bar, and what stands on the counters."""

import itertools
import math
import random
from math import pi

from mathutils import Matrix

from ..geometry import (
    box,
    cylinder,
    extrude,
    foliage,
    revolve,
    rounded_profile,
    rounded_rect,
    sweep,
    tube,
)
from ..plan import plan_x, plan_y
from ..scene import add_collider, home, point_light, strip_light
from .decor import branches, bulb, low_plant, seat_placement

BACK = plan_y(1499)
FRONT = plan_y(1405)
SIDE_FRONT = plan_x(845)
SIDE_BACK = plan_x(935)
SIDE_END = plan_y(1200)
FRIDGE_WALL = plan_x(605)
WINDOW_WALL = plan_x(896)
GAP = 0.004
CLEANING_CUPBOARD_WIDTH = 0.418
BAR = (683, 839, 1117, 1198)


def _units_start():
    return FRIDGE_WALL + (CLEANING_CUPBOARD_WIDTH if home.is_walnut else 0)


def _cabinet_fronts(edges, heights, y):
    for x0, x1 in itertools.pairwise(edges):
        for z0, z1 in heights:
            box(
                x0 + GAP / 2,
                y,
                z0 + GAP / 2,
                x1 - GAP / 2,
                y + 0.02,
                z1 - GAP / 2,
                "creamgloss",
                0.0015,
                1,
            )
            if home.is_walnut:
                _handle(x0, x1, y, z0, z1)


def _handle(x0, x1, y, z0, z1):
    if z1 - z0 < 0.3:
        middle = (x0 + x1) / 2
        box(
            middle - 0.09,
            y + 0.035,
            z1 - 0.055,
            middle + 0.09,
            y + 0.045,
            z1 - 0.045,
            "gold",
            0.002,
        )
        return
    bottom = z1 - 0.24 if z0 < 1 else z0 + 0.05
    box(x1 - 0.05, y + 0.035, bottom, x1 - 0.04, y + 0.045, bottom + 0.19, "gold", 0.002)


def _lower_cabinets():
    west, south = _units_start(), plan_y(1203)
    box(west, BACK, 0.09, SIDE_BACK, FRONT - 0.02, 0.86, "creamgloss", 0.002, 1)
    box(SIDE_FRONT + 0.02, FRONT - 0.02, 0.09, SIDE_BACK, south, 0.86, "creamgloss", 0.002, 1)
    box(west, BACK, 0, SIDE_BACK, FRONT - 0.07, 0.09, "black", 0)
    box(SIDE_FRONT + 0.07, FRONT - 0.07, 0, SIDE_BACK, south, 0.09, "black", 0)
    add_collider(plan_x(514), BACK, SIDE_BACK, FRONT)
    add_collider(SIDE_FRONT, FRONT, SIDE_BACK, SIDE_END)
    for edges, heights in (
        ((west, plan_x(690)), [(0.09, 0.84)]),
        ((plan_x(690), plan_x(780)), [(0.09, 0.33), (0.345, 0.58), (0.595, 0.84)]),
        ((plan_x(780), SIDE_FRONT), [(0.09, 0.84)]),
    ):
        _cabinet_fronts(edges, heights, FRONT - 0.02)
    edges = [FRONT, plan_y(1340), plan_y(1280)]
    for y0, y1 in itertools.pairwise(edges):
        box(
            SIDE_FRONT,
            y0 + GAP / 2,
            0.09,
            SIDE_FRONT + 0.02,
            y1 - GAP / 2,
            0.84,
            "creamgloss",
            0.0015,
            1,
        )
        if home.is_walnut:
            box(
                SIDE_FRONT - 0.025,
                y1 - 0.06,
                0.6,
                SIDE_FRONT - 0.015,
                y1 - 0.05,
                0.79,
                "gold",
                0.002,
            )


def _oven():
    x0, x1 = plan_x(692), plan_x(778)
    box(x0, FRONT, 0.13, x1, FRONT + 0.012, 0.8, "blackgloss", 0.004)
    box(x0 + 0.05, FRONT + 0.04, 0.655, x1 - 0.05, FRONT + 0.055, 0.67, "steel", 0.004)
    for knob in (0.15, 0.33, 0.51):
        box(
            x0 + knob - 0.015,
            FRONT + 0.012,
            0.725,
            x0 + knob + 0.015,
            FRONT + 0.03,
            0.755,
            "steel",
            0.006,
        )


def _washing_machine():
    y0, y1 = plan_y(1277), plan_y(1206)
    box(SIDE_FRONT + 0.005, y0, 0.03, SIDE_BACK, y1, 0.85, "white", 0.006)
    box(SIDE_FRONT - 0.004, y0 + 0.01, 0.73, SIDE_FRONT + 0.006, y1 - 0.01, 0.84, "steel", 0.002)
    y = (y0 + y1) / 2
    facing = Matrix.Rotation(-pi / 2, 4, "Y")
    for profile, material in (
        ([(0, 0), (0.19, 0), (0.2, 0.012), (0.175, 0.022), (0.15, 0.012)], "steel"),
        ([(0, 0), (0.15, 0), (0.15, 0.012), (0, 0.012)], "blackgloss"),
    ):
        revolve(profile, (SIDE_FRONT + 0.004, y, 0.42), material, 36, rotation=facing)
    revolve(
        [(0, 0.02), (0.022, 0.018), (0.022, 0)],
        (SIDE_FRONT - 0.004, y, 0.785),
        "chrome",
        20,
        rotation=facing,
    )


def _counters_and_sink():
    west = _units_start()
    box(west, BACK, 0.86, SIDE_BACK, FRONT + 0.012, 0.9, "quartz", 0.004)
    box(SIDE_FRONT - 0.012, FRONT + 0.012, 0.86, SIDE_BACK, SIDE_END, 0.9, "quartz", 0.004)
    box(west, BACK, 0.9, WINDOW_WALL, BACK + 0.008, 1.5, "quartz", 0)
    box(SIDE_BACK - 0.008, BACK, 0.9, SIDE_BACK, SIDE_END, 1.08, "quartz", 0)
    x, y = plan_x(884), plan_y(1340)
    extrude(rounded_rect(x - 0.17, y - 0.24, x + 0.17, y + 0.24, 0.03), 0.9, 0.9015, "steel", 0)
    extrude(
        rounded_rect(x - 0.155, y - 0.225, x + 0.155, y + 0.225, 0.03), 0.9015, 0.902, "black", 0
    )
    tap = x + 0.2
    tube(
        [(tap, y, 0.9), (tap, y, 1.18)]
        + [
            (tap - 0.09 * (1 - math.cos(t)), y, 1.18 + 0.09 * math.sin(t))
            for t in [pi * i / 10 for i in range(1, 11)]
        ]
        + [(x + 0.02, y, 1.12)],
        0.011,
        "chrome",
        10,
    )
    tube([(tap, y, 0.96), (tap, y - 0.07, 0.99)], 0.006, "chrome")


def _hob():
    x = plan_x(727)
    y = (FRONT + BACK) / 2
    extrude(
        rounded_rect(x - 0.38, y - 0.22, x + 0.38, y + 0.22, 0.015), 0.9, 0.908, "blackgloss", 0.002
    )
    for side in (-1, 1):
        revolve(
            [(0, 0.03), (0.03, 0.03), (0.045, 0.012), (0.06, 0.012), (0.06, 0)],
            (x + side * 0.2, y, 0.908),
            "black",
            24,
        )
        for arm in range(4):
            angle = arm * pi / 2 + pi / 4
            box(
                -0.012,
                0.035,
                0,
                0.012,
                0.12,
                0.035,
                "black",
                0.004,
                rotation=angle,
                position=(x + side * 0.2, y, 0.908),
            )
        revolve(
            [(0, 0.028), (0.018, 0.026), (0.02, 0)], (x + side * 0.06, y + 0.17, 0.908), "steel", 16
        )


def _glass_shelf(x0, x1):
    box(x0, BACK, 1.48, x1, BACK + 0.34, 1.5, "oaklight", 0.002)
    box(x0, BACK, 1.76, x1, BACK + 0.03, 1.775, "led", 0)
    for i in range(3):
        revolve(
            [
                (0, 0.002),
                (0.02, 0),
                (0.02, 0.003),
                (0.004, 0.01),
                (0.004, 0.06),
                (0.028, 0.09),
                (0.03, 0.14),
            ],
            (x0 + 0.08 + i * 0.075, BACK + 0.17, 1.5),
            "glassware",
            14,
        )


def _upper_cabinets():
    depth = BACK + 0.34
    panel = FRIDGE_WALL + 0.014
    box(plan_x(514), BACK, 1.92, plan_x(604), FRONT - 0.02, 2.5, "creamgloss", 0.002)
    _cabinet_fronts([plan_x(514), plan_x(559), plan_x(604)], [(1.92, 2.495)], FRONT - 0.02)
    box(plan_x(604), BACK, 0, panel, FRONT, 2.5, "creamgloss", 0.002)
    if home.is_walnut:
        cupboards = [(_units_start(), plan_x(690), 1.56, False)]
    else:
        cupboards = [(panel, plan_x(650), 1.78, True), (plan_x(650), plan_x(690), 1.56, False)]
    cupboards += [
        (plan_x(690), plan_x(764), 1.62, False),
        (plan_x(764), plan_x(830), 1.56, False),
        (plan_x(830), plan_x(896), 1.78, True),
    ]
    for x0, x1, bottom, has_glasses in cupboards:
        box(x0, BACK, bottom, x1, depth, 2.5, "creamgloss", 0.002, 1)
        box(
            x0 + GAP / 2,
            depth,
            bottom - 0.01,
            x1 - GAP / 2,
            depth + 0.02,
            2.495,
            "creamgloss",
            0.0015,
            1,
        )
        if has_glasses:
            _glass_shelf(x0, x1)
    box(
        plan_x(690) + 0.01, BACK, 1.56, plan_x(764) - 0.01, depth + 0.03, 1.615, "blackgloss", 0.004
    )
    light_start = plan_x(664 if home.is_walnut else 610)
    strip_light(
        ((light_start + plan_x(890)) / 2, BACK + 0.1, 1.55),
        plan_x(890) - light_start,
        14 * (plan_x(890) - light_start),
    )
    for x0, x1 in (
        (plan_x(662 if home.is_walnut else 650), plan_x(690)),
        (plan_x(764), plan_x(830)),
    ):
        box(x0, BACK + 0.02, 1.552, x1, BACK + 0.035, 1.56, "led", 0)


def _cleaning_cupboard():
    x0, x1 = FRIDGE_WALL + 0.016, FRIDGE_WALL + 0.416
    box(x0, BACK + 0.005, 0.09, x1, FRONT - 0.006, 2.5, "wcab", 0.001)
    box(x0, BACK + 0.005, 0, x1, FRONT - 0.05, 0.09, "black", 0)
    for z0, z1, handle, length in ((0.092, 1.888, 0.85, 0.42), (1.892, 2.495, 1.93, 0.19)):
        box(x0 + 0.002, FRONT - 0.004, z0, x1 - 0.002, FRONT + 0.016, z1, "wcab", 0.0015, 1)
        box(
            x1 - 0.05,
            FRONT + 0.031,
            handle,
            x1 - 0.04,
            FRONT + 0.041,
            handle + length,
            "gold",
            0.002,
        )


def _fridge():
    x0, x1 = plan_x(514) + 0.012, plan_x(604) - 0.005
    middle = (x0 + x1) / 2
    box(x0, BACK + 0.02, 0.03, x1, FRONT - 0.03, 1.88, "black", 0.004)
    for left, right, handle in (
        (x0, middle - 0.002, middle - 0.052),
        (middle + 0.002, x1, middle + 0.052),
    ):
        box(
            left,
            FRONT - 0.03,
            0.05,
            right,
            FRONT + 0.03,
            1.88,
            "steel" if home.is_walnut else "black",
            0.008,
            3,
        )
        if home.is_walnut:
            box(handle - 0.01, FRONT + 0.06, 0.6, handle + 0.01, FRONT + 0.08, 1.5, "steel", 0.006)
    if not home.is_walnut:
        box(middle + 0.02, FRONT + 0.03, 1.62, middle + 0.11, FRONT + 0.032, 1.78, "sticker", 0)


def _island():
    x0, x1, y0, y1 = plan_x(504), plan_x(757), plan_y(1291), SIDE_END
    box(x0, y0, 0, x1, y1, 0.86, "quartz", 0.003, collides=True)
    box(x0 - 0.01, y0 - 0.01, 0.86, x1 + 0.01, y1 + 0.01, 0.9, "quartz", 0.004)


def _roman_blind():
    x, y0, y1 = SIDE_BACK, plan_y(1392), plan_y(1222)
    for i in range(5):
        top = 2.315 - i * 0.045
        box(x - 0.05 - 0.008 * i, y0, top - 0.09, x - 0.02, y1, top, "linen", 0.018, 3)
    box(x - 0.045, y0, 2.3, x - 0.01, y1, 2.48, "linen", 0.006)


def kitchen_units():
    swaps = {"creamgloss": "wcab", "chrome": "black", "oaklight": "wcab"} if home.is_walnut else {}
    with home.kitchen_units():
        with home.materials(**swaps):
            _lower_cabinets()
            if home.is_walnut:
                _oven()
                _cleaning_cupboard()
            _washing_machine()
            _counters_and_sink()
            _hob()
            _upper_cabinets()
            _fridge()
        if not home.is_walnut:
            _island()
        _roman_blind()


def _bar_stool(x, wall_side):
    place_outline, place_point = seat_placement(x, wall_side + 0.2, pi)
    extrude(
        place_outline(rounded_rect(-0.21, -0.02, 0.21, 0.36, 0.15, 10)),
        0.6,
        0.665,
        "beige",
        0.028,
        5,
        smooth=70,
    )
    back = [
        (0.225 * math.sin(t), 0.12 - 0.16 * math.cos(t))
        for t in [-1.2 + 2.4 * i / 16 for i in range(17)]
    ]
    sweep(
        place_outline(back),
        lambda t: rounded_profile(
            0.05 * min(1, 0.55 + min(t, 1 - t) * 8),
            0.76,
            0.95 - 0.05 * abs(2 * t - 1) ** 2,
            0.024 * min(1, 0.55 + min(t, 1 - t) * 8),
            5,
        ),
        "beige",
        smooth=80,
    )
    rail = [
        (0.262 * math.sin(t), 0.115 - 0.2 * math.cos(t))
        for t in [-1.25 + 2.5 * i / 16 for i in range(17)]
    ]
    tube([place_point(a, b, 0.8) for a, b in rail], 0.012, "walnutw", 10)
    for side in (-1, 1):
        tube(
            [
                place_point(side * 0.215, -0.09, 0),
                place_point(side * 0.19, -0.02, 0.6),
                place_point(side * 0.195, -0.03, 0.8),
            ],
            0.015,
            "walnutw",
            10,
        )
        tube(
            [place_point(side * 0.215, 0.4, 0), place_point(side * 0.18, 0.33, 0.61)],
            0.015,
            "walnutw",
            10,
        )
        tube(
            [place_point(side * 0.207, -0.066, 0.22), place_point(side * 0.205, 0.376, 0.22)],
            0.01,
            "walnutw",
            8,
        )
    tube([place_point(-0.205, 0.376, 0.22), place_point(0.205, 0.376, 0.22)], 0.01, "walnutw", 8)
    tube([place_point(-0.2, -0.05, 0.32), place_point(0.2, -0.05, 0.32)], 0.01, "walnutw", 8)
    add_collider(x - 0.23, wall_side - 0.05, x + 0.23, wall_side + 0.29)


def _bar_lamp(x, y):
    revolve([(0, 0), (0.05, 0), (0.05, -0.025), (0, -0.025)], (x, y, 2.5), "black", 24)
    tube([(x, y, 2.48), (x, y, 1.93)], 0.003, "black", 6)
    revolve(
        [
            (0.0, 0.23),
            (0.03, 0.22),
            (0.035, 0.17),
            (0.07, 0.15),
            (0.125, 0.08),
            (0.14, 0.0),
            (0.134, 0.0),
            (0.118, 0.075),
            (0.065, 0.143),
            (0, 0.15),
        ],
        (x, y, 1.7),
        "dome",
        36,
    )
    revolve(
        [(0.133, 0.002), (0.117, 0.074), (0.064, 0.141), (0, 0.148)],
        (x, y, 1.698),
        "gold",
        36,
        flip=True,
    )
    bulb(x, y, 1.775, 0.035)
    point_light((x, y, 1.71), 0.04, 11, (1, 0.76, 0.48))


def _bar_cabinet(x0, x1, y0, y1):
    middle = x0 + 0.64
    box(x0, y0 + 0.035, 0.09, x1, y1, 0.86, "wcab", 0.003)
    count = 12
    width = (x1 - x0) / count
    for i in range(1, count):
        box(
            x0 + i * width - 0.002,
            y1 - 0.001,
            0.09,
            x0 + i * width + 0.002,
            y1 + 0.0015,
            0.86,
            "black",
            0,
        )
    box(x0 + 0.02, y0 + 0.08, 0, x1, y1 - 0.01, 0.09, "black", 0)
    for z0, z1 in ((0.095, 0.47), (0.475, 0.855)):
        box(x0 + 0.002, y0 + 0.015, z0, middle - 0.002, y0 + 0.035, z1, "wcab", 0.0015, 1)
        box(
            (x0 + middle) / 2 - 0.1,
            y0 - 0.005,
            z1 - 0.075,
            (x0 + middle) / 2 + 0.1,
            y0 + 0.005,
            z1 - 0.063,
            "gold",
            0.002,
        )
    box(middle + 0.002, y0 + 0.015, 0.095, x1 - 0.002, y0 + 0.035, 0.44, "wcab", 0.0015, 1)
    box(
        (middle + x1) / 2 - 0.09,
        y0 - 0.005,
        0.365,
        (middle + x1) / 2 + 0.09,
        y0 + 0.005,
        0.377,
        "gold",
        0.002,
    )
    box(middle + 0.004, y0 + 0.012, 0.46, x1 - 0.006, y0 + 0.036, 0.84, "steel", 0.004)
    box(middle + 0.03, y0 + 0.008, 0.5, x1 - 0.13, y0 + 0.013, 0.8, "blackgloss", 0.002)
    box(x1 - 0.115, y0 + 0.008, 0.5, x1 - 0.02, y0 + 0.013, 0.8, "black", 0.002)
    box(x1 - 0.105, y0 + 0.005, 0.74, x1 - 0.03, y0 + 0.009, 0.775, "screen", 0)
    box(x1 - 0.14, y0 - 0.01, 0.52, x1 - 0.125, y0 + 0.003, 0.78, "steel", 0.003)


def bar_table():
    x0, x1, y1, y0 = plan_x(BAR[0]), plan_x(BAR[1]) - 0.002, plan_y(BAR[2]), plan_y(BAR[3])
    box(x0, y0, 0.86, x1, y1, 0.9, "marble", 0.005, 2)
    _bar_cabinet(x0 + 0.03, x1, y0, y0 + 0.37)
    add_collider(x0, y0, x1, y1)
    for i in range(2):
        _bar_stool(x0 + 0.31 + 0.57 * i, y1)
    for part in (0.27, 0.73):
        _bar_lamp(x0 + (x1 - x0) * part, plan_y(1184))
    tray_x, tray_y = x0 + 0.3, (y0 + y1) / 2 - 0.02
    revolve(
        [(0, 0), (0.16, 0), (0.17, 0.02), (0.155, 0.012), (0, 0.01)],
        (tray_x, tray_y, 0.9),
        "darkwood",
        36,
    )
    revolve(
        [(0, 0), (0.04, 0), (0.075, 0.06), (0.07, 0.12), (0.04, 0.15), (0, 0.13)],
        (tray_x - 0.05, tray_y + 0.04, 0.91),
        "pot",
        26,
    )
    branches(tray_x - 0.05, tray_y + 0.04, 1.03, 0.22, 7, 0.15, 0.05, 30)
    for dx, dy, height in ((0.07, 0.05, 0.08), (0.09, -0.04, 0.055)):
        revolve(
            [(0, 0), (0.03, 0), (0.03, height), (0, height)],
            (tray_x + dx, tray_y + dy, 0.912),
            "ceramic",
            18,
        )


def _coffee_machine():
    x, y = plan_x(893), plan_y(1278)
    box(x - 0.13, y - 0.1, 0.9, x + 0.13, y + 0.1, 0.93, "black", 0.008)
    box(x + 0.03, y - 0.1, 0.93, x + 0.13, y + 0.1, 1.21, "black", 0.01)
    box(x - 0.11, y - 0.1, 1.15, x + 0.13, y + 0.1, 1.23, "steel", 0.01)
    revolve(
        [(0, 0), (0.055, 0), (0.065, 0.06), (0.05, 0.12), (0.045, 0.125), (0, 0.12)],
        (x - 0.045, y, 0.935),
        "smoke",
        24,
    )


def _spice_rack():
    x, y = plan_x(864), BACK + 0.09
    box(x - 0.07, y - 0.04, 0.9, x + 0.07, y + 0.04, 0.912, "walnutw", 0.002)
    box(x - 0.07, y - 0.04, 1.0, x + 0.07, y + 0.04, 1.01, "walnutw", 0.002)
    for side in (-0.07, 0.066):
        box(x + side, y - 0.04, 0.9, x + side + 0.004, y + 0.04, 1.12, "walnutw", 0.001)
    for z in (0.912, 1.01):
        for i, spice in enumerate(("ochre", "rust", "stem")):
            jar_x = x - 0.043 + 0.043 * i
            cylinder(jar_x, y, z, z + 0.055, 0.017, spice, 14)
            cylinder(jar_x, y, z + 0.055, z + 0.068, 0.018, "steel", 14)


def cooking_corner():
    x0, x1, y0, y1 = plan_x(575), plan_x(800), plan_y(1392), plan_y(1322)
    extrude(rounded_rect(x0, y0, x1, y1, 0.01), 0, 0.01, "juteb", 0.003)
    extrude(rounded_rect(x0 + 0.05, y0 + 0.05, x1 - 0.05, y1 - 0.05, 0.005), 0.01, 0.012, "jute", 0)
    x = plan_x(795)
    box(x - 0.14, BACK + 0.012, 0.9, x + 0.1, BACK + 0.034, 1.24, "walnutw", 0.006)
    x, y = plan_x(828), BACK + 0.16
    revolve(
        [(0, 0), (0.045, 0), (0.05, 0.13), (0.042, 0.13), (0.04, 0.02), (0, 0.02)],
        (x, y, 0.9),
        "ceramic",
        24,
    )
    for i in range(4):
        angle = i * 1.6
        tube(
            [
                (x + 0.01 * math.cos(angle), y + 0.01 * math.sin(angle), 0.93),
                (x + 0.035 * math.cos(angle), y + 0.035 * math.sin(angle), 1.17),
            ],
            0.006,
            "oaklight",
            8,
        )
    x, y = plan_x(727) + 0.2, (FRONT + BACK) / 2
    revolve(
        [(0, 0), (0.1, 0), (0.112, 0.02), (0.112, 0.09), (0, 0.09)], (x, y, 0.944), "ceramic", 36
    )
    revolve(
        [(0, 0.115), (0.02, 0.115), (0.018, 0.1), (0.1, 0.094), (0.112, 0.09), (0, 0.09)],
        (x, y, 0.944),
        "ceramic",
        36,
    )
    low_plant(plan_x(905), plan_y(1395), 0.9, 1.2)
    _coffee_machine()
    _spice_rack()


def _lemon_bowl(x, y):
    z = 0.9
    revolve(
        [(0, 0.01), (0.06, 0), (0.1, 0.03), (0.15, 0.09), (0.16, 0.1)], (x, y, z), "glassware", 30
    )
    lemon = [(0.031 * math.sin(pi * i / 9), -0.039 * math.cos(pi * i / 9)) for i in range(10)]
    for i in range(13):
        angle = i * 2.4
        r = 0.075 * math.sqrt(i % 7 / 6)
        height = z + 0.045 + 0.045 * (i // 7)
        revolve(
            lemon,
            (x + r * math.cos(angle), y + r * math.sin(angle), height),
            "lemon",
            14,
            rotation=Matrix.Rotation(random.random() * 3, 4, "X"),
        )


def counter_dressing():
    _lemon_bowl(*((plan_x(805), plan_y(1160)) if home.is_walnut else (plan_x(630), plan_y(1236))))
    x, y = plan_x(895), plan_y(1240)
    revolve(
        [(0, 0), (0.045, 0), (0.055, 0.1), (0.04, 0.2), (0.052, 0.24)],
        (x, y, 0.9),
        "glassware",
        24,
        ribs=0.03,
    )
    for i in range(9):
        angle = i * 0.7
        tube(
            [
                (x, y, 0.92),
                (x + 0.05 * math.cos(angle), y + 0.05 * math.sin(angle), 1.15),
                (x + 0.17 * math.cos(angle), y + 0.17 * math.sin(angle), 1.36),
            ],
            0.003,
            "stem",
            5,
        )
    foliage((x, y, 1.3), 0.24, 230, 0.085)
    x, y = plan_x(800), plan_y(1455)
    extrude(rounded_rect(x - 0.13, y - 0.09, x + 0.13, y + 0.09, 0.06), 0.9, 0.912, "steel", 0.003)
    revolve(
        [(0, 0), (0.045, 0), (0.05, 0.12), (0.02, 0.15), (0.03, 0.2), (0, 0.2)],
        (x, y, 0.912),
        "glassware",
        18,
    )
    for side in (-0.08, 0.08):
        revolve([(0, 0), (0.028, 0), (0.032, 0.08)], (x + side, y, 0.912), "glassware", 16)
    if not home.is_walnut:
        revolve(
            [(0, 0), (0.1, 0), (0.1, 0.012), (0, 0.012)],
            (plan_x(655), plan_y(1450), 0.9),
            "oaklight",
            28,
        )
