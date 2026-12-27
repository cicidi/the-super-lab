#!/usr/bin/env python3
"""Tests for personal-skills/pic-to-txt/ocr.py: which images it takes, and that one bad image costs only itself.

A stand-in engine returns the size of what it is given, so no OCR library is needed; Pillow and numpy are.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

SCRIPT = Path(__file__).resolve().parents[1] / "personal-skills" / "pic-to-txt" / "ocr.py"
ENGINE = '''
import os
class Reader:
    def __init__(self, *a, **k): print("engine started")
    def readtext(self, image):
        assert image.dtype == "uint8", image.dtype
        height, width, colors = image.shape
        if (width, height) == (13, 13): raise RuntimeError("engine trouble")
        if (width, height) == (11, 11): raise KeyboardInterrupt
        blue, green, red = image[0, 0]
        return [] if (width, height) == (9, 9) else [(0, f"{width}x{height} r{red} b{blue}", 1)]
'''


class OcrTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.folder = self.root / "pages"
        self.folder.mkdir()
        (self.root / "lib").mkdir()
        (self.root / "lib/easyocr.py").write_text(ENGINE)
        (self.root / "lib/paddleocr.py").write_text('raise ImportError("stand-in for: not installed")')

    def save(self, name, size=(20, 10), color=(255, 0, 0), mode="RGB", **how):
        Image.new(mode, size, color).save(self.folder / name, **how)

    def run_it(self, *args, folder=None, cwd=None, code=0):
        done = subprocess.run([sys.executable, "-B", str(SCRIPT), str(folder or self.folder), *args], cwd=cwd,
                              capture_output=True, text=True, env={**os.environ, "PYTHONPATH": str(self.root / "lib")})
        self.assertNotIn("Traceback", done.stderr)
        self.assertEqual(done.returncode, code, done.stderr)
        return done.stdout, done.stderr

    def raw(self):
        return (self.folder / "_raw_ocr_output.txt").read_text(encoding="utf-8")

    def test_every_format_is_read_in_natural_order(self):
        names = ["1.png", "2.JPG", "3.Jpg", "4.tif", "5.gif", "6.webp", "7.bmp", "8.tiff", "10.jpeg"]
        for name in reversed(names):
            self.save(name, format="JPEG" if name.lower().endswith("jpg") else None)
        self.run_it("--lang", "en")
        self.assertEqual([line[4:-4] for line in self.raw().splitlines() if line.startswith("---")], names)
        self.assertEqual(self.raw().count("20x10"), len(names))

    def test_a_photo_taken_sideways_is_turned(self):
        exif = Image.Exif()
        exif[0x0112] = 6
        self.save("1.jpg", exif=exif)
        self.run_it("--lang", "en")
        self.assertIn("10x20", self.raw())

    def test_colors_are_blue_first_and_transparent_is_white(self):
        self.save("1.png", color=(200, 0, 7))
        self.save("2.png", color=(0, 0, 0, 0), mode="RGBA")
        self.run_it("--lang", "en")
        self.assertIn("r200 b7", self.raw())
        self.save("3.png", color=(255, 255, 255, 0), mode="RGBA")
        with Image.open(self.folder / "3.png") as light:
            light.putpixel((5, 5), (255, 255, 255, 255))
            light.save(self.folder / "3.png")
        self.run_it("--lang", "en")
        self.assertIn("--- 2.png ---\n20x10 r255 b255", self.raw())
        self.assertIn("--- 3.png ---\n20x10 r0 b0", self.raw(), "light text needs a dark ground")

    def test_every_page_of_a_tiff_is_read(self):
        more = [Image.new("RGB", (30, 10)), Image.new("RGB", (40, 10))]
        self.save("scan.tif", save_all=True, append_images=more)
        self.run_it("--lang", "en")
        self.assertIn("--- scan.tif (page 3 of 3) ---\n40x10", self.raw())

    def test_a_bad_image_costs_only_itself(self):
        self.save("1.png")
        (self.folder / "2.png").write_bytes(b"not an image")
        self.save("3.png", size=(13, 13))
        (self.folder / "4.heic").write_bytes(b"broken")
        self.save("5.png", size=(50, 10))
        said = self.run_it("--lang", "en", code=1)[1]
        self.assertIn("20x10", self.raw())
        self.assertIn("50x10", self.raw())
        self.assertIn("--- 2.png ---\n[this image could not be read]", self.raw())
        for name in ("2.png", "3.png", "4.heic"):
            self.assertIn(f"[failed] {name}", said)

    def test_a_bad_page_of_a_tiff_costs_only_itself(self):
        noise = [Image.effect_noise((60 + n, 50), 90) for n in range(3)]
        noise[0].save(self.folder / "scan.tif", save_all=True, append_images=noise[1:], compression="tiff_lzw")
        with Image.open(self.folder / "scan.tif") as scan:
            scan.seek(1)
            at, length = scan.tag_v2[273][0], scan.tag_v2[279][0]
        content = bytearray((self.folder / "scan.tif").read_bytes())
        content[at:at + length] = b"\xff" * length
        (self.folder / "scan.tif").write_bytes(content)
        said = self.run_it("--lang", "en", code=1)[1]
        self.assertIn("(page 1 of 3) ---\n60x50", self.raw())
        self.assertIn("(page 2 of 3) ---\n[this image could not be read]", self.raw())
        self.assertIn("(page 3 of 3) ---\n62x50", self.raw())
        self.assertIn("[failed] scan.tif (page 2 of 3)", said)

    def test_a_photo_that_is_cut_off_is_read_and_named(self):
        Image.effect_noise((200, 200), 90).save(self.folder / "1.jpg")
        content = (self.folder / "1.jpg").read_bytes()
        (self.folder / "1.jpg").write_bytes(content[:-300])
        said = self.run_it("--lang", "en")[1]
        self.assertIn("200x200", self.raw())
        self.assertIn("[incomplete] 1.jpg", said)

    def test_what_was_read_is_kept_when_the_run_is_stopped(self):
        self.save("1.png")
        self.save("2.png", size=(11, 11))
        self.run_it("--lang", "en", code=130)
        self.assertIn("20x10", (self.folder / "_raw_ocr_output.partial.txt").read_text())
        self.assertFalse((self.folder / "_raw_ocr_output.txt").exists())
        (self.folder / "2.png").unlink()
        self.run_it("--lang", "en")
        self.assertEqual([f.name for f in self.folder.glob("_raw*")], ["_raw_ocr_output.txt"])

    def test_a_heic_photo_with_another_ending_is_read(self):
        try:
            import pillow_heif
        except ImportError:
            self.skipTest("pillow-heif is not installed")
        pillow_heif.from_pillow(Image.new("RGB", (64, 64))).save(self.folder / "1.heic")
        (self.folder / "1.heic").rename(self.folder / "1.jpg")
        self.run_it("--lang", "en")
        self.assertIn("64x64", self.raw())

    def test_when_no_image_is_read_an_earlier_result_stays(self):
        (self.folder / "1.png").write_bytes(b"not an image")
        (self.folder / "_raw_ocr_output.txt").write_text("from before")
        self.run_it("--lang", "en", code=1)
        self.assertEqual(self.raw(), "from before")

    def test_an_image_without_text_is_named(self):
        self.save("1.png")
        self.save("2.png", size=(9, 9))
        self.assertIn("[no text] 2.png", self.run_it("--lang", "en")[1])

    def test_hidden_files_and_folders_are_no_images(self):
        self.save("1.png")
        (self.folder / "._1.png").write_bytes(b"\0\5\26\7")
        (self.folder / "2.png").mkdir()
        (self.folder / "3.png").symlink_to("/nonexistent")
        said = self.run_it("--lang", "en", code=1)[1]
        self.assertIn("found 2 images", said)
        self.assertIn("[failed] 3.png", said)

    def test_odd_names(self):
        for name in ("1².png", "1.png", "1.gif", "a.png"):
            self.save(name)
        out = {self.run_it("--list")[0] for _ in range(4)}
        self.assertEqual(len(out), 1, "the order changes from run to run")

    def test_list_shows_the_order_and_what_cannot_be_read_without_ocr(self):
        self.save("10.png")
        self.save("2.JPG", format="JPEG")
        (self.folder / "3.png").write_bytes(b"not an image")
        (self.folder / "4.avif").write_bytes(b"x")
        out, said = self.run_it("--list", code=1)
        self.assertEqual(out.splitlines(), ["1. 2.JPG", "2. 3.png", "3. 10.png"])
        self.assertIn("[failed] 3.png", said)
        self.assertIn("[not taken] 4.avif", said)
        self.assertNotIn("engine started", out)
        self.assertIn("[not taken] 4.avif", self.run_it("--lang", "en", code=1)[1])

    def test_the_folder_name_counts_for_the_language_also_as_a_dot(self):
        folder = self.root / "说明书"
        self.folder.rename(folder)
        self.folder = folder
        self.save("1.png")
        said = subprocess.run([sys.executable, "-B", str(SCRIPT), "."], cwd=folder, capture_output=True, text=True,
                              env={**os.environ, "PYTHONPATH": str(self.root / "lib")}).stderr
        self.assertIn("auto-detected: zh", said)
        self.assertIn("pip install paddlepaddle paddleocr", said)
        self.assertNotIn("Traceback", said)

    def test_a_scan_with_16_bits_is_not_washed_out(self):
        self.save("1.png", color=120 * 256, mode="I;16")
        self.run_it("--lang", "en")
        self.assertIn("r120 b120", self.raw())


if __name__ == "__main__":
    unittest.main()
