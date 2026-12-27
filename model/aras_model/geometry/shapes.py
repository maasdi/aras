"""Solid shapes. Each one is added to the home that is being built."""

import itertools
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

from ..materials import blender_material
from ..scene import add_collider, home

SHARP_EDGE = 0.6


def add_mesh(mesh, material, grain="z", smooth=40, rotation=None, position=None, collides=False):
    """Adds a bmesh to the home. `smooth` is the largest angle that is shaded as a curve."""
    material = home.material_swaps.get(material, material)
    if rotation is not None:
        is_angle = not isinstance(rotation, Matrix)
        mesh.transform(Matrix.Rotation(rotation, 4, "Z") if is_angle else rotation)
    if position is not None:
        mesh.transform(Matrix.Translation(Vector(position)))
    mesh.normal_update()
    _project_texture(mesh, "xyz".index(grain))
    _set_shading(mesh, smooth)
    if collides:
        xs = [vertex.co.x for vertex in mesh.verts]
        ys = [vertex.co.y for vertex in mesh.verts]
        add_collider(min(xs), min(ys), max(xs), max(ys))
    data = bpy.data.meshes.new(material)
    mesh.to_mesh(data)
    mesh.free()
    data.materials.append(blender_material(material))
    item = bpy.data.objects.new(material, data)
    item["group"] = home.group
    item["is_kitchen"] = home.in_kitchen
    item["door"] = home.current_door
    item["fan"] = home.current_fan
    bpy.context.scene.collection.objects.link(item)
    home.meshes.append(item)
    return item


def _project_texture(mesh, grain_axis):
    layer = mesh.loops.layers.uv.new("UVMap")
    for face in mesh.faces:
        normal = [abs(value) for value in face.normal]
        facing = normal.index(max(normal))
        axes = [axis for axis in (0, 1, 2) if axis != facing]
        along = grain_axis if grain_axis in axes else axes[1]
        across = next(axis for axis in axes if axis != along)
        for corner in face.loops:
            corner[layer].uv = (corner.vert.co[across], corner.vert.co[along])


def _set_shading(mesh, smooth):
    for face in mesh.faces:
        face.smooth = smooth > 0
    if smooth <= 0:
        return
    limit = math.radians(smooth)
    for edge in mesh.edges:
        if len(edge.link_faces) == 2 and edge.calc_face_angle(0) > limit:
            edge.smooth = False


def bevel_edges(mesh, width, segments=2, edges=None):
    if width <= 0:
        return
    edges = edges or [
        edge
        for edge in mesh.edges
        if len(edge.link_faces) == 2 and edge.calc_face_angle(0) > SHARP_EDGE
    ]
    bmesh.ops.bevel(
        mesh,
        geom=edges,
        offset=width,
        segments=segments,
        affect="EDGES",
        profile=0.5,
        clamp_overlap=True,
    )


def box_mesh(x0, y0, z0, x1, y1, z1, bevel=0.004, segments=2):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    z0, z1 = sorted((z0, z1))
    size = (x1 - x0, y1 - y0, z1 - z0)
    centre = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    mesh = bmesh.new()
    bmesh.ops.create_cube(mesh, size=1)
    for vertex in mesh.verts:
        vertex.co = Vector(c + v * s for c, v, s in zip(centre, vertex.co, size))
    bevel_edges(mesh, min(bevel, *(side * 0.45 for side in size)), segments)
    return mesh


def box(x0, y0, z0, x1, y1, z1, material, bevel=0.004, segments=2, **options):
    return add_mesh(box_mesh(x0, y0, z0, x1, y1, z1, bevel, segments), material, **options)


def extruded_mesh(outline, z0, z1, bevel=0.004, segments=2):
    mesh = bmesh.new()
    bottom = [mesh.verts.new((x, y, z0)) for x, y in outline]
    top = [mesh.verts.new((x, y, z1)) for x, y in outline]
    following = [*outline[1:], outline[0]]
    signed_area = sum(ax * by - bx * ay for (ax, ay), (bx, by) in zip(outline, following))
    if signed_area < 0:
        bottom.reverse()
        top.reverse()
    mesh.faces.new(top)
    mesh.faces.new(bottom[::-1])
    _join_rings(mesh, bottom, top)
    mesh.normal_update()
    if bevel > 0:

        def is_flat(edge):
            return abs(edge.verts[0].co.z - edge.verts[1].co.z) < 1e-6

        bevel_edges(mesh, bevel, segments, [edge for edge in mesh.edges if is_flat(edge)])
    return mesh


def extrude(outline, z0, z1, material, bevel=0.004, segments=2, **options):
    return add_mesh(extruded_mesh(outline, z0, z1, bevel, segments), material, **options)


def _join_rings(mesh, first, second):
    count = len(first)
    for i in range(count):
        following = (i + 1) % count
        mesh.faces.new((first[i], first[following], second[following], second[i]))


def _close_tube(mesh, rings):
    for first, second in itertools.pairwise(rings):
        _join_rings(mesh, first, second)
    mesh.faces.new(rings[0][::-1])
    mesh.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(mesh, faces=mesh.faces[:])


def revolve(profile, position, material, segments=28, ribs=0, flip=False, **options):
    """Turns a (radius, height) profile around a vertical line, like a potter's wheel."""
    mesh = bmesh.new()
    rings = []
    for radius, z in profile:
        if radius <= 1e-5:
            rings.append([mesh.verts.new((0, 0, z))])
            continue
        ring = []
        for i in range(segments):
            angle = 2 * math.pi * i / segments
            ribbed = radius * (1 + ribs * math.cos(i * math.pi))
            ring.append(mesh.verts.new((ribbed * math.cos(angle), ribbed * math.sin(angle), z)))
        rings.append(ring)
    for lower, upper in itertools.pairwise(rings):
        for i in range(segments):
            j = (i + 1) % segments
            corners = (
                lower[i % len(lower)],
                lower[j % len(lower)],
                upper[j % len(upper)],
                upper[i % len(upper)],
            )
            corners = list(dict.fromkeys(corners))
            if len(corners) > 2:
                mesh.faces.new(corners)
    bmesh.ops.recalc_face_normals(mesh, faces=mesh.faces[:])
    if flip:
        bmesh.ops.reverse_faces(mesh, faces=mesh.faces[:])
    return add_mesh(mesh, material, position=position, **options)


def cylinder(x, y, z0, z1, radius, material, segments=20, **options):
    profile = [(0, z0), (radius, z0), (radius, z1), (0, z1)]
    return revolve(profile, (x, y, 0), material, segments, **options)


def cone_mesh(radius, height, segments):
    mesh = bmesh.new()
    tip = mesh.verts.new((0, 0, height))
    angles = [2 * math.pi * i / segments for i in range(segments)]
    ring = [mesh.verts.new((radius * math.cos(a), radius * math.sin(a), 0)) for a in angles]
    for start, end in zip(ring, [*ring[1:], ring[0]]):
        mesh.faces.new((start, end, tip))
    return mesh


def tube(points, radius, material, segments=8, **options):
    points = [Vector(point) for point in points]
    mesh = bmesh.new()
    rings = []
    up = None
    for i, point in enumerate(points):
        ahead = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
        if up is None:
            up = ahead.orthogonal().normalized()
        up = (up - ahead * up.dot(ahead)).normalized()
        side = ahead.cross(up)
        angles = [2 * math.pi * j / segments for j in range(segments)]
        rings.append(
            [
                mesh.verts.new(point + radius * (math.cos(angle) * up + math.sin(angle) * side))
                for angle in angles
            ]
        )
    _close_tube(mesh, rings)
    return add_mesh(mesh, material, **options)


def sweep(path, profile_at, material, **options):
    """Moves a profile along a flat path. `profile_at` gets how far along it is, from 0 to 1."""
    lengths = [0]
    for start, end in itertools.pairwise(path):
        lengths.append(lengths[-1] + math.dist(start, end))
    mesh = bmesh.new()
    rings = []
    for i, (x, y) in enumerate(path):
        before = path[max(i - 1, 0)]
        after = path[min(i + 1, len(path) - 1)]
        ahead = Vector((after[0] - before[0], after[1] - before[1])).normalized()
        side = Vector((ahead.y, -ahead.x))
        profile = profile_at(lengths[i] / lengths[-1])
        rings.append(
            [mesh.verts.new((x + side.x * offset, y + side.y * offset, z)) for offset, z in profile]
        )
    _close_tube(mesh, rings)
    return add_mesh(mesh, material, **options)


def loft(layers, material, **options):
    """Joins stacked (outline, height) layers that have the same number of points."""
    mesh = bmesh.new()
    rings = [[mesh.verts.new((x, y, z)) for x, y in outline] for outline, z in layers]
    _close_tube(mesh, rings)
    return add_mesh(mesh, material, **options)
