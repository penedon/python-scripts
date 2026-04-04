from pathlib import Path
from PIL import Image
from typing import List
import pytest

from src.main.helpers.image_compression import (
    get_image_files,
    create_output_folder,
    compute_new_size,
    get_save_kwargs,
    process_single_image,
    resize_and_compress_images,
)


@pytest.fixture
def tmp_image(tmp_path: Path) -> Path:
    """Create a small dummy image for testing."""
    img = Image.new("RGB", (100, 50), color="red")
    image_path = tmp_path / "test.jpg"
    img.save(image_path, "JPEG")
    return image_path


def test_get_image_files(tmp_path: Path) -> None:
    # create dummy image
    img = Image.new("RGB", (10, 10), color="green")
    img_path = tmp_path / "test.jpg"
    img.save(img_path, "JPEG")

    # create non‑image file
    (tmp_path / "note.txt").write_text("not image")

    paths: List[Path] = get_image_files(tmp_path)
    assert len(paths) == 1
    assert paths[0].name == "test.jpg"


def test_create_output_folder(tmp_path: Path) -> None:
    folder_path = tmp_path / "test_folder"
    folder_path.mkdir()
    output: Path = create_output_folder(folder_path, 512)
    assert output.name == "512"
    assert output.is_dir()


def test_compute_new_size() -> None:
    new_w: int
    new_h: int
    new_w, new_h = compute_new_size(100, 50, 200)
    assert new_w == 200
    assert new_h == 100


def test_get_save_kwargs_no_compress() -> None:
    path: Path = Path("test.jpg")
    kwargs: Dict[str, Any] = get_save_kwargs(
        path, compress_for_web=False, jpeg_quality=80
    )
    assert kwargs == {}


def test_get_save_kwargs_jpeg_compress() -> None:
    path: Path = Path("test.jpg")
    kwargs: Dict[str, Any] = get_save_kwargs(
        path, compress_for_web=True, jpeg_quality=75
    )
    assert kwargs["optimize"] is True
    assert kwargs["quality"] == 75


def test_get_save_kwargs_png_compress() -> None:
    path: Path = Path("test.png")
    kwargs: Dict[str, Any] = get_save_kwargs(
        path, compress_for_web=True, jpeg_quality=80
    )
    assert kwargs["optimize"] is True


def test_process_single_image(tmp_image: Path, tmp_path: Path) -> None:
    output_folder: Path = tmp_path / "512"
    output_folder.mkdir()
    ok: bool = process_single_image(
        tmp_image,
        output_folder,
        target_width=128,
        compress_for_web=False,
        jpeg_quality=85,
    )
    assert ok is True

    out_path: Path = output_folder / tmp_image.name
    assert out_path.exists()

    with Image.open(out_path) as img:
        assert img.size == (128, 64)


def test_resize_and_compress_images(tmp_image: Path, tmp_path: Path) -> None:
    folder: Path = tmp_path
    target_width = 128
    img_path = folder / "test.jpg"
    with Image.open(tmp_image) as img:
        img.save(img_path, "JPEG")

    non_output = [p for p in folder.iterdir() if p.name != "512"]
    assert len(non_output) == 1

    resize_and_compress_images(
        folder_path=folder,
        target_width=target_width,
        compress_for_web=True,
        jpeg_quality=75,
    )

    output_folder: Path = folder / str(target_width)
    assert output_folder.is_dir()

    output_files: List[Path] = list(output_folder.iterdir())
    assert len(output_files) == 1
    out_path: Path = output_files[0]

    with Image.open(out_path) as img:
        assert img.size == (target_width, 64)
