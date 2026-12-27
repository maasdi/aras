from aras_model.designs import WALNUT_CAFE
from aras_model.furniture.main_bedroom import EAST, PANEL_SPLIT
from aras_model.home import build_home
from aras_model.materials import base_name


def test_walnut_mirror_hangs_above_the_slats():
    mirrors = [
        item
        for item in build_home(WALNUT_CAFE).meshes
        if base_name(item) == "mirror" and abs(item.data.vertices[0].co.x - EAST) < 0.1
    ]
    heights = [vertex.co.z for item in mirrors for vertex in item.data.vertices]
    assert len(mirrors) == 1
    assert min(heights) > PANEL_SPLIT
