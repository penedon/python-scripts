from pathlib import Path
from typing import List, Tuple, Dict, Any
from PIL import Image
from tqdm import tqdm


def get_image_files(folder_path: Path) -> List[Path]:
    """Return list of image files in the folder.

    Args:
        folder_path: Path to the input folder containing images.

    Returns:
        List of image file paths in the folder, filtered by common image extensions.
    """
    valid_extensions = {".jpg", ".jpeg", ".png", ".bmp", ".gif", ".tiff", ".webp"}
    return [
        p
        for p in folder_path.iterdir()
        if p.is_file() and p.suffix.lower() in valid_extensions
    ]


def create_output_folder(folder_path: Path, target_width: int) -> Path:
    """Create and return the output folder (named after target width).

    Args:
        folder_path: Path to the input folder.
        target_width: Target width used to name the output subfolder.

    Returns:
        Path to the created (or existing) output folder.
    """
    folder = Path(folder_path)
    output_folder = folder / str(target_width)
    output_folder.mkdir(exist_ok=True)  # <-- this must run
    return output_folder


def compute_new_size(
    original_width: int, original_height: int, target_width: int
) -> Tuple[int, int]:
    """Compute new image size keeping aspect ratio (width → target_width).

    Args:
        original_width: Original image width in pixels.
        original_height: Original image height in pixels.
        target_width: Desired width in pixels.

    Returns:
        New (width, height) tuple preserving aspect ratio.
    """
    new_height = round((target_width / original_width) * original_height)
    return target_width, new_height


def get_save_kwargs(
    path: Path, compress_for_web: bool, jpeg_quality: int
) -> Dict[str, Any]:
    """Build save kwargs for web‑friendly compression.

    Args:
        path: Path to the image file.
        compress_for_web: Whether to apply web‑oriented compression.
        jpeg_quality: JPEG quality level (0–100).

    Returns:
        Kwargs to pass to `Image.save()`, e.g. `optimize` and `quality`.
    """
    save_kwargs: Dict[str, Any] = {}
    ext = path.suffix.lower()

    if compress_for_web:
        if ext in {".jpg", ".jpeg"}:
            save_kwargs["optimize"] = True
            save_kwargs["quality"] = jpeg_quality
        elif ext == ".png":
            save_kwargs["optimize"] = True  # PNG compression

    return save_kwargs


def process_single_image(
    image_path: Path,
    output_folder: Path,
    target_width: int,
    compress_for_web: bool,
    jpeg_quality: int,
) -> bool:
    """Process one image: resize + save.

    Args:
        image_path: Path to the input image file.
        output_folder: Path to the output folder.
        target_width: Target width for the resized image.
        compress_for_web: Whether to enable web‑friendly compression.
        jpeg_quality: JPEG quality level (0–100).

    Returns:
        True if processing succeeded, False if an error occurred.
    """
    try:
        with Image.open(image_path) as img:
            original_width, original_height = img.size
            new_size = compute_new_size(original_width, original_height, target_width)

            resized_img = img.resize(new_size, Image.LANCZOS)
            output_path = output_folder / image_path.name

            save_kwargs = get_save_kwargs(image_path, compress_for_web, jpeg_quality)
            resized_img.save(output_path, **save_kwargs)

            return True
    except Exception as e:
        tqdm.write(f"Error processing {image_path.name}: {e}")
        return False


def resize_and_compress_images(
    folder_path: Path,
    target_width: int,
    compress_for_web: bool = False,
    jpeg_quality: int = 85,
) -> None:
    """Resize all images in folder and optionally compress for web.

    Args:
        folder_path: Path to the input folder containing images.
        target_width: Target width for resized images (keeps aspect ratio).
        compress_for_web: Whether to apply web‑friendly compression.
        jpeg_quality: JPEG quality level (0–100); only used when compress_for_web=True.

    Example:
        resize_and_compress_images(
            folder_path=Path("images"),
            target_width=512,
            compress_for_web=True,
            jpeg_quality=80,
        )
    """
    image_files = get_image_files(folder_path)
    output_folder = create_output_folder(folder_path, target_width)

    print(f"Loading images from: {folder_path}")
    print(f"Saving resized images to: {output_folder}")
    print(f"Compress for web: {compress_for_web} (JPEG quality: {jpeg_quality})")

    n_converted = 0

    for image_path in tqdm(image_files, desc="Resizing images", unit="file"):
        if process_single_image(
            image_path, output_folder, target_width, compress_for_web, jpeg_quality
        ):
            n_converted += 1

    print(f"✅ Done. Converted {n_converted} images to width = {target_width} pixels.")
