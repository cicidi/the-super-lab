#!/usr/bin/env python3
"""Unit tests for personal-skills/import-media/import_media.py: where its paths come from."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "personal-skills" / "import-media" / "import_media.py"
sys.path.insert(0, str(SCRIPT.parent))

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


if __name__ == "__main__":
    unittest.main()
