"""Surface materials. The website reads the same list from scene.json."""

from typing import NamedTuple

import bpy


class Material(NamedTuple):
    color: tuple
    rough: float = 0.6
    metal: float = 0
    texture: str | None = None
    repeat: float = 1
    bump: float = 0
    glow: float = 0
    kind: str = "std"
    opacity: float | None = None
    speckle: float | None = None

    def for_website(self):
        settings = {
            "color": self.color,
            "rough": self.rough,
            "metal": self.metal,
            "tex": self.texture,
            "rep": self.repeat,
            "nrm": self.bump,
            "emit": self.glow,
            "kind": self.kind,
        }
        if self.opacity is not None:
            settings["op"] = self.opacity
        if self.speckle is not None:
            settings["vary"] = self.speckle
        return settings


MATERIALS = {
    # Walls, floors and ceilings
    "paint": Material((226, 218, 206), 0.85, texture="plaster", repeat=0.5, bump=0.15),
    "paintm": Material((224, 216, 205), 0.85, texture="plaster", repeat=0.5, bump=0.15),
    "wallbed2": Material((190, 172, 152), 0.9, texture="grass", repeat=1, bump=0.5),
    "ext": Material((205, 200, 192), 0.9, texture="plaster", repeat=0.5, bump=0.3),
    "ceil": Material((240, 236, 230), 0.95),
    "trim": Material((238, 235, 230), 0.5),
    "cap": Material((92, 74, 58), 0.9, kind="cap"),
    "tile": Material((222, 214, 202), 0.09, texture="tile", repeat=1 / 1.2, bump=0.12),
    "slatewall": Material((94, 92, 91), 0.3, texture="slate", repeat=1 / 1.2, bump=0.25),
    "palewall": Material((212, 213, 218), 0.28, texture="paletile", repeat=1 / 1.2, bump=0.2),
    "palefloor": Material((222, 222, 225), 0.38, texture="palefloor", repeat=1 / 1.2, bump=0.15),
    "walnut": Material((134, 103, 78), 0.38, texture="planks", repeat=1 / 1.6, bump=0.3),
    "bathfloor": Material((200, 193, 184), 0.4, texture="stonetile", repeat=1 / 1.2, bump=0.2),
    "bathlight": Material((188, 180, 171), 0.3, texture="bathtile", repeat=1 / 1.2, bump=0.25),
    "bathdark": Material((108, 99, 91), 0.33, texture="bathtile", repeat=1 / 1.2, bump=0.25),
    "balcfloor": Material((170, 164, 156), 0.6, texture="stonetile", repeat=1 / 1.2, bump=0.2),
    # Wood, stone and panels
    "oak": Material((155, 144, 123), 0.5, texture="oak", repeat=0.8, bump=0.25),
    "oaklight": Material((184, 158, 124), 0.5, texture="oak", repeat=0.8, bump=0.2),
    "darkwood": Material((66, 46, 38), 0.4, texture="oak", repeat=1, bump=0.2),
    "bronze": Material((88, 68, 54), 0.4, metal=0.6),
    "cream": Material((220, 204, 180), 0.6, texture="plaster", repeat=0.8, bump=0.12),
    "creamgloss": Material((226, 218, 205), 0.12),
    "fluted": Material((228, 222, 212), 0.45),
    "quartz": Material((240, 238, 233), 0.14, texture="quartz", repeat=1),
    "marble": Material((222, 214, 203), 0.16, texture="marble", repeat=0.8),
    "granite": Material((34, 32, 33), 0.12, texture="granite", repeat=2.5),
    # Fabrics
    "linen": Material((226, 214, 194), 0.9, texture="weave", repeat=3, bump=0.4),
    "sofa": Material((222, 212, 197), 0.95, texture="boucle", repeat=4, bump=0.9),
    "chair": Material((212, 196, 170), 0.6, texture="weave", repeat=5, bump=0.15),
    "armchair": Material((196, 188, 180), 0.95, texture="boucle", repeat=4, bump=0.8),
    "orange": Material((172, 92, 56), 0.8, texture="weave", repeat=4, bump=0.4),
    "taupe": Material((150, 124, 102), 0.75, texture="weave", repeat=4, bump=0.4),
    "taupel": Material((196, 182, 166), 0.8, texture="weave", repeat=4, bump=0.4),
    "goldfab": Material((206, 184, 146), 0.6, texture="weave", repeat=4, bump=0.5),
    "greyfab": Material((158, 157, 156), 0.8, texture="weave", repeat=4, bump=0.4),
    "bedwhite": Material((238, 234, 228), 0.92, texture="weave", repeat=3, bump=0.15),
    "duvet": Material((210, 196, 176), 0.85, texture="weave", repeat=3, bump=0.2),
    "curtain": Material((160, 147, 133), 0.92, texture="weave", repeat=3, bump=0.35),
    "sheer": Material((240, 234, 224), 0.95, kind="sheer"),
    "wallmaster": Material((146, 130, 117), 0.9, texture="grass", repeat=1.2, bump=0.7),
    "headboard": Material((192, 172, 145), 0.6),
    # Rugs
    "rugl": Material((200, 184, 170), 1, texture="rug1", repeat=1, kind="rug"),
    "rugm": Material((206, 196, 184), 1, texture="rug2", repeat=1, kind="rug"),
    "rugb": Material((216, 200, 176), 1, texture="rug3", repeat=1, kind="rug"),
    # Metal, glass and small parts
    "black": Material((22, 22, 24), 0.45),
    "blackgloss": Material((12, 12, 14), 0.08),
    "frame": Material((34, 37, 40), 0.5),
    "doorframe": Material((190, 190, 186), 0.5),
    "door": Material((206, 203, 196), 0.5),
    "white": Material((240, 239, 236), 0.3),
    "ceramic": Material((246, 245, 242), 0.08),
    "chrome": Material((210, 212, 214), 0.12, metal=1),
    "steel": Material((170, 170, 172), 0.3, metal=1),
    "nozzle": Material((112, 112, 114), 0.6, kind="probe"),
    "gold": Material((196, 156, 92), 0.25, metal=1),
    "kick": Material((104, 84, 66), 0.5),
    "mirror": Material((235, 238, 238), 0.02, metal=1, kind="mirror"),
    "tallmirror": Material((235, 238, 238), 0.02, metal=1, kind="mirror"),
    "glass": Material((235, 245, 242), 0.03, kind="glass", opacity=0.1),
    "glassware": Material((245, 248, 250), 0.03, kind="glass", opacity=0.18),
    "smoke": Material((70, 52, 38), 0.05, kind="glass", opacity=0.45),
    "amber": Material((190, 104, 38), 0.08, kind="glass", opacity=0.55),
    "amberd": Material((104, 54, 26), 0.08, kind="glass", opacity=0.72),
    "frost": Material((214, 230, 238), 0.6, kind="frost"),
    # Lamps
    "lampshade": Material((255, 236, 206), 0.8, glow=2.2, kind="emit"),
    "led": Material((255, 222, 170), 0.8, glow=4, kind="emit"),
    "down": Material((255, 240, 214), 0.8, glow=6, kind="emit"),
    "screen": Material((8, 8, 10), 0.05),
    # Plants and decoration
    "hydrangea": Material((196, 104, 122), 0.8, kind="probe", speckle=0.25),
    "peony": Material((222, 128, 110), 0.8, kind="probe", speckle=0.2),
    "leaf": Material((72, 104, 54), 0.55, kind="probe", speckle=0.3),
    "lemon": Material((250, 196, 16), 0.45, kind="probe"),
    "stem": Material((88, 84, 48), 0.8, kind="probe"),
    "sticker": Material((206, 60, 48), 0.5),
    "book": Material((228, 224, 216), 0.7),
    "towel": Material((244, 242, 238), 1, texture="boucle", repeat=6, bump=0.8),
    "leather": Material((112, 54, 48), 0.5),
    # Walnut Café
    "wcab": Material((84, 61, 47), 0.42, texture="oak", repeat=0.8, bump=0.25),
    "walnutw": Material((96, 67, 49), 0.4, texture="oak", repeat=1, bump=0.2),
    "clad": Material((228, 218, 202), 0.8, texture="plaster", repeat=0.8, bump=0.12),
    "bluegrey": Material((122, 140, 148), 0.85, texture="weave", repeat=4, bump=0.4),
    "creamb": Material((226, 214, 194), 0.95, texture="boucle", repeat=5, bump=0.9),
    "beige": Material((196, 180, 160), 0.9, texture="weave", repeat=5, bump=0.5),
    "jute": Material((182, 162, 132), 1, texture="weave", repeat=1.6, bump=1),
    "juteb": Material((142, 118, 90), 1, texture="weave", repeat=2, bump=0.8),
    "stone": Material((222, 209, 188), 0.7, texture="plaster", repeat=1, bump=0.3),
    "rust": Material((150, 66, 48), 0.7, texture="weave", repeat=4, bump=0.3),
    "pot": Material((224, 214, 198), 0.8, texture="plaster", repeat=2, bump=0.3),
    "ochre": Material((196, 150, 88), 0.9),
    "canvas": Material((214, 204, 186), 0.95, texture="weave", repeat=3, bump=0.3),
    "dome": Material((24, 23, 23), 0.4),
    "paper": Material((244, 234, 216), 0.9),
    "khaki": Material((176, 164, 132), 0.6),
    "olive": Material((56, 56, 44), 0.95, texture="boucle", repeat=5, bump=0.7),
    "umber": Material((70, 44, 35), 0.85, texture="weave", repeat=4, bump=0.4),
    "throw": Material((164, 144, 120), 0.95, texture="weave", repeat=2.2, bump=1),
    "rugc": Material((196, 178, 152), 1, texture="boucle", repeat=2.5, bump=0.8),
    "curtainl": Material((206, 192, 170), 0.92, texture="weave", repeat=3, bump=0.3),
    "curtaind": Material((112, 92, 76), 0.92, texture="weave", repeat=3, bump=0.3),
    "smokedoak": Material((58, 42, 34), 0.45, texture="oak", repeat=0.8, bump=0.25),
    # Outdoor air conditioning
    "acbody": Material((226, 222, 210), 0.42),
    "acbase": Material((120, 122, 122), 0.5),
    "acdark": Material((34, 35, 36), 0.7),
    "acblade": Material((74, 76, 78), 0.45),
    "acwire": Material((206, 204, 196), 0.4),
    "acrubber": Material((46, 44, 42), 0.9),
    "acpipe": Material((232, 230, 222), 0.7),
    "acblue": Material((62, 112, 146), 0.6),
}

# These kinds are lit live by the website instead of using a baked lightmap.
KINDS_WITHOUT_LIGHTMAP = ("glass", "emit", "probe", "mirror", "frost", "sheer", "cap")


def material_of(item):
    """The description behind a Blender object that is named after its material."""
    return MATERIALS[base_name(item)]


def base_name(item):
    return item.name.split(".")[0].split("|")[0]


def _to_linear(channel):
    value = channel / 255
    return ((value + 0.055) / 1.055) ** 2.4 if value > 0.04045 else value / 12.92


def blender_material(name):
    existing = bpy.data.materials.get(name)
    if existing:
        return existing
    definition = MATERIALS[name]
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    surface = material.node_tree.nodes["Principled BSDF"]
    surface.inputs["Base Color"].default_value = (*map(_to_linear, definition.color), 1)
    surface.inputs["Roughness"].default_value = max(0.35, definition.rough)
    surface.inputs["Metallic"].default_value = 0
    return material
