"""TST: SDD skill stamps match parent PRD version."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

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


# --- TST-BQ: the skill's standard is a copy of the one in the spec (ARD-EL)

def _standard(tmp_path, monkeypatch, source="rule\n", copy=None):
    sys.path.insert(0, str(ROOT / "tools"))
    import build_spec_skills as b

    monkeypatch.setattr(b, "STANDARD", tmp_path / "spec.md")
    monkeypatch.setattr(b, "STANDARD_COPY", tmp_path / "copy.md")
    b.STANDARD.write_text(source, encoding="utf-8")
    if copy is not None:
        b.STANDARD_COPY.write_text(copy, encoding="utf-8")
    return b


def test_the_build_copies_the_standard_byte_for_byte(tmp_path, monkeypatch):
    b = _standard(tmp_path, monkeypatch, copy="old\n")
    assert b.copy_standard() is True
    assert b.STANDARD_COPY.read_bytes() == b.STANDARD.read_bytes()
    assert b.copy_standard() is False
    b.check_standard()


@pytest.mark.parametrize("copy", ["rule\nedited by hand\n", None])
def test_the_check_fails_when_the_copy_differs_or_is_missing(tmp_path, monkeypatch, copy):
    b = _standard(tmp_path, monkeypatch, copy=copy)
    with pytest.raises(SystemExit) as end:
        b.check_standard()
    assert "spec.md" in str(end.value) and "build_spec_skills.py" in str(end.value)


def test_the_standard_is_complete_by_itself():
    """No link to another file: it would be dead in one of the two folders. No heading takes a clause id:
    the site would send every link to that id to this file."""
    import re

    from checks.anchors import _LINK, _prose

    text = (ROOT / "docs/features/spec-driven-development/features/document-standard/design/SPEC-STANDARD.md").read_text(encoding="utf-8")
    targets = [m.group(1) or m.group(2) for m in _LINK.finditer(_prose(text))]
    assert [t for t in targets if not t.startswith("#")] == []
    assert not re.search(r"^#+ (?:PRD|DSGN|PIPE|ARD|IMPL|TST|QUES)-", text, re.M)


@pytest.mark.parametrize(
    "spec, copy, stage, code",
    [
        ("new\n", "new\n", ("spec", "copy"), 0),
        ("old\n", "by hand\n", ("copy",), 1),
        ("new\n", "new\n", ("spec",), 1),  # the build ran, but the copy was not staged
    ],
)
def test_the_pre_commit_hook_compares_the_staged_files(tmp_path, spec, copy, stage, code):
    import os
    import subprocess

    names = {
        "spec": "docs/features/spec-driven-development/features/document-standard/design/SPEC-STANDARD.md",
        "copy": "skills/spec-organize/SPEC-STANDARD.md",
    }
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}

    def git(*args):
        subprocess.run(["git", *args], cwd=tmp_path, env=env, check=True, capture_output=True)

    def write(**texts):
        for key, text in texts.items():
            (tmp_path / names[key]).parent.mkdir(parents=True, exist_ok=True)
            (tmp_path / names[key]).write_text(text, encoding="utf-8")

    git("init", "-q")
    write(spec="old\n", copy="old\n")
    git("add", ".")
    git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "core.hooksPath=/dev/null", "commit", "-qm", "x")
    write(spec=spec, copy=copy)
    git("add", *(names[key] for key in stage))
    run = subprocess.run(["bash", str(ROOT / "tools/git-hooks/pre-commit")], cwd=tmp_path, env=env, capture_output=True, text=True)
    assert run.returncode == code, run.stderr
