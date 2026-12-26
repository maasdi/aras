import re

from aras_model.paths import PROJECT
from aras_model.pictures.loading_plan import draw_loading_plan


def _lines(html):
    drawing = html[html.index('id="loading-plan"') :]
    drawing = drawing[: drawing.index("</svg>")]
    return re.findall(r'\sd="([^"]+)"', drawing)


def test_loading_screen_shows_the_current_plan():
    page = (PROJECT / "index.html").read_text()
    assert _lines(page) == _lines(draw_loading_plan())


def test_lines_are_drawn_one_after_another():
    times = re.findall(r"--s:([\d.]+);--l:([\d.]+)", draw_loading_plan())
    starts = [float(start) for start, _ in times]
    assert starts == sorted(starts)
    assert starts[-1] + float(times[-1][1]) <= 1
