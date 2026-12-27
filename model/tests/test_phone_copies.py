from PIL import Image

from aras_model.paths import ASSETS
from aras_model.pictures.phone_copies import LARGEST, PHONE_FOLDER, save_phone_copies


def test_only_large_pictures_get_a_phone_copy(tmp_path):
    folder = tmp_path / "textures"
    folder.mkdir()
    Image.new("RGB", (1024, 512)).save(folder / "large.webp")
    Image.new("RGB", (512, 512)).save(folder / "small.webp")

    save_phone_copies(tmp_path)

    copies = list((tmp_path / PHONE_FOLDER).rglob("*.webp"))
    assert [copy.name for copy in copies] == ["large.webp"]
    assert Image.open(copies[0]).size == (512, 256)


def test_every_large_published_picture_has_a_phone_copy():
    for picture in ASSETS.rglob("*.webp"):
        path = picture.relative_to(ASSETS)
        largest = LARGEST.get(path.parent.name)
        if path.parts[0] == PHONE_FOLDER or largest is None:
            continue
        if Image.open(picture).width > largest:
            assert (ASSETS / PHONE_FOLDER / path).exists(), path
