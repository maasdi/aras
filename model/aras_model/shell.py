"""Walls, floors, ceilings and skirting boards, built from the floor plan."""

import itertools
from collections import defaultdict
from functools import cache
from typing import NamedTuple

import bmesh
from mathutils import Vector

from .geometry import add_mesh, box
from .plan import (
    CEILING_HEIGHT,
    FLOOR_AREAS,
    OPENINGS,
    PILLARS,
    WALL_TOP_HEIGHT,
    WALLS,
    plan_x,
    plan_y,
)
from .scene import FIXED, WALL, add_collider, home

SOLID = 1
OUTSIDE = None

CEILING_HEIGHTS = {
    "main": CEILING_HEIGHT,
    "bed2": 2.845,
    "master": CEILING_HEIGHT,
    "bath1": 2.5,
    "bath2": 2.5,
    "balcony": 2.8,
    "ledge": 2.8,
    "foyer": 2.6,
}
FLOOR_MATERIALS = {
    "main": "tile",
    "bed2": "walnut",
    "master": "walnut",
    "bath1": "palefloor",
    "bath2": "bathfloor",
    "balcony": "balcfloor",
    "ledge": "balcfloor",
    "foyer": "tile",
}
# The side of each shower pillar, by its position on the plan, has the darker tiles.
DARK_PILLAR_SIDES = {("bath1", 1304): "slatewall", ("bath2", 1065): "bathdark"}
ROOMS_WITH_SKIRTING = ("main", "bed2", "master")
SKIRTING_HEIGHT = 0.08
SKIRTING_DEPTH = 0.012


class Cell(NamedTuple):
    room: str
    is_opening: bool = False


class Skirting(NamedTuple):
    runs_along_x: bool
    wall: float
    start: float
    end: float
    direction: int
    room: str


def _cuts(position):
    openings = [opening.area for opening in OPENINGS]
    rooms = [area for _, area in FLOOR_AREAS]
    areas = [*WALLS, *PILLARS, *openings, *rooms]
    return sorted({area[side] for area in areas for side in (position, position + 2)})


COLUMNS = _cuts(0)
ROWS = _cuts(1)
LAYERS = sorted({0, CEILING_HEIGHT} | {height for opening in OPENINGS for height in opening[1:3]})


def _cell_at(x, y, z):
    for area, bottom, top, room in OPENINGS:
        if area.contains(x, y):
            return Cell(room, is_opening=True) if bottom < z < top else SOLID
    if any(area.contains(x, y) for area in (*WALLS, *PILLARS)):
        return SOLID
    return next((Cell(room) for room, area in FLOOR_AREAS if area.contains(x, y)), OUTSIDE)


@cache
def _cells():
    """The home cut into blocks, each one solid, inside a room, or outside."""

    def middles(cuts):
        return [(start + end) / 2 for start, end in itertools.pairwise(cuts)]

    return {
        (i, j, k): _cell_at(x, y, z)
        for i, x in enumerate(middles(COLUMNS))
        for j, y in enumerate(middles(ROWS))
        for k, z in enumerate(middles(LAYERS))
    }


def _merge_squares(squares):
    """Joins neighbouring squares that hold the same value into large rectangles."""
    squares = dict(squares)
    rectangles = []
    while squares:
        a, b = min(squares)
        value = squares[(a, b)]
        width = height = 1
        while squares.get((a + width, b)) == value:
            width += 1
        while all(squares.get((a + i, b + height)) == value for i in range(width)):
            height += 1
        for i in range(width):
            for j in range(height):
                del squares[(a + i, b + j)]
        rectangles.append((a, b, a + width, b + height, value))
    return rectangles


def _exposed_faces(is_exposed):
    """Every flat piece of solid wall that `is_exposed` accepts for the cell in front of it."""
    cells = _cells()
    counts = (len(COLUMNS) - 1, len(ROWS) - 1, len(LAYERS) - 1)
    for axis in (0, 1, 2):
        others = [counts[other] for other in (0, 1, 2) if other != axis]
        for position in range(counts[axis] + 1):
            for direction in (1, -1):
                squares = {}
                for a in range(others[0]):
                    for b in range(others[1]):
                        behind, front = [a, b], [a, b]
                        behind.insert(axis, position - 1 if direction > 0 else position)
                        front.insert(axis, position if direction > 0 else position - 1)
                        facing = cells.get(tuple(front))
                        if cells.get(tuple(behind)) == SOLID and is_exposed(facing):
                            squares[(a, b)] = facing
                yield axis, position, direction, squares


def _wall_material(cell, axis, direction):
    if cell.is_opening:
        return "paint"
    if cell.room == "bath1":
        return "slatewall" if axis == 1 and direction > 0 else "palewall"
    if cell.room == "bath2":
        return "bathdark" if axis == 0 and direction < 0 else "bathlight"
    if cell.room == "bed2":
        return "clad" if home.is_walnut else "wallbed2"
    return {"main": "paint", "master": "paintm"}.get(cell.room, "ext")


class _Surfaces:
    def __init__(self):
        self.by_material = {}
        self.skirtings = []

    def add(self, material, corners, facing):
        a, b, c, _ = map(Vector, corners)
        if (b - a).cross(c - a).dot(Vector(facing)) < 0:
            corners = corners[::-1]
        self.by_material.setdefault(material, []).append(corners)

    def add_walls(self):
        for axis, position, direction, squares in _exposed_faces(
            lambda cell: isinstance(cell, Cell)
        ):
            if axis == 2:
                self._add_ledges(position, direction, squares)
                continue
            outward = direction if axis == 0 else -direction
            styled = {
                square: (_wall_material(cell, axis, outward), cell.room)
                for square, cell in squares.items()
            }
            for a0, b0, a1, b1, (material, room) in _merge_squares(styled):
                self._add_wall(axis, position, outward, (a0, a1), (b0, b1), material, room)

    def _add_wall(self, axis, position, outward, span, layers, material, room):
        z0, z1 = LAYERS[layers[0]], LAYERS[layers[1]]
        edge = COLUMNS[position] if axis == 0 else ROWS[position]
        material = DARK_PILLAR_SIDES.get((room, edge), material)
        if axis == 0:
            x = plan_x(COLUMNS[position])
            y0, y1 = plan_y(ROWS[span[0]]), plan_y(ROWS[span[1]])
            corners = [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]
            self.add(material, corners, (outward, 0, 0))
            skirting = Skirting(False, x, min(y0, y1), max(y0, y1), outward, room)
        else:
            y = plan_y(ROWS[position])
            x0, x1 = plan_x(COLUMNS[span[0]]), plan_x(COLUMNS[span[1]])
            corners = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
            self.add(material, corners, (0, outward, 0))
            skirting = Skirting(True, y, x0, x1, outward, room)
        if z0 == 0:
            self.skirtings.append(skirting)

    def _add_ledges(self, position, direction, squares):
        for *rectangle, _ in _merge_squares(dict.fromkeys(squares, "trim")):
            self.add_level("trim", rectangle, LAYERS[position], direction)

    def add_level(self, material, rectangle, z, direction):
        a0, b0, a1, b1 = rectangle
        x0, x1 = plan_x(COLUMNS[a0]), plan_x(COLUMNS[a1])
        y0, y1 = plan_y(ROWS[b0]), plan_y(ROWS[b1])
        corners = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
        self.add(material, corners, (0, 0, direction))

    def add_floors_and_ceilings(self):
        ground = {(i, j): cell for (i, j, k), cell in _cells().items() if k == 0}
        rooms = {square: cell for square, cell in ground.items() if isinstance(cell, Cell)}
        floors = {square: FLOOR_MATERIALS[cell.room] for square, cell in rooms.items()}
        ceilings = {square: cell.room for square, cell in rooms.items() if not cell.is_opening}
        for *rectangle, material in _merge_squares(floors):
            self.add_level(material, rectangle, 0, 1)
        for *rectangle, room in _merge_squares(ceilings):
            self.add_level("ceil", rectangle, CEILING_HEIGHTS[room], -1)

    def add_wall_tops(self):
        top = len(LAYERS) - 2
        solid = {(i, j): 1 for (i, j, k), cell in _cells().items() if k == top and cell == SOLID}
        for *rectangle, _ in _merge_squares(solid):
            self.add_level("cap", rectangle, WALL_TOP_HEIGHT, 1)


def _line_through(start, end):
    """Which way a straight edge runs, and the line that it lies on."""
    axis = max((0, 1, 2), key=lambda i: abs(end[i] - start[i]))
    return axis, tuple(round(start[i], 5) for i in (0, 1, 2) if i != axis)


def _share_corners(faces_by_material):
    """Adds the corners of neighbouring pieces to every edge, so no light shows between them."""
    corners = {corner for faces in faces_by_material.values() for face in faces for corner in face}
    on_line = defaultdict(set)
    for corner in corners:
        for axis in (0, 1, 2):
            line = tuple(round(corner[i], 5) for i in (0, 1, 2) if i != axis)
            on_line[axis, line].add(corner)

    def outline(face):
        for start, end in zip(face, [*face[1:], face[0]]):
            yield start
            axis, line = _line_through(start, end)
            low, high = sorted((start[axis], end[axis]))
            between = [c for c in on_line[axis, line] if low + 1e-5 < c[axis] < high - 1e-5]
            yield from sorted(between, key=lambda c: abs(c[axis] - start[axis]))

    return {
        material: [list(outline(face)) for face in faces]
        for material, faces in faces_by_material.items()
    }


def _build_skirting(skirting):
    if skirting.room not in ROOMS_WITH_SKIRTING or skirting.end - skirting.start <= 0.03:
        return
    front = skirting.wall + SKIRTING_DEPTH * skirting.direction
    if skirting.runs_along_x:
        area = (skirting.start, skirting.wall, 0, skirting.end, front, SKIRTING_HEIGHT)
    else:
        area = (skirting.wall, skirting.start, 0, front, skirting.end, SKIRTING_HEIGHT)
    box(*area, "trim", 0.003, 1)


def _add_wall_colliders(wall):
    """Blocks the wall, except where a doorway goes through it."""
    first, last = (0, 2) if wall.is_horizontal else (1, 3)
    doorways = sorted(
        opening.area
        for opening in OPENINGS
        if opening.bottom == 0
        and wall.left <= opening.area.left
        and opening.area.right <= wall.right
        and wall.top <= opening.area.top
        and opening.area.bottom <= wall.bottom
    )
    position = wall[first]
    for start, end in [(door[first], door[last]) for door in doorways] + [(wall[last], None)]:
        if start > position:
            piece = list(wall)
            piece[first], piece[last] = position, start
            left, top, right, bottom = piece
            add_collider(plan_x(left), plan_y(bottom), plan_x(right), plan_y(top), WALL)
        position = end


def build_shell():
    home.group = FIXED
    surfaces = _Surfaces()
    surfaces.add_walls()
    surfaces.add_floors_and_ceilings()
    surfaces.add_wall_tops()
    for material, faces in _share_corners(surfaces.by_material).items():
        mesh = bmesh.new()
        for corners in faces:
            mesh.faces.new([mesh.verts.new(corner) for corner in corners])
        add_mesh(mesh, material, smooth=0)
    for skirting in surfaces.skirtings:
        _build_skirting(skirting)
    for wall in (*WALLS, *PILLARS):
        _add_wall_colliders(wall)


def outside_walls():
    """The walls seen from outside, as [x0, y0, x1, y1, bottom, top, facing x, facing y]."""
    walls = []
    for axis, position, direction, squares in _exposed_faces(lambda cell: cell is OUTSIDE):
        if axis == 2:
            continue
        for a0, b0, a1, b1, _ in _merge_squares(dict.fromkeys(squares, 1)):
            if axis == 0:
                x = plan_x(COLUMNS[position])
                line = (x, plan_y(ROWS[a0]), x, plan_y(ROWS[a1]))
                facing = (direction, 0)
            else:
                y = plan_y(ROWS[position])
                line = (plan_x(COLUMNS[a0]), y, plan_x(COLUMNS[a1]), y)
                facing = (0, -direction)
            heights = (LAYERS[b0], LAYERS[b1])
            walls.append([round(value, 4) for value in (*line, *heights, *facing)])
    return walls
