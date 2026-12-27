import pytest

from aras_model.designs import WALNUT_CAFE
from aras_model.furniture.main_bedroom import EAST, VANITY_TOP
from aras_model.home import build_home
from aras_model.materials import base_name

STOOL_SEAT = 0.46
SEATED_EYES = STOOL_SEAT + 0.7


def test_walnut_make_up_mirror_shows_a_seated_face():
    mirrors = [
        item
        for item in build_home(WALNUT_CAFE).meshes
        if base_name(item) == "mirror" and abs(item.data.vertices[0].co.x - EAST) < 0.3
    ]
    heights = [vertex.co.z for item in mirrors for vertex in item.data.vertices]
    assert len(mirrors) == 1
    assert min(heights) > VANITY_TOP
    assert (min(heights) + max(heights)) / 2 == pytest.approx(SEATED_EYES, abs=0.1)
