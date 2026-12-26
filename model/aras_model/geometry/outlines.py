"""Flat outlines and paths, as lists of points."""

import itertools
import math

from mathutils import Vector


def rounded_rect(x0, y0, x1, y1, radius, segments=8):
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    radius = min(radius, (x1 - x0) / 2 - 1e-4, (y1 - y0) / 2 - 1e-4)
    corners = (
        (x1 - radius, y1 - radius, 0),
        (x0 + radius, y1 - radius, 90),
        (x0 + radius, y0 + radius, 180),
        (x1 - radius, y0 + radius, 270),
    )
    points = []
    for centre_x, centre_y, start in corners:
        for i in range(segments + 1):
            angle = math.radians(start + 90 * i / segments)
            points.append(
                (centre_x + radius * math.cos(angle), centre_y + radius * math.sin(angle))
            )
    return points


def rounded_profile(width, bottom, top, radius=None, segments=5):
    """A rounded rectangle centred on the path that it is swept along."""
    radius = min(radius or width / 2, width / 2 - 1e-4, (top - bottom) / 2 - 1e-4)
    return rounded_rect(-width / 2, bottom, width / 2, top, radius, segments)


def u_path(width, depth, radius, segments=10, longest_step=0.12):
    """A U that is open towards +y, from the front of the right arm to the front of the left."""
    corners = [(width / 2, depth)]
    for centre_x, start in ((width / 2 - radius, 0), (-width / 2 + radius, -90)):
        for i in range(segments + 1):
            angle = math.radians(start - 90 * i / segments)
            corners.append((centre_x + radius * math.cos(angle), radius + radius * math.sin(angle)))
    corners.append((-width / 2, depth))
    points = [corners[0]]
    for (ax, ay), (bx, by) in itertools.pairwise(corners):
        steps = max(1, int(math.dist((ax, ay), (bx, by)) / longest_step))
        points += [
            (ax + (bx - ax) * i / steps, ay + (by - ay) * i / steps) for i in range(1, steps + 1)
        ]
    return points


def _signed_power(value, exponent):
    return math.copysign(abs(value) ** exponent, value)


def pebble_outline(
    centre_x, centre_y, radius_x, radius_y, squareness=2.5, wobble=0.06, phase=0.6, segments=52
):
    points = []
    for i in range(segments):
        angle = 2 * math.pi * i / segments
        stretch = (
            1 + wobble * math.sin(2 * angle + phase) + wobble * 0.6 * math.cos(3 * angle + phase)
        )
        points.append(
            (
                centre_x + radius_x * stretch * _signed_power(math.cos(angle), 2 / squareness),
                centre_y + radius_y * stretch * _signed_power(math.sin(angle), 2 / squareness),
            )
        )
    return points


def path_through(points):
    """A smooth curve through every point."""
    points = [Vector(point) for point in points]
    padded = [points[0], *points, points[-1]]
    curve = []
    for before, start, end, after in zip(padded, padded[1:], padded[2:], padded[3:]):
        for t in (0, 0.25, 0.5, 0.75):
            curve.append(
                tuple(
                    0.5
                    * (
                        (2 * start)
                        + (end - before) * t
                        + (2 * before - 5 * start + 4 * end - after) * t * t
                        + (3 * start - before - 3 * end + after) * t**3
                    )
                )
            )
    return [*curve, tuple(points[-1])]
