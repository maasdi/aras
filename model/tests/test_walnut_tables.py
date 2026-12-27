from aras_model.designs import WALNUT_CAFE
from aras_model.furniture.dining import _cafe_table
from aras_model.furniture.kitchen import bar_table
from aras_model.furniture.living import _walnut_coffee_table
from aras_model.materials import base_name
from aras_model.scene import home


def test_walnut_tables_carry_no_plants():
    home.start(WALNUT_CAFE)
    _cafe_table(0, 0)
    bar_table()
    _walnut_coffee_table(0, 0)
    assert not {base_name(item) for item in home.meshes} & {"leaf", "stem"}
