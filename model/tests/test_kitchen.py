from aras_model.designs import WALNUT_CAFE
from aras_model.furniture.kitchen import FRONT
from aras_model.home import build_home
from aras_model.materials import base_name
from aras_model.plan import plan_x


def test_no_drawer_handle_sticks_out_of_the_oven():
    left, right = plan_x(692), plan_x(778)
    in_front_of_oven = [
        item
        for item in build_home(WALNUT_CAFE).meshes
        if base_name(item) == "gold"
        and all(
            left < corner.co.x < right
            and FRONT < corner.co.y < FRONT + 0.1
            and 0.13 < corner.co.z < 0.8
            for corner in item.data.vertices
        )
    ]
    assert not in_front_of_oven
