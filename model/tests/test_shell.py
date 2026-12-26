import json

from aras_model.paths import SURROUNDINGS
from aras_model.shell import outside_walls


def test_outside_walls_match_the_published_ones():
    published = json.loads((SURROUNDINGS / "facade.json").read_text())
    assert outside_walls() == published
