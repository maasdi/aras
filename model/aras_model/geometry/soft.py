"""Pillows, padding and curtains."""

import itertools
import math
import random

import bmesh
from mathutils import Matrix, Vector, noise

from .shapes import add_mesh, box_mesh, tube

PILLOW_LAYER = "pillow"


def _pillow_rim(width, height, dent, segments=48):
    def squared(value):
        return math.copysign(abs(value) ** 0.31, value)

    rim = []
    for i in range(segments):
        angle = 2 * math.pi * i / segments
        u, v = squared(math.cos(angle)), squared(math.sin(angle))
        x = u * width / 2 * (1 - 0.05 * (1 - v * v))
        z = v * height / 2 * (1 - 0.045 * (1 - u * u))
        if v > 0:
            z -= dent * height * math.exp(-((u / 0.34) ** 2)) * v
        rim.append((x, max(z, -height / 2 * 0.95)))
    return rim


def cushion(position, width, height, thickness, material, yaw=0, tilt=0, piping=True, dent=0.018):
    """An upright pillow, leaning back by `tilt` and turned by `yaw`."""
    shift = random.random() * 50
    rings = 9
    rotation = Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(-tilt, 4, "X")
    rim = _pillow_rim(width, height, dent)
    count = len(rim)
    lift = height / 2 * 0.95

    def bulge(i, x, z, distance, side):
        angle = 2 * math.pi * i / count
        fold = (
            max(0, abs(math.sin(2 * angle)) - 0.45)
            * distance**3
            * (1 - distance)
            * 3.2
            * math.sin(angle * 22 + shift)
        )
        return (
            thickness
            / 2
            * (1 - distance**2.7) ** 0.56
            * (
                1
                - 0.16 * z / (height / 2)
                + 0.20 * noise.noise(Vector((x * 8 + shift, z * 8, side * 3)))
                + 0.5 * fold
            )
        )

    mesh = bmesh.new()
    edge = [mesh.verts.new((x, 0, z)) for x, z in rim]
    for side in (-1, 1):
        centre = mesh.verts.new((0, side * thickness / 2, -0.03 * height))
        inner = None
        for ring in range(1, rings + 1):
            distance = math.sin(math.pi / 2 * ring / rings)
            if ring == rings:
                outer = edge
            else:
                outer = []
                for i, (rim_x, rim_z) in enumerate(rim):
                    x = rim_x * distance
                    z = rim_z * distance - 0.03 * height * (1 - distance)
                    outer.append(mesh.verts.new((x, side * bulge(i, x, z, distance, side), z)))
            for i in range(count):
                j = (i + 1) % count
                if inner is None:
                    mesh.faces.new((centre, outer[i], outer[j]))
                else:
                    mesh.faces.new((inner[i], outer[i], outer[j], inner[j]))
            inner = outer
    bmesh.ops.recalc_face_normals(mesh, faces=mesh.faces[:])
    layer = mesh.faces.layers.int.new(PILLOW_LAYER)
    for face in mesh.faces:
        face[layer] = 1
    rim_vertices = set(edge)
    for line in mesh.edges:
        line.seam = line.verts[0] in rim_vertices and line.verts[1] in rim_vertices
    bmesh.ops.translate(mesh, verts=mesh.verts[:], vec=(0, 0, lift))
    item = add_mesh(mesh, material, smooth=180, position=position, rotation=rotation)
    if piping:
        tube(
            [(x, 0, z + lift) for x, z in rim + rim[:1]],
            0.0042,
            material,
            5,
            position=position,
            rotation=rotation,
        )
    return item


def soft_slab(
    x0,
    y0,
    z0,
    x1,
    y1,
    z1,
    material,
    bevel=0.05,
    wrinkle=0.006,
    cuts=16,
    segments=4,
    frequency=3,
    drape=0,
):
    """A padded slab with gentle wrinkles. `drape` adds hanging folds to the sides."""
    mesh = box_mesh(x0, y0, z0, x1, y1, z1, bevel, segments)
    long_edges = [edge for edge in mesh.edges if edge.calc_length() > 0.2]
    bmesh.ops.subdivide_edges(mesh, edges=long_edges, cuts=cuts, use_grid_fill=True)
    mesh.normal_update()
    for vertex in mesh.verts:
        spot = vertex.co * frequency
        depth = noise.noise(spot) + 0.5 * noise.noise(spot * 2.3)
        if drape:
            folds = math.sin(vertex.co.x * 23 + vertex.co.y * 19 + 2 * noise.noise(spot))
            depth += drape * folds * max(0, 1 - abs(vertex.normal.z) * 1.6)
        vertex.co += vertex.normal * wrinkle * depth
    return add_mesh(mesh, material, smooth=70)


def curtain(x0, x1, y, z0, z1, material, depth=0.035, wavelength=0.11):
    columns = max(12, int(abs(x1 - x0) / wavelength * 10))
    phase = random.random() * 9
    mesh = bmesh.new()
    rows = []
    for r in range(7):
        z = z1 + (z0 - z1) * r / 6
        row = []
        for i in range(columns + 1):
            x = x0 + (x1 - x0) * i / columns
            angle = (
                2 * math.pi * x / wavelength
                + phase
                + 0.9 * noise.noise(Vector((x * 3, phase, z * 0.25)))
            )
            swing = depth * (
                0.75 + 0.35 * noise.noise(Vector((x * 4, phase, z * 0.4))) + 0.15 * r / 6
            )
            row.append(
                mesh.verts.new(
                    (x + 0.25 * swing * math.sin(2 * angle), y + swing * math.sin(angle), z)
                )
            )
        rows.append(row)
    for upper, lower in itertools.pairwise(rows):
        for i in range(columns):
            mesh.faces.new((upper[i], lower[i], lower[i + 1], upper[i + 1]))
    return add_mesh(mesh, material, smooth=80)
