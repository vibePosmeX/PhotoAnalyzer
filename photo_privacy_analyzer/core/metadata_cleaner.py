import os

from utils.logger import get_logger

log = get_logger()

try:
    from PIL import Image
except ImportError:
    Image = None


def strip_metadata(src_path, dst_path):
    """Save a copy of the image at src_path to dst_path with all metadata removed.

    Raises:
        RuntimeError: if Pillow is not installed.
        FileNotFoundError: if src_path does not exist.
        OSError: if the image cannot be read or the output cannot be written.
    """
    if Image is None:
        raise RuntimeError("Pillow is not installed.")

    if not os.path.isfile(src_path):
        raise FileNotFoundError(f"Source image not found: {src_path}")

    try:
        img = Image.open(src_path)
        data = list(img.getdata())
        clean_img = Image.new(img.mode, img.size)
        clean_img.putdata(data)
    except Exception as exc:
        log.error("Failed to read/rebuild image %s: %s", src_path, exc)
        raise OSError(f"Could not read image: {exc}") from exc

    save_kwargs = {}
    ext = os.path.splitext(dst_path)[1].lower()
    if ext in (".jpg", ".jpeg"):
        save_kwargs["quality"] = 95

    try:
        clean_img.save(dst_path, **save_kwargs)
    except Exception as exc:
        log.error("Failed to save cleaned image to %s: %s", dst_path, exc)
        raise OSError(f"Could not save cleaned image: {exc}") from exc
