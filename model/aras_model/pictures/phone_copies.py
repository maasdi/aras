"""Smaller copies of large pictures, so phones download only what they can show."""

from PIL import Image

from ..paths import fresh_folder

PHONE_FOLDER = "phone"
LARGEST = {"textures": 512, "lightmaps": 2048, "surroundings": 2048}
QUALITY = 93


def save_phone_copies(assets):
    for source in sorted(assets.rglob("*.webp")):
        path = source.relative_to(assets)
        largest = LARGEST.get(path.parent.name)
        if path.parts[0] == PHONE_FOLDER or largest is None:
            continue
        with Image.open(source) as picture:
            width, height = picture.size
            if width <= largest:
                continue
            size = largest, round(height * largest / width)
            target = assets / PHONE_FOLDER / path
            fresh_folder(target.parent)
            small = picture.convert("RGB").resize(size, Image.Resampling.LANCZOS)
            small.save(target, quality=QUALITY, method=6)
