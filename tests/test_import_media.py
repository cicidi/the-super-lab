#!/usr/bin/env python3
"""Unit tests for personal-skills/import-media/import_media.py: its settings, and what it copies from a card and from Takeout zips."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "personal-skills" / "import-media" / "import_media.py"
sys.path.insert(0, str(SCRIPT.parent))

import import_media  # noqa: E402
from import_media import read_config, setting  # noqa: E402


class SettingsTest(unittest.TestCase):
    def test_read_config_takes_only_import_media_lines(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Path(tmp) / "env"
            cfg.write_text("# comment\nIMPORT_MEDIA_DATA = /disk/data\nexport IMPORT_MEDIA_LOGS=/logs\nOTHER=1\n")
            self.assertEqual(read_config(cfg), {"IMPORT_MEDIA_DATA": "/disk/data", "IMPORT_MEDIA_LOGS": "/logs"})

    def test_read_config_missing_file_is_empty(self):
        self.assertEqual(read_config(Path("/nonexistent/import-media/env")), {})

    def test_environment_wins_over_the_file_and_the_default(self):
        cfg = {"IMPORT_MEDIA_DATA": "/from-file"}
        self.assertEqual(setting("IMPORT_MEDIA_DATA", {"IMPORT_MEDIA_DATA": "/from-env"}, cfg), "/from-env")
        self.assertEqual(setting("IMPORT_MEDIA_DATA", {}, cfg), "/from-file")
        self.assertEqual(setting("IMPORT_MEDIA_REMOTE", {}, cfg, "gdrive:Takeout"), "gdrive:Takeout")
        self.assertIsNone(setting("IMPORT_MEDIA_LOGS", {}, cfg))

    def test_the_script_holds_no_path_of_one_machine(self):
        text = SCRIPT.read_text(encoding="utf-8")
        for needle in ("/home/", "/media/", "/Users/"):
            self.assertNotIn(needle, text)


class TakeoutTest(unittest.TestCase):
    """rclone gets exactly the packages that are not on disk yet, and is not run when there are none."""

    def calls(self, on_drive, on_disk, dry):
        seen = []

        def fake(*args, live=False):
            seen.append(args)
            if args[0] == "copy":  # the packages arrive; the marker says there is nothing to take out
                for name in [args[i + 1] for i, arg in enumerate(args) if arg == "--include"]:
                    (Path(args[2]) / name[1:]).touch()
                    (Path(args[2]) / f"{name[1:]}.extracted").touch()
            return 0, on_drive if args[0] == "lsf" else ["Total size: 1"]

        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            (dest / "zips").mkdir()
            for n in on_disk:
                (dest / "zips" / n).touch()
                (dest / "zips" / f"{n}.extracted").touch()
            with mock.patch.multiple(import_media, TAKEOUT_DEST=dest, rclone=fake, log=lambda *a: None,
                                     load_drive_client=lambda: None):
                self.assertEqual(import_media.run_takeout(dry), 0)
        return [c for c in seen if c[0] != "lsf"]

    def test_only_the_missing_package_is_listed_and_copied(self):
        drive = ["takeout-1-001.zip", "takeout-1-002.zip", "notes.txt"]
        for dry, command in ((True, "size"), (False, "copy")):
            [call] = self.calls(drive, ["takeout-1-001.zip"], dry)
            self.assertEqual(call[0], command)
            self.assertEqual([call[i + 1] for i, a in enumerate(call) if a == "--include"], ["/takeout-1-002.zip"])

    def test_nothing_missing_runs_no_copy(self):
        for dry in (True, False):
            self.assertEqual(self.calls(["takeout-1-001.zip"], ["takeout-1-001.zip"], dry), [])


class RunTest(unittest.TestCase):
    """The script itself, on a folder that stands for the card and one that stands for Drive."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for name in ("data", "logs", "bin", "drive", "home", "gvfs/card/DCIM"):
            (self.root / name).mkdir(parents=True)
        self.program("gio", 'cp "$2" "$3"')
        self.program("rclone", f"""case $1 in
            lsf) ls "{self.root}/drive" ;;
            copy) for a in "$@"; do case $a in /takeout*) cp "{self.root}/drive$a" "$3/" ;; esac; done ;;
        esac""")
        self.out = self.root / "data/google-takeout/takeout-1/Takeout"

    def program(self, name, body):
        path = self.root / "bin" / name
        path.write_text(f"#!/bin/sh\n{body}\n")
        path.chmod(0o755)

    def run_it(self, *args, **env):
        done = subprocess.run([sys.executable, "-B", str(SCRIPT), *args], capture_output=True, text=True, env={
            "PATH": f"{self.root}/bin:/usr/bin:/bin", "HOME": str(self.root / "home"),
            "IMPORT_MEDIA_DATA": str(self.root / "data"), "IMPORT_MEDIA_LOGS": str(self.root / "logs"), **env})
        self.assertNotIn("Traceback", done.stderr)
        return done.returncode, done.stdout + done.stderr

    def gopro(self, *args):
        return self.run_it("gopro", "--source", str(self.root / "gvfs/card"), *args)

    def zip(self, number, files, date=(2026, 1, 2, 3, 4, 6)):
        path = self.root / f"drive/takeout-1-{number:03}.zip"
        with zipfile.ZipFile(path, "w") as z:
            for name, content in files.items():
                z.writestr(zipfile.ZipInfo(f"Takeout/{name}", date), content, zipfile.ZIP_DEFLATED)
        return path

    def test_the_first_dry_run_counts_the_files_and_the_run_copies_them_once(self):
        (self.root / "gvfs/card/DCIM/GX1.MP4").write_bytes(b"film")
        code, said = self.gopro("--dry-run")
        self.assertEqual(code, 0)
        self.assertIn("would copy=1", said.splitlines()[-1])
        self.assertEqual(list((self.root / "data").iterdir()), [])
        self.assertIn("copied=1", self.gopro()[1].splitlines()[-1])
        [copy] = (self.root / "data/gopro").rglob("GX1.MP4")
        self.assertEqual(copy.read_bytes(), b"film")
        self.assertIn("copied=0 (0.0G) skipped=1 failed=0", self.gopro()[1].splitlines()[-1])
        self.assertEqual(len((self.root / "logs/import-manifest.tsv").read_text().splitlines()), 2)

    def test_a_broken_link_on_the_disk_stops_nothing(self):
        (self.root / "gvfs/card/DCIM/a.JPG").write_bytes(b"1")
        (self.root / "data/gopro").mkdir()
        (self.root / "data/gopro/old.JPG").symlink_to("/nonexistent")
        self.assertIn("copied=1", self.gopro()[1].splitlines()[-1])

    def test_a_copy_that_fails_leaves_nothing(self):
        (self.root / "gvfs/card/DCIM/a.JPG").write_bytes(b"12345")
        self.program("gio", 'printf 1 > "$3"')
        code, said = self.gopro()
        self.assertEqual(code, 1)
        self.assertIn("failed=1", said.splitlines()[-1])
        self.assertEqual([p for p in (self.root / "data").rglob("*") if p.is_file()], [])

    def test_a_zip_is_taken_out_once(self):
        self.zip(1, {"a.jpg": b"a", "相册/b.json": b"{}"})
        self.assertIn("failed_files=0", self.run_it("takeout")[1].splitlines()[-1])
        self.assertEqual((self.out / "相册/b.json").read_bytes(), b"{}")
        self.assertNotIn("extracted takeout", self.run_it("takeout")[1])

    def test_a_damaged_zip_does_not_stop_the_next_one(self):
        cut = self.zip(1, {"cut.jpg": os.urandom(5000)})
        cut.write_bytes(cut.read_bytes()[:2000])
        bad = self.zip(2, {"bad.jpg": b"hello world" * 900, "fine.jpg": b"fine"})
        content = bytearray(bad.read_bytes())
        content[45:60] = bytes(b ^ 0xFF for b in content[45:60])
        bad.write_bytes(content)
        self.zip(3, {"good.jpg": b"good"})
        code, said = self.run_it("takeout")
        self.assertEqual(code, 1)
        self.assertIn("failed_files=2", said.splitlines()[-1])
        self.assertIn("FAILED takeout-1-001.zip", said)
        self.assertEqual(sorted(p.name for p in self.out.iterdir()), ["fine.jpg", "good.jpg"])
        self.assertEqual([p.name for p in (self.root / "data").rglob("*.extracted")], ["takeout-1-003.zip.extracted"])

    def test_two_contents_of_one_path_and_size_are_not_the_same_file(self):
        self.zip(1, {"m.json": b"aaaa", "same.json": b"same"})
        self.zip(2, {"m.json": b"bbbb", "same.json": b"same"})
        code, said = self.run_it("takeout")
        self.assertEqual(code, 1)
        self.assertIn("different content", said)
        self.assertIn("skipped=1 failed=1", said)
        self.assertEqual((self.out / "m.json").read_bytes(), b"aaaa")

    def test_a_file_without_a_date_is_taken_out(self):
        path = self.zip(1, {"a.jpg": b"a"})
        stamp = zipfile.ZipFile(path).infolist()[0].date_time
        dos = ((stamp[0] - 1980) << 9 | stamp[1] << 5 | stamp[2]).to_bytes(2, "little")
        path.write_bytes(path.read_bytes().replace(dos, b"\0\0"))
        self.assertIn("failed_files=0", self.run_it("takeout")[1].splitlines()[-1])
        self.assertTrue((self.out / "a.jpg").exists())

    def test_a_name_that_is_too_long_fails_alone(self):
        self.zip(1, {"first.jpg": b"0", "n" * 300: b"1", "ok.jpg": b"2"})
        self.assertIn("failed_files=1", self.run_it("takeout")[1].splitlines()[-1])
        self.assertTrue((self.out / "ok.jpg").exists())

    def test_a_missing_program_is_named(self):
        for what, program in (("gopro", "gio"), ("takeout", "rclone")):
            code, said = self.run_it(what, PATH=str(self.root / "home"))
            self.assertEqual(code, 1)
            self.assertIn(f"{program} is not installed", said)

    def test_a_package_that_did_not_arrive_is_a_failure(self):
        self.zip(1, {"a.jpg": b"a"})
        self.program("rclone", f'[ "$1" = lsf ] && ls "{self.root}/drive"; exit 0')
        code, said = self.run_it("takeout")
        self.assertEqual(code, 1)
        self.assertIn("FAILED takeout-1-001.zip", said)
        self.assertIn("downloaded=0 failed_files=1", said.splitlines()[-1])

    def test_a_zip_with_a_damaged_list_of_names_does_not_stop_the_next_one(self):
        name = self.zip(1, {"é.jpg": b"a"})
        content = name.read_bytes()
        at = content.rindex("é".encode())
        name.write_bytes(content[:at] + b"\xff" + content[at + 1:])
        version = self.zip(2, {"b.jpg": b"b"})
        content = bytearray(version.read_bytes())
        content[content.rindex(b"PK\x01\x02") + 6] = 200
        version.write_bytes(content)
        self.zip(3, {"good.jpg": b"good"})
        self.assertIn("failed_files=2", self.run_it("takeout")[1].splitlines()[-1])
        self.assertTrue((self.out / "good.jpg").exists())

    @unittest.skipIf(os.geteuid() == 0, "root reads every folder")
    def test_a_folder_of_the_card_that_cannot_be_read_is_a_failure(self):
        closed = self.root / "gvfs/card/DCIM/100"
        closed.mkdir()
        (closed / "a.JPG").write_bytes(b"1")
        (self.root / "gvfs/card/DCIM/b.JPG").write_bytes(b"2")
        closed.chmod(0)
        self.addCleanup(closed.chmod, 0o755)
        code, said = self.gopro()
        self.assertEqual(code, 1)
        self.assertIn("copied=1 (0.0G) skipped=0 failed=1", said.splitlines()[-1])

    def test_a_file_that_goes_away_during_the_run_fails_alone(self):
        for name in "abc":
            (self.root / f"gvfs/card/DCIM/{name}.JPG").write_bytes(name.encode())
        self.program("gio", f'cp "$2" "$3"; rm -f "{self.root}/gvfs/card/DCIM/b.JPG"')
        said = self.gopro()[1]
        self.assertIn("copied=2 (0.0G) skipped=0 failed=1", said.splitlines()[-1])

    @unittest.skipUnless(sys.platform == "linux", "other systems refuse such a name")
    def test_a_name_that_is_not_utf8_stops_nothing(self):
        with open(os.fsencode(self.root / "gvfs/card/DCIM/a") + b"\xff.JPG", "wb") as f:
            f.write(b"1")
        (self.root / "gvfs/card/DCIM/b.JPG").write_bytes(b"2")
        self.assertIn("copied=2 (0.0G) skipped=0 failed=0", self.gopro()[1].splitlines()[-1])
        self.assertIn("skipped=2 failed=0", self.gopro()[1].splitlines()[-1])

    def test_nothing_that_exists_is_replaced(self):
        self.zip(1, {"a.jpg.part": b"mine", "a.jpg": b"photo", "link.jpg": b"new"})
        self.out.mkdir(parents=True)
        (self.out / "link.jpg").symlink_to("/offline/link.jpg")
        self.assertIn("failed_files=1", self.run_it("takeout")[1].splitlines()[-1])
        self.assertEqual((self.out / "a.jpg.part").read_bytes(), b"mine")
        self.assertEqual((self.out / "a.jpg").read_bytes(), b"photo")
        self.assertTrue((self.out / "link.jpg").is_symlink())

    def test_a_file_that_cannot_be_recorded_is_not_kept(self):
        (self.root / "gvfs/card/DCIM/a.JPG").write_bytes(b"1")
        manifest = self.root / "logs/import-manifest.tsv"
        manifest.mkdir()
        self.assertIn("failed=1", self.gopro()[1].splitlines()[-1])
        self.assertEqual([p for p in (self.root / "data").rglob("*") if p.is_file()], [])
        manifest.rmdir()
        self.assertIn("copied=1", self.gopro()[1].splitlines()[-1])
        self.assertEqual(len(manifest.read_text().splitlines()), 2)

    def test_a_dry_run_from_a_folder_does_not_need_gio(self):
        self.assertEqual(self.gopro("--dry-run")[0], 0)
        self.assertEqual(self.run_it("gopro", "--source", str(self.root / "gvfs/card"), "--dry-run",
                                     PATH=str(self.root / "home"))[0], 0)

    def test_a_card_in_a_reader_is_copied_without_gio(self):
        (self.root / "reader/DCIM").mkdir(parents=True)
        (self.root / "reader/DCIM/a.JPG").write_bytes(b"photo")
        self.program("gio", "exit 1")
        code, said = self.run_it("gopro", "--source", str(self.root / "reader"))
        self.assertEqual(code, 0, said)
        self.assertEqual([p.read_bytes() for p in (self.root / "data").rglob("a.JPG")], [b"photo"])

    def test_quotes_around_a_setting_are_not_part_of_it(self):
        cfg = self.root / "env"
        cfg.write_text("IMPORT_MEDIA_DATA=\"/my disk/data\"\nIMPORT_MEDIA_LOGS='/logs'\n")
        self.assertEqual(read_config(cfg), {"IMPORT_MEDIA_DATA": "/my disk/data", "IMPORT_MEDIA_LOGS": "/logs"})


if __name__ == "__main__":
    unittest.main()
