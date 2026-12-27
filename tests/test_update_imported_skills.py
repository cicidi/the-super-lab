"""tools/update_imported_skills.py against a source repository on disk (skill-builder DSGN-F)."""
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import update_imported_skills as tool  # noqa: E402

BODY = "# Demo\n\nFirst rule.\n\nSecond rule.\n\nThird rule.\n\nFourth rule.\n"
OURS = """---
name: demo
description: Use when testing.
metadata:
  source_author: someone
  source_url: https://github.com/someone/skills/blob/{sha}/a/demo/SKILL.md
---
"""


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
                          check=True, capture_output=True, text=True).stdout.strip()


def commit(repo, files):
    for name, text in files.items():
        path = repo / name
        if text is None:
            path.unlink()
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "x")
    return git(repo, "rev-parse", "HEAD")


@pytest.fixture
def lab(tmp_path, monkeypatch):
    source = tmp_path / "source"
    source.mkdir()
    git(source, "init", "-q")
    git(source, "config", "uploadpack.allowAnySHA1InWant", "true")
    first = commit(source, {"LICENSE": "MIT someone\n", "README.md": "hi\n", "a/demo/MORE.md": "more\n",
                            "a/demo/SKILL.md": "---\nname: demo\ndescription: old\n---\n" + BODY})
    ours = tmp_path / "import-skills" / "demo"
    ours.mkdir(parents=True)
    # Our copy has a section and a file of its own.
    (ours / "SKILL.md").write_text(OURS.format(sha=first) + BODY.replace("First", "## When to Use\n\nOurs.\n\nFirst"))
    (ours / "MORE.md").write_text("more\n")
    (ours / "OWN.md").write_text("own\n")
    (ours / "LICENSE").write_text("MIT someone\n")
    monkeypatch.setattr(tool, "IMPORTS", tmp_path / "import-skills")
    monkeypatch.setattr(tool, "clone_url", lambda repo: source.as_uri())
    return source, ours, first


def skill(text):
    return "---\nname: demo\ndescription: old\n---\n" + text


def test_nothing_new(lab, capsys):
    source, _, _ = lab
    commit(source, {"README.md": "a commit that touches no file of the skill\n"})
    assert tool.main(["check"]) == 0
    assert capsys.readouterr().out.startswith("same    demo  someone/skills")


def test_check_names_every_kind_of_change(lab, capsys):
    source, _, _ = lab
    commit(source, {"LICENSE": "other\n", "a/demo/MORE.md": None, "a/demo/NEW.md": "new\n",
                    "a/demo/SKILL.md": skill(BODY.replace("Fourth", "Last"))})
    assert tool.main(["check", "demo"]) == 1
    out = capsys.readouterr().out
    for line in ("changed at the source: SKILL.md", "removed at the source: MORE.md", "new at the source: NEW.md",
                 "licence: the source's licence file changed"):
        assert line in out


def test_merge_keeps_our_changes_and_moves_the_pin(lab, capsys):
    source, ours, first = lab
    new = commit(source, {"a/demo/SKILL.md": skill(BODY.replace("Fourth", "Last")).replace("old", "newer")})
    assert tool.main(["diff", "demo"]) == 1
    out = capsys.readouterr().out
    assert "+Last rule." in out and f"# read at {new}" in out
    assert tool.main(["merge", "demo", new]) == 0
    assert "+description: newer" in capsys.readouterr().out
    text = (ours / "SKILL.md").read_text()
    assert text.startswith(OURS.format(sha=new))
    assert "Ours." in text and "Last rule." in text and "Fourth" not in text
    assert tool.main(["check"]) == 0


def test_merge_takes_the_commit_that_was_read_not_a_later_one(lab):
    source, ours, _ = lab
    read = commit(source, {"a/demo/SKILL.md": skill(BODY.replace("Fourth", "Last"))})
    commit(source, {"a/demo/SKILL.md": skill(BODY.replace("Fourth", "Unread"))})
    assert tool.main(["merge", "demo", read]) == 0
    assert "Unread" not in (ours / "SKILL.md").read_text()
    assert tool.main(["check"]) == 1


def test_merge_conflict_is_reported(lab, capsys):
    source, ours, _ = lab
    path = ours / "SKILL.md"
    path.write_text(path.read_text().replace("Third rule.", "Our third rule."))
    new = commit(source, {"a/demo/SKILL.md": skill(BODY.replace("Third rule.", "Their third rule."))})
    assert tool.main(["merge", "demo", new]) == 1
    assert "1 conflicts to resolve" in capsys.readouterr().out
    assert "<<<<<<< ours" in path.read_text()


def test_pin_takes_no_text(lab):
    source, ours, first = lab
    new = commit(source, {"a/demo/SKILL.md": skill(BODY.replace("Fourth", "Last"))})
    before = (ours / "SKILL.md").read_text()
    assert tool.main(["pin", "demo", new]) == 0
    assert (ours / "SKILL.md").read_text() == before.replace(first, new)
    assert tool.main(["check"]) == 0


@pytest.mark.parametrize("licence", ["MIT someone 2027\n", None])
def test_pin_is_quiet_after_a_licence_change(lab, capsys, licence):
    source, _, _ = lab
    new = commit(source, {"LICENSE": licence})
    assert tool.main(["check"]) == 1
    assert "licence: " in capsys.readouterr().out
    assert tool.main(["pin", "demo", new]) == 0
    assert tool.main(["check"]) == 0
    # Without a licence, the next change of the text must say again that it cannot be taken.
    commit(source, {"a/demo/SKILL.md": skill(BODY.replace("Fourth", "Last"))})
    assert tool.main(["check"]) == 1
    assert ("no licence file" in capsys.readouterr().out) == (licence is None)


@pytest.mark.parametrize("name", ["LICENCE", "COPYING", "license.md", "LICENSE-MIT"])
def test_other_names_of_a_licence_file(lab, name):
    source, _, first = lab
    commit(source, {"LICENSE": None, name: "MIT someone\n"})
    assert tool.main(["check"]) == 0


def test_file_name_that_is_not_ascii(lab, capsys):
    source, ours, _ = lab
    first = commit(source, {"a/demo/说明.md": "一\n"})
    assert tool.main(["diff", "demo"]) == 1
    assert "new at the source: 说明.md" in capsys.readouterr().out
    assert tool.main(["pin", "demo", first]) == 0
    (ours / "说明.md").write_text("一\n", encoding="utf-8")
    new = commit(source, {"a/demo/说明.md": "二\n"})
    assert tool.main(["merge", "demo", new]) == 0
    assert (ours / "说明.md").read_text(encoding="utf-8") == "二\n"


def test_skill_removed_at_the_source(lab, capsys):
    source, _, _ = lab
    commit(source, {"a/demo/SKILL.md": None, "a/demo/MORE.md": None})
    assert tool.main(["check"]) == 1
    assert "removed at the source: SKILL.md" in capsys.readouterr().out


@pytest.mark.parametrize("args", [["merge", "demo", "main"], ["diff", "absent"], ["merge", "demo"], []])
def test_bad_input_is_an_error(lab, args):
    assert tool.main(args) == 2


def test_unpinned_source_is_an_error(lab, capsys):
    _, ours, first = lab
    path = ours / "SKILL.md"
    path.write_text(path.read_text().replace(first, "main"))
    assert tool.main(["check"]) == 2
    assert "full commit sha" in capsys.readouterr().out
