"""The floor plan. Positions are pixels on the plan drawing, heights are metres."""

from typing import NamedTuple

METRES_PER_PIXEL = 8.8 / 1143
PLAN_LEFT = 278
PLAN_BOTTOM = 1525

CEILING_HEIGHT = 3.0
DOOR_HEIGHT = 2.15
WALL_TOP_HEIGHT = 2.515


def plan_x(pixel):
    return (pixel - PLAN_LEFT) * METRES_PER_PIXEL


def plan_y(pixel):
    return (PLAN_BOTTOM - pixel) * METRES_PER_PIXEL


def to_plan(x, y):
    return x / METRES_PER_PIXEL + PLAN_LEFT, PLAN_BOTTOM - y / METRES_PER_PIXEL


class Area(NamedTuple):
    left: float
    top: float
    right: float
    bottom: float

    def contains(self, x, y):
        return self.left < x < self.right and self.top < y < self.bottom

    @property
    def is_horizontal(self):
        return self.right - self.left > self.bottom - self.top


class Opening(NamedTuple):
    area: Area
    bottom: float
    top: float
    room: str


WALLS = [
    Area(*edges)
    for edges in (
        (278, 200, 301, 1525),
        (541, 200, 561, 220),
        (719, 200, 743, 701),
        (1057, 200, 1080, 1200),
        (743, 200, 1057, 220),
        (1080, 200, 1421, 220),
        (1421, 200, 1443, 1200),
        (301, 304, 719, 323),
        (743, 681, 1057, 701),
        (839, 843, 862, 1200),
        (862, 843, 1057, 863),
        (1080, 947, 1421, 966),
        (839, 1181, 1443, 1200),
        (935, 1200, 955, 1525),
        (494, 1499, 935, 1525),
        (494, 1428, 514, 1499),
        (301, 1408, 514, 1428),
    )
]
PILLARS = [
    Area(1030, 1065, 1057, 1181),
    Area(1304, 1142, 1421, 1181),
    Area(896, 1420, 935, 1499),
]

OPENINGS = [
    Opening(Area(307, 304, 550, 323), 0, 2.4, "main"),
    Opening(Area(822, 200, 977, 220), 0.5, 2.3, "bed2"),
    Opening(Area(1134, 200, 1367, 220), 0.6, 2.3, "master"),
    Opening(Area(1057, 718, 1080, 826), 0, DOOR_HEIGHT, "main"),
    Opening(Area(934, 681, 1038, 701), 0, DOOR_HEIGHT, "main"),
    Opening(Area(882, 843, 980, 863), 0, DOOR_HEIGHT, "main"),
    Opening(Area(1099, 947, 1197, 966), 0, DOOR_HEIGHT, "main"),
    Opening(Area(961, 1181, 1003, 1200), 1.5, 2.15, "bath2"),
    Opening(Area(1213, 1181, 1278, 1200), 1.45, 2.1, "bath1"),
    Opening(Area(935, 1230, 955, 1384), 1.08, 2.1, "main"),
    Opening(Area(320, 1408, 450, 1428), 0, DOOR_HEIGHT, "main"),
]

FLOOR_AREAS = [
    ("main", Area(301, 323, 719, 1408)),
    ("main", Area(719, 701, 1057, 843)),
    ("main", Area(719, 843, 839, 1200)),
    ("main", Area(719, 1200, 935, 1408)),
    ("main", Area(514, 1408, 935, 1499)),
    ("bed2", Area(743, 220, 1057, 681)),
    ("master", Area(1080, 220, 1421, 947)),
    ("bath2", Area(862, 863, 1057, 1181)),
    ("bath1", Area(1080, 966, 1421, 1181)),
    ("balcony", Area(301, 220, 561, 304)),
    ("ledge", Area(561, 220, 719, 304)),
    ("foyer", Area(301, 1428, 494, 1525)),
]

# Areas used to name the room a surface belongs to; they reach into the walls.
LIGHTING_ROOMS = [
    ("bath2", Area(850, 853, 1068, 1190)),
    ("bath1", Area(1068, 956, 1432, 1190)),
    ("master", Area(1068, 190, 1432, 956)),
    ("bed2", Area(731, 190, 1068, 691)),
    ("hall", Area(845, 691, 1068, 853)),
    ("main", Area(290, 314, 731, 1520)),
    ("main", Area(731, 691, 945, 1520)),
]
SHARED_BATHROOM = LIGHTING_ROOMS[0][1]


def is_within(area, x, y, margin=0):
    plan_left, plan_top = to_plan(x, y)
    return (
        area.left - margin <= plan_left <= area.right + margin
        and area.top - margin <= plan_top <= area.bottom + margin
    )


def lighting_room_at(x, y):
    return next((name for name, area in LIGHTING_ROOMS if is_within(area, x, y)), "out")
