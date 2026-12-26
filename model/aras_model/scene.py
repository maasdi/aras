"""Everything collected while a home is being built: meshes, lights and colliders."""

import random
from contextlib import contextmanager
from dataclasses import asdict, dataclass, field

import bpy
from mathutils import Matrix, Vector

from .designs import WALNUT_CAFE

FIXED = "fixed"
LOOSE = "loose"
WALL = "wall"
SEED = 4

WARM_WHITE = (1, 0.76, 0.48)


@dataclass
class Light:
    kind: str
    position: tuple
    size: tuple
    watts: float
    color: tuple
    rotation: tuple = (0, 0, 0)
    is_loose: bool = False
    is_kitchen: bool = False

    as_dict = asdict


@dataclass
class HomeScene:
    design: str = ""
    group: str = FIXED
    in_kitchen: bool = False
    meshes: list = field(default_factory=list)
    lights: list = field(default_factory=list)
    colliders: list = field(default_factory=list)
    material_swaps: dict = field(default_factory=dict)

    def start(self, design):
        for item in list(bpy.data.objects):
            bpy.data.objects.remove(item)
        self.__init__(design=design)
        random.seed(SEED)

    @property
    def is_walnut(self):
        return self.design == WALNUT_CAFE

    @contextmanager
    def kitchen_units(self):
        """Kitchen units are lit as fixed parts but leave together with the furniture."""
        self.in_kitchen = True
        yield
        self.in_kitchen = False

    @contextmanager
    def materials(self, **swaps):
        """Uses other materials in place of the named ones, and no earlier swaps."""
        previous = self.material_swaps
        self.material_swaps = swaps
        yield
        self.material_swaps = previous


home = HomeScene()


def add_collider(x0, y0, x1, y1, group=None):
    group = group or (LOOSE if home.in_kitchen else home.group)
    home.colliders.append((x0, y0, x1, y1, group))


def _add_light(kind, position, size, watts, color, rotation=(0, 0, 0)):
    home.lights.append(
        Light(
            kind,
            tuple(position),
            size,
            watts,
            color,
            tuple(rotation),
            is_loose=home.group == LOOSE,
            is_kitchen=home.in_kitchen,
        )
    )


def strip_light(position, length, watts, rotation=(0, 0, 0), color=WARM_WHITE, width=0.03):
    _add_light("strip", position, (length, width), watts, color, rotation)


def point_light(position, radius, watts, color):
    _add_light("point", position, (radius, 0), watts, color)


def spot_light(position, radius, angle, watts, color):
    _add_light("spot", position, (radius, angle), watts, color)


def place(build, matrix):
    """Runs `build` around the origin, then moves what it made."""
    first_mesh, first_light = len(home.meshes), len(home.lights)
    build()
    for item in home.meshes[first_mesh:]:
        item.data.transform(matrix)
    for light in home.lights[first_light:]:
        light.position = tuple(matrix @ Vector(light.position))


def turned_at(x, y, angle=0):
    return Matrix.Translation((x, y, 0)) @ Matrix.Rotation(angle, 4, "Z")
