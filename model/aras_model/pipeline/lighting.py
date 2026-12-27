"""Works out how light falls on every surface, by day and with the lamps on."""

import json
import math
from typing import NamedTuple

import bpy
import numpy as np
from mathutils import Vector
from scipy.ndimage import distance_transform_edt

from ..plan import plan_x, plan_y
from ..scene import Door, Light
from .meshes import LIGHTMAP_UV, TEXTURE_UV, delete_faces, editing, select_only
from .packing import KITCHEN_TAG, LIGHTS_FILE, door_in, fan_in, mesh_name

DAY = "day"
LAMPS = "lamps"
TIMES = (DAY, LAMPS)
EDGE_SPREAD = 6

SKY_COLOR = (0.80, 0.90, 1.0)
SKY_GLOW = (0.55, 0.65, 0.78)
SUN_COLOR = (1, 0.9, 0.76)
SUN_DIRECTION = (-0.42, -0.80, -0.50)
WINDOW_DEPTH = 0.02

FACING_SOUTH = (-math.pi / 2, 0, 0)
FACING_NORTH = (math.pi / 2, 0, 0)
FACING_WEST = (0, math.pi / 2, 0)

# Left and right on the plan, y in metres, bottom, top, watts per square metre, direction.
WINDOWS = (
    (301, 541, plan_y(200) + WINDOW_DEPTH, 1.0, 2.75, 85, FACING_SOUTH),
    (822, 977, plan_y(200) + WINDOW_DEPTH, 0.5, 2.3, 62, FACING_SOUTH),
    (1134, 1367, plan_y(200) + WINDOW_DEPTH, 0.6, 2.3, 62, FACING_SOUTH),
    (961, 1003, plan_y(1202), 1.5, 2.15, 50, FACING_NORTH),
    (1213, 1278, plan_y(1202), 1.45, 2.1, 50, FACING_NORTH),
)


class Quality(NamedTuple):
    resolution: int
    samples: int


def sky_light(position, size, watts, rotation):
    return Light("sky", position, size, watts, SKY_COLOR, rotation)


def _daylight():
    for left, right, y, bottom, top, strength, rotation in WINDOWS:
        x0, x1 = plan_x(left), plan_x(right)
        size = (x1 - x0, top - bottom)
        position = ((x0 + x1) / 2, y, (bottom + top) / 2)
        yield sky_light(position, size, strength * size[0] * size[1], rotation)
    y0, y1 = plan_y(1384), plan_y(1230)
    kitchen_window = (plan_x(957), (y0 + y1) / 2, 1.6)
    yield sky_light(kitchen_window, (1.02, y1 - y0), 60 * (y1 - y0), FACING_WEST)


def read_lights(folder):
    saved = json.loads((folder / LIGHTS_FILE).read_text())
    return [Light(**settings) for settings in saved]


def _add_lamp(light):
    if light.kind in ("strip", "sky"):
        lamp = bpy.data.lights.new("lamp", "AREA")
        lamp.shape = "RECTANGLE"
        lamp.size, lamp.size_y = light.size
        lamp.spread = math.radians(170)
        lamp.energy = light.watts
    elif light.kind == "spot":
        lamp = bpy.data.lights.new("lamp", "SPOT")
        lamp.shadow_soft_size, lamp.spot_size = light.size
        lamp.spot_blend = 1
        lamp.energy = light.watts * 4
    else:
        lamp = bpy.data.lights.new("lamp", "POINT")
        lamp.shadow_soft_size = light.size[0]
        lamp.energy = light.watts
    lamp.color = light.color
    item = bpy.data.objects.new("lamp", lamp)
    item.location = light.position
    item.rotation_euler = light.rotation
    bpy.context.scene.collection.objects.link(item)


def _add_sun():
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 5
    sun.angle = 0.03
    sun.color = SUN_COLOR
    item = bpy.data.objects.new("sun", sun)
    item.rotation_euler = Vector(SUN_DIRECTION).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(item)


def light_scene(time, lamps, daylight=()):
    """Replaces all lights with either the daylight or the lamps."""
    for item in [item for item in bpy.data.objects if item.type == "LIGHT"]:
        bpy.data.objects.remove(item)
    is_day = time == DAY
    for light in (*_daylight(), *daylight) if is_day else lamps:
        _add_lamp(light)
    if is_day:
        _add_sun()
    scene = bpy.context.scene
    scene.world = scene.world or bpy.data.worlds.new("world")
    scene.world.use_nodes = True
    glow = SKY_GLOW if is_day else (0, 0, 0)
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (*glow, 1)


def _set_up_renderer(samples):
    bpy.context.scene.render.engine = "CYCLES"
    cycles = bpy.context.scene.cycles
    cycles.samples = samples
    cycles.use_adaptive_sampling = False
    cycles.max_bounces = 7
    cycles.diffuse_bounces = 6
    cycles.glossy_bounces = 1
    cycles.sample_clamp_indirect = 4
    cycles.caustics_reflective = False
    cycles.use_light_tree = True


def _take_out(item, belongs):
    """Moves the faces whose material `belongs` into their own mesh, which casts no shadows."""
    names = [material.name for material in item.data.materials]
    taken = item.copy()
    taken.data = item.data.copy()
    bpy.context.scene.collection.objects.link(taken)
    delete_faces(taken.data, lambda face: not belongs(names[face.material_index]))
    delete_faces(item.data, lambda face: belongs(names[face.material_index]))
    taken.visible_diffuse = taken.visible_glossy = taken.visible_shadow = False
    return taken


def take_out_doors(item, folder):
    """Moves the doors into their own mesh, half open, where they cast no shadows.

    Visitors can move them, so no door may leave its shadow on a wall, and both sides need light.
    """
    names = [material.name for material in item.data.materials]
    doors = _take_out(item, door_in)
    settings = json.loads((folder / "scene.json").read_text())["doors"]
    half_closed = {door["name"]: Door(**door).matrix(0.5) for door in settings}
    with editing(doors.data) as edited:
        for vertex in edited.verts:
            name = door_in(names[vertex.link_faces[0].material_index])
            vertex.co = half_closed[name] @ vertex.co
    return doors


def _spread_past_edges(light, is_painted):
    """Fills the pixels around each piece; done here so no mesh paints over another one."""
    distance, (rows, columns) = distance_transform_edt(~is_painted, return_indices=True)
    return np.where(distance[..., None] <= EDGE_SPREAD, light[rows, columns], 0)


def bake(items, quality, path):
    """Paints the light that reaches the meshes into one picture and saves its raw values."""
    size = quality.resolution
    picture = bpy.data.images.new("lightmap", size, size, float_buffer=True, alpha=True)
    picture.generated_color = (0, 0, 0, 0)
    picture.colorspace_settings.name = "Non-Color"
    for material in {material for item in items for material in item.data.materials}:
        node = material.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = picture
        material.node_tree.nodes.active = node
    for item in items:
        layers = item.data.uv_layers
        layers.active = layers[LIGHTMAP_UV]
        layers[TEXTURE_UV].active_render = False
        layers[LIGHTMAP_UV].active_render = True
    select_only(*items)
    _set_up_renderer(quality.samples)
    bpy.ops.object.bake(
        type="DIFFUSE",
        pass_filter={"DIRECT", "INDIRECT"},
        margin=0,
        use_clear=True,
    )
    pixels = np.empty(size * size * 4, np.float32)
    picture.pixels.foreach_get(pixels)
    top_down = pixels.reshape(size, size, 4)[::-1]
    light = _spread_past_edges(top_down[..., :3], is_painted=top_down[..., 3] > 0)
    np.save(path, light.astype(np.float16))
    bpy.data.images.remove(picture)


def is_kitchen_material(name):
    return name.endswith(f"|{KITCHEN_TAG}")


def bake_home(folder, target, time, quality):
    """`target` is the fixed parts, the loose furniture, or the fixed parts of empty rooms."""
    bpy.ops.wm.open_mainfile(filepath=str(folder / "home.blend"))
    lamps = read_lights(folder)
    items = bpy.data.objects
    for group in ("fixed", "loose"):
        items[mesh_name(group, is_baked=False)].hide_render = True
    fixed, loose = (items[mesh_name(group, is_baked=True)] for group in ("fixed", "loose"))
    blades = _take_out(loose, fan_in)
    if target == "empty":
        loose.hide_render = blades.hide_render = True
        lamps = [lamp for lamp in lamps if not lamp.is_loose and not lamp.is_kitchen]
        names = [material.name for material in fixed.data.materials]
        delete_faces(fixed.data, lambda face: is_kitchen_material(names[face.material_index]))
    doors = take_out_doors(fixed, folder)
    light_scene(time, lamps)
    parts = (loose, blades) if target == "loose" else (fixed, doors)
    bake(
        [part for part in parts if part.data.polygons],
        quality,
        raw_light_path(folder, target, time),
    )


def raw_light_path(folder, target, time):
    return folder / f"light-{target}-{time}.npy"
