"""The floor plan that draws itself on the loading screen."""

from typing import NamedTuple

from ..plan import OPENINGS, WALLS

BALCONY_LINES = ((313, 290, 551), (210, 290, 551))
SHORTEST_WALL = 6
WALLS_DRAWN_AT = 0.84
WINDOWS_DRAWN_AT = 0.97
VIEW_BOX = "280 200 1162 1316"


class Stroke(NamedTuple):
    is_horizontal: bool
    position: float
    start: float
    end: float

    @property
    def length(self):
        return self.end - self.start

    @property
    def path(self):
        if self.is_horizontal:
            return f"M{self.start:g} {self.position:g}H{self.end:g}"
        return f"M{self.position:g} {self.start:g}V{self.end:g}"


def _span(area, is_horizontal):
    return (area.left, area.right) if is_horizontal else (area.top, area.bottom)


def _touches(first, second, margin=2):
    return (
        first.left < second.right + margin
        and first.right > second.left - margin
        and first.top < second.bottom + margin
        and first.bottom > second.top - margin
    )


def _split_wall(wall):
    """A wall as lines with gaps for its doors and windows, and the lines of its windows."""
    is_horizontal = wall.is_horizontal
    middle = (wall.top + wall.bottom) / 2 if is_horizontal else (wall.left + wall.right) / 2
    openings = [
        opening
        for opening in OPENINGS
        if _touches(opening.area, wall) and opening.area.is_horizontal == is_horizontal
    ]
    openings.sort(key=lambda opening: _span(opening.area, is_horizontal)[0])
    position, end = _span(wall, is_horizontal)
    walls, windows = [], []
    for opening in openings:
        gap_start, gap_end = _span(opening.area, is_horizontal)
        walls.append(Stroke(is_horizontal, middle, position, gap_start))
        if opening.bottom > 0:
            windows.append(Stroke(is_horizontal, middle, gap_start, gap_end))
        position = gap_end
    walls.append(Stroke(is_horizontal, middle, position, end))
    return walls, windows


def _snap(stroke, value, walls):
    """Moves a wall end to the middle of the wall that it meets."""
    for other in walls:
        is_crossing = other.is_horizontal != stroke.is_horizontal
        is_near = abs(other.position - value) <= 24
        if is_crossing and is_near and other.start - 14 <= stroke.position <= other.end + 14:
            return other.position
    return value


def _strokes():
    walls, windows = [], [Stroke(True, *line) for line in BALCONY_LINES]
    for wall in WALLS:
        wall_strokes, window_strokes = _split_wall(wall)
        walls += wall_strokes
        windows += window_strokes
    walls = [stroke for stroke in walls if stroke.length > SHORTEST_WALL]
    joined = [
        stroke._replace(
            start=_snap(stroke, stroke.start, walls), end=_snap(stroke, stroke.end, walls)
        )
        for stroke in walls
    ]
    return sorted(joined, key=lambda stroke: stroke.position + stroke.start), windows


def _timed_paths(strokes, css_class, start, end):
    """Each line starts when the previous one is finished."""
    time_per_length = (end - start) / sum(stroke.length for stroke in strokes)
    paths = []
    for stroke in strokes:
        share = stroke.length * time_per_length
        style = f"--s:{start:.3f};--l:{share:.3f}"
        paths.append(
            f'<path class="{css_class}" pathLength="1" d="{stroke.path}" style="{style}"/>'
        )
        start += share
    return "".join(paths)


def draw_loading_plan():
    walls, windows = _strokes()
    outline = "".join(stroke.path for stroke in walls)
    return (
        f'<svg id="loading-plan" viewBox="{VIEW_BOX}" aria-hidden="true">'
        f'<path class="ghost" d="{outline}"/>'
        f"{_timed_paths(walls, 'wall', 0, WALLS_DRAWN_AT)}"
        f"{_timed_paths(windows, 'pane', WALLS_DRAWN_AT, WINDOWS_DRAWN_AT)}</svg>"
    )
