"""Joins a built home into four large meshes and saves everything the next steps need."""

import json

import bpy

from ..home import build_home
from ..materials import KINDS_WITHOUT_LIGHTMAP, MATERIALS, base_name, material_of
from ..plan import SHARED_BATHROOM, is_within, lighting_room_at
from .meshes import join, save_charts, unwrap_for_lightmap

STRETCHED_RUGS = ("rugl", "rugm", "rugb")
CHART_MARGINS = {"fixed": 0.0018, "loose": 0.0011}
KITCHEN_TAG = "kit"
DOOR_TAG = "door-"
FAN_TAG = "fan-"
LIGHTS_FILE = "lights.json"
BATHROOM_CEILING_MARGIN = 5


def mesh_name(group, is_baked):
    return f"{group}_{'baked' if is_baked else 'live'}"


def has_lightmap(item):
    return material_of(item).kind not in KINDS_WITHOUT_LIGHTMAP


def stretch_rug_textures(items):
    """Rug pictures cover the whole rug once instead of repeating."""
    for item in items:
        if base_name(item) not in STRETCHED_RUGS:
            continue
        mesh = item.data
        xs = [vertex.co.x for vertex in mesh.vertices]
        ys = [vertex.co.y for vertex in mesh.vertices]
        x0, y0, width, depth = min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)
        texture = mesh.uv_layers[0].data
        for corner in mesh.loops:
            spot = mesh.vertices[corner.vertex_index].co
            texture[corner.index].uv = ((spot.x - x0) / width, (spot.y - y0) / depth)


def tagged_material(name, *tags):
    """A copy of a material named "material|room|tag", which the website reads."""
    full_name = "|".join((name, *tags))
    existing = bpy.data.materials.get(full_name)
    if existing:
        return existing
    material = bpy.data.materials[name].copy()
    material.name = full_name
    return material


def reaches_out_of_bathroom(mesh, face):
    """A ceiling piece can start above the bathroom and continue over the living room."""
    spots = (mesh.vertices[index].co for index in face.vertices)
    return not all(
        is_within(SHARED_BATHROOM, spot.x, spot.y, BATHROOM_CEILING_MARGIN) for spot in spots
    )


def _room_of(item, face):
    room = lighting_room_at(face.center.x, face.center.y)
    is_shared_ceiling = room == "bath2" and base_name(item) == "ceil"
    if is_shared_ceiling and reaches_out_of_bathroom(item.data, face):
        return "main"
    return room


def tags_of(item):
    kitchen = (KITCHEN_TAG,) if item["is_kitchen"] else ()
    door = (DOOR_TAG + item["door"],) if item["door"] else ()
    fan = (FAN_TAG + item["fan"],) if item["fan"] else ()
    return (*kitchen, *door, *fan)


def _name_in(material_name, tag):
    last_tag = material_name.split("|")[-1]
    return last_tag.removeprefix(tag) if last_tag.startswith(tag) else None


def door_in(material_name):
    """The door that a tagged material moves with, if any."""
    return _name_in(material_name, DOOR_TAG)


def fan_in(material_name):
    """The fan that a tagged material turns with, if any."""
    return _name_in(material_name, FAN_TAG)


def _tag_materials(item):
    name, mesh = base_name(item), item.data
    tags = tags_of(item)
    rooms = [_room_of(item, face) for face in mesh.polygons]
    slots = {room: index for index, room in enumerate(dict.fromkeys(rooms))}
    mesh.materials.clear()
    for room in slots:
        mesh.materials.append(tagged_material(name, room, *tags))
    mesh.polygons.foreach_set("material_index", [slots[room] for room in rooms])


def pack_home(design, folder):
    home = build_home(design)
    stretch_rug_textures(home.meshes)
    groups = {}
    for item in home.meshes:
        groups.setdefault((item["group"], has_lightmap(item)), []).append(item)
    for item in home.meshes:
        _tag_materials(item)
    for (group, is_baked), items in groups.items():
        joined = join(items, mesh_name(group, is_baked))
        if is_baked:
            unwrap_for_lightmap(joined, CHART_MARGINS[group])
            save_charts(joined.data, folder / f"charts-{group}.npz")
    save_scene(folder, MATERIALS, home)
    save_lights(folder, home.lights)
    bpy.ops.wm.save_as_mainfile(filepath=str(folder / "home.blend"))


def save_scene(folder, materials, home, colliders=None):
    scene = {
        "mats": {name: material.for_website() for name, material in materials.items()},
        "col": home.colliders if colliders is None else colliders,
        "doors": [door.as_dict() for door in home.doors],
        "fans": [fan.as_dict() for fan in home.fans],
    }
    (folder / "scene.json").write_text(json.dumps(scene))


def save_lights(folder, lights):
    (folder / LIGHTS_FILE).write_text(json.dumps([light.as_dict() for light in lights]))
