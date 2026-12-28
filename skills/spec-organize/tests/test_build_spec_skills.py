"""TST: SDD skill stamps match parent PRD version."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TOOL = ROOT / "tools/build_spec_skills.py"


def test_spec_bundle_check():
    proc = subprocess.run(
        [sys.executable, str(TOOL), "--check"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr or proc.stdout

def test_upsert_metadata_is_idempotent_without_duplicate_keys():
    sys.path.insert(0, str(ROOT / "tools"))
    import build_spec_skills as b

    front = "name: x\nmetadata:\n  triggers:\n    - a"
    once = b.upsert_metadata(front, "1.0.0", "2026-01-01", "abc")
    twice = b.upsert_metadata(once.rstrip(), "1.0.0", "2026-01-02", "def")
    for key in ("spec_bundle_version", "spec_built_at", "spec_git_sha"):
        assert twice.count(f"  {key}:") == 1, twice


def test_build_bumps_last_version_part(tmp_path, monkeypatch):
    """ARD-CK: every build adds 1 to the last part of the PRD version."""
    sys.path.insert(0, str(ROOT / "tools"))
    import build_spec_skills as b

    prd = tmp_path / "prd.md"
    prd.write_text('---\ntitle: x\nversion: "1.0.9"\n---\n# x\n', encoding="utf-8")
    monkeypatch.setattr(b, "PRD", prd)
    assert b.bump_prd_version() == "1.0.10"
    assert 'version: "1.0.10"' in prd.read_text(encoding="utf-8")


def test_the_stamp_stays_inside_metadata_when_another_key_follows():
    sys.path.insert(0, str(ROOT / "tools"))
    import build_spec_skills as b
    import yaml

    front = yaml.safe_load(b.upsert_metadata("name: x\nmetadata:\n  a: 1\nlicense: MIT", "1.0.0", "2026-01-01", "abc"))
    assert front["license"] == "MIT" and front["metadata"]["spec_bundle_version"] == "1.0.0"


def test_a_missing_skill_stops_the_build_before_anything_is_written(tmp_path, monkeypatch):
    sys.path.insert(0, str(ROOT / "tools"))
    import build_spec_skills as b
    import pytest

    prd, there = tmp_path / "prd.md", tmp_path / "SKILL.md"
    prd.write_text('---\nversion: "1.0.9"\n---\n', encoding="utf-8")
    there.write_text("---\nname: x\n---\nbody\n", encoding="utf-8")
    monkeypatch.setattr(b, "PRD", prd)
    monkeypatch.setattr(b, "SKILLS", [there, tmp_path / "none/SKILL.md"])
    monkeypatch.setattr(sys, "argv", ["build_spec_skills.py"])
    with pytest.raises(SystemExit) as end:
        b.main()
    assert "none/SKILL.md" in str(end.value)
    assert "1.0.9" in prd.read_text(encoding="utf-8") and "spec_bundle" not in there.read_text(encoding="utf-8")
