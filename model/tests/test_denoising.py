import numpy as np
import pytest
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


@pytest.mark.parametrize("rim", [2, 7])
def test_a_mostly_covered_surface_has_no_black_edge(tmp_path, rim):
    light = np.full((SIZE, SIZE, 3), 0.8, "f2")
    edge = round(0.1 * SIZE) + rim
    covered = slice(edge, SIZE - edge)
    light[covered, covered] = 0
    np.save(tmp_path / "raw.npy", light)
    _save_square_chart(tmp_path / "charts.npz")

    denoise_lightmap(tmp_path / "raw.npy", tmp_path / "charts.npz", tmp_path / "clean.webp")

    clean = np.asarray(Image.open(tmp_path / "clean.webp").convert("L")).astype(float)
    assert clean.min() > 0.8 * clean.max()


def test_each_side_of_a_narrow_rim_keeps_its_own_light(tmp_path):
    light = np.full((SIZE, SIZE, 3), 0.4, "f2")
    light[:, : SIZE // 2] = 4
    edge = round(0.1 * SIZE) + 4
    light[edge : SIZE - edge, edge : SIZE - edge] = 0
    np.save(tmp_path / "raw.npy", light)
    _save_square_chart(tmp_path / "charts.npz")

    denoise_lightmap(tmp_path / "raw.npy", tmp_path / "charts.npz", tmp_path / "clean.webp")

    clean = np.asarray(Image.open(tmp_path / "clean.webp").convert("L")).astype(float)
    middle, left, right = SIZE // 2, round(0.1 * SIZE) + 2, round(0.9 * SIZE) - 3
    expected = [((level / 8) ** (1 / 2.4) * 1.055 - 0.055) * 255 for level in (4, 0.4)]
    assert np.allclose(clean[middle, [left, right]], expected, atol=12)


def test_a_narrow_grainy_strip_beside_furniture_has_no_stripes(tmp_path):
    light = np.zeros((SIZE, SIZE, 3), "f2")
    start = round(0.1 * SIZE)
    strip = slice(start, start + 6)
    grain = np.random.default_rng(5).uniform(0.3, 0.7, (SIZE, 6, 1))
    light[:, strip] = grain
    np.save(tmp_path / "raw.npy", light)
    _save_square_chart(tmp_path / "charts.npz")

    denoise_lightmap(tmp_path / "raw.npy", tmp_path / "charts.npz", tmp_path / "clean.webp")

    clean = np.asarray(Image.open(tmp_path / "clean.webp").convert("L")).astype(float)
    along = clean[start + 4 : SIZE - start - 4, strip].mean(1)
    assert along.max() - along.min() < 4
