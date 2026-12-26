"""The view around the building: trees, roads and towers under a day or evening sky."""

import json
import math
import random
from typing import NamedTuple

import bmesh
import bpy
from mathutils import Matrix, Vector
from PIL import Image

from ..shell import outside_walls

SEED = 4
GROUND = -14
CAMERA = (4, 10, 1.6)
TREE_COUNT = 620
TOWER_COUNT = 34
FLOOR_HEIGHT = 3.2
WINDOW_SPACING = 3.4
ROADS = (((0, 30), (400, 7)), ((0, -34), (400, 7)), ((42, 0), (7, 400)))
ROAD_CLEARANCE = 6
LEAVES_PER_BLOB = 900


class Sky(NamedTuple):
    colors: tuple
    cloud_color: tuple
    cloud_start: float
    brightness: float


DAY_SKY = Sky(
    colors=((0, (0.78, 0.87, 0.95)), (0.6, (0.24, 0.45, 0.78))),
    cloud_color=(1, 1, 1),
    cloud_start=0.47,
    brightness=1.1,
)
EVENING_SKY = Sky(
    colors=(
        (0, (1.0, 0.40, 0.26)),
        (0.13, (0.86, 0.30, 0.34)),
        (0.32, (0.36, 0.20, 0.42)),
        (0.75, (0.075, 0.10, 0.27)),
    ),
    cloud_color=(1.0, 0.42, 0.40),
    cloud_start=0.52,
    brightness=0.8,
)
SKIES = {"day": DAY_SKY, "evening": EVENING_SKY}


def _material(name, color, roughness=0.9, glow=0):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    inputs = material.node_tree.nodes["Principled BSDF"].inputs
    inputs["Base Color"].default_value = (*color, 1)
    inputs["Roughness"].default_value = roughness
    if glow:
        inputs["Emission Color"].default_value = (1, 0.75, 0.45, 1)
        inputs["Emission Strength"].default_value = glow
    return material


def _finish(edited, material):
    mesh = bpy.data.meshes.new("part")
    edited.to_mesh(mesh)
    edited.free()
    mesh.materials.append(material)
    return mesh


def _put(mesh, position, scale=(1, 1, 1), turn=0):
    item = bpy.data.objects.new("item", mesh)
    item.location = position
    item.scale = scale
    item.rotation_euler = (0, 0, turn)
    bpy.context.scene.collection.objects.link(item)


def _add_leaf(edited, centre, radius):
    outward = Vector((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0.25, 1))).normalized()
    reach = random.uniform(0.6, 1) * Vector((1, 1, 0.8)).length / 1.6
    stem = centre + outward * radius * reach
    along = outward.orthogonal().normalized()
    along = Matrix.Rotation(random.random() * 6, 3, outward) @ along
    across = (outward + Vector((0, 0, -0.4))).cross(along).normalized()
    length = random.uniform(0.12, 0.24)
    middle, half_width = stem + along * length * 0.5, across * length * 0.4
    corners = (stem, middle + half_width, stem + along * length, middle - half_width)
    edited.faces.new([edited.verts.new(corner) for corner in corners])


def _tree_crown(material):
    edited = bmesh.new()
    blobs = []
    for _ in range(9):
        centre = (random.gauss(0, 1.5), random.gauss(0, 1.5), random.uniform(4, 8.5))
        blobs.append((Vector(centre), random.uniform(1.2, 2.2)))
    for centre, radius in blobs:
        for _ in range(LEAVES_PER_BLOB):
            _add_leaf(edited, centre, radius)
    return _finish(edited, material)


def _is_on_road(x, y):
    return any(
        abs(y - cy) < ROAD_CLEARANCE if width > depth else abs(x - cx) < ROAD_CLEARANCE
        for (cx, cy), (width, depth) in ROADS
    )


def _plant_trees(crowns):
    edited = bmesh.new()
    bmesh.ops.create_cone(edited, segments=8, radius1=0.25, radius2=0.12, depth=6)
    trunk = _finish(edited, _material("trunk", (0.12, 0.08, 0.05)))
    for _ in range(TREE_COUNT):
        angle, distance = random.uniform(0, 6.283), 15 + 150 * random.random() ** 1.2
        x, y = distance * math.cos(angle), distance * math.sin(angle)
        if _is_on_road(x, y):
            continue
        scale = (random.uniform(0.9, 1.9),) * 3
        _put(random.choice(crowns), (x, y, GROUND), scale, random.random() * 6)
        _put(trunk, (x, y, GROUND + 2.5), scale)


def _add_ground():
    edited = bmesh.new()
    bmesh.ops.create_grid(edited, x_segments=1, y_segments=1, size=600)
    _put(_finish(edited, _material("grass", (0.10, 0.17, 0.05))), (0, 0, GROUND))
    edited = bmesh.new()
    bmesh.ops.create_cube(edited, size=1)
    road = _finish(edited, _material("road", (0.2, 0.2, 0.2)))
    for (x, y), size in ROADS:
        _put(road, (x, y, GROUND + 0.02), (*size, 0.05))


def _add_tower(position, size, turn, wall, dark_window, lit_window):
    x, y = position
    width, depth, height = size
    edited = bmesh.new()
    bmesh.ops.create_cube(edited, size=1)
    _put(_finish(edited, wall), (x, y, GROUND + height / 2), size, turn)
    dark, lit = bmesh.new(), bmesh.new()
    tower_turn = Matrix.Rotation(turn, 3, "Z")
    for floor in range(int(height / FLOOR_HEIGHT)):
        base = Vector((x, y, GROUND + floor * FLOOR_HEIGHT))
        for side in range(4):
            length, across = (width, depth) if side % 2 == 0 else (depth, width)
            side_turn = Matrix.Rotation(side * math.pi / 2, 3, "Z")
            for i in range(int(length / WINDOW_SPACING)):
                along = -length / 2 + WINDOW_SPACING / 2 + i * WINDOW_SPACING
                windows = lit if random.random() < 0.38 else dark
                corners = [
                    tower_turn @ (side_turn @ Vector((along + dx, -across / 2 - 0.05, 0)))
                    + base
                    + Vector((0, 0, dz))
                    for dx, dz in ((-1.2, 1), (1.2, 1), (1.2, 2.7), (-1.2, 2.7))
                ]
                windows.faces.new([windows.verts.new(corner) for corner in corners])
    _put(_finish(dark, dark_window), (0, 0, 0))
    _put(_finish(lit, lit_window), (0, 0, 0))


def _add_towers(is_evening):
    wall = _material("wall", (0.62, 0.60, 0.56))
    dark = _material("window", (0.05, 0.07, 0.09), 0.2)
    lit = _material("lit window", (0.5, 0.4, 0.3), 0.5, 3) if is_evening else dark
    for i in range(TOWER_COUNT):
        angle = i / TOWER_COUNT * 6.283 + random.uniform(-0.06, 0.06)
        distance = random.uniform(150, 380)
        position = distance * math.cos(angle), distance * math.sin(angle)
        size = random.uniform(18, 36), random.uniform(14, 20), random.uniform(30, 105)
        _add_tower(position, size, random.random() * 3, wall, dark, lit)


def _color_ramp(nodes, stops):
    ramp = nodes.new("ShaderNodeValToRGB")
    elements = ramp.color_ramp.elements
    for element, (position, color) in zip(list(elements), (stops[0], stops[-1])):
        element.position = position
        element.color = (*color, 1)
    for position, color in stops[1:-1]:
        elements.new(position).color = (*color, 1)
    return ramp


def _paint_sky(sky):
    world = bpy.data.worlds.new("sky")
    bpy.context.scene.world = world
    world.use_nodes = True
    nodes, links = world.node_tree.nodes, world.node_tree.links
    direction = nodes.new("ShaderNodeTexCoord").outputs["Generated"]

    split = nodes.new("ShaderNodeSeparateXYZ")
    links.new(direction, split.inputs[0])
    gradient = _color_ramp(nodes, sky.colors)
    links.new(split.outputs[2], gradient.inputs[0])

    stretch = nodes.new("ShaderNodeMapping")
    stretch.inputs["Scale"].default_value = (1, 1, 3.2)
    links.new(direction, stretch.inputs[0])
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.6
    noise.inputs["Detail"].default_value = 7
    links.new(stretch.outputs[0], noise.inputs["Vector"])
    clouds = _color_ramp(nodes, ((sky.cloud_start, (0, 0, 0)), (0.68, (1, 1, 1))))
    links.new(noise.outputs[0], clouds.inputs[0])

    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    links.new(clouds.outputs[0], mix.inputs[0])
    links.new(gradient.outputs[0], mix.inputs[6])
    mix.inputs[7].default_value = (*sky.cloud_color, 1)
    background = nodes["Background"]
    links.new(mix.outputs[2], background.inputs[0])
    background.inputs[1].default_value = sky.brightness


def _add_sun():
    light = bpy.data.lights.new("sun", "SUN")
    light.energy = 3.6
    light.angle = 0.02
    light.color = (1, 0.93, 0.82)
    item = bpy.data.objects.new("sun", light)
    item.rotation_euler = Vector((-0.5, 0.45, -0.75)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(item)


def _render(path, width, samples):
    camera = bpy.data.cameras.new("camera")
    camera.type = "PANO"
    camera.panorama_type = "EQUIRECTANGULAR"
    item = bpy.data.objects.new("camera", camera)
    item.rotation_euler = (math.pi / 2, 0, 0)
    item.location = CAMERA
    scene = bpy.context.scene
    scene.collection.objects.link(item)
    scene.camera = item
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x = width
    scene.render.resolution_y = width // 2
    scene.view_settings.view_transform = "Standard"
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def render_surroundings(time, build_folder, output_folder, width=3072, samples=32):
    """`time` is "day" or "evening"."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(SEED)
    is_evening = time == "evening"
    greens = ((0.055, 0.12, 0.03), (0.08, 0.16, 0.04), (0.11, 0.19, 0.05), (0.045, 0.10, 0.035))
    leaves = [_material("leaves", color) for color in greens]
    crowns = [_tree_crown(leaves[i % len(leaves)]) for i in range(5)]
    _add_ground()
    _plant_trees(crowns)
    _add_towers(is_evening)
    _paint_sky(SKIES[time])
    if not is_evening:
        _add_sun()
    picture = build_folder / f"{time}.png"
    _render(picture, width, samples)
    quality = 90 if is_evening else 88
    Image.open(picture).convert("RGB").save(output_folder / f"{time}.webp", quality=quality)


def save_outside_walls(folder):
    (folder / "facade.json").write_text(json.dumps(outside_walls()))
