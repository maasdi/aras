"""The main bedroom."""

import math
from math import pi

import bmesh
from mathutils import Matrix

from ..geometry import (
    add_mesh,
    box,
    curtain,
    cylinder,
    extrude,
    florets,
    foliage,
    revolve,
    rounded_profile,
    rounded_rect,
    sweep,
    tube,
)
from ..plan import plan_x, plan_y
from ..scene import add_collider, home, place, point_light, strip_light
from .beds import Bed, make_bed, olive_blanket
from .decor import picture_frame, slat_wall

WEST = plan_x(1080)
EAST = plan_x(1421)
NORTH = plan_y(220)
PANEL_Y0, PANEL_Y1 = plan_y(862), NORTH - 0.28
PANEL_SPLIT = 1.08
WARDROBE_TOP = 2.50
VANITY_TOP = 0.73
SEATED_EYE_HEIGHT = 1.1


def _bed():
    bed = Bed(EAST - 2.09, plan_y(632), EAST - 0.09, plan_y(382), head=1)
    make_bed(
        bed,
        "duvet",
        (
            (0.42, 0.46, "greyfab", 0.5, 0.48),
            (-0.42, 0.46, "greyfab", 0.5, 0.48),
            (0, 0.5, "taupel", 0.5, 0.32),
        ),
    )
    add_collider(EAST - 2.15, bed.y0 - 0.05, EAST, bed.y1 + 0.05)
    return bed


def _headboard_wall():
    box(EAST - 0.02, PANEL_Y0, 0, EAST - 0.001, PANEL_Y1, 2.85, "bronze", 0)
    count = 6
    width = (PANEL_Y1 - PANEL_Y0) / count
    for i in range(count):
        y0 = PANEL_Y0 + width * i
        y1 = PANEL_Y0 + width * (i + 1)
        box(
            EAST - 0.045,
            y0 + 0.004,
            PANEL_SPLIT + 0.03,
            EAST - 0.02,
            y1 - 0.004,
            2.845,
            "wallmaster",
            0.003,
        )
        if not home.is_walnut:
            box(
                EAST - 0.08,
                y0 + 0.002,
                0,
                EAST - 0.02,
                y1 - 0.002,
                PANEL_SPLIT - 0.04,
                "headboard",
                0.006,
            )
    box(
        EAST - 0.085,
        PANEL_Y0,
        PANEL_SPLIT - 0.04,
        EAST - 0.02,
        PANEL_Y1,
        PANEL_SPLIT - 0.025,
        "bronze",
        0.002,
    )
    box(
        EAST - 0.062,
        PANEL_Y0,
        PANEL_SPLIT - 0.024,
        EAST - 0.05,
        PANEL_Y1,
        PANEL_SPLIT - 0.012,
        "led",
        0,
    )
    strip_light(
        (EAST - 0.056, (PANEL_Y0 + PANEL_Y1) / 2, PANEL_SPLIT - 0.008),
        PANEL_Y1 - PANEL_Y0,
        22,
        rotation=(pi, 0, pi / 2),
        width=0.02,
    )


def _bedside_table(y):
    x0, x1 = EAST - 0.525, EAST - 0.518
    box(EAST - 0.52, y - 0.23, 0.1, EAST - 0.08, y + 0.23, 0.52, "cream", 0.03, 4)
    for z in (0.12, 0.31):
        box(x0, y - 0.215, z, x1, y - 0.004, z + 0.18, "headboard", 0.004)
        box(x0, y + 0.004, z, x1, y + 0.215, z + 0.18, "headboard", 0.004)
    extrude(
        rounded_rect(EAST - 0.5, y - 0.21, EAST - 0.09, y + 0.21, 0.02),
        0.52,
        0.528,
        "blackgloss",
        0.002,
    )
    add_collider(EAST - 0.53, y - 0.23, EAST, y + 0.23)
    revolve([(0, 0), (0.05, 0), (0.05, -0.02), (0, -0.02)], (EAST - 0.28, y, 2.85), "black", 22)
    tube([(EAST - 0.28, y, 2.83), (EAST - 0.28, y, 1.24)], 0.0022, "black", 5)
    revolve(
        [(0.0, 0.28), (0.055, 0.28), (0.058, 0.26), (0.058, 0), (0.05, 0)],
        (EAST - 0.28, y, 0.96),
        "amber",
        26,
    )
    revolve(
        [(0, 0.18), (0.018, 0.17), (0.026, 0.13), (0.018, 0.09), (0, 0.085)],
        (EAST - 0.28, y, 0.96),
        "lampshade",
        16,
    )
    cylinder(EAST - 0.28, y, 1.14, 1.24, 0.014, "gold", 12)
    point_light((EAST - 0.28, y, 1.09), 0.03, 4.5, (1, 0.62, 0.3))


def _photo_and_tea_tray(bed):
    y = plan_y(660)
    box(EAST - 0.36, y, 0.53, EAST - 0.35, y + 0.13, 0.7, "steel", 0.004)
    box(EAST - 0.361, y + 0.015, 0.545, EAST - 0.3605, y + 0.115, 0.685, "book", 0)
    x, y = EAST - 1.55, bed.middle_y - 0.05
    extrude(
        rounded_rect(x - 0.15, y - 0.22, x + 0.15, y + 0.22, 0.015), 0.622, 0.64, "darkwood", 0.004
    )
    for dx, dy in ((-0.05, -0.08), (0.06, 0.02)):
        revolve(
            [(0, 0.003), (0.055, 0.008), (0.055, 0.012), (0, 0.008)],
            (x + dx, y + dy, 0.64),
            "ceramic",
            22,
        )
        revolve(
            [(0, 0), (0.02, 0), (0.034, 0.04), (0.036, 0.05), (0.032, 0.05), (0, 0.04)],
            (x + dx, y + dy, 0.65),
            "ceramic",
            22,
        )
    revolve(
        [(0, 0), (0.022, 0), (0.03, 0.05), (0.018, 0.08)],
        (x - 0.02, y + 0.13, 0.64),
        "glassware",
        16,
    )
    florets((x - 0.02, y + 0.13, 0.76), 0.06, 90, 0.02, "peony")


def _vanity(y0, y1):
    def against_wall(outline):
        return [(min(x, EAST - 0.03), y) for x, y in outline]

    y = (y0 + y1) / 2
    extrude(
        against_wall(rounded_rect(EAST - 0.44, y0, EAST + 0.2, y1, 0.06)),
        0.7,
        0.73,
        "marble",
        0.006,
    )
    extrude(
        against_wall(rounded_rect(EAST - 0.42, y0 + 0.015, EAST + 0.2, y1 - 0.015, 0.05)),
        0.585,
        0.698,
        "cream",
        0.006,
    )
    box(EAST - 0.425, y - 0.002, 0.59, EAST - 0.418, y + 0.002, 0.69, "bronze", 0)
    add_collider(EAST - 0.44, y0, EAST, y1)


def _wall_mirror(y):
    y0, y1, z0, z1 = y - 0.52, y + 0.5, 1.0, 1.62
    outline = rounded_rect(y0, z0, y1, z1, 0.12, 8)
    for inset, front, back, material in (
        (0, -0.075, -0.05, "bronze"),
        (0.012, -0.079, -0.0752, "mirror"),
    ):
        edge = [
            (min(max(along, y0 + inset), y1 - inset), min(max(z, z0 + inset), z1 - inset))
            for along, z in outline
        ]
        mesh = bmesh.new()
        near = [mesh.verts.new((EAST + front, along, z)) for along, z in edge]
        mesh.faces.new(near[::-1])
        far = [mesh.verts.new((EAST + back, along, z)) for along, z in edge]
        for i in range(len(edge)):
            j = (i + 1) % len(edge)
            mesh.faces.new((near[i], near[j], far[j], far[i]))
        bmesh.ops.recalc_face_normals(mesh, faces=mesh.faces[:])
        add_mesh(mesh, material, smooth=30)


def _dressing_mirror():
    """An arched mirror for the whole body, leaning on the wall between the bed and the window."""
    width, height, rail, foot = 0.9, 2.12, 0.055, 0.14
    radius = width / 2 - rail / 2
    turns = [pi * i / 32 for i in range(33)]
    top = [
        (-radius * math.cos(turn), height - width / 2 + radius * math.sin(turn)) for turn in turns
    ]
    outline = [(-radius, 0), *top, (radius, 0)]

    def flat_mirror():
        rounded_rail = rounded_profile(rail, 0, 0.045, 0.014, 4)
        sweep(outline, lambda _: rounded_rail, "darkwood", grain="y", smooth=60)
        box(-radius, 0, 0.001, radius, rail, 0.043, "darkwood", 0.01, 3, grain="x")
        extrude(outline, 0.004, 0.02, "darkwood", 0, grain="y")
        glass = bmesh.new()
        glass.faces.new([glass.verts.new((along, up, 0.026)) for along, up in outline[::-1]])
        add_mesh(glass, "tallmirror")

    lean = math.asin((foot - 0.005) / height)
    standing = Matrix.Rotation(-lean, 4, "Y") @ Matrix(
        ((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))
    )
    middle = NORTH - 0.69
    place(flat_mirror, Matrix.Translation((WEST + foot, middle, 0.002)) @ standing)


def _table_mirror(y):
    """A round make-up mirror with a ring of light, at the eyes of someone on the stool."""
    x, radius, ring = EAST - 0.2, 0.165, 0.02
    base = [(0, 0), (0.09, 0), (0.09, 0.008), (0.012, 0.016), (0, 0.016)]
    revolve(base, (x, y, VANITY_TOP), "gold", 40)
    cylinder(x, y, VANITY_TOP + 0.01, SEATED_EYE_HEIGHT - radius - ring, 0.007, "gold", 16)

    def round_face():
        cylinder(0, 0, -0.009, 0.009, radius + ring + 0.004, "gold", 72)
        cylinder(0, 0, 0.0095, 0.012, radius, "mirror", 72)
        glow = [(radius + 0.002, 0.0095), (radius + ring, 0.0095)]
        glow += [(radius + ring, 0.014), (radius + 0.002, 0.014), glow[0]]
        revolve(glow, (0, 0, 0), "led", 72)

    into_room = Matrix.Rotation(-pi / 2, 4, "Y")
    place(round_face, Matrix.Translation((x, y, SEATED_EYE_HEIGHT)) @ into_room)
    point_light((x - 0.06, y, SEATED_EYE_HEIGHT), 0.12, 3, (1, 0.86, 0.7))


def _stool_and_vanity_things(y):
    x = EAST - 0.52
    extrude(rounded_rect(x - 0.17, y - 0.24, x + 0.17, y + 0.24, 0.08), 0, 0.36, "darkwood", 0.01)
    extrude(
        rounded_rect(x - 0.2, y - 0.28, x + 0.2, y + 0.28, 0.1),
        0.36,
        0.46,
        "greyfab",
        0.04,
        4,
        smooth=70,
    )
    for dy in (-0.42, -0.32):
        revolve(
            [(0, 0), (0.03, 0), (0.042, 0.06), (0.028, 0.11), (0.036, 0.13)],
            (EAST - 0.2, y + dy, 0.73),
            "gold",
            24,
            ribs=0.05,
        )
        florets((EAST - 0.2, y + dy, 0.93), 0.085, 130, 0.026, "peony")
        foliage((EAST - 0.2, y + dy, 0.9), 0.09, 26, 0.05, "leaf")
    box_y = y + 0.42 if home.is_walnut else y + 0.07
    extrude(
        rounded_rect(EAST - 0.3, box_y - 0.13, EAST - 0.18, box_y + 0.13, 0.01),
        VANITY_TOP,
        VANITY_TOP + 0.05,
        "leather",
        0.004,
    )
    cylinder(EAST - 0.24, y - 0.18, 0.73, 0.8, 0.034, "book", 22)
    cylinder(EAST - 0.24, y - 0.18, 0.8, 0.808, 0.035, "steel", 22)


def _wardrobe_door(x0, x1, front, top):
    ribs = 16
    pitch = (x1 - x0 - 0.008) / ribs
    for i in range(ribs):
        x = x0 + 0.004 + pitch * (i + 0.5)
        box(
            x - pitch * 0.42,
            front - 0.02,
            0.06,
            x + pitch * 0.42,
            front - 0.004,
            0.79,
            "fluted",
            0.006,
            2,
        )
    for left, bottom, right, upper in (
        (x0 + 0.002, 0.84, x0 + 0.022, top - 0.045),
        (x1 - 0.022, 0.84, x1 - 0.002, top - 0.045),
        (x0 + 0.022, 0.84, x1 - 0.022, 0.86),
        (x0 + 0.022, top - 0.065, x1 - 0.022, top - 0.045),
    ):
        box(left, front - 0.02, bottom, right, front, upper, "frame", 0.002, 1)
    box(
        x0 + 0.022,
        front - 0.012,
        0.86,
        x1 - 0.022,
        front - 0.008,
        top - 0.065,
        "smoke",
        0,
        smooth=0,
    )


def _wardrobe_contents(x0, x1, back):
    for z in (1.85, 2.44):
        box(x0 + 0.06, back + 0.035, z - 0.008, x1 - 0.04, back + 0.05, z, "led", 0)
        strip_light(
            ((x0 + x1) / 2, back + 0.07, z - 0.02), x1 - x0 - 0.12, 7, color=(1, 0.78, 0.52)
        )
    for from_side, width, height, z in (
        (0.12, 0.42, 0.2, 1.885),
        (0.22, 0.3, 0.16, 2.09),
        (1.0, 0.4, 0.22, 1.885),
    ):
        box(
            x0 + from_side,
            back + 0.12,
            z,
            x0 + from_side + width,
            back + 0.45,
            z + height,
            "taupel",
            0.01,
        )
    box(x0 + 0.6, back + 0.15, 0.83, x0 + 0.95, back + 0.3, 1.08, "orange", 0.03, 3)
    box(x0 + 0.15, back + 0.2, 0.83, x0 + 0.36, back + 0.4, 0.98, "goldfab", 0.008)
    tube([(x0 + 0.05, back + 0.3, 1.78), (x1 - 0.035, back + 0.3, 1.78)], 0.012, "steel")
    for i, material in enumerate(("greyfab", "taupe", "linen", "black", "taupel")):
        x = x0 + 0.95 + i * 0.075
        box(x, back + 0.1, 1.0 + 0.05 * (i % 2), x + 0.035, back + 0.5, 1.74, material, 0.015, 3)


def _wardrobe():
    x0, x1, y0, y1 = plan_x(1217), EAST, plan_y(947), plan_y(866)
    top = WARDROBE_TOP
    inner0, inner1 = x0 + 0.045, x1 - 0.03
    width = (inner1 - inner0) / 3
    box(x0, y0, 0, inner0, y1, top, "fluted", 0.003)
    box(inner1, y0, 0, x1, y1, top, "fluted", 0.003)
    box(inner0, y0, top - 0.04, inner1, y1, top, "fluted", 0.003)
    box(inner0, y0 + 0.01, 0, inner1, y0 + 0.03, top - 0.04, "oaklight", 0)
    for z in (0.8, 1.86):
        box(inner0, y0 + 0.03, z, inner1, y1 - 0.03, z + (0.03 if z < 1 else 0.025), "cream", 0.002)
    box(inner0, y0 + 0.03, 0, inner1, y1 - 0.02, 0.8, "fluted", 0.002)
    add_collider(x0, y0, x1, y1 + 0.02)
    for i in range(3):
        _wardrobe_door(inner0 + width * i, inner0 + width * (i + 1), y1, top)
    _wardrobe_contents(x0, x1, y0)


def _reading_corner():
    x, y = plan_x(1137), plan_y(300)
    cylinder(x, y, 0.03, 0.1, 0.24, "black", 32)
    extrude(
        rounded_rect(x - 0.3, y - 0.3, x + 0.3, y + 0.3, 0.299, 14),
        0.1,
        0.42,
        "armchair",
        0.04,
        4,
        smooth=70,
    )
    back = [
        (x + 0.265 * math.cos(t), y + 0.265 * math.sin(t))
        for t in [-0.2 + 3.6 * i / 22 for i in range(23)]
    ]

    def back_profile(t):
        full = min(1, 0.6 + min(t, 1 - t) * 8)
        return rounded_profile(0.09 * full, 0.3, 0.68, 0.044 * full, 5)

    sweep(back, back_profile, "armchair", smooth=80)
    add_collider(x - 0.3, y - 0.3, x + 0.3, y + 0.3)
    x, y = plan_x(1206), plan_y(318)
    cylinder(x, y, 0, 0.02, 0.13, "black", 28)
    cylinder(x, y, 0.02, 0.48, 0.018, "black", 14)
    revolve([(0, 0), (0.2, 0), (0.205, 0.01), (0.2, 0.02), (0, 0.02)], (x, y, 0.48), "marble", 36)
    extrude(rounded_rect(x - 0.07, y - 0.05, x + 0.07, y + 0.05, 0.003), 0.5, 0.52, "book", 0.002)
    add_collider(x - 0.18, y - 0.18, x + 0.18, y + 0.18)


def _curtains():
    for x0, x1 in ((WEST + 0.02, plan_x(1130)), (plan_x(1376), EAST - 0.02)):
        curtain(x0, x1, NORTH - 0.15, 0.01, 2.99, "curtain", 0.045)
    for x0, x1 in ((plan_x(1120), plan_x(1150)), (plan_x(1352), plan_x(1385))):
        curtain(x0, x1, NORTH - 0.07, 0.01, 2.99, "sheer", 0.02, 0.07)
    add_collider(WEST, NORTH - 0.2, EAST, NORTH)


def _cover_strip_beside_wardrobe():
    wardrobe_side = PANEL_Y0 - 0.03
    box(EAST - 0.05, wardrobe_side, 0, EAST, PANEL_Y0, 2.85, "walnutw", 0)


def _walnut_headboard(bed):
    _cover_strip_beside_wardrobe()
    slat_wall(EAST - 0.02, -1, PANEL_Y0, PANEL_Y1, PANEL_SPLIT - 0.04)
    olive_blanket(bed)
    for side in (-1, 1):
        picture_frame(EAST - 0.0445, bed.middle_y + side * 0.42, 1.42, 0.5, 0.7, -1)


def main_bedroom():
    extrude(
        rounded_rect(plan_x(1118), plan_y(690), plan_x(1340), plan_y(330), 0.3, 14),
        0,
        0.014,
        "rugm",
        0.005,
    )
    bed = _bed()
    _headboard_wall()
    for y in (plan_y(660), plan_y(352)):
        _bedside_table(y)
    _photo_and_tea_tray(bed)
    if home.is_walnut:
        with home.materials():
            _walnut_headboard(bed)
    y0, y1 = plan_y(860), plan_y(700)
    middle = (y0 + y1) / 2
    _vanity(y0, y1)
    if home.is_walnut:
        _table_mirror(middle)
    else:
        _wall_mirror(middle)
    _stool_and_vanity_things(middle)
    _wardrobe()
    if home.is_walnut:
        _dressing_mirror()
    else:
        _reading_corner()
    _curtains()
