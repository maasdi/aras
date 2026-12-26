"""The second bedroom: a guest room, or a work room in the Walnut Café."""

import math
from math import pi

from ..geometry import (
    box,
    curtain,
    cushion,
    cylinder,
    extrude,
    revolve,
    rounded_profile,
    rounded_rect,
    soft_slab,
    sweep,
    tube,
)
from ..plan import plan_x, plan_y
from ..scene import add_collider, home, place, point_light, strip_light, turned_at
from .beds import Bed, make_bed
from .decor import picture_frame, slat_wall

WEST = plan_x(743)
EAST = plan_x(1057)
NORTH = plan_y(220)
SOUTH = plan_y(616)


def _sofa_bed():
    length = 1.98
    half_width = 0.49
    extrude(rounded_rect(0, -half_width, length, half_width, 0.05), 0.1, 0.36, "walnutw", 0.015, 3)
    extrude(
        rounded_rect(0.12, -half_width + 0.12, length - 0.12, half_width - 0.06, 0.02),
        0.012,
        0.1,
        "black",
        0,
    )
    soft_slab(
        0.03,
        -half_width + 0.03,
        0.36,
        length - 0.03,
        half_width - 0.03,
        0.52,
        "bedwhite",
        0.06,
        0.004,
        10,
    )
    soft_slab(
        0.02,
        -half_width + 0.02,
        0.4,
        length - 0.02,
        half_width - 0.02,
        0.55,
        "creamb",
        0.05,
        0.005,
        18,
        4,
        4,
    )
    soft_slab(
        length - 0.48,
        -half_width - 0.02,
        0.38,
        length + 0.0,
        half_width + 0.0,
        0.572,
        "olive",
        0.05,
        0.006,
        16,
        4,
        4,
    )
    cushion(
        (0.17, 0, 0.55), 0.72, 0.46, 0.18, "bedwhite", yaw=-pi / 2, tilt=0.42, piping=False, dent=0
    )
    cushion((0.35, 0, 0.558), 0.44, 0.34, 0.13, "olive", yaw=-pi / 2, tilt=0.5, dent=0)


def _desk():
    length, depth, middle = 1.2, 0.58, 0.52
    box(0, 0.002, 0.715, length, depth, 0.745, "walnutw", 0.005)
    for x in (0.02, length - 0.05):
        for y in (0.03, depth - 0.06):
            box(x, y, 0, x + 0.03, y + 0.03, 0.714, "black", 0.003)
    box(middle - 0.1, 0.1, 0.746, middle + 0.1, 0.26, 0.758, "black", 0.003)
    box(middle - 0.02, 0.13, 0.758, middle + 0.02, 0.154, 0.98, "black", 0.003)
    box(middle - 0.31, 0.155, 0.87, middle + 0.31, 0.178, 1.235, "black", 0.006)
    box(middle - 0.3, 0.179, 0.99, middle + 0.3, 0.182, 1.225, "bluegrey", 0)
    box(middle - 0.3, 0.179, 0.885, middle + 0.3, 0.182, 0.989, "olive", 0)
    box(middle - 0.21, 0.36, 0.746, middle + 0.13, 0.47, 0.763, "canvas", 0.004)
    extrude(
        rounded_rect(middle + 0.2, 0.37, middle + 0.26, 0.47, 0.028), 0.746, 0.773, "canvas", 0.008
    )
    revolve(
        [(0, 0), (0.034, 0), (0.038, 0.085), (0.033, 0.085), (0.03, 0.01), (0, 0.01)],
        (length - 0.13, 0.4, 0.746),
        "rust",
        22,
    )


def _desk_lamp():
    x = 0.13
    cylinder(x, 0.17, 0.746, 0.762, 0.07, "black", 24)
    tube([(x, 0.17, 0.76), (x - 0.02, 0.12, 1.02), (x + 0.14, 0.26, 1.17)], 0.007, "black", 8)
    revolve(
        [(0.0, 0.07), (0.03, 0.07), (0.07, 0), (0.066, 0), (0.028, 0.063)],
        (x + 0.15, 0.27, 1.11),
        "black",
        24,
    )
    point_light((x + 0.15, 0.27, 1.1), 0.03, 7, (1, 0.72, 0.44))


def _desk_chair():
    for i in range(5):
        angle = i * 2 * pi / 5 + 0.3
        foot_x, foot_y = 0.27 * math.cos(angle), 0.27 * math.sin(angle)
        tube([(0, 0, 0.09), (foot_x, foot_y, 0.065)], 0.016, "black", 8)
        cylinder(foot_x, foot_y, 0.0, 0.055, 0.026, "black", 14)
    cylinder(0, 0, 0.07, 0.42, 0.026, "black", 16)
    extrude(rounded_rect(-0.24, -0.23, 0.24, 0.23, 0.09), 0.42, 0.5, "creamb", 0.03, 4, smooth=70)
    tube([(0, 0.18, 0.43), (0, 0.27, 0.5), (0, 0.27, 0.72)], 0.018, "black", 10)
    sweep(
        [(-0.21 + 0.42 * t / 14, 0.2 + 0.055 * (1 - ((t - 7) / 7) ** 2)) for t in range(15)],
        lambda t: rounded_profile(0.055, 0.6, 1.0, 0.026, 5),
        "creamb",
        smooth=80,
    )


def _work_room():
    bed_y = NORTH - 0.74
    extrude(
        rounded_rect(WEST + 0.75, NORTH - 2.65, EAST - 0.35, NORTH - 1.1, 0.25, 12),
        0,
        0.014,
        "rugb",
        0.005,
    )
    slat_wall(WEST, 1, SOUTH + 0.03, NORTH - 0.02, 1.1)
    box(WEST, SOUTH + 0.03, 1.1, WEST + 0.064, NORTH - 0.02, 1.125, "walnutw", 0.002)
    picture_frame(WEST + 0.0005, bed_y, 1.42, 0.6, 0.6)
    place(_sofa_bed, turned_at(WEST + 0.07, bed_y))
    add_collider(WEST, NORTH - 1.25, WEST + 2.07, NORTH - 0.24)
    desk = turned_at(WEST + 0.062, NORTH - 1.36, -pi / 2)
    place(_desk, desk)
    place(_desk_lamp, desk)
    add_collider(WEST, NORTH - 2.56, WEST + 0.65, NORTH - 1.36)
    place(_desk_chair, turned_at(WEST + 0.92, NORTH - 1.9, -pi / 2 + 0.3))
    add_collider(WEST + 0.68, NORTH - 2.14, WEST + 1.18, NORTH - 1.66)
    strip_light((WEST + 1.05, NORTH - 1.17, 0.085), 1.6, 4, color=(1, 0.66, 0.36), width=0.04)


def _guest_room():
    extrude(
        rounded_rect(plan_x(790), plan_y(600), plan_x(1040), plan_y(262), 0.3, 14),
        0,
        0.014,
        "rugb",
        0.005,
    )
    y0, y1 = plan_y(503), plan_y(308)
    make_bed(
        Bed(WEST + 0.08, y0, WEST + 2.0, y1, head=-1),
        "duvet",
        (
            (0.46, 0.48, "goldfab", 0.42, 0.42),
            (-0.05, 0.44, "goldfab", 0.42, 0.42),
            (-0.42, 0.5, "goldfab", 0.44, 0.44),
        ),
        base="taupe",
    )
    add_collider(WEST, y0 - 0.05, WEST + 2.05, y1 + 0.05)
    box(WEST, plan_y(612), 0, WEST + 0.06, NORTH - 0.02, 1.1, "headboard", 0.006)
    box(WEST, plan_y(612), 1.1, WEST + 0.064, NORTH - 0.02, 1.125, "bronze", 0.002)
    strip_light((WEST + 1.05, y0 + 0.1, 0.085), 1.6, 5, color=(1, 0.66, 0.36), width=0.05)
    strip_light(
        (WEST + 1.85, (y0 + y1) / 2, 0.085),
        1.2,
        4,
        rotation=(0, 0, pi / 2),
        color=(1, 0.66, 0.36),
        width=0.05,
    )
    for y in (plan_y(268), plan_y(543)):
        box(WEST + 0.06, y - 0.19, 0.12, WEST + 0.44, y + 0.19, 0.5, "cream", 0.03, 4)
        extrude(
            rounded_rect(WEST + 0.065, y - 0.18, WEST + 0.435, y + 0.18, 0.02),
            0.5,
            0.508,
            "blackgloss",
            0.002,
        )
        add_collider(WEST, y - 0.2, WEST + 0.45, y + 0.2)
    y = plan_y(268)
    revolve(
        [(0, 0), (0.05, 0), (0.05, 0.015), (0.01, 0.03), (0.01, 0.08), (0, 0.08)],
        (WEST + 0.24, y, 0.508),
        "gold",
        22,
    )
    revolve(
        [(0.02, 0), (0.075, 0.05), (0.085, 0.1), (0.06, 0.16), (0.0, 0.18)],
        (WEST + 0.24, y, 0.575),
        "smoke",
        24,
    )
    revolve([(0, 0), (0.03, 0.03), (0.0, 0.07)], (WEST + 0.24, y, 0.62), "lampshade", 14)
    point_light((WEST + 0.24, y, 0.66), 0.04, 3, (1, 0.68, 0.38))


def _curtains():
    for x0, x1 in ((WEST + 0.09, plan_x(822)), (plan_x(985), EAST - 0.02)):
        curtain(x0, x1, NORTH - 0.15, 0.01, 2.61, "curtain", 0.045)
    curtain(plan_x(815), plan_x(992), NORTH - 0.07, 0.01, 2.61, "sheer", 0.022, 0.08)
    add_collider(WEST, NORTH - 0.2, EAST, NORTH)


def _wardrobe():
    x1, y0, y1 = plan_x(908), plan_y(681), SOUTH
    width = (x1 - WEST) / 3
    box(WEST, y0, 0, x1, y1 - 0.02, 2.85, "fluted", 0.003)
    add_collider(WEST, y0, x1, y1)
    box(WEST, y0, 2.505, x1, y1, 2.515, "cap", 0)
    for i in range(3):
        x = WEST + width * i
        handle = x + (0.36 if i == 0 else 0.03)
        box(x + 0.002, y1 - 0.02, 0.06, x + width - 0.002, y1, 2.84, "cream", 0.002)
        box(
            handle,
            y1,
            1.0,
            handle + 0.012,
            y1 + 0.018,
            1.35,
            "gold" if home.is_walnut else "bronze",
            0.003,
        )


def second_bedroom():
    if home.is_walnut:
        with home.materials():
            _work_room()
    else:
        _guest_room()
    _curtains()
    _wardrobe()
