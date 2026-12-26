import json

import pytest

from aras_model.designs import DESIGNS
from aras_model.home import build_home
from aras_model.materials import MATERIALS, base_name
from aras_model.paths import ASSETS
from aras_model.plan import SHARED_BATHROOM, is_within
from aras_model.scene import FIXED, LOOSE


@pytest.fixture(scope="module", params=DESIGNS)
def built(request):
    return build_home(request.param)


def _is_in_bathroom(box):
    return is_within(SHARED_BATHROOM, (box[0] + box[2]) / 2, (box[1] + box[3]) / 2)


def _published_boxes(folder):
    return json.loads((ASSETS / folder / "scene.json").read_text())["col"]


def _assert_same_boxes(built, published):
    assert len(built) == len(published)
    for (*sides, group), (*published_sides, published_group) in zip(built, published):
        assert group == published_group
        assert sides == pytest.approx(published_sides, abs=0.002)


def test_every_piece_has_a_known_material_and_group(built):
    assert {base_name(item) for item in built.meshes} <= set(MATERIALS)
    assert {item["group"] for item in built.meshes} == {FIXED, LOOSE}


def test_no_piece_is_empty(built):
    assert all(len(item.data.polygons) for item in built.meshes)


def test_kitchen_units_are_marked(built):
    assert any(item["is_kitchen"] for item in built.meshes)
    assert any(light.is_kitchen for light in built.lights)


def test_published_home_has_the_same_walking_limits(built):
    published = _published_boxes(f"designs/{built.design}")
    _assert_same_boxes(
        [box for box in built.colliders if not _is_in_bathroom(box)],
        [box for box in published if not _is_in_bathroom(box)],
    )


def test_published_bathroom_has_the_same_walking_limits(built):
    inside = [box for box in built.colliders if _is_in_bathroom(box)]
    _assert_same_boxes(inside, _published_boxes("bathroom"))
