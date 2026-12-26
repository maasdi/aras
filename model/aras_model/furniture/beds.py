"""Beds and what lies on them."""

import random
from dataclasses import dataclass
from math import pi

from ..geometry import cushion, extrude, rounded_rect, soft_slab
from ..scene import home


@dataclass
class Bed:
    """A bed between x0 and x1; `head` is 1 when the headboard is at x1 and -1 at x0."""

    x0: float
    y0: float
    x1: float
    y1: float
    head: int

    @property
    def head_x(self):
        return self.x1 if self.head > 0 else self.x0

    @property
    def foot_x(self):
        return self.x0 if self.head > 0 else self.x1

    @property
    def middle_y(self):
        return (self.y0 + self.y1) / 2


def _bedding(bed, cover):
    side, head_x, foot_x, y0, y1 = bed.head, bed.head_x, bed.foot_x, bed.y0, bed.y1
    soft_slab(
        bed.x0 + 0.03, y0 + 0.02, 0.3, bed.x1 - 0.02, y1 - 0.02, 0.53, "bedwhite", 0.06, 0.004, 10
    )
    soft_slab(
        foot_x - side * 0.005,
        y0 - 0.03,
        0.18,
        head_x - side * 0.62,
        y1 + 0.03,
        0.585,
        "bedwhite",
        0.07,
        0.008,
        26,
        4,
        4,
        drape=0.5,
    )
    soft_slab(
        foot_x - side * 0.045,
        y0 - 0.065,
        0.16,
        head_x - side * 1.02,
        y1 + 0.065,
        0.622,
        cover,
        0.07,
        0.01,
        26,
        4,
        3.4,
        drape=0.5,
    )
    soft_slab(
        head_x - side * 0.86,
        y0 - 0.06,
        0.36,
        head_x - side * 0.6,
        y1 + 0.06,
        0.632,
        "bedwhite",
        0.05,
        0.008,
        18,
        4,
        5,
        drape=0.3,
    )


def make_bed(bed, cover, cushions, base="headboard"):
    """`cushions` are (across, from the headboard, material, width, height)."""
    x0, y0, x1, y1 = bed.x0, bed.y0, bed.x1, bed.y1
    extrude(rounded_rect(x0, y0, x1, y1, 0.06), 0.1, 0.3, base, 0.02, 3)
    extrude(rounded_rect(x0 + 0.15, y0 + 0.15, x1 - 0.15, y1 - 0.15, 0.02), 0.012, 0.1, "black", 0)
    _bedding(bed, cover)
    yaw = pi / 2 * bed.head
    pillow = {"yaw": yaw, "piping": False, "dent": 0}
    for side in (-1, 1):
        y = bed.middle_y + side * (y1 - y0) * 0.24
        cushion(
            (bed.head_x - bed.head * 0.14, y, 0.53),
            0.68,
            0.46,
            0.18,
            "bedwhite",
            tilt=0.42,
            **pillow,
        )
        cushion(
            (bed.head_x - bed.head * 0.3, y, 0.54),
            0.66,
            0.44,
            0.17,
            "bedwhite",
            tilt=0.55,
            **pillow,
        )
    for across, from_head, material, width, height in cushions:
        turn = random.uniform(-0.2, 0.2)
        cushion(
            (bed.head_x - bed.head * from_head, bed.middle_y + across, 0.56),
            width,
            height,
            0.15,
            material,
            yaw=yaw + (0 if home.is_walnut else turn),
            tilt=0.5,
        )


def olive_blanket(bed):
    edge = (bed.foot_x - bed.head * 0.075, bed.foot_x + bed.head * 0.42)
    soft_slab(
        min(edge),
        bed.y0 - 0.09,
        0.2,
        max(edge),
        bed.y1 + 0.09,
        0.65,
        "olive",
        0.07,
        0.01,
        20,
        4,
        4,
        drape=0.5,
    )
