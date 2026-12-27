import json

from aras_model.designs import SHOW_UNIT
from aras_model.home import build_home
from aras_model.materials import base_name
from aras_model.paths import SURROUNDINGS
from aras_model.shell import outside_walls


def test_outside_walls_match_the_published_ones():
    published = json.loads((SURROUNDINGS / "facade.json").read_text())
    assert outside_walls() == published


def test_floor_pieces_share_their_corners():
    floors = [item for item in build_home(SHOW_UNIT).meshes if base_name(item) == "tile"]
    floor = max(floors, key=lambda item: len(item.data.vertices))
    corners = {tuple(round(value, 4) for value in vertex.co) for vertex in floor.data.vertices}
    for face in floor.data.polygons:
        outline = [
            tuple(round(value, 4) for value in floor.data.vertices[index].co)
            for index in face.vertices
        ]
        for start, end in zip(outline, [*outline[1:], outline[0]]):
            for x, y, _ in corners:
                is_on_edge = (start[0] == x == end[0] and start[1] != y != end[1]) and (
                    min(start[1], end[1]) < y < max(start[1], end[1])
                )
                assert not is_on_edge
