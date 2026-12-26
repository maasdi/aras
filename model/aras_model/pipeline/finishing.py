"""Small repairs after the light is known, and the export to a 3D file."""

import bpy
import numpy as np
from mathutils import Vector

from ..plan import plan_x, plan_y
from .lighting import TIMES, raw_light_path
from .meshes import LIGHTMAP_UV, connected_parts, delete_faces, editing, export_glb
from .packing import mesh_name

THIN_FRAME = 0.03
THIN_FACE = 0.0045
LIGHTMAP_PIXEL = 1 / 2048
EDGE_INSET = 1.2 * LIGHTMAP_PIXEL
WALL_FACES = {
    0: [plan_x(pixel) for pixel in (1057, 1080, 839, 862, 980, 1197)],
    1: [plan_y(pixel) for pixel in (1408, 1428, 681, 701, 843, 863, 947, 966)],
    2: [],
}
FAR_AWAY = 9

SHEET = "bedwhite"
COVERS = ("duvet", "creamb")
BEDROOMS = ("master", "bed2")
SHEET_DROP = 0.03


class LightReader:
    """Reads how bright the lightmap is, day and lamps together."""

    def __init__(self, folder, *targets):
        pictures = [
            np.nan_to_num(np.load(raw_light_path(folder, target, time)).astype("f4")).mean(2)
            for target in targets
            for time in TIMES
        ]
        self.brightness = sum(pictures)

    def at(self, uv):
        size = self.brightness.shape[0]
        row = min(size - 1, int((1 - uv[1]) * size))
        column = min(size - 1, int(uv[0] * size))
        return float(self.brightness[row, column])


def _middle_uv(face, layer):
    return sum((corner[layer].uv for corner in face.loops), Vector((0, 0))) / len(face.loops)


def _closest_uv(face, vertex, layer):
    corner = min(face.loops, key=lambda corner: (corner.vert.co - vertex.co).length)
    return corner[layer].uv


def is_on_ledge(face):
    """The air conditioning ledge comes with the shared bathroom model."""
    return all(
        plan_x(561) - 0.02 <= vertex.co.x <= plan_x(719) + 0.005
        and plan_y(304) - 0.005 <= vertex.co.y <= plan_y(214) + 0.03
        for vertex in face.verts
    )


def _light_frame_edges(mesh, light):
    """The narrow sides of door frames and skirting take the light of their front."""
    names = [material.name for material in mesh.materials]
    with editing(mesh) as edited:
        layer = edited.loops.layers.uv[LIGHTMAP_UV]
        for part in connected_parts(edited):
            name = names[part[0].link_faces[0].material_index]
            if name.startswith(("doorframe", "trim")):
                _light_from_front(part, layer, light, is_skirting=name.startswith("trim"))


def _light_from_front(part, layer, light, is_skirting):
    sizes = [
        max(vertex.co[axis] for vertex in part) - min(vertex.co[axis] for vertex in part)
        for axis in range(3)
    ]
    axis = sizes.index(min(sizes))
    if sizes[axis] > THIN_FRAME:
        return
    faces = {face for vertex in part for face in vertex.link_faces}
    broad = [face for face in faces if abs(face.normal[axis]) > 0.9]
    broad = sorted(broad, key=lambda face: -face.calc_area())[:2]
    if len(broad) < 2:
        return

    def distance_to_wall(face):
        position = face.calc_center_median()[axis]
        return min((abs(position - wall) for wall in WALL_FACES[axis]), default=FAR_AWAY)

    def brightness(face):
        return light.at(_middle_uv(face, layer))

    front = max(broad, key=brightness if is_skirting else distance_to_wall)
    middle = _middle_uv(front, layer)
    for face in faces.difference(broad):
        for corner in face.loops:
            corner[layer].uv = _closest_uv(front, corner.vert, layer).lerp(middle, 0.04)


def _face_width(face):
    longest = max(edge.calc_length() for edge in face.edges)
    return face.calc_area() / max(longest, 1e-9) * (2 if len(face.verts) == 3 else 1)


def _light_thin_faces(mesh, light):
    """Faces too thin for their own light take it from a lit neighbour."""
    with editing(mesh) as edited:
        layer = edited.loops.layers.uv[LIGHTMAP_UV]
        thin = {face for face in edited.faces if _face_width(face) < THIN_FACE}
        changes = []
        for face in thin:
            ring = {near for vertex in face.verts for near in vertex.link_faces}
            neighbours = {
                near
                for ring_face in ring
                for vertex in ring_face.verts
                for near in vertex.link_faces
                if near not in thin and near.normal.dot(face.normal) > 0.3
            }
            if not neighbours:
                continue
            lit = {near: light.at(_middle_uv(near, layer)) for near in neighbours}
            brightest = max(lit.values())
            source = max(
                (near for near in neighbours if lit[near] >= 0.4 * brightest),
                key=lambda near: (near.material_index == face.material_index, near.calc_area()),
            )
            middle = _middle_uv(source, layer)
            for corner in face.loops:
                closest = _closest_uv(source, corner.vert, layer)
                inward = middle - closest
                share = min(0.5, EDGE_INSET / max(inward.length, 1e-9))
                changes.append((corner, closest + inward * share))
        for corner, uv in changes:
            corner[layer].uv = uv


def _extent(part, axis):
    values = [vertex.co[axis] for vertex in part]
    return min(values), max(values)


def _lower_sheets_under_covers(mesh):
    """Moves hidden bed sheets down so they do not poke through the covers."""
    names = [material.name.split("|") for material in mesh.materials]
    with editing(mesh) as edited:
        layers = []
        for part in connected_parts(edited):
            name, room = names[part[0].link_faces[0].material_index][:2]
            if name not in (SHEET, *COVERS) or room not in BEDROOMS:
                continue
            (x0, x1), (y0, y1), (_, top) = (_extent(part, axis) for axis in range(3))
            if y1 - y0 > 1.2 and top > 0.55 and x1 - x0 > 0.8:
                layers.append((name, room, x0, x1, part))
        for sheet_name, room, sheet_x0, sheet_x1, sheet in layers:
            if sheet_name != SHEET:
                continue
            for cover_name, cover_room, x0, x1, _ in layers:
                if cover_name == SHEET or cover_room != room:
                    continue
                start = x0 - 0.1 + (0.22 if sheet_x0 < x0 - 0.1 else 0)
                end = x1 + 0.1 - (0.22 if sheet_x1 > x1 + 0.1 else 0)
                for vertex in sheet:
                    if start < vertex.co.x < end and vertex.co.z > 0.45:
                        vertex.co.z -= SHEET_DROP


def finish_home(folder):
    """Repairs the packed home and writes model.glb."""
    bpy.ops.wm.open_mainfile(filepath=str(folder / "home.blend"))
    meshes = {
        (group, is_baked): bpy.data.objects[mesh_name(group, is_baked)].data
        for group in ("fixed", "loose")
        for is_baked in (True, False)
    }
    fixed_light = LightReader(folder, "fixed", "empty")
    for is_baked in (True, False):
        delete_faces(meshes["fixed", is_baked], is_on_ledge)
    _light_frame_edges(meshes["fixed", True], fixed_light)
    _lower_sheets_under_covers(meshes["loose", True])
    _light_thin_faces(meshes["fixed", True], fixed_light)
    _light_thin_faces(meshes["loose", True], LightReader(folder, "loose"))
    export_glb(folder / "model.glb")
