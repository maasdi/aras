"""Ceilings, doors, windows and the lamps and coolers fixed to them."""

import itertools
import math
from math import pi

import bmesh
from mathutils import Matrix, Vector

from ..geometry import add_mesh, bevel_edges, box, revolve, tube
from ..plan import plan_x, plan_y
from ..scene import Door, home, strip_light
from .decor import downlight, switch

ENTRY_CEILING = 2.5
LIVING_CEILING = 2.85
DOOR_TRIM = 0.05


def _ceiling_edge():
    """The curved line where the low ceiling meets the high living room ceiling."""
    x0, x1, y = plan_x(301), plan_x(775), plan_y(1165)
    r = 0.45
    path = [(x1, plan_y(695))] + [
        (x1, plan_y(701) - (plan_y(701) - (y + r)) * i / 14) for i in range(15)
    ]
    path += [
        (x1 - r + r * math.cos(-t), y + r - r * math.sin(t))
        for t in [pi / 2 * i / 14 for i in range(1, 15)]
    ]
    return path + [(x1 - r - (x1 - r - x0) * i / 10, y) for i in range(1, 11)]


def _offset_path(path, distance):
    points = []
    for i, (x, y) in enumerate(path):
        before = path[max(i - 1, 0)]
        after = path[min(i + 1, len(path) - 1)]
        ahead = Vector((after[0] - before[0], after[1] - before[1])).normalized()
        points.append((x + ahead.y * distance, y - ahead.x * distance))
    return points


def _low_ceiling():
    path = _ceiling_edge()
    radius = 0.14
    profile = [(0, LIVING_CEILING)] + [
        (-radius * (1 - math.cos(t)), ENTRY_CEILING + radius - radius * math.sin(t))
        for t in [pi / 2 * i / 8 for i in range(9)]
    ]
    mesh = bmesh.new()
    rows = [
        [mesh.verts.new((x, y, z)) for x, y in _offset_path(path, offset)] for offset, z in profile
    ]
    for upper, lower in itertools.pairwise(rows):
        for i in range(len(path) - 1):
            mesh.faces.new((upper[i], upper[i + 1], lower[i + 1], lower[i]))
    corners = [
        (301, 1408),
        (514, 1408),
        (514, 1499),
        (935, 1499),
        (935, 1200),
        (839, 1200),
        (839, 843),
        (1057, 843),
        (1057, 701),
    ]
    outline = _offset_path(path, -radius) + [(plan_x(x), plan_y(y)) for x, y in corners]
    mesh.faces.new([mesh.verts.new((x, y, ENTRY_CEILING)) for x, y in outline])
    bmesh.ops.triangulate(mesh, faces=[face for face in mesh.faces if len(face.verts) > 4])
    bmesh.ops.remove_doubles(mesh, verts=mesh.verts[:], dist=0.0001)
    bmesh.ops.recalc_face_normals(mesh, faces=mesh.faces[:])
    mesh.normal_update()
    if max(mesh.faces, key=lambda face: face.calc_area()).normal.z > 0:
        bmesh.ops.reverse_faces(mesh, faces=mesh.faces[:])
    add_mesh(mesh, "ceil", smooth=50)


def cove_light(x0, y0, x1, y1, z, watts_per_metre, rotation=(0, 0, 0)):
    length = max(abs(x1 - x0), abs(y1 - y0))
    strip_light(((x0 + x1) / 2, (y0 + y1) / 2, z), length, watts_per_metre * length, rotation)


def ceilings():
    west, east, north, south = plan_x(301), plan_x(775), plan_y(323), plan_y(1165)
    box(west + 0.13, south - 0.25, LIVING_CEILING, east + 0.3, north - 0.27, 3.0, "ceil", 0.004, 1)
    _low_ceiling()
    cove_light(west + 0.05, south + 0.1, west + 0.05, north - 0.05, 2.95, 9, (0, 0, pi / 2))
    cove_light(west + 0.1, north - 0.08, plan_x(719), north - 0.08, 2.95, 10)
    west, east, south, north = plan_x(743), plan_x(1057), plan_y(681), plan_y(220)
    for x0, y0, x1, y1 in (
        (west, south, west + 0.28, north),
        (east - 0.2, south, east, north),
        (west + 0.28, north - 0.3, east - 0.2, north),
        (west + 0.28, south, east - 0.2, south + 0.25),
    ):
        box(x0, y0, 2.62, x1, y1, 2.85, "ceil", 0.004, 1)
    west, east, south, north = plan_x(1080), plan_x(1421), plan_y(947), plan_y(220)
    box(west, south, LIVING_CEILING, east, north - 0.25, 3.0, "ceil", 0.004, 1)
    cove_light(west + 0.05, north - 0.08, east - 0.05, north - 0.08, 2.95, 8)


def door_frame(left, top, right, bottom, runs_along_x):
    x0, y1, x1, y0 = plan_x(left), plan_y(top), plan_x(right), plan_y(bottom)
    jamb = 0.045
    trim_depth = 0.016
    sunk = 0.004
    if runs_along_x:
        box(x0, y0, 0, x0 + jamb, y1, 2.15, "doorframe")
        box(x1 - jamb, y0, 0, x1, y1, 2.15, "doorframe")
        box(x0, y0, 2.105, x1, y1, 2.15, "doorframe")
        for back, front in ((y0 - trim_depth, y0 + sunk), (y1 - sunk, y1 + trim_depth)):
            box(x0 - DOOR_TRIM, back, 0, x0 + 0.01, front, 2.2, "doorframe", 0)
            box(x1 - 0.01, back, 0, x1 + DOOR_TRIM, front, 2.2, "doorframe", 0)
            box(x0 + 0.01, back, 2.14, x1 - 0.01, front, 2.2, "doorframe", 0)
    else:
        box(x0, y0, 0, x1, y0 + jamb, 2.15, "doorframe")
        box(x0, y1 - jamb, 0, x1, y1, 2.15, "doorframe")
        box(x0, y0, 2.105, x1, y1, 2.15, "doorframe")
        for back, front in ((x0 - trim_depth, x0 + sunk), (x1 - sunk, x1 + trim_depth)):
            box(back, y0 - DOOR_TRIM, 0, front, y0 + 0.01, 2.2, "doorframe", 0)
            box(back, y1 - 0.01, 0, front, y1 + DOOR_TRIM, 2.2, "doorframe", 0)
            box(back, y0 + 0.01, 2.14, front, y1 - 0.01, 2.2, "doorframe", 0)


def door_leaf(x0, y0, x1, y1, handle):
    box(x0, y0, 0.01, x1, y1, 2.1, "door", 0.003, collides=True, grain="z")
    runs_along_x = abs(x1 - x0) > abs(y1 - y0)
    handle_x, handle_y = handle
    for side in (-1, 1):
        if runs_along_x:
            y = y1 if side > 0 else y0
            tube([(handle_x, y, 1.02), (handle_x, y + side * 0.045, 1.02)], 0.009, "steel")
            tube(
                [
                    (handle_x, y + side * 0.045, 1.02),
                    (
                        handle_x + (0.12 if handle_x < (x0 + x1) / 2 else -0.12),
                        y + side * 0.045,
                        1.02,
                    ),
                ],
                0.009,
                "steel",
            )
        else:
            x = x1 if side > 0 else x0
            tube([(x, handle_y, 1.02), (x + side * 0.045, handle_y, 1.02)], 0.009, "steel")
            tube(
                [
                    (x + side * 0.045, handle_y, 1.02),
                    (
                        x + side * 0.045,
                        handle_y + (0.12 if handle_y < (y0 + y1) / 2 else -0.12),
                        1.02,
                    ),
                ],
                0.009,
                "steel",
            )


def window_frame(
    left, top, right, bottom, z0, z1, panes, rail=None, runs_along_x=True, frosted=False
):
    depth, bar = 0.05, 0.045
    x0, x1, y0, y1 = plan_x(left), plan_x(right), plan_y(bottom), plan_y(top)
    centre_x, centre_y = (x0 + x1) / 2, (y0 + y1) / 2
    start, end = (x0, x1) if runs_along_x else (y0, y1)

    def piece(from_, bottom_, to, top_, thickness=depth, material="frame", **options):
        if runs_along_x:
            box(
                from_,
                centre_y - thickness / 2,
                bottom_,
                to,
                centre_y + thickness / 2,
                top_,
                material,
                **options,
            )
        else:
            box(
                centre_x - thickness / 2,
                from_,
                bottom_,
                centre_x + thickness / 2,
                to,
                top_,
                material,
                **options,
            )

    edge = {"bevel": 0.003, "segments": 1}
    piece(start, z0, end, z0 + bar, **edge)
    piece(start, z1 - bar, end, z1, **edge)
    piece(start, z0 + bar, start + bar, z1 - bar, **edge)
    piece(end - bar, z0 + bar, end, z1 - bar, **edge)
    for i in range(1, panes):
        post = start + (end - start) * i / panes
        piece(post - 0.035, z0 + bar, post + 0.035, z1 - bar, **edge)
    if rail:
        piece(start + bar, rail - 0.03, end - bar, rail + 0.03, 0.056, **edge)
    piece(
        start + bar,
        z0 + bar,
        end - bar,
        z1 - bar,
        0.006,
        "frost" if frosted else "glass",
        bevel=0,
        smooth=0,
    )


def swinging_door(name, open_box, closed_middle, turn, handle):
    """A door modelled open that turns left around its hinge until it is closed."""
    x0, y0, x1, y1 = open_box
    rotation = Matrix.Rotation(turn, 2)
    middle = Vector(((x0 + x1) / 2, (y0 + y1) / 2))
    closed = Vector(closed_middle)
    pivot = (Matrix.Identity(2) - rotation).inverted() @ (closed - rotation @ middle)
    reach = rotation @ Vector((x1 - x0, y1 - y0)) / 2
    reach = Vector((abs(reach.x), abs(reach.y)))
    closed_box = (*(closed - reach), *(closed + reach))
    with home.moving(Door(name, open_box, closed_box, tuple(pivot), turn)):
        door_leaf(x0, y0, x1, y1, (0, y0 + handle))


def doors():
    for opening in (
        (934, 681, 1038, 701, True),
        (1057, 718, 1080, 826, False),
        (882, 843, 980, 863, True),
        (1099, 947, 1197, 966, True),
        (320, 1408, 450, 1428, True),
    ):
        door_frame(*opening)
    x, y = plan_x(1034), plan_y(677)
    closed_middle = plan_x(986), plan_y(681) - 0.03
    swinging_door("bed2", (x, y, x + 0.04, y + 0.72), closed_middle, pi / 2, handle=0.65)
    x, y = plan_x(1080) + 0.03, plan_y(832)
    closed_middle = plan_x(1080) - 0.03, plan_y(772)
    swinging_door("master", (x, y - 0.76, x + 0.04, y), closed_middle, pi, handle=0.07)
    for name, left, wall in (("bath2", 882, 863), ("bath1", 1099, 966)):
        x, y = plan_x(left + 2), plan_y(wall + 2)
        closed_middle = plan_x(left + 49), plan_y(wall) + 0.03
        swinging_door(name, (x, y - 0.68, x + 0.04, y), closed_middle, pi / 2, handle=0.07)
    y = plan_y(1420)
    door_leaf(plan_x(320) + 0.045, y, plan_x(450) - 0.045, y + 0.045, (plan_x(450) - 0.13, 0))


def windows():
    window_frame(822, 200, 977, 220, 0.5, 2.3, 2, rail=1.0)
    window_frame(1134, 200, 1367, 220, 0.6, 2.3, 3, rail=1.08)
    window_frame(935, 1230, 955, 1384, 1.08, 2.1, 2, runs_along_x=False)
    window_frame(961, 1181, 1003, 1200, 1.5, 2.15, 1, frosted=True)
    window_frame(1213, 1181, 1278, 1200, 1.45, 2.1, 1, frosted=True)


def air_conditioner(x, y, z, facing):
    profile = [(0, 0), (0, 0.29), (0.17, 0.29), (0.205, 0.27), (0.215, 0.2), (0.2, 0.05), (0.15, 0)]
    mesh = bmesh.new()
    length = 0.82
    left = [
        mesh.verts.new((x + facing * depth, y - length / 2, z + height))
        for depth, height in profile
    ]
    right = [
        mesh.verts.new((x + facing * depth, y + length / 2, z + height))
        for depth, height in profile
    ]
    count = len(profile)
    mesh.faces.new(left)
    mesh.faces.new(right[::-1])
    for i in range(count):
        mesh.faces.new((left[i], right[i], right[(i + 1) % count], left[(i + 1) % count]))
    bmesh.ops.recalc_face_normals(mesh, faces=mesh.faces[:])
    bevel_edges(mesh, 0.008, 2)
    add_mesh(mesh, "white")
    box(
        x + facing * 0.06,
        y - 0.36,
        z - 0.004,
        x + facing * 0.15,
        y + 0.36,
        z + 0.004,
        "black",
        0.001,
    )
    box(
        x + facing * 0.09,
        y - 0.36,
        z - 0.016,
        x + facing * 0.17,
        y + 0.36,
        z - 0.01,
        "white",
        0.002,
    )


def air_conditioners():
    air_conditioner(plan_x(719) - 0.035, plan_y(590), 2.36, -1)
    air_conditioner(plan_x(1080), plan_y(600), 2.45, 1)
    air_conditioner(plan_x(1057), plan_y(420), 2.28, -1)


def ceiling_lamps():
    for height, watts, places in (
        (
            LIVING_CEILING,
            11,
            (
                (370, 470),
                (510, 470),
                (650, 470),
                (370, 760),
                (510, 760),
                (650, 760),
                (400, 1010),
                (520, 1130),
                (720, 1010),
            ),
        ),
        (ENTRY_CEILING, 10, ((400, 1270), (560, 1350), (720, 1350), (840, 1290), (640, 1240))),
        (ENTRY_CEILING, 8, ((860, 772), (985, 772))),
        (2.845, 13 if home.is_walnut else 7, ((830, 330), (960, 330), (830, 560), (960, 560))),
        (
            LIVING_CEILING,
            9,
            ((1140, 330), (1140, 520), (1140, 740), (1300, 740), (1330, 330), (1150, 890)),
        ),
        (ENTRY_CEILING, 13, ((1160, 1060), (1250, 1060), (1360, 1060))),
    ):
        for x, y in places:
            downlight(plan_x(x), plan_y(y), height, watts)
    for x, y in ((925, 935), (1010, 985), (965, 1122)):
        downlight(plan_x(x), plan_y(y), ENTRY_CEILING, 17, color=(1, 0.89, 0.76))


def _sprinkler(position, rotation=None):
    profile = [(0, 0), (0.04, 0), (0.04, -0.005), (0.012, -0.01), (0.012, -0.035), (0, -0.035)]
    revolve(profile, position, "chrome", 16, rotation=rotation)


def sprinklers():
    for left, top, z in (
        (620, 1300, ENTRY_CEILING),
        (790, 1265, ENTRY_CEILING),
        (930, 772, ENTRY_CEILING),
        (1395, 715, LIVING_CEILING),
    ):
        _sprinkler((plan_x(left), plan_y(top), z))
    facing_east = Matrix.Rotation(-pi / 2, 4, "Y")
    facing_north = Matrix.Rotation(pi / 2, 4, "X")
    _sprinkler((plan_x(743) + 0.28, plan_y(330), 2.735), facing_east)
    _sprinkler((plan_x(1080), plan_y(335), 2.68), facing_east)
    _sprinkler((plan_x(1080), plan_y(690), 2.68), facing_east)
    _sprinkler((plan_x(705), plan_y(1165), 2.75), facing_north)


def switches():
    switch(plan_x(1080), plan_y(845), 1.25, 1, 0, 0.16)
    switch(plan_x(1050), plan_y(880), 1.25, -1, 0)
    switch(plan_x(870), plan_y(843), 1.25, 0, 1, 0.09)
    switch(plan_x(930) - 0.1, plan_y(681), 1.25, 0, 1)
    switch(plan_x(1080), plan_y(560), 0.3, 1, 0, 0.15)
