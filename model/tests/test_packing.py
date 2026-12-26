import bpy

from aras_model.designs import SHOW_UNIT
from aras_model.home import build_home
from aras_model.pipeline.meshes import join


def test_a_second_build_does_not_inherit_names_from_the_first():
    names = []
    for _ in range(2):
        home = build_home(SHOW_UNIT)
        joined = join(home.meshes[:2], "fixed_baked")
        names.append((joined.name, joined.data.name, len(bpy.data.materials)))
    assert names[0] == names[1]
    assert names[0][:2] == ("fixed_baked", "fixed_baked")
