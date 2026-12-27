"""Command line: builds the 3D files and pictures that the website shows."""

import argparse
import shutil
import subprocess
from concurrent.futures import ProcessPoolExecutor
from typing import NamedTuple

from .designs import DESIGNS
from .paths import ASSETS, BUILD, PROJECT, SURROUNDINGS, TEXTURES, fresh_folder
from .pictures.loading_plan import draw_loading_plan
from .pictures.phone_copies import save_phone_copies
from .pictures.surroundings import SKIES, render_surroundings, save_outside_walls
from .pictures.textures import paint_textures
from .pipeline.denoising import denoise_lightmap
from .pipeline.finishing import finish_home
from .pipeline.lighting import TIMES, Quality, bake_home, raw_light_path
from .pipeline.packing import pack_home
from .pipeline.shared_bathroom import bake_bathroom, pack_bathroom

HOME_QUALITY = {
    "fixed": Quality(2048, 48),
    "loose": Quality(3072, 40),
    "empty": Quality(2048, 40),
}
BATHROOM_QUALITY = {"furnished": Quality(1280, 72), "empty": Quality(1280, 64)}
DRAFT_SAMPLES = 2


class Options(NamedTuple):
    is_draft: bool
    output: object


def _denoise_all(folder, output, charts_for, targets):
    """Each picture is cleaned in its own process, two at a time to save memory."""
    lightmaps = fresh_folder(output / "lightmaps")
    with ProcessPoolExecutor(max_workers=2) as workers:
        jobs = [
            workers.submit(
                denoise_lightmap,
                raw_light_path(folder, target, time),
                folder / f"charts-{charts_for(target)}.npz",
                lightmaps / f"{target}-{time}.webp",
                has_rounded_joins=target == "loose",
            )
            for target in targets
            for time in TIMES
        ]
        for job in jobs:
            job.result()


def _optimize_model(folder, output):
    script = PROJECT / "scripts" / "optimize-model.ts"
    command = ["node", str(script), str(folder / "model.glb"), str(output / "home.glb")]
    subprocess.run(command, check=True, cwd=PROJECT)
    shutil.copy(folder / "scene.json", output / "scene.json")


def _bake_all(bake, folder, qualities, is_draft):
    for target, quality in qualities.items():
        for time in TIMES:
            print(f"Working out the light: {target}, {time}", flush=True)
            if is_draft:
                quality = quality._replace(samples=DRAFT_SAMPLES)
            bake(folder, target, time, quality)


def build_design(design, options):
    folder = fresh_folder(BUILD / design)
    output = fresh_folder(options.output / "designs" / design)
    pack_home(design, folder)
    _bake_all(bake_home, folder, HOME_QUALITY, options.is_draft)
    finish_home(folder)
    charts = {"fixed": "fixed", "empty": "fixed", "loose": "loose"}
    _denoise_all(folder, output, charts.get, HOME_QUALITY)
    _optimize_model(folder, output)


def build_bathroom(options):
    folder = fresh_folder(BUILD / "bathroom")
    output = fresh_folder(options.output / "bathroom")
    pack_bathroom(folder)
    _bake_all(bake_bathroom, folder, BATHROOM_QUALITY, options.is_draft)
    _denoise_all(folder, output, lambda target: "bathroom", BATHROOM_QUALITY)
    _optimize_model(folder, output)


def build_textures(options):
    paint_textures(fresh_folder(options.output / TEXTURES.name))


def build_surroundings(options):
    output = fresh_folder(options.output / SURROUNDINGS.name)
    size = {"width": 768, "samples": 4} if options.is_draft else {}
    save_outside_walls(output)
    for time in SKIES:
        render_surroundings(time, fresh_folder(BUILD / "surroundings"), output, **size)


BUILDERS = {
    **{design: lambda options, design=design: build_design(design, options) for design in DESIGNS},
    "bathroom": build_bathroom,
    "textures": build_textures,
    "surroundings": build_surroundings,
}


def _read_arguments():
    parser = argparse.ArgumentParser(prog="aras_model", description=__doc__)
    parser.add_argument("parts", nargs="+", choices=[*BUILDERS, "all", "loading-plan"])
    parser.add_argument(
        "--draft",
        action="store_true",
        help="quick, grainy result in model/build/draft, to check a change",
    )
    return parser.parse_args()


def main():
    arguments = _read_arguments()
    output = BUILD / "draft" if arguments.draft else ASSETS
    options = Options(arguments.draft, output)
    for part in BUILDERS if "all" in arguments.parts else arguments.parts:
        if part == "loading-plan":
            print(draw_loading_plan())
        else:
            BUILDERS[part](options)
            save_phone_copies(output)
            print(f"Finished {part} in {output}", flush=True)


if __name__ == "__main__":
    main()
