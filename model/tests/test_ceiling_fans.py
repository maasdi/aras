import math

import pytest

from aras_model.designs import SHOW_UNIT, WALNUT_CAFE
from aras_model.home import build_home
from aras_model.pipeline.packing import fan_in, tags_of

SAFE_BLADE_HEIGHT = 2.4


@pytest.fixture
def walnut():
    return build_home(WALNUT_CAFE)


def _blades(home, fan):
    return [item for item in home.meshes if item["fan"] == fan.name]


def _corners(item):
    return [vertex.co for vertex in item.data.vertices]


def test_only_the_walnut_cafe_has_fans():
    assert not build_home(SHOW_UNIT).fans
    assert {fan.name for fan in build_home(WALNUT_CAFE).fans} == {"living", "master", "bed2"}


def test_blades_turn_above_every_head(walnut):
    for fan in walnut.fans:
        blades = _blades(walnut, fan)
        assert len(blades) == 3
        assert min(corner.z for blade in blades for corner in _corners(blade)) > SAFE_BLADE_HEIGHT


def test_nothing_but_the_fan_is_where_the_blades_turn(walnut):
    for fan in walnut.fans:
        blades = [corner for blade in _blades(walnut, fan) for corner in _corners(blade)]
        reach = max(math.dist(corner[:2], fan.centre) for corner in blades)
        lowest = min(corner.z for corner in blades)
        for item in walnut.meshes:
            if item["fan"] or item.data.name.split(".")[0] == "ceil":
                continue
            for corner in _corners(item):
                is_beside_motor = 0.11 < math.dist(corner[:2], fan.centre) < reach + 0.1
                assert not (is_beside_motor and lowest - 0.1 < corner.z < 2.87), item.data.name


def test_blades_are_tagged_with_their_fan(walnut):
    blade = _blades(walnut, walnut.fans[0])[0]
    assert fan_in("|".join(("walnutw", "main", *tags_of(blade)))) == walnut.fans[0].name
    assert fan_in("walnutw|main") is None
