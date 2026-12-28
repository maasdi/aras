"""Cleans the grainy raw light and saves it as a lightmap picture."""

from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageDraw
from pyoidn.denoise import denoise as remove_grain
from scipy.ndimage import (
    binary_dilation,
    binary_opening,
    distance_transform_edt,
    find_objects,
    gaussian_filter,
    label,
    map_coordinates,
)

BRIGHTEST = 8.0
WEBP_QUALITY = 93
THIN_CHART = 3
SMALLEST_DENOISED_CHART = 4
SMALLEST_DENOISER_INPUT = 96
HIDDEN_BRIGHTNESS = 0.04
SMALLEST_HIDDEN_SPOT = 16
HIDDEN_EDGE = 3
SMALLEST_STRIP = 40
BRIGHT_SHARE = 98
SMALLEST_VISIBLE_PART = 8
NARROW_PART = 7
NARROW_PART_BLUR = 8
SMOOTH_JOIN = 0.78
FLAT_TRIANGLE_PIXELS = 75
SPREAD_STEPS = 40


@dataclass
class Charts:
    """The flat pieces of a lightmap, with corner positions in pixels."""

    corners: np.ndarray
    chart: np.ndarray
    node: np.ndarray
    vertex: np.ndarray
    normal: np.ndarray

    @classmethod
    def load(cls, path, resolution):
        saved = np.load(path)
        corners = saved["uv"].copy()
        corners[..., 1] = 1 - corners[..., 1]
        corners = corners * resolution - 0.5
        return cls(corners, saved["chart"], saved["node"], saved["vertex"], saved["normal"])

    def draw(self, resolution):
        """A picture that holds the number of the chart at every pixel, starting at 1."""
        picture = Image.new("I", (resolution, resolution), 0)
        pen = ImageDraw.Draw(picture)
        for corners, chart in zip(self.corners.reshape(-1, 6).tolist(), self.chart.tolist()):
            pen.polygon(corners, fill=chart + 1)
        return np.array(picture)


def _nearest(is_unknown, values):
    rows, columns = distance_transform_edt(is_unknown, return_distances=False, return_indices=True)
    return values[rows, columns]


def _blur_known(light, is_known, radius):
    """Blurs without mixing in the unknown pixels, which take the nearest known light."""
    weight = gaussian_filter(is_known.astype("f4"), radius)
    blurred = gaussian_filter(light * is_known[..., None], (radius, radius, 0))
    blurred /= np.maximum(weight, 1e-4)[..., None]
    return _nearest(weight < 0.02, blurred)


def _typical_brightness(values):
    """The middle brightness, or that of the lit part when most of a surface is covered."""
    if not values.size:
        return 0
    middle, bright = np.percentile(values, (50, BRIGHT_SHARE))
    return middle if middle > HIDDEN_BRIGHTNESS * bright else bright


def _without_specks(area, smallest):
    """Keeps only the connected spots that have at least the given number of pixels."""
    spots, _ = label(area, np.ones((3, 3)))
    return area & (np.bincount(spots.ravel())[spots] >= smallest)


def _find_hidden(brightness, core, darkest):
    """Dark spots where furniture touches a surface; they would show as dirty edges."""
    hidden = core & (brightness < darkest)
    return _without_specks(hidden, SMALLEST_HIDDEN_SPOT)


def _visible_part(light, inside, core, is_rounded):
    """Leaves out hidden spots and their dim surroundings, but keeps narrow lit strips."""
    brightness = light.max(2)
    darkest = HIDDEN_BRIGHTNESS * _typical_brightness(brightness[inside])
    hidden = _find_hidden(brightness, core, darkest)
    if not hidden.any():
        return core
    clear = core & ~binary_dilation(hidden, iterations=HIDDEN_EDGE)
    if not is_rounded:
        clear = _without_specks(clear, SMALLEST_STRIP)
    lit = inside & (brightness > darkest)
    if clear.any():
        is_far = distance_transform_edt(~clear) > HIDDEN_EDGE + 1
        lit = _without_specks(lit & is_far, SMALLEST_STRIP)
    visible = clear | lit
    return visible if visible.sum() > SMALLEST_VISIBLE_PART else core


def _smooth_narrow_parts(light, visible):
    """A narrow strip beside furniture has too few pixels to remove its grain, so stripes remain."""
    wide = binary_opening(visible, np.ones((NARROW_PART, NARROW_PART)))
    narrow = _without_specks(visible & ~binary_dilation(wide, iterations=2), SMALLEST_STRIP)
    if not narrow.any():
        return light
    is_nearest = _nearest(~visible, narrow)
    return np.where(is_nearest[..., None], _blur_known(light, narrow, NARROW_PART_BLUR), light)


def _denoise(light):
    height, width = light.shape[:2]
    padding = [max(0, SMALLEST_DENOISER_INPUT - side) for side in (height, width)]
    padded = np.pad(light, ((0, padding[0]), (0, padding[1]), (0, 0)), mode="edge")
    clean = remove_grain(np.ascontiguousarray(padded.astype(np.float32)), hdr=True)
    return np.asarray(clean)[:height, :width]


def _clean_chart(light, inside, is_rounded):
    """The clean light of one chart, or nothing when no light was measured."""
    light = np.minimum(light, BRIGHTEST)
    depth = distance_transform_edt(np.pad(inside, 1))[1:-1, 1:-1]
    thickness = depth.max()
    core = inside & (depth > 1.5) if thickness > THIN_CHART else inside
    visible = _visible_part(light, inside, core, is_rounded)

    is_large = thickness > SMALLEST_DENOISED_CHART
    margin = 16 if is_large else 6
    light = np.pad(light, ((margin, margin), (margin, margin), (0, 0)))
    core, visible = np.pad(core, margin), np.pad(visible, margin)
    if light[core].max() <= 0:
        return None
    if is_large:
        light = np.where(visible[..., None], light, _blur_known(light, visible, 3))
        light = _blur_known(_denoise(light), visible, 1.3)
        if not is_rounded:
            light = _smooth_narrow_parts(light, visible)
    else:
        light = _blur_known(light, visible, 3)
    return light[margin:-margin, margin:-margin]


def _clean_charts(light, chart_numbers, is_rounded):
    clean = np.zeros_like(light)
    is_done = np.zeros(chart_numbers.shape, bool)
    for number, area in enumerate(find_objects(chart_numbers), 1):
        if area is None:
            continue
        inside = chart_numbers[area] == number
        chart_light = _clean_chart(light[area], inside, is_rounded)
        if chart_light is not None:
            clean[area][inside] = chart_light[inside]
            is_done[area] |= inside
    return clean, is_done


def _cross(ax, ay, bx, by):
    return ax * by - ay * bx


def _triangle_pixels(corners, resolution):
    """Pixels in and just around a triangle, with how close each one is to every corner."""
    x0, y0 = np.maximum(np.floor(corners.min(0)).astype(int) - 1, 0)
    x1, y1 = np.minimum(np.ceil(corners.max(0)).astype(int) + 2, resolution)
    columns, rows = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
    (ax, ay), (bx, by), (cx, cy) = corners
    doubled_area = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if abs(doubled_area) < 1e-6:
        return None
    first = ((by - cy) * (columns - cx) + (cx - bx) * (rows - cy)) / doubled_area
    second = ((cy - ay) * (columns - cx) + (ax - cx) * (rows - cy)) / doubled_area
    weights = np.stack([first, second, 1 - first - second])
    opposite = np.array(
        [np.hypot(bx - cx, by - cy), np.hypot(cx - ax, cy - ay), np.hypot(ax - bx, ay - by)]
    )
    reach = abs(doubled_area) / 1.3
    is_near = (weights * reach >= -opposite[:, None, None]).all(0)
    weights = np.clip(weights, 0, 1)
    weights /= weights.sum(0)
    return rows[is_near], columns[is_near], weights[:, is_near]


def _corner_light(light, charts, count):
    """The light at every corner, read slightly inside its chart."""
    middle = charts.corners.mean(1)
    position, centre, uses = np.zeros((count, 2)), np.zeros((count, 2)), np.zeros(count)
    for corner in range(3):
        nodes = charts.node[:, corner]
        np.add.at(centre, nodes, middle)
        np.add.at(uses, nodes, 1)
        position[nodes] = charts.corners[:, corner]
    inside = position + (centre / uses[:, None] - position) * 0.4
    rows_and_columns = [inside[:, 1], inside[:, 0]]
    return np.stack(
        [
            map_coordinates(light[..., channel], rows_and_columns, order=1, mode="nearest")
            for channel in range(3)
        ],
        1,
    )


def _corner_normals(charts, count):
    normals = np.zeros((count, 3), "f4")
    for corner in range(3):
        np.add.at(normals, charts.node[:, corner], charts.normal)
    return normals / np.maximum(np.linalg.norm(normals, axis=1), 1e-6)[:, None]


def _join_corrections(light, normals, vertices, is_flat):
    """How much each corner must change to match the same corner in the other charts."""
    corrections = np.zeros((len(light), 3))
    is_join = np.zeros(len(light), bool)
    order = np.argsort(vertices, kind="stable")
    for nodes in np.split(order, np.flatnonzero(np.diff(vertices[order])) + 1):
        nodes = nodes[~is_flat[nodes]]
        if len(nodes) < 2:
            continue
        is_smooth = normals[nodes] @ normals[nodes].T > SMOOTH_JOIN
        for node, neighbours in zip(nodes, is_smooth):
            if neighbours.sum() > 1:
                limit = 0.35 * light[node].max()
                change = light[nodes[neighbours]].mean(0) - light[node]
                corrections[node] = np.clip(change, -limit, limit)
                is_join[node] = True
    return corrections, is_join


def _spread_corrections(corrections, is_join, is_flat, triangles):
    """Lets the change fade out from the joins into each chart."""
    count = len(corrections)
    edges = np.concatenate([triangles[:, [0, 1]], triangles[:, [1, 2]], triangles[:, [2, 0]]])
    edges = np.concatenate([edges, edges[:, ::-1]])
    neighbours = np.maximum(np.bincount(edges[:, 0], minlength=count), 1)[:, None]
    spread = corrections.copy()
    for _ in range(SPREAD_STEPS):
        total = [
            np.bincount(edges[:, 0], spread[edges[:, 1], channel], minlength=count)
            for channel in range(3)
        ]
        spread = np.where(is_join[:, None], corrections, np.stack(total, 1) / neighbours * 0.9)
        spread[is_flat] = 0
    return spread


def _match_joins(light, charts):
    """Makes the light equal on both sides of the joins on rounded furniture."""
    count = charts.node.max() + 1
    vertices = np.zeros(count, "i8")
    for corner in range(3):
        vertices[charts.node[:, corner]] = charts.vertex[:, corner]
    first, second, third = (charts.corners[:, corner] for corner in range(3))
    areas = np.abs(_cross(*(second - first).T, *(third - first).T)) / 2
    is_flat = np.zeros(count, bool)
    is_flat[charts.node[areas > FLAT_TRIANGLE_PIXELS].ravel()] = True

    corrections, is_join = _join_corrections(
        _corner_light(light, charts, count), _corner_normals(charts, count), vertices, is_flat
    )
    corrections = _spread_corrections(corrections, is_join, is_flat, charts.node)
    change = np.zeros_like(light)
    is_changed = np.abs(corrections[charts.node]).max((1, 2)) > 0.004
    for corners, nodes in zip(charts.corners[is_changed], charts.node[is_changed]):
        pixels = _triangle_pixels(corners, light.shape[0])
        if pixels:
            rows, columns, weights = pixels
            change[rows, columns] = weights.T @ corrections[nodes]
    return np.maximum(light + change, 0)


def _to_picture(light):
    """Packs the light into 8 bits, with a little noise so slow gradients show no steps."""
    share = np.clip(light / BRIGHTEST, 0, 1)
    encoded = np.where(
        share <= 0.0031308,
        share * 12.92,
        1.055 * np.maximum(share, 1e-6) ** (1 / 2.4) - 0.055,
    )
    noise = np.random.default_rng(1).uniform(-0.35, 0.35, encoded.shape)
    return Image.fromarray(np.clip(encoded * 255 + noise + 0.5, 0, 255).astype("uint8"))


def denoise_lightmap(raw_path, charts_path, output, has_rounded_joins=False):
    light = np.nan_to_num(np.load(raw_path).astype("f4"))
    resolution = light.shape[0]
    charts = Charts.load(charts_path, resolution)
    clean, is_done = _clean_charts(light, charts.draw(resolution), has_rounded_joins)
    if has_rounded_joins:
        clean = _match_joins(clean, charts)
    _to_picture(_nearest(~is_done, clean)).save(output, quality=WEBP_QUALITY, method=4)
