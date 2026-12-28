"""`--help` of every program in tools/ says what it does, and nothing runs or is written."""

import subprocess
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parents[1] / "tools"
PROGRAMS = sorted(p for p in TOOLS.glob("*.py") if "__name__ ==" in p.read_text(encoding="utf-8"))


@pytest.mark.parametrize("tool", PROGRAMS, ids=lambda p: p.stem)
def test_help(tool, tmp_path):
    code = tool.read_text(encoding="utf-8")
    assert "argparse" in code or "cli_help.show(__doc__)" in code
    run = subprocess.run([sys.executable, "-B", str(tool), "--help"], cwd=tmp_path, capture_output=True, text=True, timeout=30)
    assert run.returncode == 0, run.stderr
    assert len(run.stdout) > 20
    assert not list(tmp_path.iterdir())


def test_tagging_the_registry_again_changes_nothing():
    """A check named by hand, with no pattern in the tool, was turned back into `llm` by the next run."""
    run = subprocess.run([sys.executable, "-B", str(TOOLS / "tag_must_registry_checks.py"), "--check"], capture_output=True, text=True)
    assert run.returncode == 0, run.stdout
