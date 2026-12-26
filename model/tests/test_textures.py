import json

from aras_model.paths import TEXTURES
from aras_model.pictures.textures import paint_textures


def test_textures_repaint_exactly_as_published(tmp_path):
    paint_textures(tmp_path)
    painted = {path.name for path in tmp_path.glob("*.webp")}
    assert painted == {path.name for path in TEXTURES.glob("*.webp")}
    colors = json.loads((tmp_path / "average-colors.json").read_text())
    published = json.loads((TEXTURES / "average-colors.json").read_text())
    for name, color in colors.items():
        assert all(abs(a - b) < 1e-3 for a, b in zip(color, published[name], strict=True))
