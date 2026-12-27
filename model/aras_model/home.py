"""Builds a whole home in one of the designs."""

import random

from .furniture import (
    balcony,
    ceiling_fans,
    dining,
    entrance,
    kitchen,
    living,
    main_bathroom,
    main_bedroom,
    second_bathroom,
    second_bedroom,
    structure,
)
from .scene import FIXED, LOOSE, home
from .shell import build_shell

DINING_SEED = 11
BEDROOM_SEED = 21

WALNUT_PANELS = {"oak": "clad", "cream": "clad", "bronze": "clad"}
WALNUT_BEDROOMS = {
    "bronze": "walnutw",
    "wallmaster": "clad",
    "greyfab": "olive",
    "curtain": "curtainl",
    "rugm": "rugc",
    "rugb": "rugc",
    "peony": "ochre",
    "goldfab": "rust",
    "leather": "walnutw",
    "oaklight": "walnutw",
    "cream": "walnutw",
    "headboard": "walnutw",
    "duvet": "creamb",
    "taupel": "rust",
    "fluted": "walnutw",
    "amber": "dome",
    "taupe": "walnutw",
}


def _build_fixed_parts():
    home.group = FIXED
    build_shell()
    structure.ceilings()
    structure.doors()
    structure.windows()
    balcony.sliding_door()
    balcony.railing_and_louvres()
    balcony.outdoor_units()
    kitchen.kitchen_units()
    main_bathroom.main_bathroom()
    second_bathroom.second_bathroom()
    structure.air_conditioners()
    structure.ceiling_lamps()
    structure.sprinklers()
    structure.switches()


def _furnish_show_unit():
    entrance.show_unit_wall()
    living.television()
    living.panelled_wall()
    living.curtains()
    living.rug()
    living.show_unit_seating()
    dining.show_unit_dining()


def _furnish_walnut_cafe():
    with home.materials(**WALNUT_PANELS):
        entrance.walnut_wall()
    living.walnut_drawers()
    with home.materials(**WALNUT_PANELS):
        living.panelled_wall()
    living.curtains()
    living.rug()
    living.walnut_seating()
    entrance.shoe_cabinet()
    random.seed(DINING_SEED)
    dining.walnut_dining()
    kitchen.bar_table()
    kitchen.cooking_corner()
    ceiling_fans.ceiling_fans()


def _furnish():
    home.group = LOOSE
    if home.is_walnut:
        _furnish_walnut_cafe()
    else:
        _furnish_show_unit()
    kitchen.counter_dressing()
    random.seed(BEDROOM_SEED)
    with home.materials(**(WALNUT_BEDROOMS if home.is_walnut else {})):
        main_bedroom.main_bedroom()
        second_bedroom.second_bedroom()
    main_bathroom.main_bathroom_dressing()
    second_bathroom.second_bathroom_dressing()


def build_home(design):
    home.start(design)
    _build_fixed_parts()
    _furnish()
    return home
