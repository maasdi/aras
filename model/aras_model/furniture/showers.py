"""The water heater, shower heads, hoses and taps on the shower wall of each bathroom."""

import math
from typing import NamedTuple

from mathutils import Matrix, Vector

from ..geometry import add_mesh, box, cone_mesh, loft, path_through, revolve, rounded_rect, tube

HEATER_HEIGHT = 0.48
HEATER_WIDTH = 0.2
HEATER_DEPTH = 0.095
PIPE_DEPTH = 0.06
DIVERTER_HEIGHT = 1.05
MIXER_HEIGHT = 0.78
HANDLE_ANGLE = math.radians(42)


class ShowerWall(NamedTuple):
    """Places are (metres away from the glass, metres out from the wall, height)."""

    corner: Vector
    away_from_glass: Vector
    outward: Vector

    def direction(self, along, out, up):
        return self.away_from_glass * along + self.outward * out + Vector((0, 0, up))

    def place(self, along, out, z):
        return self.corner + self.direction(along, out, z)

    def tube(self, points, radius, material, segments=12):
        tube([self.place(*point) for point in points], radius, material, segments)

    def hose(self, points, radius, material):
        tube(path_through([self.place(*point) for point in points]), radius, material, 10)

    def box(self, start, end, material, bevel=0.003):
        box(*self.place(*start), *self.place(*end), material, bevel, 3)

    def facing(self, place, direction):
        turn = Vector((0, 0, 1)).rotation_difference(self.direction(*direction))
        return Matrix.Translation(self.place(*place)) @ turn.to_matrix().to_4x4()

    def round_part(self, place, direction, profile, material, segments=28):
        """A (radius, distance) profile turned around a line in the given direction."""
        turned = self.facing(place, direction)
        revolve(profile, (0, 0, 0), material, segments, rotation=turned)


def _rod(radius, length, edge=0.002):
    return [
        (0, 0),
        (radius, 0),
        (radius, length - edge),
        (radius - edge, length),
        (0, length),
    ]


def _nozzles(wall, place, direction, rings):
    turned = wall.facing(place, direction)
    for radius, count in rings:
        for i in range(count):
            angle = 2 * math.pi * i / count
            spot = Matrix.Translation((radius * math.cos(angle), radius * math.sin(angle), 0))
            add_mesh(cone_mesh(0.0028, 0.0025, 6), "nozzle", rotation=turned @ spot)


def _heater_body(wall, along, bottom):
    layers = []
    steps = 20
    for i in range(steps + 1):
        height = -math.cos(math.pi * i / steps) * 0.998
        half_width = HEATER_WIDTH / 2 * (1 - abs(height) ** 3.2) ** (1 / 3.2)
        depth = HEATER_DEPTH * (1 - abs(height) ** 9) ** (1 / 9)
        outline = rounded_rect(-half_width, 0.004, half_width, depth, 0.042, 5)
        places = [wall.place(along + side, out, 0).xy for side, out in outline]
        layers.append((places, bottom + HEATER_HEIGHT * (1 + height) / 2))
    loft(layers, "black", smooth=50)


def _heater_front(wall, along, bottom):
    front = HEATER_DEPTH - 0.001
    dial = (along, front, bottom + 0.115)
    wall.round_part(dial, (0, 1, 0), [(0.031, 0), (0.034, 0.002), (0.034, 0)], "steel", 36)
    wall.round_part(dial, (0, 1, 0), _rod(0.031, 0.003, 0.001), "blackgloss", 36)
    wall.round_part(dial, (0, 1, 0), _rod(0.021, 0.012), "black", 32)
    wall.box(
        (along - 0.0015, front + 0.011, bottom + 0.12),
        (along + 0.0015, front + 0.0125, bottom + 0.134),
        "white",
        0,
    )
    wall.box(
        (along - 0.022, front, bottom + 0.385),
        (along + 0.022, front + 0.0016, bottom + 0.392),
        "steel",
        0,
    )
    edge = along - HEATER_WIDTH / 2
    wall.box((edge - 0.002, 0.03, bottom + 0.14), (edge + 0.006, 0.055, bottom + 0.2), "white")


def _heater_water_supply(wall, along, bottom):
    inlet = along - 0.04
    wall.round_part((inlet, 0.05, bottom + 0.015), (0, 0, -1), _rod(0.012, 0.13), "black")
    for drop in (0.02, 0.085):
        collar = (inlet, 0.05, bottom - drop)
        wall.round_part(collar, (0, 0, -1), _rod(0.018, 0.028), "black", 20)
    wall.round_part((inlet, 0.05, bottom - 0.034), (0, 1, 0), _rod(0.009, 0.03), "black", 16)
    wall.round_part((inlet, 0.078, bottom - 0.034), (0, 1, 0), _rod(0.015, 0.014), "chrome", 24)

    tap = along + 0.03
    tap_height = bottom - 0.16
    wall.round_part((tap, 0, tap_height), (0, 1, 0), _rod(0.024, 0.006), "chrome", 28)
    wall.round_part((tap, 0, tap_height), (0, 1, 0), _rod(0.01, 0.05), "chrome", 16)
    wall.round_part((tap, 0.048, tap_height), (0, 1, 0), _rod(0.02, 0.012), "chrome", 28)
    wall.round_part((tap, 0.03, tap_height), (0, 0, -1), _rod(0.009, 0.035), "chrome", 16)
    wall.round_part((inlet, 0.05, bottom - 0.112), (0, 0, -1), _rod(0.009, 0.022), "chrome", 16)
    wall.hose(
        [
            (inlet, 0.05, bottom - 0.13),
            (inlet - 0.004, 0.05, bottom - 0.24),
            (inlet + 0.01, 0.048, bottom - 0.33),
            ((inlet + tap) / 2, 0.044, bottom - 0.36),
            (tap - 0.008, 0.038, bottom - 0.33),
            (tap, 0.03, tap_height - 0.03),
        ],
        0.006,
        "steel",
    )


def water_heater(wall, along, bottom):
    _heater_body(wall, along, bottom)
    _heater_front(wall, along, bottom)
    _heater_water_supply(wall, along, bottom)
    outlet = (along + 0.045, 0.05, bottom + 0.02)
    wall.round_part(outlet, (0, 0, -1), _rod(0.011, 0.045), "black", 16)
    return along + 0.045, 0.05, bottom - 0.02


def hand_shower(wall, along, height):
    """Rests in a holder on the pipe. Returns where its hose starts."""
    out, up = math.cos(HANDLE_ANGLE), math.sin(HANDLE_ANGLE)
    wall.box((along - 0.021, 0, height - 0.024), (along + 0.021, 0.082, height + 0.024), "black")
    grip = Vector((along, 0.1, height - 0.02))
    wall.round_part(
        grip, (0, out, up), [(0, -0.03), (0.017, -0.03), (0.021, 0.02), (0, 0.02)], "black"
    )
    handle = Vector((0, out, up))
    wall.round_part(
        grip,
        handle,
        [(0, -0.05), (0.0095, -0.05), (0.0125, 0), (0.0145, 0.09), (0.0125, 0.18), (0, 0.18)],
        "black",
        18,
    )
    face = (0, up, -out)
    centre = grip + handle * 0.212
    wall.round_part(
        centre,
        face,
        [
            (0, -0.017),
            (0.02, -0.016),
            (0.045, -0.007),
            (0.055, 0.004),
            (0.055, 0.011),
            (0.052, 0.014),
            (0, 0.014),
        ],
        "black",
        36,
    )
    front = centre + Vector(face) * 0.014
    wall.round_part(front, face, [(0.047, 0), (0.049, 0.0012), (0.051, 0)], "steel", 36)
    _nozzles(wall, front, face, ((0.012, 6), (0.025, 12), (0.038, 18)))
    return tuple(grip - handle * 0.05)


def rain_shower(wall, along, top):
    reach, corner, end_corner = 0.42, 0.09, 0.045
    bends = [
        (PIPE_DEPTH + corner * (1 - math.cos(turn)), top - corner + corner * math.sin(turn))
        for turn in (math.pi / 2 * i / 8 for i in range(9))
    ] + [
        (reach - end_corner + end_corner * math.sin(turn), top - end_corner * (1 - math.cos(turn)))
        for turn in (math.pi / 2 * i / 6 for i in range(7))
    ]
    pipe = [(PIPE_DEPTH, DIVERTER_HEIGHT), *bends, (reach, top - 0.075)]
    wall.tube([(along, out, z) for out, z in pipe], 0.0105, "chrome", 16)

    head = (along, reach, top - 0.112)
    wall.round_part(
        head,
        (0, 0, 1),
        [
            (0.108, -0.003),
            (0.112, 0),
            (0.112, 0.004),
            (0.106, 0.008),
            (0.05, 0.014),
            (0.022, 0.02),
            (0.017, 0.028),
            (0.017, 0.046),
            (0.0105, 0.05),
        ],
        "chrome",
        48,
    )
    wall.round_part(head, (0, 0, -1), [(0.108, 0.003), (0.105, 0.0045), (0, 0.0045)], "black", 48)
    face = (along, reach, head[2] - 0.0045)
    _nozzles(
        wall, face, (0, 0, -1), ((0.018, 6), (0.038, 12), (0.058, 18), (0.078, 24), (0.096, 30))
    )


def diverter(wall, along):
    """Sends the water to the rain shower or to the hand shower."""
    centre = (along, 0, DIVERTER_HEIGHT)
    wall.round_part(centre, (0, 1, 0), _rod(0.028, 0.008), "chrome")
    wall.round_part(centre, (0, 1, 0), _rod(0.017, 0.1), "chrome", 24)
    wall.round_part((along, 0.096, DIVERTER_HEIGHT), (0, 1, 0), _rod(0.021, 0.026, 0.003), "chrome")
    wall.round_part(
        (along, PIPE_DEPTH, DIVERTER_HEIGHT), (0, 0, 1), _rod(0.014, 0.04), "chrome", 20
    )
    inlet, outlet = (along, 0.08, DIVERTER_HEIGHT - 0.035), (along, 0.04, DIVERTER_HEIGHT - 0.035)
    for x, out, z in (inlet, outlet):
        wall.round_part((x, out, z + 0.03), (0, 0, -1), _rod(0.0095, 0.035), "chrome", 16)
    return inlet, outlet


def wall_mixer(wall, along):
    """The round plate and lever that turn the water on."""
    centre = (along, 0, MIXER_HEIGHT)
    wall.round_part(centre, (0, 1, 0), _rod(0.056, 0.01, 0.003), "chrome", 40)
    wall.round_part(centre, (0, 1, 0), _rod(0.023, 0.062, 0.003), "chrome", 28)
    wall.box(
        (along - 0.011, 0.048, MIXER_HEIGHT - 0.105),
        (along + 0.011, 0.06, MIXER_HEIGHT + 0.012),
        "chrome",
        0.004,
    )


def rain_shower_set(wall, heater, pipe):
    heater_outlet = water_heater(wall, heater, bottom=1.24)
    rain_shower(wall, pipe, top=2.0)
    hose_start = hand_shower(wall, pipe, height=1.6)
    inlet, outlet = diverter(wall, pipe)
    wall_mixer(wall, pipe - 0.05)
    wall.hose(
        [
            heater_outlet,
            (heater + 0.05, 0.055, 1.05),
            (heater + 0.08, 0.07, 0.9),
            ((heater + pipe) / 2 + 0.03, 0.085, 0.83),
            (pipe - 0.03, 0.09, 0.89),
            inlet,
        ],
        0.0075,
        "black",
    )
    wall.hose(
        [
            outlet,
            (pipe + 0.012, 0.045, 0.9),
            (pipe + 0.05, 0.055, 0.82),
            (pipe + 0.085, 0.06, 0.9),
            (pipe + 0.06, 0.065, 1.1),
            (pipe + 0.03, 0.065, 1.35),
            hose_start,
        ],
        0.0065,
        "black",
    )


def hand_shower_set(wall, heater, rail):
    bottom, top = 1.2, 1.88
    heater_outlet = water_heater(wall, heater, bottom=1.36)
    wall.box((rail - 0.0125, 0.045, bottom), (rail + 0.0125, 0.07, top), "black", 0.005)
    for z in (bottom + 0.03, top - 0.06):
        wall.box((rail - 0.017, 0, z), (rail + 0.017, 0.055, z + 0.036), "black", 0.004)
    hose_start = hand_shower(wall, rail, height=1.6)
    wall_mixer(wall, rail - 0.02)
    wall.hose(
        [
            heater_outlet,
            (heater + 0.05, 0.055, 1.1),
            (heater + 0.075, 0.075, 0.95),
            ((heater + rail) / 2 + 0.02, 0.09, 0.88),
            (rail - 0.045, 0.1, 0.96),
            (rail - 0.008, 0.1, 1.2),
            (rail, 0.092, 1.4),
            hose_start,
        ],
        0.0075,
        "black",
    )
