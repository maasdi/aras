"""Paints the repeating pictures of wood, stone, tiles and fabric."""

import json

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

SIZE = 1024
ROWS, COLUMNS = np.mgrid[0:SIZE, 0:SIZE] / SIZE
SEED = 3
STONE_SEED = 11
FLECK_REACH = 12


def _blur(values, radius):
    return gaussian_filter(values, radius, mode="wrap")


def _grey(values):
    return np.repeat(values[..., None], 3, 2)


class TexturePainter:
    """Paints and saves textures, and remembers their average colours."""

    def __init__(self, folder, seed):
        self.folder = folder
        self.random = np.random.default_rng(seed)
        self.averages = {}

    def noise(self, width, height=None):
        """Soft random blobs of about the given size in pixels, repeating at the edges."""
        height = width if height is None else height
        values = _blur(self.random.standard_normal((SIZE, SIZE)), (height, width))
        return values / values.std()

    def save(self, name, color, height=None, strength=2.0, quality=86, size=SIZE):
        color = np.clip(_grey(color) if color.ndim == 2 else color, 0, 1)
        self.averages[name] = [float(value) for value in (color**2.2).mean((0, 1))]
        self._save_picture(name, color, size, quality)
        if height is not None:
            self._save_picture(f"{name}-normal", _slopes(height, strength), size, 88)

    def _save_picture(self, name, values, size, quality):
        picture = Image.fromarray((values * 255).astype("uint8"))
        if size != SIZE:
            picture = picture.resize((size, size), Image.LANCZOS)
        picture.save(self.folder / f"{name}.webp", quality=quality)


def _slopes(height, strength):
    """A height map as the directions the surface faces."""
    across = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength
    down = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * strength
    normals = np.dstack([-across, down, np.ones_like(height)])
    normals /= np.linalg.norm(normals, axis=2, keepdims=True)
    return normals * 0.5 + 0.5


def _tint(values, green, blue):
    return np.dstack([values, values * green, values * blue])


def _wood_grain(paint, warp, contrast):
    bend = paint.noise(60, 240) * warp + paint.noise(14, 120) * 0.0018
    rings = map_coordinates(
        paint.noise(5, 300),
        [(ROWS * SIZE) % SIZE, ((COLUMNS + bend) * SIZE) % SIZE],
        order=1,
        mode="wrap",
    )
    fine = paint.noise(0.8, 40)
    pores = (paint.noise(0.7, 9) > 1.9).astype(float)
    broad = paint.noise(70, 330)
    color = 0.80 + contrast * (0.040 * rings + 0.022 * fine + 0.03 * broad)
    color -= 0.085 * _blur(pores, (0.8, 0.4)) * contrast
    return color, fine * 0.25 - pores * 0.8 + rings * 0.15


def _paint_oak(paint):
    grain, height = _wood_grain(paint, 0.012, 0.7)
    color = np.dstack([grain, grain**1.10 * 0.99, grain**1.25 * 0.985])
    paint.save("oak", color, _blur(height, 0.6), 0.5)


def _paint_planks(paint, count=8):
    color, height = np.zeros((SIZE, SIZE, 3)), np.zeros((SIZE, SIZE))
    width, half = SIZE // count, SIZE // 2
    for i in range(count):
        grain, grain_height = _wood_grain(paint, 0.02, 1.0)
        shift = int(paint.random.integers(0, SIZE))
        plank = np.zeros((SIZE, width, 3))
        for start in (0, half):
            tone = paint.random.uniform(-0.045, 0.035)
            column = paint.random.integers(0, SIZE - width)
            piece = np.roll(grain[:, column:][:, :width], paint.random.integers(0, SIZE), 0) + tone
            tinted = np.dstack([piece, piece**1.12, piece**1.28])
            plank[start : start + half] = tinted[start : start + half]
        plank_height = grain_height[:, :width] * 0.2
        for joint in (0, half):
            plank[joint : joint + 2] *= 0.55
        plank[:, :1] *= 0.6
        plank_height[:, :2] -= 2
        for joint in (0, half):
            plank_height[joint : joint + 2] -= 2
        area = slice(i * width, (i + 1) * width)
        color[:, area] = np.roll(plank, shift, 0)
        height[:, area] = np.roll(plank_height, shift, 0)
    paint.save("planks", color, _blur(height, 0.7), 0.8)


def _grout_lines(columns, rows, width):
    lines = np.zeros((SIZE, SIZE), bool)
    around = np.arange(width) - width // 2
    for i in range(columns):
        lines[:, (i * (SIZE // columns) + around) % SIZE] = True
    for j in range(rows):
        lines[(j * (SIZE // rows) + around) % SIZE] = True
    return lines


def _vary_tiles(paint, color, columns, rows, amount):
    width, height = SIZE // columns, SIZE // rows
    for j in range(rows):
        for i in range(columns):
            tile = slice(j * height, (j + 1) * height), slice(i * width, (i + 1) * width)
            color[tile] += paint.random.uniform(-amount, amount)


def _grout_height(lines):
    return _blur(np.where(lines, -1.5, 0.0), 1.1)


def _paint_tiles(paint, name, columns, rows, cloud, speckle, grout):
    color = 0.86 + cloud * paint.noise(50)
    color = color + cloud * 0.6 * paint.noise(12) + speckle * paint.noise(1)
    _vary_tiles(paint, color, columns, rows, 0.012)
    lines = _grout_lines(columns, rows, 3)
    color = np.where(lines, grout, color)
    paint.save(name, _tint(color, 0.995, 0.985), _grout_height(lines), 1.2, 84)


def _paint_plaster_and_grasscloth(paint):
    color = 0.88 + 0.01 * paint.noise(30) + 0.006 * paint.noise(1.5)
    paint.save("plaster", color, paint.noise(2.2) * 0.5 + paint.noise(7) * 0.5, 0.25, 80, 512)
    paint.noise(1.0, 1)
    threads = paint.noise(26, 0.9) * 0.6 + paint.noise(60, 1.6) * 0.5 + paint.noise(0.9, 14) * 0.25
    paint.save("grass", 0.82 + 0.045 * threads, threads, 0.45, 82)


def _paint_fabrics(paint, threads=96):
    across, down = np.sin(COLUMNS * np.pi * threads), np.sin(ROWS * np.pi * threads)
    weave = np.where(np.sign(across * down) > 0, np.abs(across), np.abs(down))
    color = 0.72 + 0.16 * weave + 0.02 * paint.noise(1) + 0.012 * paint.noise(20)
    paint.save("weave", color, weave + 0.15 * paint.noise(1), 1.0, 82)
    loops = np.abs(paint.noise(3.4)) + 0.6 * np.abs(paint.noise(2))
    loops = loops / loops.max()
    color = 0.80 + 0.22 * loops + 0.01 * paint.noise(30)
    paint.save("boucle", color, _blur(loops, 0.8) * 3, 2.4, 82)


def _marble(paint, vein, base):
    bend_x = paint.noise(60) * 30 + paint.noise(16) * 7
    bend_y = paint.noise(60) * 30 + paint.noise(16) * 7
    rows, columns = ROWS * SIZE, COLUMNS * SIZE
    field = map_coordinates(
        paint.noise(45),
        [(rows + bend_y) % SIZE, (columns + bend_x) % SIZE],
        order=1,
        mode="wrap",
    )
    fine_field = map_coordinates(
        paint.noise(24),
        [(rows + bend_x) % SIZE, (columns + bend_y) % SIZE],
        order=1,
        mode="wrap",
    )
    veins = np.exp(-np.abs(field) * 16)
    fine_veins = np.exp(-np.abs(fine_field) * 20)
    clouds = base + 0.018 * paint.noise(40) + 0.008 * paint.noise(5)
    return clouds - vein * (
        veins * np.clip(0.5 + 0.5 * paint.noise(60), 0, 1)
        + 0.45 * fine_veins * np.clip(paint.noise(50), 0, 1)
    )


def _paint_counters(paint):
    marble = _marble(paint, 0.17, 0.88)
    paint.save("marble", np.dstack([marble, marble**1.05, marble**1.16]), quality=88)
    paint.save("quartz", _marble(paint, 0.03, 0.94), quality=84, size=512)
    crystals = (paint.noise(1.3) > 2.35).astype(float)
    granite = 0.5 + 0.05 * paint.noise(3) + 0.5 * _blur(crystals, 0.7) * 1.6
    paint.save("granite", granite, quality=80, size=512)


def _waves(paint, count):
    total = 0
    for _ in range(count):
        angle, frequency = paint.random.uniform(0, 6.28), paint.random.uniform(0.5, 1.7)
        along = COLUMNS * np.cos(angle) + ROWS * np.sin(angle)
        total = total + np.sin(2 * np.pi * frequency * along + paint.random.uniform(0, 6.28))
    return total


def _paint_rugs(paint):
    fibres = paint.noise(1.1) * 0.018 + paint.noise(0.9, 3) * 0.012
    stripe = ((_waves(paint, 4) * 0.55 + COLUMNS * 3.2 + ROWS * 1.4) * 2.1) % 1
    groove = 0.075 * np.exp(-(((stripe - 0.5) / 0.06) ** 2))
    shade = 0.05 * (stripe < 0.5) * np.clip(stripe * 2, 0, 1)
    color = 0.86 - groove - shade + fibres
    paint.save("rug1", color, _blur(color, 1) * 9, 1.2)

    stripe = ((_waves(paint, 3) * 0.42 + ROWS * 1.0 + COLUMNS * 2.6) * 1.7) % 1
    swell = 1.4 * np.sin(5 * ROWS + 3 * COLUMNS + 1) * np.cos(3 * COLUMNS - 2 * ROWS)
    mask = np.clip(0.5 + swell, 0, 1)
    lines = np.exp(-(((stripe - 0.5) / (0.02 + 0.075 * mask)) ** 4))
    paint.save("rug2", _tint(0.88 + fibres - 0.30 * lines * (mask > 0.02), 0.99, 0.975))

    stripe = (np.abs(_waves(paint, 5)) * 1.05 * 5.2) % 1
    lines = np.exp(-(((stripe - 0.5) / 0.17) ** 6))
    paint.save("rug3", _tint(0.90 + fibres - 0.34 * lines, 0.98, 0.94))


def _flecks(paint, count, smallest, largest):
    """Small uneven spots, like the grains in stone."""
    canvas = np.zeros((SIZE, SIZE))
    around = np.arange(-FLECK_REACH, FLECK_REACH + 1)
    rows, columns = np.meshgrid(around, around, indexing="ij")
    random = paint.random
    for _ in range(count):
        x, y = random.integers(0, SIZE, 2)
        radius, squash = random.uniform(smallest, largest), random.uniform(0.35, 1)
        angle = random.uniform(0, np.pi)
        along = columns * np.cos(angle) + rows * np.sin(angle)
        across = -columns * np.sin(angle) + rows * np.cos(angle)
        spot = np.clip(1.4 - np.hypot(along, across / squash) / radius, 0, 1)
        area = np.ix_((y + around) % SIZE, (x + around) % SIZE)
        canvas[area] = np.maximum(canvas[area], squash * random.uniform(0.4, 1) * spot)
    return canvas


def _paint_speckled_tiles(paint, name, columns, rows, look):
    clouds = look["cloud"] * (paint.noise(60) * 0.6 + paint.noise(14) * 0.4)
    color = look["base"] + clouds + look["grain"] * paint.noise(0.9)
    color = color + look["pale"] * _flecks(paint, 1500, 0.7, 2.6)
    color = color - look["dark"] * _flecks(paint, 1100, 0.6, 1.7)
    _vary_tiles(paint, color, columns, rows, 0.006)
    lines = _grout_lines(columns, rows, look["grout_width"])
    color = np.where(lines, look["grout"], color)
    paint.save(name, color, _grout_height(lines), 1.2, look["quality"])


SPECKLED_TILES = {
    "slate": (
        (2, 4),
        {"base": 0.56, "cloud": 0.008, "grain": 0.016, "pale": 0.30, "dark": 0.20, "grout": 0.80},
        {"grout_width": 3, "quality": 84},
    ),
    "paletile": (
        (2, 4),
        {"base": 0.86, "cloud": 0.005, "grain": 0.006, "pale": 0.035, "dark": 0.05, "grout": 0.74},
        {"grout_width": 3, "quality": 82},
    ),
    "palefloor": (
        (2, 1),
        {"base": 0.86, "cloud": 0.006, "grain": 0.007, "pale": 0.04, "dark": 0.06, "grout": 0.80},
        {"grout_width": 2, "quality": 82},
    ),
}


def paint_textures(folder):
    paint = TexturePainter(folder, SEED)
    _paint_oak(paint)
    _paint_planks(paint)
    _paint_tiles(paint, "tile", 2, 2, cloud=0.006, speckle=0.003, grout=0.42)
    _paint_tiles(paint, "stonetile", 2, 2, cloud=0.016, speckle=0.014, grout=0.68)
    _paint_tiles(paint, "bathtile", 2, 4, cloud=0.016, speckle=0.016, grout=0.97)
    _paint_plaster_and_grasscloth(paint)
    _paint_fabrics(paint)
    _paint_counters(paint)
    _paint_rugs(paint)

    stone = TexturePainter(folder, STONE_SEED)
    for name, ((columns, rows), stone_look, finish) in SPECKLED_TILES.items():
        _paint_speckled_tiles(stone, name, columns, rows, {**stone_look, **finish})
    averages = {**paint.averages, **stone.averages}
    (folder / "average-colors.json").write_text(json.dumps(averages))
