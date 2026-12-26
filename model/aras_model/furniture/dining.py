"""The dining table in both designs."""

import math
import random
from math import pi

from ..geometry import (
    box,
    cylinder,
    extrude,
    florets,
    revolve,
    rounded_profile,
    rounded_rect,
    sweep,
    tube,
    u_path,
)
from ..plan import plan_x, plan_y
from ..scene import add_collider, point_light, strip_light
from .decor import branches, bulb, picture_frame, seat_placement, trailing_plant, vase, wall_shelf

CEILING = 2.85
TABLE_RADIUS = 0.60


def _show_unit_chair(x, y, angle):
    place_outline, place_point = seat_placement(x, y, angle)

    def back_profile(t):
        from_end = min(t, 1 - t)
        rise = min(1, max(0, (from_end - 0.1) / 0.22))
        rise = rise * rise * (3 - 2 * rise)
        full = min(1, 0.5 + from_end * 10)
        return rounded_profile(0.055 * full, 0.4, 0.63 + 0.19 * rise, 0.027 * full, 4)

    sweep(place_outline(u_path(0.52, 0.47, 0.24, 12)), back_profile, "chair", smooth=80)
    extrude(
        place_outline(rounded_rect(-0.24, 0.03, 0.24, 0.5, 0.13)), 0.36, 0.42, "chair", 0.012, 2
    )
    extrude(
        place_outline(rounded_rect(-0.225, 0.04, 0.225, 0.5, 0.12)),
        0.42,
        0.485,
        "chair",
        0.025,
        4,
        smooth=70,
    )
    for leg_x, leg_y in ((-0.2, 0.07), (0.2, 0.07), (-0.2, 0.44), (0.2, 0.44)):
        tube(
            [
                place_point(leg_x * 1.12, leg_y + (0.03 if leg_y > 0.2 else -0.05), 0),
                place_point(leg_x, leg_y, 0.37),
            ],
            0.014,
            "black",
            8,
        )


def _place_setting(x, table_y, side, reach):
    y = table_y + side * reach
    box(x - 0.2, y - 0.145, 0.755, x + 0.2, y + 0.145, 0.757, "linen", 0)
    z = 0.757
    for radius, material in ((0.145, "taupel"), (0.12, "ceramic"), (0.095, "ceramic")):
        revolve(
            [
                (0, 0.004),
                (radius * 0.6, 0.003),
                (radius, 0.012),
                (radius, 0.016),
                (radius * 0.62, 0.008),
                (0, 0.008),
            ],
            (x, y, z),
            material,
            32,
        )
        z += 0.011
    tube(
        [
            (x - 0.09, y - 0.02, z + 0.022),
            (x - 0.03, y, z + 0.026),
            (x + 0.04, y + 0.01, z + 0.022),
            (x + 0.09, y - 0.01, z + 0.018),
        ],
        0.017,
        "linen",
        10,
    )
    for _piece, along in enumerate((-0.172, 0.165, 0.185)):
        box(x + along - 0.004, y - 0.1, 0.757, x + along + 0.004, y + 0.09, 0.76, "steel", 0.001, 1)
        box(
            x + along - 0.01,
            y + side * 0.05 - 0.03,
            0.757,
            x + along + 0.01,
            y + side * 0.05 + 0.03,
            0.7605,
            "steel",
            0.004,
        )
    glass_x, glass_y = x + 0.16, y - side * 0.17
    revolve(
        [
            (0.0, 0.002),
            (0.034, 0),
            (0.034, 0.003),
            (0.005, 0.012),
            (0.004, 0.085),
            (0.03, 0.11),
            (0.04, 0.15),
            (0.034, 0.2),
        ],
        (glass_x, glass_y, 0.755),
        "glassware",
        22,
    )


def _flowers(x, y):
    revolve(
        [(0, 0), (0.05, 0), (0.085, 0.07), (0.08, 0.14), (0.045, 0.19), (0.05, 0.2)],
        (x, y, 0.755),
        "glassware",
        36,
        ribs=0.02,
    )
    florets((x, y, 1.06), 0.19, 620, 0.036, "hydrangea", 0.72)
    for i in range(7):
        angle = i * 0.9
        tube(
            [
                (x + 0.02 * math.cos(angle), y + 0.02 * math.sin(angle), 0.77),
                (x + 0.07 * math.cos(angle), y + 0.07 * math.sin(angle), 1.02),
            ],
            0.003,
            "stem",
            5,
        )


def _show_unit_pendant(x, y):
    z = 2.85
    revolve([(0, 0), (0.07, 0), (0.07, -0.04), (0, -0.04)], (x, y, z), "gold", 28)
    for angle in (0, 2.1, 4.2):
        tube(
            [
                (x + 0.03 * math.cos(angle), y + 0.03 * math.sin(angle), z - 0.04),
                (x + 0.03 * math.cos(angle), y + 0.03 * math.sin(angle), 1.8),
            ],
            0.0014,
            "gold",
            5,
        )
    revolve(
        [(0, 0.012), (0.2, 0.012), (0.33, -0.005), (0.33, -0.011), (0.2, 0.004), (0, 0.004)],
        (x, y, 1.9),
        "white",
        48,
    )
    revolve(
        [(0, 0.05), (0.12, 0.05), (0.15, 0.03), (0.12, 0.015), (0, 0.015)],
        (x, y, 1.8),
        "lampshade",
        32,
    )
    cylinder(x, y, 1.6, 1.74, 0.014, "gold", 16)
    tube([(x, y, 1.74), (x, y, 1.82)], 0.002, "gold", 5)
    point_light((x, y, 1.74), 0.08, 14, (1, 0.8, 0.55))


def _show_unit_screen():
    """The glowing wooden lattice behind the table."""
    wall, depth = plan_x(839), 0.11
    y0, y1, z0, z1 = plan_y(1197), plan_y(846), 0.03, 2.46
    frame_width = 0.05
    inner0, inner1 = y0 + frame_width, y1 - frame_width
    box(wall - 0.006, y0, z0, wall - 0.001, y1, z1, "linen", 0, smooth=0)
    for start, bottom, end, top in (
        (y0, z0, inner0, z1),
        (inner1, z0, y1, z1),
        (inner0, z0, inner1, z0 + frame_width),
        (inner0, z1 - frame_width, inner1, z1),
    ):
        box(wall - depth, start, bottom, wall - 0.006, end, top, "oaklight", 0.003)
    columns, rows = 9, 9
    for i in range(1, columns):
        y = inner0 + (inner1 - inner0) * i / columns
        box(
            wall - depth + 0.002,
            y - 0.014,
            z0 + 0.05,
            wall - depth + 0.034,
            y + 0.014,
            z1 - 0.05,
            "oaklight",
            0.002,
            1,
        )
    for i in range(columns):
        y = inner0 + (inner1 - inner0) * (i + 0.5) / columns
        box(
            wall - 0.05, y - 0.01, z0 + 0.05, wall - 0.03, y + 0.01, z1 - 0.05, "oaklight", 0.002, 1
        )
    for i in range(1, rows):
        z = z0 + (z1 - z0) * i / rows
        box(
            wall - depth + 0.036,
            inner0,
            z - 0.011,
            wall - 0.052,
            inner1,
            z + 0.011,
            "bronze",
            0.002,
            1,
        )
    for z, lift, turn in ((z0 + 0.056, 0.008, pi), (z1 - 0.056, -0.008, 0)):
        box(wall - 0.03, inner0, z - 0.004, wall - 0.012, inner1, z + 0.004, "led", 0)
        strip_light(
            (wall - 0.028, (inner0 + inner1) / 2, z + lift),
            inner1 - inner0,
            34,
            rotation=(turn, 0, pi / 2),
            color=(1, 0.8, 0.55),
        )
    add_collider(wall - depth - 0.02, y0, wall, y1)


def show_unit_dining():
    x0, x1, y0, y1 = plan_x(478), plan_x(745), plan_y(1048) - 0.06, plan_y(944) + 0.06
    x, y = (x0 + x1) / 2, (y0 + y1) / 2
    seats = [plan_x(530), plan_x(612), plan_x(694)]
    extrude(rounded_rect(x0, y0, x1, y1, 0.09), 0.725, 0.755, "marble", 0.012, 3)
    for foot in (x0 + 0.35, x1 - 0.75):
        extrude(rounded_rect(foot, y - 0.2, foot + 0.4, y + 0.2, 0.19, 12), 0, 0.725, "oak", 0.004)
    add_collider(x0 - 0.05, y0 - 0.42, x1 + 0.05, y1 + 0.42)
    for seat in seats:
        _show_unit_chair(seat, y0 - 0.3, random.uniform(-0.05, 0.05))
        _show_unit_chair(seat, y1 + 0.3, pi + random.uniform(-0.05, 0.05))
    for seat in seats:
        for side in (-1, 1):
            _place_setting(seat, y, side, (y1 - y0) / 2 - 0.21)
    _flowers(x - 0.02, y)
    _show_unit_pendant(x, y)
    _show_unit_screen()


def _cafe_chair(x, y, angle):
    place_outline, place_point = seat_placement(x, y, angle)
    extrude(
        place_outline(rounded_rect(-0.24, 0.03, 0.24, 0.5, 0.19, 12)),
        0.415,
        0.49,
        "creamb",
        0.034,
        5,
        smooth=70,
    )
    back = [
        (0.25 * math.sin(t), 0.12 - 0.14 * math.cos(t))
        for t in [-1.15 + 2.3 * i / 16 for i in range(17)]
    ]
    sweep(
        place_outline(back),
        lambda t: rounded_profile(
            0.055 * min(1, 0.55 + min(t, 1 - t) * 8),
            0.57,
            0.84 - 0.07 * abs(2 * t - 1) ** 2,
            0.027 * min(1, 0.55 + min(t, 1 - t) * 8),
            5,
        ),
        "creamb",
        smooth=80,
    )
    for side in (-1, 1):
        tube(
            [
                place_point(side * 0.21, -0.07, 0),
                place_point(side * 0.195, 0, 0.42),
                place_point(side * 0.19, 0.0, 0.72),
            ],
            0.011,
            "black",
            8,
        )
        tube(
            [place_point(side * 0.225, 0.5, 0), place_point(side * 0.18, 0.42, 0.43)],
            0.011,
            "black",
            8,
        )


def _cafe_table(x, y):
    radius = TABLE_RADIUS
    revolve(
        [
            (0, 0.7),
            (radius - 0.02, 0.7),
            (radius, 0.715),
            (radius, 0.735),
            (radius - 0.01, 0.745),
            (0, 0.745),
        ],
        (x, y, 0),
        "darkwood",
        72,
    )
    revolve([(0, 0), (0.25, 0), (0.25, 0.7), (0, 0.7)], (x, y, 0), "darkwood", 56, ribs=0.03)
    for i in range(4):
        angle = pi / 4 + i * pi / 2
        distance = radius + 0.28
        _cafe_chair(
            x + distance * math.cos(angle),
            y + distance * math.sin(angle),
            angle + pi / 2 + random.uniform(-0.06, 0.06),
        )
    add_collider(x - 0.82, y - 0.82, x + 0.82, y + 0.82)
    revolve(
        [(0, 0), (0.05, 0), (0.1, 0.07), (0.09, 0.15), (0.05, 0.19), (0.055, 0.21), (0, 0.17)],
        (x, y, 0.745),
        "pot",
        30,
    )
    branches(x, y, 0.93, 0.34, 8, 0.22, 0.05, 32)


def _cafe_pendant(x, y):
    revolve([(0, 0), (0.06, 0), (0.06, -0.03), (0, -0.03)], (x, y, CEILING), "black", 24)
    tube([(x, y, CEILING), (x, y, 1.98)], 0.003, "black", 6)
    revolve(
        [
            (0.02, 0.19),
            (0.07, 0.17),
            (0.2, 0.09),
            (0.3, 0.0),
            (0.295, -0.004),
            (0.19, 0.08),
            (0.06, 0.155),
            (0.02, 0.17),
        ],
        (x, y, 1.8),
        "dome",
        48,
    )
    revolve(
        [(0.29, 0.002), (0.188, 0.078), (0.06, 0.153), (0.0, 0.16)],
        (x, y, 1.797),
        "gold",
        48,
        flip=True,
    )
    bulb(x, y, 1.88, 0.045)
    point_light((x, y, 1.8), 0.05, 22, (1, 0.77, 0.5))


def _cafe_shelves():
    wall = plan_x(839)
    y0, y1 = plan_y(1068), plan_y(872)
    for z in (1.3, 1.76):
        wall_shelf(wall - 0.001, wall - 0.22, y0, y1, z)
    z = 1.335
    x = wall - 0.12
    trailing_plant(x, y0 + 0.18, z, 1.1)
    vase(x, y0 + 0.46, z, 1.3, "stone")
    vase(x, y0 + 0.62, z, 1, "dome")
    picture_frame(wall - 0.05, y0 + 0.98, z, 0.26, 0.34, -1)
    vase(x, y1 - 0.2, z, 1.4, "pot")
    z = 1.795
    picture_frame(wall - 0.05, y0 + 0.3, z, 0.34, 0.44, -1)
    vase(x, y0 + 0.62, z, 1.5, "pot")
    trailing_plant(x, y0 + 0.95, z, 1.2)
    vase(x, y1 - 0.2, z, 1.1, "dome")
    add_collider(wall - 0.23, y0, wall, y1)


def walnut_dining():
    x, y = plan_x(545), plan_y(905)
    _cafe_table(x, y)
    _cafe_pendant(x, y)
    _cafe_shelves()
