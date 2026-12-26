"""Leaves and flowers."""

import math
import random

import bmesh
from mathutils import Matrix, Vector

from .shapes import add_mesh

GOLDEN_ANGLE = 2.39996


def florets(centre, radius, count, size, material, squash=0.8):
    """A ball of small four-petal flowers."""
    mesh = bmesh.new()
    for i in range(count):
        z = 1 - 1.55 * (i + 0.5) / count
        angle = i * GOLDEN_ANGLE
        ring = math.sqrt(max(0, 1 - z * z))
        outward = Vector((ring * math.cos(angle), ring * math.sin(angle), z))
        spread = 1 + random.uniform(-0.1, 0.06)
        base = Vector(centre) + Vector((outward.x, outward.y, outward.z * squash)) * radius * spread
        side = outward.orthogonal().normalized()
        side = Matrix.Rotation(random.random() * 6, 3, outward) @ side
        other_side = outward.cross(side)
        for petal in range(4):
            turn = petal * math.pi / 2
            along = math.cos(turn) * side + math.sin(turn) * other_side
            across = outward.cross(along)
            corners = [
                base,
                base + size * (0.55 * along + 0.4 * across) + outward * size * 0.25,
                base + size * along + outward * size * 0.12,
                base + size * (0.55 * along - 0.4 * across) + outward * size * 0.25,
            ]
            mesh.faces.new([mesh.verts.new(corner) for corner in corners[::-1]])
    return add_mesh(mesh, material, smooth=0)


def foliage(centre, radius, count, size, material="leaf", upward=0.6):
    """A loose cloud of folded leaves."""
    mesh = bmesh.new()
    for _ in range(count):
        outward = Vector(
            (random.gauss(0, 1), random.gauss(0, 1), random.uniform(-0.2, 1.2) + upward)
        ).normalized()
        base = Vector(centre) + outward * radius * random.uniform(0.35, 1)
        side = outward.orthogonal().normalized()
        side = Matrix.Rotation(random.random() * 6, 3, outward) @ side
        along = (outward + side * 0.8).normalized()
        across = along.cross(outward).normalized()
        above = across.cross(along)
        length = size * random.uniform(0.7, 1.2)
        middle = base + along * length * 0.35 + above * length * 0.06
        corners = [
            base,
            middle + across * length * 0.26,
            base + along * length - above * length * 0.12,
            middle - across * length * 0.26,
        ]
        stem, left, tip, right = (mesh.verts.new(corner) for corner in corners)
        mesh.faces.new((stem, left, tip))
        mesh.faces.new((stem, tip, right))
    return add_mesh(mesh, material, smooth=0)
