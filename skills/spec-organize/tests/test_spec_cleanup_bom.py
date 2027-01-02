"""spec-cleanup TST-AM, issue #155: a PROTECTED marker on the first line of a UTF-8 file with a BOM.

The apply script asks the same protected() of the scan script, so one check covers both."""

import importlib.util
from pathlib import Path

import pytest

SCAN = Path(__file__).resolve().parents[1] / "spec_cleanup_scan.py"
spec = importlib.util.spec_from_file_location("spec_cleanup_scan", SCAN)
scan = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scan)

LOCK = "<!-- PROTECTED:CORE -->\nnever change this\n<!-- END PROTECTED:CORE -->\n"


@pytest.mark.parametrize("text, expected", [(LOCK, True), ("plain note\n", False)])
def test_a_bom_does_not_change_what_is_protected(tmp_path, text, expected):
    plain, bom = tmp_path / "plain.md", tmp_path / "bom.md"
    plain.write_bytes(text.encode("utf-8"))
    bom.write_bytes(b"\xef\xbb\xbf" + text.encode("utf-8"))
    assert scan.protected(plain) is expected
    assert scan.protected(bom) is expected


@pytest.mark.parametrize("code", ["utf-16", "utf-16-le"])
def test_utf16_is_still_read(tmp_path, code):
    path = tmp_path / "f.md"
    path.write_bytes(LOCK.encode(code))
    assert scan.protected(path)
