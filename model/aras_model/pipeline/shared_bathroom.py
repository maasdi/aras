"""The second bathroom and the outdoor units, which both designs share as one model."""

import bmesh
import bpy

from ..designs import SHOW_UNIT
from ..home import build_home
from ..materials import MATERIALS, base_name
from ..plan import SHARED_BATHROOM, is_within, plan_x, plan_y
from ..scene import Light
from .finishing import is_on_ledge
from .lighting import (
    FACING_SOUTH,
    bake,
    light_scene,
    raw_light_path,
    read_lights,
    sky_light,
    take_out_doors,
)
from .meshes import delete_faces, editing, export_glb, join, save_charts, unwrap_for_lightmap
from .packing import (
    has_lightmap,
    reaches_out_of_bathroom,
    save_lights,
    save_scene,
    tagged_material,
    tags_of,
)

CHART_MARGIN = 0.002
CEILING_GAP = 0.0008
WARM = (1, 0.80, 0.58)


def _extra_lamps():
    """The balcony lamps, which only the outdoor units see."""
    return [
        Light("point", (plan_x(450), plan_y(262), 2.0), (0.25, 0), 9, WARM),
        Light("point", (plan_x(585), plan_y(236), 2.45), (0.12, 0), 7, WARM),
    ]


def _ledge_daylight():
    x0, x1 = plan_x(563), plan_x(717)
    size = (x1 - x0, 2.6)
    position = ((x0 + x1) / 2, plan_y(214) - 0.004, 1.45)
    return [sky_light(position, size, 48 * size[0] * size[1], FACING_SOUTH)]


def _face_places(item):
    """Where each face belongs: "bath2", "out" for the ledge, or nothing for other rooms."""
    mesh, is_ceiling = item.data, base_name(item) == "ceil"
    edited = bmesh.new()
    edited.from_mesh(mesh)
    edited.faces.ensure_lookup_table()
    places = []
    for face in mesh.polygons:
        is_inside = is_within(SHARED_BATHROOM, face.center.x, face.center.y)
        if is_inside and not (is_ceiling and reaches_out_of_bathroom(mesh, face)):
            places.append("bath2")
        else:
            places.append("out" if is_on_ledge(edited.faces[face.index]) else None)
    edited.free()
    return places


def _lower_ceiling(mesh):
    """Keeps this ceiling just below the ceiling in the main model."""
    with editing(mesh) as edited:
        for vertex in edited.verts:
            is_over_room = plan_x(861) < vertex.co.x < plan_x(1058) and plan_y(
                1182
            ) < vertex.co.y < plan_y(862)
            if is_over_room:
                vertex.co.z -= CEILING_GAP


def _copy_part(item, places, place):
    copy = item.copy()
    copy.data = item.data.copy()
    bpy.context.scene.collection.objects.link(copy)
    delete_faces(copy.data, lambda face: places[face.index] != place)
    if base_name(item) == "ceil":
        _lower_ceiling(copy.data)
    copy.data.materials.clear()
    copy.data.materials.append(
        tagged_material(base_name(item), place, item["group"], *tags_of(item))
    )
    return copy


def _split_home(home):
    """Takes the shared parts out of the home; the rest stays to block and bounce light."""
    baked, live = [], []
    for item in home.meshes:
        places = _face_places(item)
        parts = live if not has_lightmap(item) else baked
        for place in ("bath2", "out"):
            if place in places:
                parts.append(_copy_part(item, places, place))
        if parts is live or all(places):
            bpy.data.objects.remove(item)
        elif any(places):
            delete_faces(item.data, lambda face, places=places: places[face.index])
    return join(baked, "bathroom_baked"), join(live, "bathroom_live")


def _is_bathroom_collider(collider):
    x0, y0, x1, y1, _ = collider
    return is_within(SHARED_BATHROOM, (x0 + x1) / 2, (y0 + y1) / 2)


def pack_bathroom(folder):
    home = build_home(SHOW_UNIT)
    baked, live = _split_home(home)
    unwrap_for_lightmap(baked, CHART_MARGIN)
    save_charts(baked.data, folder / "charts-bathroom.npz")
    names = {
        material.name.split("|")[0] for item in (baked, live) for material in item.data.materials
    }
    colliders = [collider for collider in home.colliders if _is_bathroom_collider(collider)]
    save_scene(folder, {name: MATERIALS[name] for name in sorted(names)}, home, colliders)
    export_glb(folder / "model.glb", (baked, live))
    bpy.ops.wm.save_as_mainfile(filepath=str(folder / "home.blend"))
    save_lights(folder, home.lights)


def bake_bathroom(folder, target, time, quality):
    """`target` is the furnished or the empty bathroom."""
    bpy.ops.wm.open_mainfile(filepath=str(folder / "home.blend"))
    baked = bpy.data.objects["bathroom_baked"]
    bpy.data.objects["bathroom_live"].hide_render = True
    if target == "empty":
        names = [material.name for material in baked.data.materials]
        delete_faces(baked.data, lambda face: "loose" in names[face.material_index].split("|"))
    doors = take_out_doors(baked, folder)
    light_scene(time, [*read_lights(folder), *_extra_lamps()], _ledge_daylight())
    bake((baked, doors), quality, raw_light_path(folder, target, time))
