"""Small pieces used in several rooms."""

import math
import random
from math import pi

from mathutils import Matrix, Vector

from ..geometry import add_mesh, box, extruded_mesh, foliage, revolve, tube
from ..scene import spot_light, strip_light, turned_at

CEILING_LAMP = (1, 0.80, 0.57)


def downlight(x, y, z, watts=9, color=CEILING_LAMP):
    revolve([(0.034, 0), (0.034, -0.004), (0.026, -0.004), (0.024, 0.012)], (x, y, z), "chrome", 18)
    revolve([(0.024, -0.0015), (0, -0.0015)], (x, y, z), "down", 14)
    spot_light((x, y, z - 0.02), 0.03, 1.9, watts, color)


def switch(x, y, z, facing_x, facing_y, width=0.09, height=0.09):
    thickness = 0.009
    if facing_x:
        box(
            x, y - width / 2, z, x + facing_x * thickness, y + width / 2, z + height, "white", 0.003
        )
        box(
            x + facing_x * thickness,
            y - width / 2 + 0.012,
            z + 0.014,
            x + facing_x * (thickness + 0.004),
            y + width / 2 - 0.012,
            z + height - 0.014,
            "trim",
            0.002,
        )
    else:
        box(
            x - width / 2, y, z, x + width / 2, y + facing_y * thickness, z + height, "white", 0.003
        )
        box(
            x - width / 2 + 0.012,
            y + facing_y * thickness,
            z + 0.014,
            x + width / 2 - 0.012,
            y + facing_y * (thickness + 0.004),
            z + height - 0.014,
            "trim",
            0.002,
        )


def branches(x, y, z, height, count, spread, leaf_size=0.05, leaves=60):
    for i in range(count):
        angle = i * 2.4 + random.random()
        tip = (
            x + spread * math.cos(angle) * random.uniform(0.6, 1),
            y + spread * math.sin(angle) * random.uniform(0.6, 1),
            z + height * random.uniform(0.75, 1.1),
        )
        tube(
            [
                (x, y, z),
                (x + (tip[0] - x) * 0.3, y + (tip[1] - y) * 0.3, z + (tip[2] - z) * 0.6),
                tip,
            ],
            0.0028,
            "stem",
            5,
        )
        foliage(
            (tip[0], tip[1], tip[2] - height * 0.12), spread * 0.55, leaves, leaf_size, "leaf", 0.3
        )


def trailing_plant(x, y, z, size=1):
    revolve(
        [
            (0, 0),
            (0.05 * size, 0),
            (0.065 * size, 0.1 * size),
            (0.055 * size, 0.1 * size),
            (0, 0.08 * size),
        ],
        (x, y, z),
        "pot",
        24,
    )
    foliage((x, y, z + 0.12 * size), 0.1 * size, 70, 0.05 * size, "leaf")
    for i in range(4):
        dy = (i - 1.5) * 0.05
        foliage((x + 0.06, y + dy, z - 0.06 - 0.05 * (i % 3)), 0.05, 26, 0.045, "leaf", -0.6)


def low_plant(x, y, z, size=1):
    revolve(
        [
            (0, 0),
            (0.045 * size, 0),
            (0.055 * size, 0.09 * size),
            (0.05 * size, 0.09 * size),
            (0.045 * size, 0.075 * size),
            (0, 0.075 * size),
        ],
        (x, y, z),
        "white",
        22,
    )
    foliage((x, y, z + 0.1 * size), 0.09 * size, 46, 0.07 * size, "leaf")


def vase(x, y, z, size, material):
    revolve(
        [
            (0, 0),
            (0.035 * size, 0),
            (0.06 * size, 0.05 * size),
            (0.055 * size, 0.09 * size),
            (0.022 * size, 0.13 * size),
            (0.032 * size, 0.17 * size),
            (0, 0.165 * size),
        ],
        (x, y, z),
        material,
        28,
    )


def bulb(x, y, z, radius):
    revolve(
        [
            (radius * math.sin(pi * i / 14), -radius * 1.1 * math.cos(pi * i / 14))
            for i in range(15)
        ],
        (x, y, z),
        "lampshade",
        24,
    )


def picture_frame(x, y, z, width, height, facing=1):
    box(x, y - width / 2, z, x + 0.02 * facing, y + width / 2, z + height, "walnutw", 0.002)
    box(
        x + 0.02 * facing,
        y - width / 2 + 0.02,
        z + 0.02,
        x + 0.022 * facing,
        y + width / 2 - 0.02,
        z + height - 0.02,
        "canvas",
        0,
    )
    box(
        x + 0.022 * facing,
        y - width * 0.16,
        z + height * 0.3,
        x + 0.023 * facing,
        y + width * 0.16,
        z + height * 0.7,
        "ochre",
        0,
    )


def wall_shelf(back, front, y0, y1, z):
    box(back, y0, z, front, y1, z + 0.035, "walnutw", 0.003)
    glow = back + math.copysign(0.03, front - back)
    box(glow, y0 + 0.03, z - 0.006, glow + (glow - back) * 0.5, y1 - 0.03, z - 0.001, "led", 0)
    strip_light(
        (back + (glow - back) * 1.6, (y0 + y1) / 2, z - 0.012),
        y1 - y0 - 0.06,
        13 * (y1 - y0),
        rotation=(0, 0, pi / 2),
    )


def wall_panel(outline, x, facing, back, front, material, bevel=0.002, **options):
    """Hangs a flat (along the wall, height) outline on a wall that faces along x."""
    to_wall = Matrix(((0, 0, facing, x), (facing, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    add_mesh(
        extruded_mesh([(facing * along, height) for along, height in outline], back, front, bevel),
        material,
        rotation=to_wall,
        **options,
    )


def slat_wall(wall, facing, y0, y1, height):
    back, front = wall + facing * 0.038, wall + facing * 0.06
    box(wall, y0, 0, back, y1, height, "darkwood", 0)
    count = int((y1 - y0) / 0.045)
    pitch = (y1 - y0) / count
    for i in range(count):
        y = y0 + (i + 0.5) * pitch
        box(back, y - pitch * 0.33, 0, front, y + pitch * 0.33, height, "walnutw", 0.004, 1)


def seat_placement(x, y, angle):
    """How to turn a seat drawn at the origin: for outlines, and for single points."""
    matrix = turned_at(x, y, angle)

    def place_outline(outline):
        return [tuple((matrix @ Vector((a, b, 0))).xy) for a, b in outline]

    def place_point(a, b, z):
        return tuple(matrix @ Vector((a, b, z)))

    return (place_outline, place_point)
