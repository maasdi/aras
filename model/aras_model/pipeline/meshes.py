"""Shared work on large joined meshes."""

import math
from contextlib import contextmanager

import bmesh
import bpy
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from ..geometry.soft import PILLOW_LAYER

LIGHTMAP_UV = "LM"
TEXTURE_UV = "UVMap"


def select_only(*items):
    bpy.ops.object.select_all(action="DESELECT")
    for item in items:
        item.select_set(True)
    bpy.context.view_layer.objects.active = items[0]


def join(items, name):
    select_only(*items)
    bpy.ops.object.join()
    joined = bpy.context.object
    joined.name = name
    joined.data.name = name
    return joined


@contextmanager
def editing(mesh):
    """Gives a bmesh to change, and writes the changes back."""
    edited = bmesh.new()
    edited.from_mesh(mesh)
    yield edited
    edited.to_mesh(mesh)
    edited.free()


def delete_faces(mesh, should_delete):
    with editing(mesh) as edited:
        faces = [face for face in edited.faces if should_delete(face)]
        bmesh.ops.delete(edited, geom=faces, context="FACES")


def connected_parts(edited):
    """The separate pieces of a mesh, each as a list of vertices."""
    seen = set()
    for first in edited.verts:
        if first in seen:
            continue
        seen.add(first)
        waiting, part = [first], []
        while waiting:
            vertex = waiting.pop()
            part.append(vertex)
            for edge in vertex.link_edges:
                other = edge.other_vert(vertex)
                if other not in seen:
                    seen.add(other)
                    waiting.append(other)
        yield part


def unwrap_for_lightmap(item, margin):
    """Lays every surface out flat, side by side, so light can be painted on it."""
    item.data.uv_layers.new(name=LIGHTMAP_UV)
    item.data.uv_layers.active_index = 1
    select_only(item)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(
        angle_limit=math.radians(60), island_margin=0, area_weight=0, scale_to_bounds=False
    )
    _unwrap_pillows(item.data)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(
        rotate=True, margin_method="FRACTION", margin=margin, shape_method="AABB"
    )
    bpy.ops.object.mode_set(mode="OBJECT")


def _unwrap_pillows(mesh):
    """Pillows get one piece per side, so no joins show on them."""
    edited = bmesh.from_edit_mesh(mesh)
    layer = edited.faces.layers.int.get(PILLOW_LAYER)
    if layer is None or not any(face[layer] for face in edited.faces):
        return
    bpy.ops.mesh.select_all(action="DESELECT")
    for face in edited.faces:
        face.select = face[layer] == 1
    bmesh.update_edit_mesh(mesh)
    bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0)
    bpy.ops.mesh.select_all(action="SELECT")


def save_charts(mesh, path):
    """Saves which triangles belong to the same flat piece ("chart") of the lightmap."""
    mesh.calc_loop_triangles()
    corner_count = len(mesh.loops)
    uv = np.empty(corner_count * 2, "f4")
    mesh.uv_layers[LIGHTMAP_UV].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    vertices = np.empty(corner_count, "i4")
    mesh.loops.foreach_get("vertex_index", vertices)
    triangles = np.empty(len(mesh.loop_triangles) * 3, "i4")
    mesh.loop_triangles.foreach_get("loops", triangles)
    triangles = triangles.reshape(-1, 3)

    keys = np.column_stack([vertices, np.round(uv * 20000).astype("i4")])
    _, node = np.unique(keys, axis=0, return_inverse=True)
    node = node.ravel()
    start = np.concatenate([node[triangles[:, 0]], node[triangles[:, 1]]])
    end = np.concatenate([node[triangles[:, 1]], node[triangles[:, 2]]])
    size = node.max() + 1
    links = coo_matrix((np.ones(len(start)), (start, end)), (size, size))
    _, chart = connected_components(links, directed=False)
    np.savez(
        path,
        uv=uv[triangles],
        chart=chart[node[triangles[:, 0]]],
        node=node[triangles].astype("i4"),
        vertex=vertices[triangles],
        normal=np.array([triangle.normal for triangle in mesh.loop_triangles], "f4"),
    )


def export_glb(path, items=()):
    if items:
        select_only(*items)
    bpy.ops.export_scene.gltf(
        filepath=str(path),
        use_selection=bool(items),
        export_materials="EXPORT",
        export_yup=True,
        export_apply=False,
        export_attributes=False,
        export_animations=False,
        export_skins=False,
    )
