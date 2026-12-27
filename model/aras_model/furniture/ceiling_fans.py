"""Slim ceiling fans with three walnut blades."""

import math
from math import pi

from mathutils import Matrix

from ..geometry import extrude, revolve, tube
from ..plan import plan_x, plan_y
from ..scene import Fan, home

BLADE_HEIGHT = 2.575
BLADE_COUNT = 3
BLADE_PITCH = 0.2
BLADE_POINTS = 24

LIVING_FAN = Fan("living", (plan_x(510), plan_y(615)), 0.66)
MAIN_BEDROOM_FAN = Fan("master", (plan_x(1246), plan_y(500)), 0.6)
SECOND_BEDROOM_FAN = Fan("bed2", (plan_x(900), plan_y(445)), 0.52)


def _blade_outline(radius):
    root, tip_length = 0.05, 0.1
    front, back = [], []
    for i in range(BLADE_POINTS + 1):
        along = i / BLADE_POINTS
        half_width = 0.045 + 0.035 * math.sin(pi * min(1, along * 1.15) ** 0.8)
        into_tip = max(0, (along - 1 + tip_length) / tip_length)
        half_width *= math.sqrt(max(0.02, 1 - into_tip**2))
        x = root + (radius - root) * along
        curve = 0.09 * along**2
        front.append((x, curve + half_width))
        back.append((x, curve - half_width))
    return back + front[::-1]


def _ceiling_fan(fan, ceiling):
    x, y = fan.centre
    z = BLADE_HEIGHT
    cup = [(0, 0), (0.075, 0), (0.07, -0.04), (0.02, -0.055), (0, -0.055)]
    revolve(cup, (x, y, ceiling), "black", 36)
    tube([(x, y, ceiling - 0.04), (x, y, z + 0.05)], 0.012, "black", 12)
    motor = [
        (0, 0.09),
        (0.05, 0.085),
        (0.095, 0.055),
        (0.1, 0.02),
        (0.1, -0.02),
        (0.08, -0.04),
        (0, -0.045),
    ]
    revolve(motor, (x, y, z), "black", 40)
    outline = _blade_outline(fan.radius)
    with home.spinning(fan):
        for i in range(BLADE_COUNT):
            turn = Matrix.Rotation(0.5 + i * 2 * pi / BLADE_COUNT, 4, "Z")
            extrude(
                outline,
                -0.005,
                0.005,
                "walnutw",
                0.003,
                rotation=turn @ Matrix.Rotation(BLADE_PITCH, 4, "X"),
                position=(x, y, z),
                grain="x",
            )


def ceiling_fans():
    _ceiling_fan(LIVING_FAN, 2.85)
    _ceiling_fan(MAIN_BEDROOM_FAN, 2.85)
    _ceiling_fan(SECOND_BEDROOM_FAN, 2.845)
