"""The living room in both designs."""

import itertools
import math
import random
from math import pi

import bmesh
from mathutils import Matrix

from ..geometry import (
    add_mesh,
    box,
    curtain,
    cushion,
    cylinder,
    extrude,
    florets,
    foliage,
    pebble_outline,
    revolve,
    rounded_profile,
    rounded_rect,
    soft_slab,
    sweep,
    tube,
    u_path,
)
from ..plan import plan_x, plan_y
from ..scene import add_collider, home, point_light, strip_light
from .decor import branches, seat_placement, switch, trailing_plant, vase

WEST = plan_x(301)
EAST = plan_x(719)
NORTH = plan_y(323)
MIDDLE_Y = 7.50
PANEL_TOP = 2.85


def _wall_panel_strip(path):
    sweep(
        path, lambda _: [(0, 0), (0, PANEL_TOP), (-0.03, PANEL_TOP), (-0.03, 0)], "oak", smooth=30
    )


def panelled_wall():
    """Panels behind the sofa that bend around the corner into the hall."""
    corner_y, end = plan_y(701), plan_x(925)
    radius = 0.1
    x, y = EAST - 0.035, corner_y - 0.035
    seam = 0.002
    edges = [
        plan_y(352),
        plan_y(352) - 0.62,
        plan_y(352) - 1.24,
        plan_y(352) - 1.86,
        y + radius + 0.22,
    ]
    for top, bottom in itertools.pairwise(edges):
        if top - bottom > 0.05:
            _wall_panel_strip([(x, top - seam), (x, bottom + seam)])
    bend = [
        (x + radius - radius * math.cos(t), y + radius - radius * math.sin(t))
        for t in [pi / 2 * i / 10 for i in range(11)]
    ]
    _wall_panel_strip([(x, edges[-1] - seam), *bend, (bend[-1][0] + 0.2, y)])
    edges = [bend[-1][0] + 0.2, bend[-1][0] + 0.8, end]
    for left, right in itertools.pairwise(edges):
        _wall_panel_strip([(left + seam, y), (right - seam, y)])
    box(EAST - 0.02, plan_y(352), 0, EAST - 0.001, corner_y + 0.1, PANEL_TOP, "black", 0)
    box(EAST + 0.1, corner_y - 0.02, 0, end, corner_y - 0.001, PANEL_TOP, "black", 0)
    add_collider(EAST - 0.04, corner_y - 0.04, end, plan_y(352))
    switch(plan_x(752), y, 1.2, 0, -1, 0.15)


def curtains():
    curtain_material = "curtainl" if home.is_walnut else "curtain"
    bottom, top = 0.01, 2.99
    curtain_y, sheer_y = (
        (NORTH - 0.18, NORTH - 0.105) if home.is_walnut else (NORTH - 0.16, NORTH - 0.07)
    )
    if home.is_walnut:
        for x0, x1 in ((plan_x(366), plan_x(396)), (plan_x(464), plan_x(508))):
            curtain(x0, x1, NORTH - 0.045, bottom, top, "curtaind", 0.028)
    for x0, x1 in ((WEST + 0.02, plan_x(352)), (plan_x(606), plan_x(716) - 0.02)):
        curtain(x0, x1, curtain_y, bottom, top, curtain_material, 0.05)
    for x0, x1 in ((plan_x(340), plan_x(388)), (plan_x(478), plan_x(625))):
        curtain(x0, x1, sheer_y, bottom, top, "sheer", 0.022, 0.075)
    add_collider(WEST, curtain_y - 0.06, plan_x(375), curtain_y + 0.1)
    add_collider(plan_x(490), curtain_y, EAST, curtain_y + 0.1)


def television():
    y0, y1, y = plan_y(700), plan_y(352), plan_y(522)
    reach = WEST + 0.03

    def against_wall(outline):
        return [(max(x, reach), y) for x, y in outline]

    extrude(
        against_wall(rounded_rect(WEST - 0.1, y0, WEST + 0.36, y1, 0.12)),
        0.42,
        0.47,
        "marble",
        0.006,
    )
    extrude(
        against_wall(rounded_rect(WEST - 0.1, y0 + 0.02, WEST + 0.34, y1 - 0.02, 0.1)),
        0.27,
        0.418,
        "bronze",
        0.004,
    )
    width = (y1 - y0 - 0.28) / 3
    for i in range(3):
        start = y0 + 0.14 + width * i
        box(
            WEST + 0.335,
            start + 0.01,
            0.285,
            WEST + 0.345,
            start + width - 0.01,
            0.405,
            "cream",
            0.002,
        )
    add_collider(WEST, y0, WEST + 0.37, y1)
    box(WEST + 0.035, y - 0.4, 0.85, WEST + 0.06, y + 0.4, 1.45, "black", 0.004)
    box(WEST + 0.06, y - 0.62, 0.78, WEST + 0.085, y + 0.62, 1.49, "black", 0.006)
    box(WEST + 0.085, y - 0.612, 0.79, WEST + 0.087, y + 0.612, 1.482, "screen", 0, smooth=0)
    y = plan_y(436)
    box(WEST + 0.17, y - 0.05, 0.47, WEST + 0.27, y + 0.05, 0.72, "cream", 0.012, 3)
    revolve([(0, 0.12), (0.03, 0.1), (0.035, 0.05), (0.02, 0)], (WEST + 0.22, y, 0.72), "gold", 18)


def rug():
    if home.is_walnut:
        extrude(pebble_outline(1.93, 7.42, 1.16, 1.22, 3.2, 0.035), 0, 0.018, "rugc", 0.007, 2)
    else:
        extrude(
            rounded_rect(plan_x(395), plan_y(745), plan_x(700), plan_y(372), 0.28, 14),
            0,
            0.016,
            "rugl",
            0.006,
            2,
        )


def _show_unit_sofa():
    x, y = plan_x(655), plan_y(535)
    width = 1.78
    place_outline, _ = seat_placement(x + 0.4, y, pi / 2)

    def back_profile(t):
        from_end = min(t, 1 - t)
        height = 0.6 + 0.11 * min(1, max(0, (from_end - 0.12) / 0.2))
        full = min(1, 0.55 + from_end * 9)
        return rounded_profile(
            0.21 * full, 0.05 + (1 - full) * 0.12, height - (1 - full) * 0.12, 0.095 * full, 6
        )

    sweep(place_outline(u_path(width - 0.2, 0.72, 0.36, 14)), back_profile, "sofa", smooth=80)
    seat = place_outline(rounded_rect(-width / 2 + 0.12, 0.05, width / 2 - 0.12, 0.8, 0.2))
    extrude(seat, 0.06, 0.3, "sofa", 0.03, 3)
    extrude(seat, 0.305, 0.455, "sofa", 0.055, 5, smooth=70)
    extrude([((a - x) * 0.92 + x, (b - y) * 0.94 + y) for a, b in seat], 0.016, 0.06, "black", 0)
    add_collider(x - 0.42, y - width / 2, x + 0.5, y + width / 2)
    for along, forward, material, size, yaw, tilt in (
        (0.6, 0.13, "orange", 0.46, -1.25, 0.28),
        (0.42, -0.03, "taupe", 0.42, -1.5, 0.3),
        (-0.24, 0.1, "taupel", 0.4, -1.75, 0.3),
        (-0.36, -0.02, "taupe", 0.4, -1.95, 0.35),
        (-0.62, 0.06, "orange", 0.43, -2.1, 0.3),
    ):
        cushion(
            (x + forward, y + along, 0.45), size, size, 0.17, material, yaw=yaw + pi, tilt=-tilt
        )


def _armchair():
    x, y = plan_x(455) + 0.42, plan_y(385) - 0.02
    turn = pi - 0.25
    place_outline, place_point = seat_placement(x, y + 0.36, turn)

    def back_profile(t):
        from_end = min(t, 1 - t)
        full = min(1, 0.6 + from_end * 8)
        return rounded_profile(
            0.13 * full, 0.12, 0.6 + 0.1 * min(1, from_end / 0.3), 0.06 * full, 5
        )

    sweep(place_outline(u_path(0.66, 0.52, 0.32, 12)), back_profile, "armchair", smooth=80)
    extrude(
        place_outline(rounded_rect(-0.3, 0.03, 0.3, 0.62, 0.2)), 0.12, 0.28, "armchair", 0.03, 3
    )
    extrude(
        place_outline(rounded_rect(-0.29, 0.05, 0.29, 0.63, 0.2)),
        0.285,
        0.43,
        "armchair",
        0.05,
        5,
        smooth=70,
    )
    extrude(place_outline(rounded_rect(-0.24, 0.08, 0.24, 0.55, 0.2)), 0.016, 0.12, "black", 0.004)
    cushion(place_point(0, 0.13, 0.42), 0.42, 0.4, 0.15, "greyfab", yaw=turn + pi, tilt=-0.25)
    add_collider(x - 0.36, y - 0.3, x + 0.36, y + 0.36)


def _side_table_and_lamp():
    x, y = plan_x(608), plan_y(395)
    cylinder(x, y, 0.016, 0.4, 0.17, "darkwood", 36)
    revolve(
        [(0, 0), (0.19, 0), (0.195, 0.01), (0.19, 0.022), (0, 0.022)], (x, y, 0.4), "marble", 36
    )
    for i in range(3):
        revolve(
            [(0, -0.012), (0.03, -0.01), (0.034, 0), (0.03, 0.01), (0, 0.012)],
            (x - 0.03 + 0.03 * i, y + 0.02 * (i % 2), 0.437 + 0.022 * i),
            "steel",
            14,
        )
    add_collider(x - 0.2, y - 0.2, x + 0.2, y + 0.2)
    x, y = plan_x(690), plan_y(372)
    cylinder(x, y, 0, 0.02, 0.13, "black", 28)
    cylinder(x, y, 0.02, 1.32, 0.011, "black", 12)
    revolve(
        [(0, 1.33), (0.055, 1.33), (0.045, 1.44), (0.06, 1.56), (0, 1.56)],
        (x, y, 0),
        "lampshade",
        26,
    )
    revolve(
        [(0.03, 1.31), (0.12, 1.36), (0.135, 1.44), (0.12, 1.54), (0.09, 1.58)],
        (x, y, 0),
        "smoke",
        28,
    )
    point_light((x, y, 1.45), 0.06, 9, (1, 0.74, 0.46))


def _marble_coffee_table():
    x, y = plan_x(520), plan_y(560)

    def lobe(centre_x, centre_y, radius_x, radius_y, phase):
        def stretch(t):
            return 1 + 0.08 * math.cos(3 * t + phase)

        return [
            (
                centre_x + radius_x * stretch(t) * math.cos(t),
                centre_y + radius_y * stretch(t) * math.sin(t),
            )
            for t in [2 * pi * i / 44 for i in range(44)]
        ]

    def legs(centre_x, centre_y, radius, height, angles):
        for angle in angles:
            path = [
                (
                    centre_x + radius * math.cos(angle + bend),
                    centre_y + radius * math.sin(angle + bend),
                )
                for bend in [-0.62 + 1.24 * i / 10 for i in range(11)]
            ]
            sweep(
                path,
                lambda _: rounded_profile(0.045, 0.016, height, 0.02, 3),
                "darkwood",
                smooth=60,
            )

    extrude(lobe(x + 0.12, y - 0.16, 0.36, 0.31, 0.4), 0.4, 0.435, "marble", 0.012, 3)
    extrude(lobe(x - 0.13, y + 0.24, 0.34, 0.34, 2), 0.345, 0.38, "marble", 0.012, 3)
    legs(x + 0.12, y - 0.16, 0.255, 0.4, (-2.4, 0.3, -0.9))
    legs(x - 0.13, y + 0.24, 0.25, 0.345, (2.2, 0.8, 3.6))
    add_collider(x - 0.45, y - 0.48, x + 0.46, y + 0.56)
    extrude(rounded_rect(x - 0.33, y + 0.14, x + 0.02, y + 0.42, 0.02), 0.38, 0.392, "cream", 0.003)
    extrude(
        rounded_rect(x - 0.27, y + 0.18, x - 0.02, y + 0.36, 0.004), 0.392, 0.422, "book", 0.002
    )
    extrude(
        rounded_rect(x - 0.25, y + 0.19, x - 0.03, y + 0.35, 0.004), 0.4225, 0.444, "white", 0.002
    )
    revolve(
        [(0, 0), (0.04, 0), (0.085, 0.035), (0.095, 0.07), (0.088, 0.07), (0, 0.02)],
        (x + 0.16, y - 0.12, 0.435),
        "gold",
        26,
    )
    florets((x + 0.16, y - 0.12, 0.51), 0.105, 190, 0.026, "hydrangea", 0.62)


def show_unit_seating():
    _show_unit_sofa()
    _armchair()
    _side_table_and_lamp()
    _marble_coffee_table()


def _drawers(wall):
    x0, x1 = wall + 0.09, wall + 0.47
    y0, y1 = MIDDLE_Y - 1.067, MIDDLE_Y + 1.067
    width = (y1 - y0) / 4
    box(x0, y0 + 0.03, 0, x1 - 0.05, y1 - 0.03, 0.07, "black", 0.002)
    box(x0, y0, 0.07, x1, y1, 0.5, "walnutw", 0.006)
    for i in range(4):
        box(
            x1,
            y0 + i * width + 0.004,
            0.085,
            x1 + 0.014,
            y0 + (i + 1) * width - 0.004,
            0.488,
            "walnutw",
            0.002,
        )
    add_collider(wall, y0, x1 + 0.02, y1)
    y = MIDDLE_Y
    vase(wall + 0.28, y + 0.8, 0.5, 1.5, "pot")
    extrude(
        rounded_rect(wall + 0.17, y - 0.88, wall + 0.41, y - 0.58, 0.004), 0.5, 0.53, "book", 0.002
    )
    extrude(
        rounded_rect(wall + 0.19, y - 0.86, wall + 0.39, y - 0.61, 0.004),
        0.53,
        0.555,
        "canvas",
        0.002,
    )


def _tall_plant(x, y):
    revolve(
        [(0, 0), (0.145, 0), (0.175, 0.05), (0.18, 0.4), (0.165, 0.4), (0.16, 0.35), (0, 0.35)],
        (x, y, 0),
        "dome",
        36,
    )
    tube(
        [
            (x, y, 0.33),
            (x + 0.025, y - 0.01, 0.75),
            (x - 0.01, y - 0.02, 1.15),
            (x + 0.01, y - 0.03, 1.5),
        ],
        0.014,
        "stem",
        8,
    )
    tube(
        [(x + 0.02, y - 0.01, 0.8), (x + 0.08, y - 0.05, 1.15), (x + 0.11, y - 0.09, 1.5)],
        0.009,
        "stem",
        7,
    )
    for i in range(11):
        angle = i * 2.4
        reach = 0.1 + 0.13 * (i * 5 % 7) / 6
        tip = (
            x + 0.03 + reach * math.cos(angle),
            y - 0.07 + reach * 0.8 * math.sin(angle),
            1.32 + 0.075 * i,
        )
        tube([(x, y - 0.02, 1.0 + 0.045 * i), tip], 0.005, "stem", 6)
        foliage(tip, 0.17, 95, 0.05, "leaf", 0.35)
    add_collider(x - 0.2, y - 0.2, x + 0.2, y + 0.2)


def _small_lamp(x, y):
    revolve([(0, 0), (0.055, 0), (0.055, 0.12), (0, 0.12)], (x, y, 0), "darkwood", 24)
    revolve(
        [(0, 0.12), (0.075, 0.13), (0.095, 0.17), (0.09, 0.22), (0.06, 0.255), (0, 0.265)],
        (x, y, 0),
        "lampshade",
        28,
    )
    point_light((x, y, 0.34), 0.08, 6, (1, 0.72, 0.42))
    add_collider(x - 0.09, y - 0.09, x + 0.09, y + 0.09)


def _corner_sofa(back):
    material = "olive"
    y0, y1 = 6.5, 8.74
    front, lounge_front, lounge_start = back - 0.94, back - 1.5, y1 - 0.88
    extrude(
        rounded_rect(front + 0.03, y0 + 0.03, back - 0.02, y1 - 0.02, 0.06), 0.016, 0.07, "black", 0
    )
    extrude(
        rounded_rect(lounge_front + 0.05, lounge_start + 0.04, back - 0.02, y1 - 0.03, 0.06),
        0.016,
        0.07,
        "black",
        0,
    )
    soft_slab(front + 0.02, y0 + 0.02, 0.06, back - 0.01, y1 - 0.01, 0.29, material, 0.06, 0.004, 8)
    soft_slab(
        lounge_front, lounge_start, 0.06, front + 0.1, y1 - 0.01, 0.29, material, 0.07, 0.004, 8
    )
    seat_start, seat_end = y0 + 0.24, lounge_start + 0.005
    seat_middle = (seat_start + seat_end) / 2
    for start, end in ((seat_start, seat_middle - 0.004), (seat_middle + 0.004, seat_end - 0.004)):
        soft_slab(front, start, 0.285, back - 0.22, end, 0.465, material, 0.065, 0.007, 10)
    soft_slab(
        lounge_front - 0.01,
        lounge_start,
        0.285,
        back - 0.22,
        y1 - 0.2,
        0.465,
        material,
        0.07,
        0.008,
        12,
    )
    soft_slab(back - 0.27, y0 + 0.03, 0.2, back, y1, 0.72, material, 0.1, 0.008, 12)
    soft_slab(front + 0.18, y1 - 0.23, 0.2, back - 0.02, y1, 0.66, material, 0.095, 0.008, 10)
    soft_slab(front - 0.02, y0, 0.06, back, y0 + 0.25, 0.6, material, 0.095, 0.008, 10)
    for start, end in ((seat_start + 0.02, seat_middle - 0.01), (seat_middle + 0.01, seat_end)):
        soft_slab(back - 0.42, start, 0.44, back - 0.22, end, 0.8, material, 0.085, 0.012, 10)
    for x, y, fabric, size, yaw, tilt in (
        (back - 0.5, y1 - 0.4, "creamb", 0.45, -0.4, 0.28),
        (back - 0.7, y1 - 0.51, "umber", 0.37, -0.26, 0.36),
        (back - 0.55, seat_end - 0.38, "creamb", 0.46, -1.42, 0.3),
    ):
        cushion((x, y, 0.455), size, size, 0.18, fabric, yaw=yaw, tilt=tilt)


def _sofa_blanket(back):
    y0 = 6.5
    front = back - 0.94
    columns = 22
    x0, x1 = front + 0.12, front + 0.6
    path = [
        (y0 + 0.6, 0.476),
        (y0 + 0.42, 0.478),
        (y0 + 0.285, 0.485),
        (y0 + 0.262, 0.53),
        (y0 + 0.245, 0.588),
        (y0 + 0.2, 0.612),
        (y0 + 0.12, 0.616),
        (y0 + 0.045, 0.606),
        (y0 - 0.004, 0.56),
        (y0 - 0.014, 0.45),
        (y0 - 0.018, 0.33),
        (y0 - 0.022, 0.21),
    ]
    mesh = bmesh.new()
    rows = []
    for i, (y, z) in enumerate(path):
        t = i / (len(path) - 1)
        row = []
        for j in range(columns + 1):
            fold = 0.012 * (1 + math.sin(j * 1.35)) if i > 7 else 0
            lift = 0.006 * (1 + math.sin(j * 1.35 + t * 3)) if i < 8 else 0.012 * math.sin(j * 0.5)
            row.append(
                mesh.verts.new((x0 + (x1 - x0) * j / columns + 0.05 * t, y - fold, z + lift))
            )
        rows.append(row)
    for upper, lower in itertools.pairwise(rows):
        for j in range(columns):
            mesh.faces.new((upper[j], upper[j + 1], lower[j + 1], lower[j]))
    mesh.normal_update()
    if sum(face.normal.z for face in mesh.faces) < 0:
        bmesh.ops.reverse_faces(mesh, faces=mesh.faces[:])
    add_mesh(mesh, "throw", smooth=80)
    for j in range(columns + 1):
        x = x0 + (x1 - x0) * j / columns + 0.05
        y = y0 - 0.022 - 0.012 * (1 + math.sin(j * 1.35))
        z = 0.21 + 0.012 * math.sin(j * 0.5)
        tube(
            [(x, y, z + 0.01), (x + random.uniform(-0.008, 0.008), y - 0.004, z - 0.07)],
            0.0035,
            "throw",
            5,
        )


def _sofa_lamp(back):
    x, y = back - 0.24, 8.9
    cylinder(x, y, 0, 0.02, 0.12, "black", 28)
    tube(
        [(x, y, 0.02), (x, y, 1.42)]
        + [
            (x - 0.1 + 0.1 * math.cos(angle), y, 1.42 + 0.1 * math.sin(angle))
            for angle in (0.4, 0.8, 1.2, 1.57)
        ]
        + [(x - 0.1, y, 1.5)],
        0.009,
        "black",
        10,
    )
    revolve(
        [
            (0, 0.17),
            (0.06, 0.165),
            (0.13, 0.12),
            (0.165, 0.05),
            (0.17, 0),
            (0.16, 0),
            (0.12, 0.1),
            (0, 0.15),
        ],
        (x - 0.1, y - 0.05, 1.33),
        "lampshade",
        32,
    )
    point_light((x - 0.1, y - 0.05, 1.3), 0.07, 11, (1, 0.74, 0.46))


def _corner_sofa_area(back):
    _corner_sofa(back)
    _sofa_blanket(back)
    add_collider(back - 0.94, 6.5, back, 8.74)
    add_collider(back - 1.5, 8.74 - 0.88, back, 8.74)
    _sofa_lamp(back)


def _projector(x, z):
    y = MIDDLE_Y
    for along in (-0.12, 0.12):
        for across in (-0.08, 0.08):
            cylinder(x + across, y + along, z, z + 0.015, 0.014, "black", 12)
    box(x - 0.13, y - 0.17, z + 0.012, x + 0.13, y + 0.17, z + 0.132, "white", 0.03, 4)

    def facing(front):
        return Matrix.Translation((front, y - 0.06, z + 0.072)) @ Matrix.Rotation(-pi / 2, 4, "Y")

    revolve(
        [(0, 0), (0.05, 0), (0.055, 0.012), (0.043, 0.016), (0.04, 0.006), (0, 0.004)],
        (0, 0, 0),
        "black",
        36,
        rotation=facing(x - 0.128),
    )
    revolve(
        [(0, 0), (0.036, 0), (0.03, 0.01), (0, 0.014)],
        (0, 0, 0),
        "blackgloss",
        36,
        rotation=facing(x - 0.13),
    )
    for i in range(6):
        box(
            x - 0.02 + i * 0.014,
            y - 0.1705,
            z + 0.04,
            x - 0.013 + i * 0.014,
            y - 0.169,
            z + 0.105,
            "black",
            0,
        )


def _projector_shelf(wall):
    y, z = MIDDLE_Y, 1.62
    box(wall - 0.34, y - 0.95, z, wall - 0.001, y + 0.95, z + 0.04, "walnutw", 0.004)
    box(wall - 0.05, y - 0.9, z - 0.006, wall - 0.035, y + 0.9, z - 0.001, "led", 0)
    strip_light((wall - 0.052, y, z - 0.012), 1.8, 18, rotation=(0, 0, pi / 2))
    top = z + 0.04
    _projector(wall - 0.17, top)
    vase(wall - 0.17, y + 0.74, top, 1.5, "pot")
    book_y = y + 0.36
    for thickness, height, material in (
        (0.026, 0.21, "umber"),
        (0.032, 0.19, "book"),
        (0.022, 0.22, "olive"),
        (0.03, 0.2, "canvas"),
        (0.026, 0.18, "darkwood"),
        (0.03, 0.215, "book"),
    ):
        box(wall - 0.24, book_y, top, wall - 0.1, book_y + thickness, top + height, material, 0.002)
        book_y += thickness + 0.002
    trailing_plant(wall - 0.16, y - 0.72, top, 1.2)


def _walnut_coffee_table(x, y):
    extrude(pebble_outline(x, y, 0.335, 0.54), 0.345, 0.4, "darkwood", 0.018, 4)
    extrude(pebble_outline(x, y + 0.03, 0.2, 0.31), 0.016, 0.35, "darkwood", 0.02, 3)
    add_collider(x - 0.36, y - 0.56, x + 0.36, y + 0.56)
    revolve(
        [
            (0, 0),
            (0.05, 0),
            (0.09, 0.06),
            (0.092, 0.11),
            (0.06, 0.165),
            (0.052, 0.19),
            (0.044, 0.19),
            (0, 0.15),
        ],
        (x + 0.02, y + 0.22, 0.4),
        "dome",
        30,
    )
    branches(x + 0.02, y + 0.22, 0.57, 0.24, 10, 0.17, 0.038, 46)
    florets((x + 0.02, y + 0.22, 0.74), 0.15, 34, 0.016, "creamb", 0.6)
    extrude(rounded_rect(x - 0.19, y - 0.12, x + 0.03, y + 0.1, 0.004), 0.4, 0.424, "book", 0.002)
    extrude(
        rounded_rect(x - 0.17, y - 0.1, x + 0.02, y + 0.09, 0.004), 0.424, 0.444, "greyfab", 0.002
    )
    revolve(
        [
            (0, 0),
            (0.035, 0),
            (0.07, 0.035),
            (0.076, 0.055),
            (0.068, 0.053),
            (0.03, 0.014),
            (0, 0.012),
        ],
        (x + 0.06, y - 0.26, 0.4),
        "walnutw",
        28,
    )


def walnut_drawers():
    _drawers(WEST)
    _tall_plant(WEST + 0.32, 8.87)
    _small_lamp(WEST + 0.63, 8.8)


def walnut_seating():
    _corner_sofa_area(EAST - 0.045)
    _projector_shelf(EAST - 0.036)
    _walnut_coffee_table(1.5, 7.16)
