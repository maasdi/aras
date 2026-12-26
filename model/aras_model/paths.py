"""Where files are read from and written to."""

from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
ASSETS = PROJECT / "public" / "assets"
BUILD = PROJECT / "model" / "build"

TEXTURES = ASSETS / "textures"
SURROUNDINGS = ASSETS / "surroundings"


def fresh_folder(path):
    path.mkdir(parents=True, exist_ok=True)
    return path
