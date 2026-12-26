import numpy as np
from PIL import Image

from aras_model.pipeline.denoising import denoise_lightmap

SIZE = 128


def _save_square_chart(path):
    corners = np.array([[0.1, 0.1], [0.9, 0.1], [0.9, 0.9], [0.1, 0.9]], "f4")
    triangles = np.array([[0, 1, 2], [0, 2, 3]])
    np.savez(
        path,
        uv=corners[triangles],
        chart=np.zeros(2, "i4"),
        node=triangles.astype("i4"),
        vertex=triangles.astype("i4"),
        normal=np.tile(np.array([0, 0, 1], "f4"), (2, 1)),
    )


def test_grain_is_removed_and_brightness_kept(tmp_path):
    grain = np.random.default_rng(2).uniform(0.5, 1.5, (SIZE, SIZE, 3))
    np.save(tmp_path / "raw.npy", grain.astype("f2"))
    _save_square_chart(tmp_path / "charts.npz")

    denoise_lightmap(tmp_path / "raw.npy", tmp_path / "charts.npz", tmp_path / "clean.webp")

    clean = np.asarray(Image.open(tmp_path / "clean.webp").convert("RGB")).astype(float)
    even_light = ((1 / 8) ** (1 / 2.4) * 1.055 - 0.055) * 255
    assert clean.std() < 6
    assert abs(clean.mean() - even_light) < 5
