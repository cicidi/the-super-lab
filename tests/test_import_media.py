#!/usr/bin/env python3
"""Unit tests for personal-skills/import-media/import_media.py: where its paths come from."""

from __future__ import annotations

import sys
import tempfile
import unittest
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


if __name__ == "__main__":
    unittest.main()
