import pytest

from aras_model.designs import SHOW_UNIT
from aras_model.home import build_home
from aras_model.materials import base_name
from aras_model.plan import Area, is_within

MAIN_SHOWER = Area(1300, 966, 1421, 1142)
SECOND_SHOWER = Area(862, 1065, 1030, 1181)
TOUCHING = 0.02


@pytest.fixture(scope="module")
def home():
    return build_home(SHOW_UNIT)


def corners(item):
    return [vertex.co for vertex in item.data.vertices]


def is_inside(item, area):
    return all(is_within(area, x, y, margin=1) for x, y, _ in corners(item))


def hoses(parts):
    """Bent tubes: long, thin and not straight."""
    found = []
    for part in parts:
        points = corners(part)
        if len(points) > 200 and len(points) % 10 == 0:
            ends = [sum(ring[1:], ring[0].copy()) / 10 for ring in (points[:10], points[-10:])]
            if all((point - ends[0]).length < 0.01 for point in points[:10]):
                found.append((part, ends))
    return found


@pytest.mark.parametrize(("shower", "hose_count"), [(MAIN_SHOWER, 3), (SECOND_SHOWER, 2)])
def test_both_ends_of_every_shower_hose_are_connected(home, shower, hose_count):
    parts = [item for item in home.meshes if is_inside(item, shower)]
    found = hoses(parts)
    assert len(found) == hose_count
    for hose, ends in found:
        others = [point for part in parts if part is not hose for point in corners(part)]
        for end in ends:
            assert min((point - end).length for point in others) < TOUCHING


def test_shower_glass_stays_inside_the_main_bathroom(home):
    panes = [
        item
        for item in home.meshes
        if base_name(item) == "glass"
        and any(is_within(MAIN_SHOWER, x, y) for x, y, _ in corners(item))
    ]
    assert len(panes) == 2
    assert all(is_inside(pane, MAIN_SHOWER) for pane in panes)
