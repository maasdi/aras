import pytest

from aras_model.plan import lighting_room_at, plan_x, plan_y, to_plan


def test_plan_positions_convert_both_ways():
    column, row = to_plan(plan_x(700), plan_y(900))
    assert column == pytest.approx(700)
    assert row == pytest.approx(900)


@pytest.mark.parametrize(
    ("column", "row", "room"),
    [
        (400, 700, "main"),
        (900, 400, "bed2"),
        (1250, 500, "master"),
        (1250, 1080, "bath1"),
        (950, 1000, "bath2"),
    ],
)
def test_every_room_is_found_on_the_plan(column, row, room):
    assert lighting_room_at(plan_x(column), plan_y(row)) == room
