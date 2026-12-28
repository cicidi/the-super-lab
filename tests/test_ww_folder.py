"""tools/ww_folder.py gives the folder walter-worker itself would use."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import ww_folder  # noqa: E402


@pytest.mark.parametrize("there, marked, counts", [
    ([".ww"], True, ".ww"),
    ([".coworker"], False, ".coworker"),
    ([".ww", ".coworker"], True, ".ww"),
    ([".ww", ".coworker"], False, ".coworker"),  # a ~/.ww that walter-worker did not make
    ([], False, ".ww"),
])
def test_the_folder_that_counts(tmp_path, monkeypatch, there, marked, counts):
    monkeypatch.setattr(ww_folder.Path, "home", lambda: tmp_path)
    for name in there:
        (tmp_path / name).mkdir()
    if marked:
        (tmp_path / ".ww/.walter-worker").touch()
    assert ww_folder.folder() == tmp_path / counts
