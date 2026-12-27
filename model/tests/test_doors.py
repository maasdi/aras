import bpy  # noqa: F401  mathutils comes with it
import pytest
from mathutils import Vector

from aras_model.designs import SHOW_UNIT
from aras_model.home import build_home


@pytest.fixture(scope="module")
def doors():
    return {door.name: door for door in build_home(SHOW_UNIT).doors}


def test_every_inside_door_can_move(doors):
    assert set(doors) == {"bed2", "master", "bath1", "bath2", "balcony"}


def test_closing_brings_the_door_to_its_closed_place(doors):
    for door in doors.values():
        x0, y0, x1, y1 = door.open_box
        corners = [door.matrix(1) @ Vector((x, y, 0)) for x in (x0, x1) for y in (y0, y1)]
        reached = (
            min(corner.x for corner in corners),
            min(corner.y for corner in corners),
            max(corner.x for corner in corners),
            max(corner.y for corner in corners),
        )
        assert reached == pytest.approx(door.closed_box, abs=1e-5), door.name


def test_closed_doors_fill_their_opening(doors):
    for name, width in (("bed2", 0.71), ("master", 0.74), ("bath1", 0.66), ("bath2", 0.66)):
        x0, y0, x1, y1 = doors[name].closed_box
        assert width <= max(x1 - x0, y1 - y0) < width + 0.09
