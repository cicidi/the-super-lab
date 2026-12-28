#!/usr/bin/env python3
"""
pic-to-txt OCR companion script.

Usage:
    python3 ocr.py <folder> --list      # only show the images in order, and what cannot be read
    python3 ocr.py <folder> [--lang zh|en|auto]
    python3 ocr.py <folder> --lang zh   # Chinese → PaddleOCR
    python3 ocr.py <folder> --lang en   # English → EasyOCR
    python3 ocr.py <folder> --lang auto # heuristic detection

Output:
    - Writes raw OCR text to <folder>/_raw_ocr_output.txt
    - Prints to stdout for piping/LLM refinement
    - Exit code 1 when an image could not be read; the text of the others is still written

Every image is read with Pillow, turned the way the camera noted, and given to the
engine as pixels at its full size. HEIC/HEIF (iPhone photos) need pillow-heif, else
`heif-convert`, else `sips` (part of macOS), else ImageMagick (`magick`/`convert`).
"""

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HEIC_EXTS = {".heic", ".heif"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tif", ".tiff", ".webp"} | HEIC_EXTS


def natural_sort_key(path: Path) -> list:
    """Sort filenames naturally: page2 < page10 < page100. The full name decides between 1.jpg and 1.png."""
    parts = re.split(r"(\d+)", path.stem)  # every second part is a number
    return [[int(c) if i % 2 else c.lower() for i, c in enumerate(parts)], path.name]


def find_images(folder: Path) -> tuple[list[Path], list[Path]]:
    """The image files in folder, sorted naturally, and the files this script does not take. Hidden files are neither."""
    # Not a folder, rather than a file: a link that leads nowhere is an image that cannot be read.
    files = sorted((f for f in folder.iterdir() if not f.is_dir() and not f.name.startswith(".")), key=natural_sort_key)
    images = [f for f in files if f.suffix.lower() in IMAGE_EXTS]
    return images, [f for f in files if f not in images and f.suffix.lower() not in {".md", ".txt"}]


def detect_language(images: list[Path]) -> str:
    """Heuristic: check filenames and folder for Chinese indicators."""
    chinese_pattern = re.compile(r"[一-鿿]")
    for img in images:
        if chinese_pattern.search(img.stem):
            return "zh"
    # Check folder name; resolved, because the folder can be given as "."
    folder_name = images[0].resolve().parent.name if images else ""
    if chinese_pattern.search(folder_name):
        return "zh"
    return "en"


def open_image(path: Path, tmp_dir: Path):
    """The image, opened with Pillow. A HEIC/HEIF photo is converted first when pillow-heif is not installed."""
    from PIL import Image

    Image.MAX_IMAGE_PIXELS = None  # a large scan of the user's own is no attack
    try:
        from pillow_heif import register_heif_opener

        register_heif_opener()  # for every image: a HEIC photo can carry the ending .jpg
        return Image.open(path)
    except ImportError:
        if path.suffix.lower() not in HEIC_EXTS:
            return Image.open(path)
    jpg = tmp_dir / "heic.jpg"
    jpg.unlink(missing_ok=True)
    for tool, *args in (("heif-convert", str(path), str(jpg)),
                        ("sips", "-s", "format", "jpeg", str(path), "--out", str(jpg)),  # part of macOS
                        ("magick", f"{path}[0]", str(jpg)), ("convert", f"{path}[0]", str(jpg))):
        if shutil.which(tool):
            done = subprocess.run([tool, *args], capture_output=True)
            if done.returncode == 0 and jpg.exists():
                return Image.open(jpg)
    raise OSError(
        "nothing here can read this HEIC photo. Install one of:\n"
        "  pip install pillow-heif                      (recommended)\n"
        "  sudo apt install libheif-examples            (provides heif-convert)\n"
        "  brew install libheif                         (macOS; the same)\n"
        "  ImageMagick built with HEIC support          (magick / convert)"
    )


def loaded(path: Path, tmp_dir: Path):
    """open_image(), with the pixels read. Of a file that is cut off, what is there is used, and that is said."""
    from PIL import ImageFile

    image = open_image(path, tmp_dir)
    try:
        image.load()
    except OSError as error:
        if "truncated" not in str(error):
            return image  # a page of a TIFF; pixels_of() meets the error again
        ImageFile.LOAD_TRUNCATED_IMAGES = True
        try:
            image = open_image(path, tmp_dir)
            image.load()
        finally:
            ImageFile.LOAD_TRUNCATED_IMAGES = False
        print(f"[incomplete] {path.name}: the file is cut off; only what is there was read", file=sys.stderr)
    return image


def pixels_of(page):
    """What both engines take: height x width x (blue, green, red), 8 bits each, turned the way the camera noted."""
    import numpy as np
    from PIL import Image, ImageOps

    page = ImageOps.exif_transpose(page)
    if page.mode.startswith("I;16"):
        page = Image.fromarray((np.asarray(page) >> 8).astype("uint8"))
    page = page.convert("RGBA")
    alpha = np.asarray(page)[:, :, 3]
    ground = "white"
    if alpha.min() < 255 and alpha.any():  # light text on a transparent ground needs a dark one
        ground = "black" if np.average(np.asarray(page.convert("L")), weights=alpha) > 127 else "white"
    page = Image.alpha_composite(Image.new("RGBA", page.size, ground), page).convert("RGB")
    return np.asarray(page)[:, :, ::-1].copy()


def pages(path: Path, tmp_dir: Path):
    """Yield (name, pixels) for an image: one for each page of a TIFF, else the first frame.

    In place of the pixels stands the exception when an image or a page cannot be read.
    """
    try:
        image = loaded(path, tmp_dir)
        count = getattr(image, "n_frames", 1) if path.suffix.lower() in {".tif", ".tiff"} else 1
    except Exception as error:  # Pillow raises many kinds
        yield path.name, error
        return
    with image:
        for number in range(count):
            name = f"{path.name} (page {number + 1} of {count})" if count > 1 else path.name
            try:
                if count > 1:
                    image.seek(number)
                pixels = pixels_of(image)
            except Exception as error:
                pixels = error
            yield name, pixels


def easyocr_engine():
    """A function from pixels to text, with EasyOCR."""
    import easyocr

    reader = easyocr.Reader(["en"], gpu=True)
    return lambda pixels: " ".join(item[1] for item in reader.readtext(pixels))


def paddleocr_engine():
    """A function from pixels to text, with PaddleOCR."""
    from paddleocr import PaddleOCR

    # PaddleOCR 3.x API; oneDNN is off because paddlepaddle 3.3.1 crashes with it on CPU.
    ocr = PaddleOCR(use_textline_orientation=True, lang="ch", enable_mkldnn=False)
    return lambda pixels: " ".join(text for result in ocr.predict(pixels) for text in result["rec_texts"])


def read_all(images: list[Path], engine, out) -> tuple[int, int]:
    """Write the text of each image to out as soon as it is read. Returns how many were read and how many not."""
    read = failed = 0
    with tempfile.TemporaryDirectory(prefix="pic-to-txt-") as tmp:
        for path in images:
            for name, pixels in pages(path, Path(tmp)):
                try:
                    if isinstance(pixels, Exception):
                        raise pixels
                    text = engine(pixels)
                    read += 1
                    if not text.strip():
                        print(f"[no text] {name}", file=sys.stderr)
                except Exception as error:  # the engines raise many kinds too
                    failed += 1
                    text = "[this image could not be read]"
                    print(f"[failed] {name}: {error}", file=sys.stderr)
                out.write(("\n\n" if read + failed > 1 else "") + f"--- {name} ---\n{text}")
                out.flush()
    return read, failed


def list_images(images: list[Path]) -> int:
    """Print the images in the order they are read, and name what cannot be read. Returns the exit code."""
    failed = 0
    with tempfile.TemporaryDirectory(prefix="pic-to-txt-") as tmp:
        for number, path in enumerate(images, 1):
            print(f"{number}. {path.name}")
            for name, pixels in pages(path, Path(tmp)):
                if isinstance(pixels, Exception):
                    failed += 1
                    print(f"[failed] {name}: {pixels}", file=sys.stderr)
    return 1 if failed else 0


def main():
    parser = argparse.ArgumentParser(
        description="OCR image folder to text. Chinese → PaddleOCR, English → EasyOCR."
    )
    parser.add_argument("folder", help="Path to folder containing images")
    parser.add_argument(
        "--lang",
        choices=["zh", "en", "auto"],
        default="auto",
        help="Language: zh (PaddleOCR), en (EasyOCR), auto (heuristic)",
    )
    parser.add_argument("--list", action="store_true", help="only show the images in order and what cannot be read")
    args = parser.parse_args()
    sys.stdout.reconfigure(errors="backslashreplace")  # a file name need not be valid UTF-8

    folder = Path(args.folder)
    if not folder.is_dir():
        print(f"Error: folder not found: {folder}", file=sys.stderr)
        sys.exit(1)

    images, others = find_images(folder)
    if not images:
        print(f"Error: no image files found in {folder}", file=sys.stderr)
        sys.exit(1)

    for path in others:
        print(f"[not taken] {path.name}: not an image format this script reads", file=sys.stderr)
    if args.list:
        sys.exit(list_images(images))

    lang = args.lang
    if lang == "auto":
        lang = detect_language(images)
        print(f"[lang] auto-detected: {'zh (PaddleOCR)' if lang == 'zh' else 'en (EasyOCR)'}", file=sys.stderr)

    print(f"[info] found {len(images)} images, using {'PaddleOCR' if lang == 'zh' else 'EasyOCR'}", file=sys.stderr)

    try:
        engine = paddleocr_engine() if lang == "zh" else easyocr_engine()
    except ImportError as error:
        needs = "paddlepaddle paddleocr" if lang == "zh" else "easyocr"
        print(f"Error: the OCR engine does not load ({error}). Install it with: pip install {needs}", file=sys.stderr)
        sys.exit(1)

    # The text goes to a file of its own until all images are read, so a run that is stopped loses only the rest.
    raw_path = folder / "_raw_ocr_output.txt"
    partial = folder / "_raw_ocr_output.partial.txt"
    try:
        out = open(partial, "w", encoding="utf-8", errors="backslashreplace")
    except OSError as error:  # said before the OCR, not after it
        print(f"Error: cannot write in {folder}: {error}", file=sys.stderr)
        sys.exit(1)
    try:
        with out:
            read, failed = read_all(images, engine, out)
    except KeyboardInterrupt:
        print(f"[stopped] what was read until now is in {partial}", file=sys.stderr)
        sys.exit(130)
    if not read:
        partial.unlink()
        print("Error: no image could be read; nothing was saved", file=sys.stderr)
        sys.exit(1)
    partial.replace(raw_path)
    print(f"[save] raw OCR text -> {raw_path}", file=sys.stderr)

    # Print to stdout for piping
    print(raw_path.read_text(encoding="utf-8"))
    if failed:
        print(f"[failed] {failed} of {read + failed} images or pages could not be read", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
