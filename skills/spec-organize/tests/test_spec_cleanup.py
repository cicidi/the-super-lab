"""spec-cleanup TST-A to TST-N, TST-Q, TST-U to TST-AD, TST-AF to TST-AP: the scan and the apply script.

Every case works in a small repository made for it; nothing outside tmp_path is touched."""

import errno
import hashlib
import json
import os
import pty
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from threading import Barrier

import pytest

TOOLS = Path(__file__).resolve().parents[1]
SCAN, APPLY = TOOLS / "spec_cleanup_scan.py", TOOLS / "spec_cleanup_apply.py"
F = "docs/features/demo"
OLD, NEW = 100, 10
COLS = ["类别", "路径", "大小", "最后改动", "为什么", "引用", "引用校验", "提到它的那句话", "建议", "保留", "校验和", "内容已读", "确认"]


def git(repo, *args, days=0):
    stamp = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%S")
    env = {**os.environ, "GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp}
    return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.com",
                           "-c", "core.hooksPath=/dev/null", *args], check=True, capture_output=True, text=True, env=env).stdout


def put(repo, rel, text, days=OLD):
    path = repo / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text) if isinstance(text, bytes) else path.write_text(text, encoding="utf-8")
    when = (datetime.now() - timedelta(days=days)).timestamp()
    os.utime(path, (when, when))
    return path


def sections(count):
    """A file of `count` ten-line sections: `## Part 1`, `## Part 2`, ..."""
    return "".join(f"## Part {i}\n" + "".join(f"part {i} line {n}\n" for n in range(2, 11)) for i in range(1, count + 1))


DESIGN = f"""# Demo
[b]({'../raw/b.md'}) and `{F}/raw/site/page.html`.
The list is in index.html.
Notes are under `raw/notes/`; see also [g1](../raw/g1.md), [m1](../raw/m1.md), [m2](../raw/m2.md).
[short](../raw/short.md#part-2) and [long](../raw/long.md#part-3).
An export called loose-site/ exists.
"""


@pytest.fixture
def repo(tmp_path):
    r = tmp_path / "repo"
    r.mkdir()
    git(r, "init", "-q", "-b", "main")
    put(r, ".gitignore", "raw/\ndocs/state/\n")
    put(r, f"{F}/design/demo-design.md", DESIGN)
    put(r, f"{F}/research/h.md", "old committed note\n")
    git(r, "add", ".")
    git(r, "commit", "-qm", "start", days=OLD)
    put(r, "other.txt", "x\n")
    git(r, "add", ".")
    git(r, "commit", "-qm", f"docs\n\nSpec-Review: {F}/raw/review/c.md", days=OLD)
    for name in "abd":
        put(r, f"{F}/raw/{name}.md", f"note {name}\n" + ("see f.md\n" if name == "a" else ""))
    put(r, f"{F}/raw/review/c.md", "review\n")
    put(r, f"{F}/raw/e.md", "new note\n", NEW)
    put(r, f"{F}/raw/f.md", "note f\n")
    for name in ("g1", "g2"):
        put(r, f"{F}/raw/{name}.md", "the same g\n", NEW)
    put(r, f"{F}/raw/index.html", "<p>one</p>")
    put(r, f"{F}/raw/more/index.html", "<p>two</p>")
    put(r, f"{F}/raw/site/page.html", "<link href=style.css>")
    put(r, f"{F}/raw/site/style.css", "p{}")
    put(r, f"{F}/raw/old-site/start.html", "<link href=look.css>")
    put(r, f"{F}/raw/old-site/look.css", "b{}")
    put(r, f"{F}/raw/loose-site/lone.txt", "loose\n")
    put(r, f"{F}/raw/notes/one.md", "one\n")
    put(r, f"{F}/raw/notes/two.md", "two\n")
    put(r, f"{F}/raw/short.md", sections(5))
    put(r, f"{F}/raw/long.md", sections(30))
    put(r, f"{F}/raw/pic.png", b"\x89PNG\0\0")
    put(r, f"{F}/raw/k1.md", "the same k\n", OLD + 5)
    put(r, f"{F}/raw/k2.md", "the same k\n", OLD)
    for name in ("m1", "m2"):
        put(r, f"{F}/raw/{name}.md", "the same m\n")
    put(r, f"{F}/features/child/raw/n.md", "child note\n")
    put(r, f"{F}/raw/conclusion.md", "We decided to use B.\n")
    put(r, f"{F}/raw/p.md", "note p\n")
    git(r, "worktree", "add", "-q", "-b", "side", str(tmp_path / "side"))
    put(tmp_path / "side", "docs/draft.md", "from `raw/p.md`\n")
    issues(r)
    return r


def issues(repo, state="open"):
    path = repo.parent / "issues.json"
    path.write_text(json.dumps([
        {"number": 7, "state": state, "title": "t", "body": "", "comments": [{"body": f"see {F}/raw/d.md"}]},
        {"number": 8, "state": "open", "title": "u", "body": "nothing", "comments": []}]), encoding="utf-8")
    return path


def scan(repo, *args, env=None, read=True):
    args = args or ("--issues", str(repo.parent / "issues.json"))
    run = subprocess.run([sys.executable, str(SCAN), str(repo), *args], capture_output=True, text=True, check=True,
                         env={**os.environ, **(env or {})})
    lists = [Path(line.split("  候选")[0]) for line in run.stdout.splitlines() if "候选" in line]
    target = next(p for p in lists if p.is_relative_to(repo))
    if read:  # what an agent fills in before a person confirms
        edit(target, lambda row: row.update({"内容已读": row["内容已读"] or "没有未进 spec 的结论"}))
    return target


def rows(target):
    found = {}
    for line in target.read_text(encoding="utf-8").splitlines():
        if line.startswith("| ") and not line.startswith("| 类别"):
            row = dict(zip(COLS, [c.strip() for c in line.strip().strip("|").split(" | ")]))
            found[row["路径"].removeprefix(F + "/")] = row
    return found


def edit(target, change):
    lines = target.read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines):
        if line.startswith("| ") and not line.startswith("| 类别"):
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
            row = dict(zip(COLS, cells))
            change(row)
            lines[i] = "| " + " | ".join(row[c] for c in COLS) + " |"
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")


def confirm(target, *names, **values):
    hit = []

    def change(row):
        if row["路径"].removeprefix(F + "/") in names:
            hit.append(row["路径"])
            row.update({"确认": "确认", **values})
    edit(target, change)
    assert len(hit) == len(names), (hit, names)


def apply(repo, target, *answers, flags=(), env=None):
    """Run the apply script in a pretended terminal and type the answers."""
    args = [str(target)] if target else ["--repo", str(repo)]
    main, side = pty.openpty()
    for answer in answers:
        os.write(main, f"{answer}\n".encode())
    run = subprocess.run([sys.executable, str(APPLY), *args, "--issues", str(repo.parent / "issues.json"), *flags],
                         stdin=side, capture_output=True, text=True, timeout=60, env={**os.environ, **(env or {})})
    os.close(main)
    os.close(side)
    return run.stdout + run.stderr


def machine(repo, settings="", ww=True, message="", issues="[[]]", down=False, source=None, lines=False):
    """The environment of another user: a home of its own, a gh with one page of issues that logs what it is asked, and a ww
    that answers like the real one: `tracker_repo` in its settings, else local files. `source`: where it says it found that.
    `lines`: it follows the line of CLAUDE.local.md first."""
    home, bin_ = repo.parent / "home", repo.parent / "bin"
    (home / ".ww").mkdir(parents=True, exist_ok=True)
    (home / ".ww/coworker.yaml").write_text(settings, encoding="utf-8")
    (home / "issues.json").write_text(issues, encoding="utf-8")
    bin_.mkdir(exist_ok=True)
    (bin_ / "ww").unlink(missing_ok=True)
    programs = {"gh": '''#!%s
import json, os, sys
from pathlib import Path
home, args = Path(os.environ["HOME"]), sys.argv[1:]
with (home / "asked").open("a") as log: log.write(" ".join(args) + "\\n")
if (home / "down").exists(): sys.exit(1)
if args[:2] == ["repo", "view"]:
    print(json.dumps({"nameWithOwner": args[2] if args[2][0] != "-" else "me/" + Path.cwd().name, "visibility": "PRIVATE"}))
else: print("[[]]" if "issues/comments" in args[-1] else (home / "issues.json").read_text())
'''}
    if ww:
        programs["ww"] = f'''#!%s
import json, os, re, sys
from pathlib import Path
if sys.argv[1:3] != ["tracker", "resolve"]: sys.exit(2)
home = Path(os.environ["HOME"]) / ".ww"
option = re.search(r"tracker_repo: (\\S+)", (home / "coworker.yaml").read_text())
message, source = {message!r}, {source!r}
own = Path(sys.argv[sys.argv.index("--project") + 1]) / "CLAUDE.local.md"
if {lines} and own.exists():
    option, source = re.search(r"tracker: (?:github:)?(\\S+)", own.read_text()), "project"
    if option[1] == "local": option = None
kind = "github" if option and not message else "local"
print(json.dumps({{"kind": kind, "repo": option[1] if kind == "github" else "", "path": str(home / "tracker"), "host_label": "",
                  "source": source if source is not None else "option" if option else "default", "message": message}}))
'''
    for name, text in programs.items():
        (bin_ / name).write_text(text % sys.executable, encoding="utf-8")
        (bin_ / name).chmod(0o755)
    (home / "down").touch() if down else (home / "down").unlink(missing_ok=True)
    return {"HOME": str(home), "PATH": f"{bin_}:/usr/bin:/bin", "CLAUDE_PROJECT_DIR": ""}


def ticket(repo, name, text, feature="demo"):
    return put(repo.parent, f"home/.ww/tracker/{feature}/{name}.md", text)


def scan_alone(repo, env, script=SCAN):
    """The scan as a user runs it, without --tracker and --issues: (the list, what it said)."""
    run = subprocess.run([sys.executable, str(script), str(repo)], capture_output=True, text=True, env={**os.environ, **env})
    assert run.returncode == 0, run.stderr
    target = next(p for p in (Path(line.split("  候选")[0]) for line in run.stdout.splitlines() if "候选" in line) if p.is_relative_to(repo))
    edit(target, lambda row: row.update({"内容已读": row["内容已读"] or "没有未进 spec 的结论"}))
    return target, run.stdout + run.stderr


def apply_alone(target, env, count=1, script=APPLY):
    """The apply script as a user runs it, without --issues."""
    main, side = pty.openpty()
    os.write(main, f"{count}\n".encode())
    run = subprocess.run([sys.executable, str(script), str(target)], stdin=side, capture_output=True, text=True, timeout=60,
                         env={**os.environ, **env})
    os.close(main)
    os.close(side)
    return run.stdout + run.stderr


def sums(repo):
    return {p.relative_to(repo).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in repo.rglob("*") if p.is_file() and ".git" not in p.relative_to(repo).parts}


def here(repo, name):
    return (repo / F / name).exists()


# --- the scan ---


def test_what_is_a_candidate(repo):
    found = rows(scan(repo))
    kinds = {name: row["类别"] for name, row in found.items()}
    for name in ("raw/a.md", "raw/f.md", "raw/pic.png", "features/child/raw/n.md", "raw/conclusion.md",
                 "research/h.md", "raw/old-site"):
        assert kinds.get(name) == "整份可删", (name, kinds)  # TST-A, F, AD, AC, I, AA
    for name in ("raw/b.md", "raw/review/c.md", "raw/d.md", "raw/e.md", "raw/notes/one.md", "raw/notes/two.md", "raw/site",
                 "raw/site/page.html", "raw/site/style.css", "raw/old-site/start.html", "raw/short.md", "raw/p.md"):
        assert name not in kinds, name  # TST-B, C, D, E, AA, AD, AG


def test_commit_times_keep_newlines_in_tracked_paths(repo, monkeypatch):
    monkeypatch.syspath_prepend(str(TOOLS))
    from spec_cleanup_scan import Checkout

    plain = f"{F}/research/plain.md"
    multiline = f"{F}/research/a\nb.md"
    changed = f"{F}/research/changed.md"
    untracked = f"{F}/research/untracked.md"
    for rel in (plain, multiline, changed):
        put(repo, rel, "first version\n")
    git(repo, "add", "--", plain, multiline, changed)
    git(repo, "commit", "-qm", "Add notes", days=OLD)
    put(repo, multiline, "second version\n", NEW)
    git(repo, "commit", "-qm", "Revise multiline note", "--", multiline, days=OLD - 1)
    for rel in (plain, multiline):
        os.utime(repo / rel, (1_700_000_000, 1_700_000_000))
    put(repo, changed, "uncommitted revision\n", NEW)
    put(repo, untracked, "new note\n", NEW)

    checkout = Checkout(repo, main=True)
    for rel in (plain, multiline):
        expected = float(git(repo, "log", "-1", "--format=%ct", "--", rel).strip())
        assert checkout.time(rel) == expected
    for rel in (changed, untracked):
        assert checkout.time(rel) == (repo / rel).stat().st_mtime


def test_a_closed_issue_does_not_count(repo):
    issues(repo, state="closed")
    assert "raw/d.md" in rows(scan(repo))  # TST-D


def test_duplicates(repo):
    found = rows(scan(repo))
    assert found["raw/g2.md"]["类别"] == "重复" and f"{F}/raw/g1.md" in found["raw/g2.md"]["建议"]  # TST-G
    assert found["raw/k1.md"]["类别"] == "重复" and f"{F}/raw/k2.md" in found["raw/k1.md"]["建议"]  # TST-AF
    assert not {"raw/g1.md", "raw/k2.md", "raw/m1.md", "raw/m2.md"} & set(found)


def test_of_two_copies_the_committed_one_stays(repo):
    """The newer copy is ignored by git, so it is on this machine only."""
    put(repo, f"{F}/research/kept.md", "the same words\n")
    git(repo, "add", f"{F}/research/kept.md")
    git(repo, "commit", "-q", "-m", "a study", days=OLD)
    put(repo, f"{F}/raw/copy.md", "the same words\n", days=NEW)
    found = rows(scan(repo))
    assert "research/kept.md" not in found
    assert found["raw/copy.md"]["类别"] == "重复" and f"{F}/research/kept.md" in found["raw/copy.md"]["建议"]  # TST-AL


@pytest.mark.parametrize("committed_before", [False, True])
def test_a_copy_with_uncommitted_content_does_not_count_as_committed(repo, committed_before):
    """Staged only, or edited since its commit: git does not have this text, so the clean committed copy stays."""
    put(repo, f"{F}/research/kept.md", "the same words\n")
    git(repo, "add", f"{F}/research/kept.md")
    if committed_before:
        put(repo, f"{F}/research/other.md", "something else\n")
        git(repo, "add", f"{F}/research/other.md")
    git(repo, "commit", "-q", "-m", "a study", days=OLD)
    put(repo, f"{F}/research/other.md", "the same words\n", days=NEW)
    if not committed_before:
        git(repo, "add", f"{F}/research/other.md")
    found = rows(scan(repo))
    assert "research/kept.md" not in found and found["research/other.md"]["类别"] == "重复"  # TST-AL


@pytest.mark.parametrize("name, written", [
    ("raw/notes2/one.md", "Kept under raw/notes2/."), ("raw/notes2/one.md", "证据在 docs/features/demo/raw/notes2/下的两份笔记"),
    ("raw/notes2/2026-one.md", "See raw/notes2/2026-*.md"), ("raw/旧笔记/one.txt", "详见raw/旧笔记/"),
    ("raw/my notes/one.txt", "[x](../raw/my%20notes/)"), ("raw/a (1).md", "[x](../raw/a%20(1).md)"),
    ("raw/笔.md", "[x](../raw/%e7%ac%94.md)"), ("raw/q.md", "https://x.test/blob?path=raw%2Fq.md"), ("raw/q.md", "See _raw/q.md_"),
    ("raw/my_note.md", "See my\\_note.md"), ("raw/a&b.md", "<a href='x'>a&amp;b.md</a>"), ("raw/q.md", "raw/q.md/two.md"),
    ("raw/q.md", "See raw/Q.MD"), ("raw/q.md", "raw\\q.md"), ("raw/2026-note.md", "See raw/2026-note"),
    ("raw/2026-note.md", "[[2026-note]]"), ("raw/same.md", "See raw/same.md"), ("raw/my notes/same.md", "See raw/my notes/same.md"),
    ("raw/shot-1.png", "raw/shot-*.png"), ("raw/bb.md", "raw/{aa,bb}.md"), ("raw/bb/x1.md", "raw/{aa,bb}/"),
    ("raw/shot-1.png", "证据是 raw/shot-*.png，共三张"), ("raw/shot-1.png", "raw/shot-*.png的截图"), ("raw/shot-1.png", "见raw/shot-{1,2}.png。"),
    ("raw/shot-1.png", "See raw/*.png"),
    ("raw/2026-note.md", "<a href='raw/2026-note.html'>"), ("raw/笔.md", '{"p": "raw/\\u7b14.md"}'),
    ("raw/笔.md", '"raw/\\347\\254\\224.md"'), ("raw/caf\u00e9.md", "raw/cafe\u0301.md"), ("raw/cafe\u0301.md", "raw/caf\u00e9.md"),
    ("raw/q.md", "raw/q.md-based"), ("raw/my note.md", "?f=raw/my+note.md"), ("raw/_export/same.md", "See _export/same.md")])
def test_the_ways_a_path_is_written(repo, name, written):
    """None of these may end up as 整份可删."""
    put(repo, f"{F}/{name}", "text\n")
    put(repo, "raw/same.md", "a file at the root with the same path\n")
    put(repo, "src/same.md", "and one elsewhere\n")
    git(repo, "add", "-f", "raw", "src")
    assert rows(scan(repo))[name]["类别"] == "整份可删"
    put(repo, f"{F}/design/more.md", written + "\n")
    assert rows(scan(repo)).get(name, {}).get("类别") in (None, "可能被引用")


@pytest.mark.parametrize("code", ["gb18030", "utf-16", "utf-16-le"])
def test_text_that_is_not_utf8(repo, code):
    put(repo, f"{F}/design/more.md", "证据在 raw/笔记.md\n".encode(code))
    put(repo, f"{F}/raw/笔记.md", "x\n")
    put(repo, f"{F}/raw/old.txt", "我们决定用 B。\n".encode(code))
    target = scan(repo, read=False)
    assert "raw/笔记.md" not in rows(target) and rows(target)["raw/old.txt"]["内容已读"] == ""
    confirm(target, "raw/old.txt", 内容已读="不适用")
    assert "内容已读" in apply(repo, target, 1) and here(repo, "raw/old.txt")


@pytest.mark.parametrize("code,bom", [
    ("utf-16-le", b"\xff\xfe"),
    ("utf-16-be", b"\xfe\xff"),
])
def test_utf16_readings_keep_the_expected_byte_order(tmp_path, monkeypatch, code, bom):
    monkeypatch.syspath_prepend(str(TOOLS))
    from spec_cleanup_scan import readings

    text = "AB"
    contents = text.encode(code)
    path = tmp_path / "note.txt"
    path.write_bytes(contents)
    assert text in readings(path)
    path.write_bytes(bom + contents)
    assert readings(path) == [text]


@pytest.mark.parametrize("code", ["utf-16-le", "utf-16-be"])
def test_scan_finds_ascii_path_in_bomless_utf16(repo, code):
    put(repo, f"{F}/raw/evidence.md", "Keep this evidence.\n")
    put(repo, f"{F}/design/evidence.md", "raw/evidence.md".encode(code))

    assert "raw/evidence.md" not in rows(scan(repo))


@pytest.mark.parametrize("code", ["utf-16-le", "utf-16-be"])
def test_scan_keeps_stylesheet_used_by_bomless_utf16_page(repo, code):
    put(repo, f"{F}/raw/style.css", "p {}\n")
    put(repo, f"{F}/raw/independent.css", "div {}\n")
    put(repo, f"{F}/raw/page.html", "<link href=style.css>".encode(code))

    listed = rows(scan(repo))
    assert "raw/style.css" not in listed
    assert listed["raw/independent.css"]["类别"] == "整份可删"


def test_a_damaged_byte_hides_nothing(repo):
    put(repo, f"{F}/raw/笔记.md", "x\n")
    for bad in range(1, 5):
        put(repo, f"{F}/design/more.md", "据".encode()[:1] * bad + "证据在 raw/笔记.md\n".encode())
        assert "raw/笔记.md" not in rows(scan(repo))


def test_committed_folders_are_never_skipped(repo):
    for name, cited in (("docs/features/worktrees/design/w.md", "a"), ("docs/venv/n.md", "f"), (".worktrees/x.md", "conclusion")):
        put(repo, name, f"{F}/raw/{cited}.md\n")
        git(repo, "add", "-f", name)
    assert not {"raw/a.md", "raw/f.md", "raw/conclusion.md"} & set(rows(scan(repo)))


def tracker_name(repo, env):
    return subprocess.run([sys.executable, "-c", "import sys, pathlib, spec_cleanup_scan as s; print(s.tracker_name(pathlib.Path(sys.argv[1])))",
                           str(repo)], cwd=TOOLS, capture_output=True, text=True, env={**os.environ, **env}).stdout.strip()


def test_a_linked_local_file_is_read(repo):
    put(repo.parent, "dot/local.md", f"tracker: github:linked/tracker\n{F}/raw/a.md\n")
    (repo / "CLAUDE.local.md").symlink_to(repo.parent / "dot/local.md")
    assert "raw/a.md" not in rows(scan(repo))
    assert tracker_name(repo, machine(repo, ww=False)) == "linked/tracker"


def test_a_tracker_that_is_only_github_is_this_repo(repo):
    put(repo, "CLAUDE.local.md", "tracker: github\n")
    assert tracker_name(repo, machine(repo, ww=False)) == "me/repo"


def test_ignored_notes_and_links_count(repo):
    put(repo, ".gitignore", "raw/\ndocs/state/\n.scratch/\n")
    put(repo, ".scratch/h.md", f"{F}/raw/a.md\n")
    (repo / "docs/latest.txt").symlink_to("features/demo/raw/f.md")
    assert not {"raw/a.md", "raw/f.md"} & set(rows(scan(repo)))


def test_a_page_keeps_what_it_uses(repo):
    put(repo, f"{F}/raw/rep.html", "<link href='rep_files/s.css'><img src=pics/p%20q.png>")
    put(repo, f"{F}/raw/rep_files/s.css", "p{}")
    put(repo, f"{F}/raw/pics/p q.png", b"\x89PNG\0")
    put(repo, f"{F}/raw/min.html", "<LINK HREF=css/t.css rel=stylesheet><img srcset='one.png 1x, two.png 2x'><script src=m.js></script>")
    for name, text in (("css/t.css", "@import 'u.css'"), ("css/u.css", "@import 't.css'"), ("one.png", ""), ("two.png", "."),
                       ("m.js", "import './n.js'"), ("n.js", "1"), ("rep_files/unnamed.js", "2"), ("loose.css", "@import 'loose2.css'"),
                       ("loose2.css", "@import 'loose.css'")):
        put(repo, f"{F}/raw/{name}", text)
    assert {n for n in rows(scan(repo)) if n.endswith((".css", ".js", ".png")) and "site" not in n} == \
        {"raw/pic.png", "raw/loose.css", "raw/loose2.css"}


def test_a_picture_in_another_zone_and_a_twin_folder(repo):
    put(repo, f"{F}/raw/rep.html", "<img src=../research/p.png>")
    put(repo, f"{F}/research/p.png", b"\x89PNG\0")
    for name, days in (("rep1", OLD), ("rep2", OLD), ("rep3", NEW)):
        put(repo, f"{F}/raw/{name}/page.html", f"<title>{name}</title><link href='look2.css'>", days)
        put(repo, f"{F}/raw/{name}/look2.css", f"/* {name} */", days)
    found = rows(scan(repo))
    assert "research/p.png" not in found and {"raw/rep1", "raw/rep2"} <= set(found) and "raw/rep3" not in found


def test_the_list_shows_the_sentence_that_matters(repo):
    for name in ("one", "two"):
        put(repo, f"{F}/raw/{name}/look3.css", name)
    for name in "abcdefghijk":
        put(repo, f"{F}/design/{name}.html", "<look3>x</look3> look3.css\n")
    put(repo, f"{F}/design/z.md", "a look3.css\nb look3.css\nKEEP: the evidence is look3.css of the export\n")
    put(repo, f"{F}/design/tags.html", "<look3>x</look3>\n")
    row = rows(scan(repo))["raw/one/look3.css"]
    assert "KEEP" in row["提到它的那句话"] and "还有 4 处" in row["提到它的那句话"] and "tags.html" not in row["引用"]


def test_a_page_folder_with_notes_must_be_read(repo):
    put(repo, f"{F}/raw/old-site/decision.md", "We decided to use B.\n")
    target = scan(repo, read=False)
    assert rows(target)["raw/old-site"]["内容已读"] == ""
    confirm(target, "raw/old-site")
    assert "内容已读" in apply(repo, target, 1) and here(repo, "raw/old-site")


def test_a_repository_inside_raw_is_left_alone(repo):
    git(repo, "init", "-q", f"{F}/raw/clone")
    put(repo, f"{F}/raw/clone/x.txt", "x\n")
    assert "raw/clone" not in scan(repo).read_text(encoding="utf-8")


@pytest.mark.parametrize("cited, keep", [
    (":45", "41-50"), ("#L45-L55", "41-60"), (":45,250", ""), (":45–250", ""), (":45 and 250", ""), (":45 和 :250", ""), (":45/250", ""), ("#L45,#L250", ""), ("#part-3 and line 250", ""),
    ("#results", "311-315"), ("#nothing", "")])
def test_which_lines_to_keep(repo, cited, keep):
    text = sections(30) + "## Results of the pilot\n" + "a\n" * 9 + "## Results\n" + "b\n" * 4 + "## \n"
    put(repo, f"{F}/raw/big.md", text.replace("part 1 line 5", "part 1\fline 5"))
    put(repo, f"{F}/design/more.md", f"See raw/big.md{cited}\n")
    row = rows(scan(repo))["raw/big.md"]
    assert row["类别"] == "部分清理" and row["保留"].replace("311-316", "311-315") == keep


def test_the_commit_date_counts_for_a_committed_file(repo):
    put(repo, f"{F}/research/young.md", "new text, old modification time\n")
    git(repo, "add", F + "/research")
    git(repo, "commit", "-qm", "young", days=NEW)
    put(repo, f"{F}/research/h.md", "old committed note\n", days=0)
    found = rows(scan(repo))
    assert "research/young.md" not in found and "research/h.md" in found  # TST-I


def test_an_unclear_name_gets_no_advice(repo):
    found = rows(scan(repo))
    for name in ("raw/index.html", "raw/more/index.html", "raw/loose-site/lone.txt"):  # TST-H, and a bare folder name
        assert found[name]["类别"] == "可能被引用" and not found[name]["建议"] and found[name]["提到它的那句话"]


def test_a_path_to_something_else_is_no_reference(repo):
    put(repo, f"{F}/raw/kit/templates/x.md", "x\n")
    put(repo, "notes.txt", "The text is in src/app/templates/ and src/templates/x.md.\n")
    put(repo, "src/templates/x.md", "another\n")
    git(repo, "add", "src")
    assert rows(scan(repo))["raw/kit/templates/x.md"]["类别"] == "整份可删"
    put(repo, "notes.txt", "It was in docs/features/old-name/raw/kit/templates/ before.\n")
    assert "raw/kit/templates/x.md" not in rows(scan(repo))
    put(repo, "notes.txt", "It was in docs/features/demo/raw/old-kit/templates/ before.\n")
    assert rows(scan(repo))["raw/kit/templates/x.md"]["类别"] == "可能被引用"


def test_a_bare_folder_name_after_a_variable_is_unclear(repo):
    put(repo, f"{F}/raw/kit/x.txt", "x\n")
    put(repo, "run.sh", 'ls "$ROOT"/kit/\n')
    put(repo, ".worktrees/gone/notes.txt", f"{F}/raw/a.md\n")
    put(repo, ".gitignore", "raw/\ndocs/state/\n.worktrees/\n")
    found = rows(scan(repo))
    assert found["raw/kit/x.txt"]["类别"] == "可能被引用" and found["raw/a.md"]["类别"] == "整份可删"


def test_a_path_right_after_chinese_text_is_found(repo):
    put(repo, "notes.txt", "详见docs/features/demo/raw/a.md，以及目录docs/features/demo/raw/old-site/。\n")
    assert not {"raw/a.md", "raw/old-site"} & set(rows(scan(repo)))


def test_the_cleanups_own_issue_is_no_reference(repo):
    path = issues(repo)
    data = json.loads(path.read_text(encoding="utf-8"))
    data[0]["labels"] = [{"name": "feature:spec-cleanup"}]
    path.write_text(json.dumps(data), encoding="utf-8")
    assert "raw/d.md" in rows(scan(repo))


def test_a_long_file_keeps_the_section_that_is_cited(repo):
    row = rows(scan(repo))["raw/long.md"]
    assert (row["类别"], row["保留"]) == ("部分清理", "21-30")


def test_nearly_the_same_is_only_listed(repo):
    put(repo, f"{F}/raw/a2.md", "note a\n\nsee   f.md\n")
    text = scan(repo).read_text(encoding="utf-8")
    assert re.search(r"去掉空白以后相同：.*raw/a\.md.*raw/a2\.md", text.split("## 相近")[1])  # TST-Q


def test_the_scan_changes_nothing(repo):
    side = repo.parent / "side"
    before, status = {**sums(repo), **{"side/" + k: v for k, v in sums(side).items()}}, git(repo, "status", "--porcelain")
    scan(repo, read=False)
    after = {**sums(repo), **{"side/" + k: v for k, v in sums(side).items()}}
    new = set(after) - set(before)
    assert {k: v for k, v in after.items() if k not in new} == before and git(repo, "status", "--porcelain") == status
    assert len(new) == 2 and all("docs/state/spec-cleanup/" in n for n in new)  # TST-I
    listed = next((side / "docs/state/spec-cleanup").glob("*.md")).read_text(encoding="utf-8")
    assert "research/h.md" not in listed  # TST-AG: a committed file is listed once


def test_a_second_scan_keeps_the_first_list(repo):
    first = scan(repo)
    confirm(first, "raw/a.md")
    text = first.read_text(encoding="utf-8")
    assert scan(repo) != first and first.read_text(encoding="utf-8") == text


def test_a_feature_called_research_is_not_a_zone(repo):
    put(repo, "docs/features/research/design/research-design.md", "# spec\n")
    put(repo, f"{F}/features/raw/prd/raw-prd.md", "# spec\n")
    text = scan(repo).read_text(encoding="utf-8")
    assert "research-design.md" not in text and "raw-prd.md" not in text


def test_the_scan_script_cannot_delete():
    text = SCAN.read_text(encoding="utf-8")
    for word in ("unlink", "rmtree", "rmdir", "rename", "git rm", '"rm"', "shutil", "os.replace", "remove(", "truncate", "open("):
        assert word not in text, word  # TST-Z
    assert text.count("write_text(") == 1 and "write_bytes" not in text


def test_an_unreachable_tracker_is_said_and_refused(repo):
    fake = repo.parent / "bin"
    fake.mkdir()
    (fake / "gh").write_text("#!/bin/sh\nexit 1\n")
    (fake / "gh").chmod(0o755)
    target = scan(repo, "--tracker", "some/repo", env={"PATH": f"{fake}:{os.environ['PATH']}"})
    assert "- tracker：没有查 tracker" in target.read_text(encoding="utf-8")  # TST-AB
    confirm(target, "raw/a.md")
    assert "没有查 tracker" in apply(repo, target, 1) and here(repo, "raw/a.md")  # TST-M
    assert "读了 2 个没有关闭的 issue、1 条评论" in scan(repo).read_text(encoding="utf-8")


# --- which tracker ---

OPTION = "options:\n  tracker_repo: mine/tracker\n"  # as walter-worker keeps it in ~/.ww/coworker.yaml
CITES_F = json.dumps([[{"number": 3, "title": "t", "body": f"see {F}/raw/f.md"}]])


def test_a_tracker_that_only_walter_worker_knows(repo):
    env = machine(repo, OPTION, issues=CITES_F)
    target, _ = scan_alone(repo, env)
    assert "- tracker：mine/tracker，读了 1 个" in target.read_text(encoding="utf-8")
    assert "raw/f.md" not in rows(target)
    confirm(target, "raw/a.md")
    out = apply_alone(target, env)
    assert not here(repo, "raw/a.md") and here(repo, "raw/f.md"), out  # TST-AN


def test_the_default_local_tracker(repo):
    env = machine(repo)
    ticket(repo, "issues/TICKET-01-x", f"# x\n\nStatus: open\nParent: _feature\n\nsee {F}/raw/f.md\n")
    ticket(repo, "issues/TICKET-02-y", f"# y\n\nStatus: done\n\nsee {F}/raw/a.md\n\ndone: repo@1\n")
    ticket(repo, "map", f"# m\n\nphase: Map\n\nno use\n\n## Handoff — x\n\nread {F}/raw/conclusion.md\n")
    ticket(repo, "map", f"# m\n\nphase: Map\n\ncleaned: {F}/raw/a.md\n", feature="spec-cleanup")
    target, _ = scan_alone(repo, env)
    found = rows(target)
    assert f"- tracker：{repo.parent}/home/.ww/tracker，读了 2 个" in target.read_text(encoding="utf-8")
    assert "raw/a.md" in found and not {"raw/f.md", "raw/conclusion.md"} & set(found)
    named = scan(repo, "--tracker", f"{repo.parent}/home/.ww/tracker", env=machine(repo, ww=False))
    assert set(rows(named)) == set(found)  # without walter-worker the folder is named by hand
    confirm(target, "raw/a.md", "raw/pic.png")
    ticket(repo, "issues/TICKET-03-z", "# z\n\nStatus: claimed\n\nsee raw/pic.png\n")  # after the scan
    out = apply_alone(target, env)
    assert not here(repo, "raw/a.md") and here(repo, "raw/pic.png") and "已被引用" in out, out  # TST-AO


def test_a_local_tracker_without_a_ticket_yet(repo):
    env = machine(repo)
    target, _ = scan_alone(repo, env)
    confirm(target, "raw/a.md")
    out = apply_alone(target, env)
    assert not here(repo, "raw/a.md"), out


def test_a_local_tracker_that_is_gone_or_cannot_be_read_is_refused(repo):
    env = machine(repo)
    file = ticket(repo, "issues/TICKET-01-x", "# x\n\nStatus: open\n\nnothing\n")
    target, _ = scan_alone(repo, env)
    confirm(target, "raw/a.md")
    file.parent.chmod(0)
    try:
        assert "查不到 tracker" in apply_alone(target, env)
    finally:
        file.parent.chmod(0o755)
    (repo.parent / "home/.ww").rename(repo.parent / "home/.moved")
    assert "查不到 tracker" in apply_alone(target, env) and here(repo, "raw/a.md")


@pytest.mark.parametrize("status", ["open", "done"])
@pytest.mark.parametrize("left", ["nothing", "a dangling link"])
def test_a_ticket_folder_that_went_away_after_the_scan(repo, status, left):
    env = machine(repo)
    ticket(repo, "issues/TICKET-01-x", f"# x\n\nStatus: {status}\n\nnothing\n")
    target, _ = scan_alone(repo, env)
    confirm(target, "raw/a.md")
    folder = repo.parent / "home/.ww/tracker"
    folder.rename(repo.parent / "home/moved")
    if left != "nothing":
        folder.symlink_to(repo.parent / "home/gone")
    assert "查不到 tracker" in apply_alone(target, env) and here(repo, "raw/a.md")


@pytest.mark.parametrize("link", [".ww/tracker", ".ww/tracker/demo"])
def test_a_dangling_link_is_no_empty_tracker(repo, link):
    env = machine(repo)
    path = repo.parent / "home" / link
    path.parent.mkdir(exist_ok=True)
    path.symlink_to(repo.parent / "gone")
    target, said = scan_alone(repo, env)
    assert "- tracker：没有查 tracker" in target.read_text(encoding="utf-8") and str(path) in said


def test_a_folder_named_by_hand_must_be_there(repo):
    env = machine(repo)
    target = scan(repo, "--tracker", f"{repo.parent}/home/.ww/trakcer", env=env)
    assert "- tracker：没有查 tracker" in target.read_text(encoding="utf-8")
    ticket(repo, "issues/TICKET-01-x", "# x\n\nStatus: open\n\nnothing\n")
    odd = repo.parent / "home/票，据"  # the sign that ends the name of the tracker in the list
    (repo.parent / "home/.ww/tracker").rename(odd)
    target = scan(repo, "--tracker", str(odd), env=env)
    confirm(target, "raw/a.md")
    out = apply_alone(target, env)
    assert not here(repo, "raw/a.md"), out


def test_an_empty_tracker_that_is_not_the_one_of_walter_worker_any_more(repo):
    """The list was made before the first ticket; since then walter-worker sends tickets to GitHub."""
    env = machine(repo)
    target, _ = scan_alone(repo, env)
    confirm(target, "raw/a.md")
    machine(repo, OPTION)
    assert "查不到 tracker" in apply_alone(target, env) and here(repo, "raw/a.md")


@pytest.mark.parametrize("file", ["repo/AGENTS.local.md", "repo/CLAUDE.local.md", "home/.claude/CLAUDE.md"])
@pytest.mark.parametrize("settings", ["", "options:\n  tracker_repo: some/other\n"])
def test_a_line_that_walter_worker_does_not_follow(repo, file, settings):
    """The real ww skips a line with text after the value, and answers as if there were none."""
    env = machine(repo, settings)
    put(repo.parent, file, "tracker: github:mine/tracker (private)\n")
    target, said = scan_alone(repo, env)
    assert "- tracker：没有查 tracker" in target.read_text(encoding="utf-8") and "`tracker:` line" in said
    confirm(target, "raw/a.md")
    assert "没有查 tracker" in apply_alone(target, env) and here(repo, "raw/a.md")


AGENTS, CLAUDE, GLOBAL = "repo/AGENTS.local.md", "repo/CLAUDE.local.md", "home/.claude/CLAUDE.md"


@pytest.mark.parametrize("settings", ["", OPTION])
@pytest.mark.parametrize("source, file, certain", [
    ("project-settings", CLAUDE, True), ("project-settings", GLOBAL, True), ("project-settings", AGENTS, False),
    ("project", GLOBAL, True), ("project", CLAUDE, False), ("project", AGENTS, False),
    ("settings", GLOBAL, True), ("settings", CLAUDE, False), ("settings", AGENTS, False),
    ("global-claude-md", GLOBAL, False), ("global-claude-md", CLAUDE, False), ("option", GLOBAL, False), ("default", GLOBAL, False),
    ("a new one", GLOBAL, False), ("", GLOBAL, False)])
def test_a_line_that_the_answer_overrides_is_no_doubt(repo, settings, source, file, certain):
    """A line counts against the answer only when walter-worker would have taken it first: then it did not read the line."""
    env = machine(repo, settings, source=source)
    put(repo.parent, file, "tracker: github:some/other (private)\n")
    target, _ = scan_alone(repo, env)
    assert ("- tracker：没有查 tracker" not in target.read_text(encoding="utf-8")) == certain
    confirm(target, "raw/a.md")
    out = apply_alone(target, env)
    assert here(repo, "raw/a.md") != certain, out


@pytest.mark.parametrize("settings", ["", OPTION])
def test_an_example_of_a_line_names_no_tracker(repo, settings):
    env = machine(repo, settings)
    put(repo, "AGENTS.local.md", "```\ntracker: github:some/example\n```\n")
    assert "，读了 0 个" in scan_alone(repo, env)[0].read_text(encoding="utf-8")


def test_the_warning_that_local_tickets_are_not_shared_is_no_doubt(repo):
    env = machine(repo)
    put(repo, "docs/features/spec-driven-development/x.txt", "x\n")
    target, said = scan_alone(repo, env)
    assert "Warning: " in said and "，读了 0 个" in target.read_text(encoding="utf-8")


def test_an_issues_file_asks_no_tracker(repo):
    env = machine(repo, OPTION)
    scan(repo, env=env)
    assert not (repo.parent / "home/asked").exists()


@pytest.mark.parametrize(("content", "reason"), [
    (None, "No such file or directory"),
    (b"{", "Expecting property name"),
    (b"\xff", "invalid start byte"),
])
def test_unavailable_issue_fixture_keeps_cleanup_read_only(repo, content, reason):
    fixture = repo.parent / "issues.json"
    fixture.write_text("[]", encoding="utf-8")
    target = scan(repo)
    assert "读了 0 个没有关闭的 issue、0 条评论" in target.read_text(encoding="utf-8")
    confirm(target, "raw/a.md")

    if content is None:
        fixture.unlink()
    else:
        fixture.write_bytes(content)
    env = {**os.environ, **machine(repo, OPTION), "LC_ALL": "C"}
    rerun = subprocess.run(
        [sys.executable, str(SCAN), str(repo), "--issues", str(fixture)],
        capture_output=True, encoding="utf-8", env=env, check=True,
    )
    assert str(fixture) in rerun.stderr and reason in rerun.stderr
    assert "Traceback" not in rerun.stderr
    latest = target.with_name(target.name.replace("-candidates.md", "-2-candidates.md"))
    assert "- tracker：没有查 tracker" in latest.read_text(encoding="utf-8")
    said = apply(repo, target, 1, env=env)
    assert "现在查不到 tracker" in said and reason in said
    assert "Traceback" not in said and here(repo, "raw/a.md")
    assert not (repo.parent / "home/asked").exists()


def test_the_reason_is_said_when_github_gives_no_issues(repo):
    env = machine(repo, OPTION, issues="not json")
    target, said = scan_alone(repo, env)
    assert "- tracker：没有查 tracker" in target.read_text(encoding="utf-8") and "mine/tracker 的 issue" in said


@pytest.mark.parametrize("why, settings, local_file", [
    ("gh is not logged in", {"settings": OPTION, "message": "gh is not logged in, so tracker items stay here"}, ""),
    ("gave no answer", {"ww": False}, ""),
    ("Jira", {"ww": False}, "tracker: jira\n"),
    ("AGENTS.local.md", {}, "tracker: github:other/tracker\n"), ("AGENTS.local.md", {}, "tracker: jira\n"),
    ("AGENTS.local.md", {"settings": OPTION}, "tracker: github:other/tracker\n"),
    ("AGENTS.local.md", {"settings": OPTION}, "tracker: local\n"),
    ("GitHub refused", {"settings": OPTION, "down": True}, "")])
def test_a_tracker_that_is_not_certain_is_not_checked(repo, why, settings, local_file):
    """Local files count only when walter-worker says so: a GitHub tracker it cannot reach may name the file."""
    env = machine(repo, **settings)
    if local_file:
        put(repo, "AGENTS.local.md", local_file)
    target, said = scan_alone(repo, env)
    assert why in said and "- tracker：没有查 tracker" in target.read_text(encoding="utf-8")
    confirm(target, "raw/a.md")
    assert "没有查 tracker" in apply_alone(target, env) and here(repo, "raw/a.md")  # TST-AP


@pytest.mark.parametrize("line", ["github:mine/tracker", "github"])
def test_a_line_in_the_new_private_file_that_agrees(repo, line):
    env = machine(repo, OPTION if ":" in line else OPTION.replace("mine/tracker", "me/repo"))
    put(repo, "AGENTS.local.md", f"tracker: {line}\n")
    assert "，读了 0 个" in scan_alone(repo, env)[0].read_text(encoding="utf-8")


@pytest.mark.parametrize("by_hand", [False, True])
def test_tickets_that_stayed_here_while_github_could_not_be_reached(repo, by_hand):
    """walter-worker keeps tickets in its local folder while gh is not logged in. They count next to those on GitHub."""
    env = machine(repo, OPTION, issues=CITES_F)
    ticket(repo, "issues/TICKET-01-x", f"# x\n\nStatus: open\n\nsee {F}/raw/conclusion.md\n")
    target = scan(repo, "--tracker", "mine/tracker", env=env) if by_hand else scan_alone(repo, env)[0]
    assert f"- tracker：mine/tracker，读了 1 个没有关闭的 issue、0 条评论；另加 {repo.parent}/home/.ww/tracker 里的 1 个" in target.read_text(encoding="utf-8")
    assert "raw/a.md" in rows(target) and not {"raw/f.md", "raw/conclusion.md"} & set(rows(target))
    confirm(target, "raw/a.md", "raw/pic.png")
    ticket(repo, "issues/TICKET-02-y", "# y\n\nStatus: open\n\nsee raw/pic.png\n")  # after the scan
    edit(target, lambda row: row.update({"内容已读": "没有未进 spec 的结论"}))
    out = apply_alone(target, env)
    assert not here(repo, "raw/a.md") and here(repo, "raw/pic.png") and "已被引用" in out, out  # TST-AR


def test_tickets_that_stayed_here_and_cannot_be_read(repo):
    env, folder = machine(repo, OPTION), repo.parent / "home/.ww/tracker"
    ticket(repo, "issues/TICKET-01-x", "# x\n\nStatus: open\n\nno file\n")
    target, _ = scan_alone(repo, env)
    confirm(target, "raw/a.md")
    folder.rename(folder.with_name("away"))
    assert "查不到 tracker" in apply_alone(target, env) and here(repo, "raw/a.md")  # TST-AR
    folder.symlink_to("nowhere")
    assert "- tracker：没有查 tracker" in scan_alone(repo, env)[0].read_text(encoding="utf-8")
    assert "查不到 tracker" in apply_alone(target, env) and here(repo, "raw/a.md")


def two_trackers(repo, main, side, scanned):
    """The lists of the main and the linked checkout, each with a `tracker:` line of its own."""
    env = machine(repo, issues=json.dumps([[{"number": 3, "title": "t", "body": f"see {F}/raw/own.md"}]]), lines=True)
    put(repo.parent / "side", f"{F}/raw/own.md", "only here\n")
    for root, line in ((repo, main), (repo.parent / "side", side)):
        put(root, "CLAUDE.local.md", line and f"tracker: {line}\n") if line else (root / "CLAUDE.local.md").unlink(missing_ok=True)
    run = subprocess.run([sys.executable, str(SCAN), str(repo.parent / scanned)], capture_output=True, text=True, check=True, env={**os.environ, **env})
    lists = [next((root / "docs/state/spec-cleanup").glob("*-candidates.md")) for root in (repo, repo.parent / "side")]
    return env, lists, run.stderr


@pytest.mark.parametrize("main, side", [("", "github:mine/tracker"), ("github:some/other", "github:mine/tracker"), ("local", "github:mine/tracker")])
@pytest.mark.parametrize("scanned", ["repo", "side"])
def test_a_linked_checkout_with_another_tracker(repo, main, side, scanned):
    env, (of_main, of_side), said = two_trackers(repo, main, side, scanned)
    assert "mine/tracker" in said and (main.removeprefix("github:") if "/" in main else "home/.ww/tracker") in said and "--tracker" in said
    confirm(of_main, "raw/a.md", 内容已读="没有未进 spec 的结论")
    for target in (of_main, of_side):
        assert "- tracker：没有查 tracker" in target.read_text(encoding="utf-8")
        assert "没有查 tracker" in apply_alone(target, env)
    assert here(repo, "raw/a.md") and here(repo.parent / "side", "raw/own.md")  # TST-AS


@pytest.mark.parametrize("scanned", ["repo", "side"])
@pytest.mark.parametrize("main, side", [("github:mine/tracker", "github:mine/tracker"), ("github:mine/tracker", ""), ("github:mine/tracker", "local"), ("local", "")])
def test_a_linked_checkout_whose_tracker_is_read_too(repo, main, side, scanned):
    """Its own tracker is the same one, or the local folder, which is read next to GitHub. A new checkout has no CLAUDE.local.md yet."""
    _, lists, said = two_trackers(repo, main, side, scanned)
    assert all("没有查 tracker" not in p.read_text(encoding="utf-8").split("## 候选")[0] for p in lists), said


@pytest.mark.parametrize("ww, main, side, certain", [
    ("missing", "github:mine/tracker", "", True), ("broken", "github:mine/tracker", "", False),
    ("missing", "github:mine/tracker", "github:some/other", False), ("missing", "local", "", False)])
def test_a_linked_checkout_without_a_line_and_without_walter_worker(repo, ww, main, side, certain):
    """Without walter-worker nothing but a line names a tracker. When it is there and gives no answer, its settings may."""
    env = machine(repo, ww=False)
    if ww == "broken":
        put(repo.parent, "bin/ww", "#!/bin/sh\nexit 1\n").chmod(0o755)
    put(repo, "CLAUDE.local.md", f"tracker: {main}\n")
    if side:
        put(repo.parent / "side", "CLAUDE.local.md", f"tracker: {side}\n")
    target, said = scan_alone(repo, env)
    assert ("- tracker：没有查 tracker" not in target.read_text(encoding="utf-8")) == certain, said


def asked(repo):
    """What gh was asked since the last time."""
    log = repo.parent / "home/asked"
    said = log.read_text() if log.exists() else ""
    log.unlink(missing_ok=True)
    return said


@pytest.mark.parametrize("ww, line", [(True, ""), (False, "tracker: github:mine/tracker\n")])
def test_offline_before_the_scan(repo, ww, line):
    env = machine(repo, OPTION, ww=ww)
    put(repo, "AGENTS.local.md", line + "offline: true\n")
    target, said = scan_alone(repo, env)
    confirm(target, "raw/a.md")
    out = apply_alone(target, env)
    assert "- tracker：没有查 tracker" in target.read_text(encoding="utf-8") and "`offline:`" in said
    assert "没有查 tracker" in out and here(repo, "raw/a.md") and not asked(repo) and "Traceback" not in said + out  # TST-AQ


@pytest.mark.parametrize("file", ["repo/AGENTS.local.md", "side/CLAUDE.local.md", "home/.claude/CLAUDE.md"])
@pytest.mark.parametrize("cleaned", ["repo", "side"])
def test_offline_after_the_scan(repo, file, cleaned):
    """`side` is a linked checkout; what stands in the main one counts for it too."""
    env, root = machine(repo, OPTION), repo.parent / cleaned
    put(root, f"{F}/raw/own.md", "only here\n")
    target, _ = scan_alone(repo, env)
    target = next((root / "docs/state/spec-cleanup").glob("*-candidates.md"))
    edit(target, lambda row: row.update({"内容已读": "没有未进 spec 的结论"}))
    confirm(target, "raw/own.md")
    assert "mine/tracker" in asked(repo)
    put(repo.parent, file, "offline: true\n")
    out = apply_alone(target, env)
    if file.startswith("side") and cleaned == "repo":  # another checkout than the one that is cleaned
        assert not here(root, "raw/own.md"), out
    else:
        assert "查不到 tracker" in out and "`offline:`" in out and here(root, "raw/own.md") and not asked(repo)  # TST-AQ


def test_offline_with_a_tracker_named_by_hand(repo):
    env = machine(repo)
    put(repo, "AGENTS.local.md", "offline: true\n")
    target = scan(repo, "--tracker", "mine/tracker", env=env)
    assert "- tracker：没有查 tracker" in target.read_text(encoding="utf-8") and not asked(repo)  # TST-AQ
    (repo.parent / "home/.ww/tracker").mkdir()
    target = scan(repo, "--tracker", f"{repo.parent}/home/.ww/tracker", env=env)
    assert "，读了 0 个" in target.read_text(encoding="utf-8")


@pytest.mark.parametrize("main", ["", "offline: false\n"])
def test_offline_only_in_the_linked_checkout_that_is_scanned(repo, main):
    env, side = machine(repo, OPTION), repo.parent / "side"
    put(side, "AGENTS.local.md", "offline: true\n")
    put(repo, "AGENTS.local.md", main)
    run = subprocess.run([sys.executable, str(SCAN), str(side)], capture_output=True, text=True, check=True, env={**os.environ, **env})
    lists = [*repo.glob("docs/state/spec-cleanup/*.md"), *side.glob("docs/state/spec-cleanup/*.md")]
    assert len(lists) == 2 and all("- tracker：没有查 tracker" in p.read_text(encoding="utf-8") for p in lists)
    assert "`offline:`" in run.stderr and not asked(repo)  # TST-AQ


@pytest.mark.parametrize("where", ["repo", "side"])
def test_offline_does_not_stop_a_local_tracker(repo, where):
    env = machine(repo)
    ticket(repo, "issues/TICKET-01-x", f"# x\n\nStatus: open\n\nsee {F}/raw/f.md\n")
    put(repo.parent / where, "AGENTS.local.md", "offline: true\n")
    run = subprocess.run([sys.executable, str(SCAN), str(repo.parent / where)], capture_output=True, text=True, check=True, env={**os.environ, **env})
    target = next(repo.glob("docs/state/spec-cleanup/*.md"))
    assert "，读了 1 个" in target.read_text(encoding="utf-8"), run.stderr
    edit(target, lambda row: row.update({"内容已读": "没有未进 spec 的结论"}))
    confirm(target, "raw/a.md")
    out = apply_alone(target, env)
    assert not here(repo, "raw/a.md") and here(repo, "raw/f.md") and not asked(repo), out


@pytest.mark.parametrize("ww", [True, False])
def test_a_private_file_that_is_not_utf8(repo, ww):
    put(repo, "AGENTS.local.md", "说明\ntracker: github:mine/tracker\n".encode("gb18030"))
    target, _ = scan_alone(repo, machine(repo, OPTION, ww=ww))
    assert "- tracker：mine/tracker，读了 0 个" in target.read_text(encoding="utf-8")


@pytest.mark.parametrize("file", [AGENTS, CLAUDE, GLOBAL])
def test_a_file_that_cannot_be_read_may_name_another_tracker(repo, file):
    env = machine(repo)
    path = put(repo.parent, file, "tracker: github:mine/tracker\n")
    path.chmod(0)
    target, said = scan_alone(repo, env)
    assert "- tracker：没有查 tracker" in target.read_text(encoding="utf-8") and str(path) in said


def test_the_cleanup_of_an_installed_plugin_finds_the_tracker(repo):
    root = repo.parent / "my home/plugins/cache/market/the-super-lab/v1"
    for name in ("tools", "skills"):
        shutil.copytree(TOOLS.parents[1] / name, root / name, ignore=shutil.ignore_patterns("__pycache__", "runs", "reports", ".pytest_cache"))
    env = machine(repo, OPTION)
    target, _ = scan_alone(repo, env, root / "skills/spec-organize/spec_cleanup_scan.py")
    confirm(target, "raw/a.md")
    out = apply_alone(target, env, script=root / "skills/spec-organize/spec_cleanup_apply.py")
    assert not here(repo, "raw/a.md"), out
    shutil.rmtree(root / "tools")  # the skill's folder copied on its own
    target, said = scan_alone(repo, env, root / "skills/spec-organize/spec_cleanup_scan.py")
    assert "--tracker" in said and "- tracker：没有查 tracker" in target.read_text(encoding="utf-8")


# --- the apply script ---


def test_nothing_confirmed_nothing_done(repo):
    target = scan(repo)
    before = sums(repo)
    assert "没有确认过的项" in apply(repo, target, 0) and sums(repo) == before  # TST-J


def test_only_the_confirmed_row_goes_to_the_trash_and_can_come_back(repo):
    target = scan(repo)
    old = (repo / F / "raw/a.md").read_bytes()
    confirm(target, "raw/a.md")
    out = apply(repo, target, 1)
    assert not here(repo, "raw/a.md") and here(repo, "raw/f.md"), out  # TST-K
    kept = next((repo / "docs/state/spec-cleanup/trash").glob(f"*/{F}/raw/a.md"))
    assert kept.read_bytes() == old  # TST-AJ
    log = (repo / "docs/state/spec-cleanup/log.md").read_text(encoding="utf-8")
    assert target.name in log and str(kept.relative_to(repo)) in log


def test_changed_file_is_skipped(repo):
    target = scan(repo)
    confirm(target, "raw/a.md", "raw/f.md")
    (repo / F / "raw/a.md").write_text("changed\n")
    out = apply(repo, target, 1)
    assert "扫描以后改过" in out and here(repo, "raw/a.md") and not here(repo, "raw/f.md")  # TST-L
    assert "跳过" in (repo / "docs/state/spec-cleanup/log.md").read_text(encoding="utf-8")


def test_an_expired_list_is_refused(repo):
    target = scan(repo)
    confirm(target, "raw/a.md")
    late = (datetime.now() - timedelta(days=8)).strftime("%Y-%m-%d %H:%M:%S")
    target.write_text(re.sub(r"生成时间：.*", f"生成时间：{late}", target.read_text(encoding="utf-8")), encoding="utf-8")
    assert "过期" in apply(repo, target, 1) and here(repo, "raw/a.md")  # TST-M


def test_a_committed_file_is_staged_not_committed(repo):
    target, head = scan(repo), git(repo, "rev-parse", "HEAD")
    confirm(target, "research/h.md")
    apply(repo, target, 1)
    assert f"D  {F}/research/h.md" in git(repo, "status", "--porcelain") and git(repo, "rev-parse", "HEAD") == head  # TST-N


@pytest.mark.parametrize("stdin", ["pipe", "null"])
def test_without_a_terminal_it_refuses(repo, stdin):
    target = scan(repo)
    confirm(target, "raw/a.md")
    feed = {"input": "1\n"} if stdin == "pipe" else {"stdin": subprocess.DEVNULL}
    run = subprocess.run([sys.executable, str(APPLY), str(target), "--issues", str(repo.parent / "issues.json")],
                         capture_output=True, text=True, **feed)
    assert run.returncode and "拒绝" in run.stderr and here(repo, "raw/a.md")  # TST-U


def test_wrong_number_and_dry_run_change_nothing(repo):
    target = scan(repo)
    confirm(target, "raw/a.md")
    before = sums(repo)
    for answer in (2, "y", ""):
        assert "不对" in apply(repo, target, answer)
    out = apply(repo, target, flags=["--dry-run"])
    assert "raw/a.md" in out and "输入" not in out and sums(repo) == before  # TST-V


def tree(folder):
    """Every file with its content and every folder, each with its time, those of `.git` too."""
    return {p.relative_to(folder).as_posix(): (p.lstat().st_mtime_ns, p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest())
            for p in folder.rglob("*")}


def outside(repo):
    """A confirmed list that lies outside the repository, which has no state folder yet."""
    made = scan(repo)
    confirm(made, "raw/a.md")
    target = Path(shutil.move(made, repo.parent / "list.md"))
    shutil.rmtree(repo / "docs/state")
    return target


@pytest.mark.parametrize("state", [False, True])
@pytest.mark.parametrize("with_list", [False, True])
def test_a_dry_run_leaves_every_file_and_folder_alone(repo, with_list, state):
    target = outside(repo) if with_list else None
    if state:
        put(repo, "docs/state/spec-cleanup/log.md", "- old\n")
        put(repo, f"docs/state/spec-cleanup/trash/2020-01-01-120000/{F}/raw/z.md", "z\n")
    before = tree(repo)
    out = apply(repo, target, flags=["--repo", str(repo), "--dry-run"])
    assert ("raw/a.md" in out) == with_list and ("z.md" in out) == state and "Traceback" not in out, out
    assert tree(repo) == before  # issue #157
    apply(repo, None, "")
    assert (repo / "docs/state/spec-cleanup").is_dir()  # a real run still makes it


@pytest.mark.parametrize("with_list", [False, True])
@pytest.mark.parametrize("index", ["whole", "to be split", "split", "split .gitmodules", "split .git/config", "none", "named from outside"])
def test_a_dry_run_leaves_the_index_of_git_alone(repo, index, with_list):
    target, side, sub, env = outside(repo), repo.parent / "side", repo / "sub", {}
    git(repo, "-c", "protocol.file.allow=always", "submodule", "--quiet", "add", str(repo), "sub")
    if index.startswith("split ."):  # this setting asks git to look into the submodule
        git(repo, "config", "-f", str(repo / index.split()[1]), "submodule.sub.ignore", "none")
    git(repo, "commit", "-qam", "sub")
    for checkout in (repo, side, sub):
        if index == "to be split":
            git(checkout, "config", "core.splitIndex", "true")  # the next write would split it
        if index.startswith("split"):
            git(checkout, "update-index", "--split-index")
        os.utime(checkout / "other.txt", (1, 1))  # git diff wants to note the new time in the index
    if index == "none":
        (repo / ".git/index").unlink()
    if index == "named from outside":
        env["GIT_INDEX_FILE"] = str(shutil.copy2(repo / ".git/index", repo.parent / "index"))
    assert len(list((repo / ".git").rglob("sharedindex.*"))) == (3 if index.startswith("split") else 0)
    before = tree(repo.parent)
    out = apply(repo, target if with_list else None, flags=["--repo", str(repo), "--dry-run"], env=env)
    assert ("将要处理 1 项" in out) == with_list and "Traceback" not in out, out
    after = tree(repo.parent)
    assert {k for k in before.keys() | after.keys() if before.get(k) != after.get(k)} == set()  # the linked checkout and the submodule too


@pytest.mark.parametrize("settings", ["", "options:\n  tracker_repo: mine/tracker\n"])
def test_every_git_call_of_a_dry_run_gets_a_copy_of_the_index(repo, settings):
    env, calls = machine(repo, settings), repo.parent / "calls"
    git(repo, "worktree", "add", "-q", "-b", "blank", str(repo.parent / "a b"))
    git(repo, "config", "filter.up.clean", "cat")  # a filter that is switched off adds options to git diff
    target, _ = scan_alone(repo, env)
    confirm(target, "raw/a.md")
    wrapper = repo.parent / "bin/git"  # notes the index and the arguments of each call, then is git
    wrapper.write_text(f"""#!/bin/sh
{{ printf '%s\\0' "${{GIT_INDEX_FILE:-real}}" "$@"; echo; }} >> "{calls}"
exec "{shutil.which("git")}" "$@"
""", encoding="utf-8")
    wrapper.chmod(0o755)
    run = subprocess.run([sys.executable, str(APPLY), str(target), "--dry-run"], capture_output=True, text=True, env={**os.environ, **env})
    assert "将要处理 1 项" in run.stdout, run.stderr
    real, copied = [], set()
    for index, *words in (call.split("\0") for call in calls.read_text(encoding="utf-8").split("\0\n")[:-1]):
        while words[0].startswith("-"):
            words = words[2 if words[0] in ("-C", "-c") else 1:]
        if index == "real" or Path(index).is_relative_to(repo):
            real.append(words)
        else:
            copied.add(words[0])
    assert [w for w in real if w[0] != "rev-parse" and w[:2] != ["remote", "get-url"]] == []  # these two read no index
    assert copied >= {"check-ignore", "ls-files", "diff", "log", "worktree"}


@pytest.mark.parametrize("program", ["post-index-change", "fsmonitor"])
def test_a_dry_run_starts_no_program_of_the_repository(repo, program):
    target, ran = outside(repo), repo / "ran"
    file = put(repo, f".git/hooks/{program}", f"#!/bin/sh\necho >> '{ran}'\nprintf 'token\\0/\\0'\n")
    file.chmod(0o755)
    if program == "fsmonitor":
        git(repo, "config", "core.fsmonitor", str(file))
        git(repo, "update-index", "--fsmonitor")
    git(repo, "-c", "core.hooksPath=.git/hooks", "update-index", "--split-index")
    assert ran.exists()  # git does start it
    ran.unlink()
    before = tree(repo.parent)
    out = apply(repo, target, flags=["--repo", str(repo), "--dry-run"])
    assert "将要处理 1 项" in out and not ran.exists(), out
    assert tree(repo.parent) == before


FILTER = """#!%s
import sys
open(%r, "a").close()
read, write = sys.stdin.buffer.read, sys.stdout.buffer.write
def packets():
    while size := int(read(4) or b"0", 16):
        yield read(size - 4)
def send(*texts):
    for text in texts: write(b"%%04x" %% (len(text) + 4) + text)
    write(b"0000"); sys.stdout.flush()
if %r == "clean":
    write(read().upper())
else:  # gitattributes(5), "Long Running Filter Process"
    list(packets()); send(b"git-filter-server\\n", b"version=2\\n")
    list(packets()); send(b"capability=clean\\n")
    while list(packets()):
        text = b"".join(packets()).upper()
        send(b"status=success\\n"); send(text); send()
"""


def filtered(repo, setting="clean", name="up"):
    """Committed notes that are old: h.md and a page folder go through the git filter `up`, i.md and the script of the page do not.
    The filter makes a file under .git, as the one of Git LFS does. Returns that file."""
    ran = repo / ".git/ran"
    program = put(repo.parent, "filter", FILTER % (sys.executable, str(ran), setting))
    program.chmod(0o755)
    put(repo, ".git/info/attributes", f"h.md filter={name}\npage.html filter={name}\n")  # counts in the linked checkout too
    git(repo, "config", f"filter.up.{setting}", str(program))
    git(repo, "config", "filter.up.required", "true")
    put(repo, f"{F}/research/i.md", "another old note\n")
    put(repo, f"{F}/research/web/page.html", "<link href=look.css>\n")
    put(repo, f"{F}/research/web/look.css", "b{}\n")
    put(repo, f"{F}/research/h.md", "old committed note, filtered\n")
    git(repo, "add", f"{F}/research")
    git(repo, "commit", "-qm", "filtered", days=OLD)
    return ran


def change(repo, target, name):
    """Change a file, and put its new sum into the list."""
    digest = hashlib.sha256(put(repo, f"{F}/{name}", "changed\n").read_bytes()).hexdigest()
    edit(target, lambda row: row.update({"校验和": digest} if row["路径"] == f"{F}/{name}" else {}))


@pytest.mark.parametrize("changed", [False, True])
@pytest.mark.parametrize("setting", ["clean", "process"])
def test_a_dry_run_starts_no_git_filter_and_says_what_it_did_not_compare(repo, setting, changed):
    ran = filtered(repo, setting)
    assert ran.exists()  # git add did start it
    target = scan(repo)
    confirm(target, "research/h.md", "research/i.md", "research/web")
    if changed:
        change(repo, target, "research/h.md")
    for checkout in (repo, repo.parent / "side"):
        for name in ("h.md", "i.md"):
            if (checkout / F / "research" / name).exists() and not changed:
                os.utime(checkout / F / "research" / name, (1, 1))
    ran.unlink(missing_ok=True)
    before = tree(repo.parent)
    out = apply(repo, target, flags=["--dry-run"])
    assert not ran.exists() and tree(repo.parent) == before, out
    sure, unsure = out.split("没有比较 2 项")
    assert "将要处理 1 项" in sure and "research/i.md" in sure and "h.md" not in sure and "research/web" not in sure, out
    assert re.search(r"research/h\.md .*过滤器 up", unsure) and re.search(r"research/web .*过滤器 up", unsure), out
    assert "跳过" not in out and "有没提交的改动" not in out, out


def test_a_dry_run_finds_the_filters_that_git_diff_would_start(repo):
    """`git config` reads only the file in GIT_CONFIG, and git diff does not know that variable."""
    ran, home = filtered(repo), repo.parent
    git(repo, "config", "-f", str(home / "all.cfg"), "filter.up.clean", str(home / "filter"))
    git(repo, "config", "--remove-section", "filter.up")
    env = {"GIT_CONFIG_GLOBAL": str(home / "all.cfg")}
    target = scan(repo, env=env)
    confirm(target, "research/h.md")
    os.utime(repo / F / "research/h.md", (1, 1))
    ran.unlink(missing_ok=True)
    out = apply(repo, target, flags=["--dry-run"], env={**env, "GIT_CONFIG": str(put(home, "empty.cfg", ""))})
    assert "没有比较 1 项" in out and not ran.exists(), out


def test_a_dry_run_stops_when_the_filters_cannot_be_looked_up(repo):
    target = scan(repo)
    confirm(target, "raw/a.md")
    put(repo.parent, "bin/git", f"""#!/bin/sh
case "$*" in *--get-regexp*) echo broken >&2; exit 3;; esac
exec "{shutil.which("git")}" "$@"
""").chmod(0o755)
    out = apply(repo, target, flags=["--dry-run"], env={"PATH": f"{repo.parent}/bin:{os.environ['PATH']}"})
    assert "拒绝这份清单" in out and "broken" in out and "将要处理" not in out, out


@pytest.mark.parametrize("name", ["unspecified", "set", "unset"])
def test_a_filter_named_like_an_answer_of_git_takes_no_file(repo, name):
    filtered(repo, name="nobody")
    put(repo, ".git/info/attributes", "h.md filter\nlook.css -filter\n")  # said as set and unset; i.md is unspecified
    git(repo, "config", f"filter.{name}.clean", "cat")
    target = scan(repo)
    confirm(target, "research/h.md", "research/i.md", "research/web")
    out = apply(repo, target, flags=["--dry-run"])
    assert "将要处理 3 项" in out and "过滤器" not in out, out


def test_a_dry_run_compares_a_file_whose_filter_has_no_program(repo):
    filtered(repo, name="nobody")
    target = scan(repo)
    confirm(target, "research/h.md", "research/web")
    change(repo, target, "research/h.md")
    out = apply(repo, target, flags=["--dry-run"])
    assert re.search(r"research/h\.md  有没提交的改动", out) and "将要处理 1 项" in out and "过滤器" not in out, out


def test_what_stops_a_filtered_file_anyway_is_said_in_a_dry_run(repo):
    filtered(repo)
    target = scan(repo)
    confirm(target, "research/h.md", "research/web")
    put(repo, f"{F}/research/h.md", "changed\n")
    change(repo, target, "research/web/look.css")
    out = apply(repo, target, flags=["--dry-run"])
    assert re.search(r"research/h\.md  扫描以后改过", out) and re.search(r"research/web  扫描以后改过", out) and "过滤器" not in out, out


@pytest.mark.parametrize("changed", [False, True])
def test_a_real_run_compares_through_the_filter(repo, changed):
    ran = filtered(repo)
    target = scan(repo)
    confirm(target, "research/h.md", "research/i.md")
    os.utime(repo / F / "research/h.md", (1, 1))
    if changed:
        change(repo, target, "research/h.md")
    ran.unlink(missing_ok=True)
    out = apply(repo, target, 1 if changed else 2)
    assert ran.exists() and "过滤器" not in out and not here(repo, "research/i.md"), out
    assert here(repo, "research/h.md") == changed == ("有没提交的改动" in out), out


def test_no_signature_is_checked(repo):
    """`log.showSignature` starts a program for every signed commit, and what it says would stand among the texts that cite."""
    ran = repo / "ran"
    gpg = put(repo.parent, "gpg", f"""#!/bin/sh
echo >> '{ran}'; cat > /dev/null
echo '[GNUPG:] SIG_CREATED x' >&2
echo '-----BEGIN PGP SIGNATURE-----'; echo; echo x; echo '-----END PGP SIGNATURE-----'
""")
    gpg.chmod(0o755)
    git(repo, "config", "gpg.program", str(gpg))
    put(repo, f"{F}/research/h.md", "old signed note\n")
    git(repo, "commit", "-qS", "-am", "signed, see raw/b.md", days=OLD)
    ran.unlink()  # git did start it
    lists = []
    for value in ("false", "true"):
        git(repo, "config", "log.showSignature", value)
        target = scan(repo)
        lists.append(rows(target))
        confirm(target, "raw/a.md")
        assert "将要处理 1 项" in apply(repo, target, flags=["--dry-run"])
        assert not ran.exists()
    assert lists[0] == lists[1] and "research/h.md" in lists[0]
    assert "raw/a.md" in apply(repo, target, 1) and not here(repo, "raw/a.md") and not ran.exists()


def test_a_dry_run_follows_the_settings_for_this_git_folder(repo):
    target, home = outside(repo), repo.parent
    put(repo, ".gitignore", "raw/\n")
    put(home, "ignore", "docs/state/\n")
    put(home, "here.cfg", f"[core]\n\texcludesFile = {home}/ignore\n")
    put(home, "all.cfg", f'[includeIf "gitdir:{repo}/"]\n\tpath = {home}/here.cfg\n')
    for split in (False, True):
        if split:
            git(repo, "update-index", "--split-index")
        out = apply(repo, target, flags=["--repo", str(repo), "--dry-run"], env={"GIT_CONFIG_GLOBAL": str(home / "all.cfg")})
        assert "将要处理 1 项" in out, out


def test_a_dry_run_still_sees_an_uncommitted_change(repo):
    target = scan(repo)
    confirm(target, "research/h.md")
    changed = put(repo, f"{F}/research/h.md", "another text\n")
    digest = hashlib.sha256(changed.read_bytes()).hexdigest()
    edit(target, lambda row: row.update({"校验和": digest} if row["确认"] else {}))
    assert "有没提交的改动" in apply(repo, target, flags=["--dry-run"])


def test_a_dry_run_of_the_script_in_its_own_repository_leaves_no_bytecode(repo):
    for file in (SCAN, APPLY):
        put(repo, f"skills/{file.name}", file.read_bytes())
    target = scan(repo)
    confirm(target, "raw/a.md")
    before = tree(repo)
    run = subprocess.run([sys.executable, str(repo / "skills" / APPLY.name), str(target), "--dry-run", "--issues", str(repo.parent / "issues.json")],
                         capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": ""})
    assert "只是演练" in run.stdout and tree(repo) == before, run.stderr


def test_a_damaged_list_reaches_nothing_outside(repo):
    target = scan(repo)
    text = target.read_text(encoding="utf-8")
    outside = put(repo.parent, "outside.md", "x\n")
    link = repo / F / "raw/link.md"
    link.symlink_to(repo / F / "raw/b.md")
    (repo / F / "raw/out").symlink_to(repo.parent)
    for rel, why in ((f"{F}/design/demo-design.md", "路径不在范围内"), (str(outside), "路径不在范围内"),
                     (f"{F}/raw/../design/demo-design.md", "路径不在范围内"), (f"{F}/raw/out/outside.md", "路径不在范围内"),
                     (f"{F}/raw/link.md", "不是普通文件"), (f"{F}/raw", "路径不在范围内")):
        target.write_text(text, encoding="utf-8")
        real = repo / rel
        digest = hashlib.sha256(real.read_bytes()).hexdigest() if real.is_file() else "0"
        confirm(target, "raw/a.md", 路径=rel, 校验和=digest)
        before = sums(repo)
        out = apply(repo, target, 1)
        assert f"{rel}  {why}" in out, out  # TST-W
        assert {k: v for k, v in sums(repo).items() if "spec-cleanup/" not in k} == \
            {k: v for k, v in before.items() if "spec-cleanup/" not in k}
    assert outside.exists()
    target.write_text(re.sub(r"工作目录：.*", "工作目录：/elsewhere", text), encoding="utf-8")
    confirm(target, "raw/a.md")
    assert "拒绝这份清单" in apply(repo, target, 1) and here(repo, "raw/a.md")


def test_a_new_reference_stops_it(repo):
    target = scan(repo)
    confirm(target, "raw/a.md")
    put(repo, f"{F}/design/demo-design.md", DESIGN + "\nSee `raw/a.md`.\n")
    assert "已被引用" in apply(repo, target, 1) and here(repo, "raw/a.md")  # TST-X


def late(repo, target, change, *flags):
    """Start the script, change something while it waits for the number, then answer."""
    main, side = pty.openpty()
    run = subprocess.Popen([sys.executable, "-u", str(APPLY), str(target), "--issues", str(repo.parent / "issues.json"), *flags],
                           stdin=side, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for line in run.stdout:
        if "输入将要处理的项数" in line:
            break
    change()
    os.write(main, b"1\n")
    return run.communicate(timeout=60)[0]


def test_a_reference_made_while_it_waits(repo):
    target = scan(repo)
    confirm(target, "raw/a.md")
    out = late(repo, target, lambda: put(repo, f"{F}/design/more.md", "raw/a.md\n"))
    assert "已被引用" in out and here(repo, "raw/a.md")


def test_only_one_run_at_a_time(repo):
    target, second = scan(repo), []
    confirm(target, "raw/a.md")
    late(repo, target, lambda: second.append(apply(repo, target, 1)))
    assert "正在运行" in second[0] and not here(repo, "raw/a.md")


@pytest.mark.parametrize("first", [False, True])
def test_a_dry_run_is_refused_while_a_real_run_is_going(repo, first):
    target, second = outside(repo), []
    if not first:
        (repo / "docs/state/spec-cleanup").mkdir(parents=True)
    flags = ("--repo", str(repo))
    late(repo, target, lambda: second.append(apply(repo, target, flags=[*flags, "--dry-run"])), *flags)
    assert "正在运行" in second[0] and "只是演练" not in second[0] and not here(repo, "raw/a.md")


@pytest.mark.parametrize("lock_errno", [errno.EAGAIN, errno.EACCES, errno.ENOLCK, errno.EIO])
def test_apply_reports_why_the_checkout_lock_failed(repo, monkeypatch, capsys, lock_errno):
    monkeypatch.syspath_prepend(str(TOOLS))
    monkeypatch.setattr(sys, "dont_write_bytecode", sys.dont_write_bytecode)
    import spec_cleanup_apply as cleanup

    error = OSError(lock_errno, os.strerror(lock_errno))

    def reject_lock(fd, operation):
        assert operation == cleanup.fcntl.LOCK_EX | cleanup.fcntl.LOCK_NB
        raise error

    def unexpected_cleanup(*args):
        pytest.fail("cleanup started without holding the checkout lock")

    monkeypatch.setattr(cleanup.fcntl, "flock", reject_lock)
    monkeypatch.setattr(cleanup, "apply_list", unexpected_cleanup)
    monkeypatch.setattr(cleanup, "empty_trash", unexpected_cleanup)
    monkeypatch.setattr(sys, "argv", [str(APPLY), str(repo / "list.md"), "--repo", str(repo), "--dry-run"])

    assert cleanup.main() == 2
    stderr = capsys.readouterr().err
    if lock_errno == errno.EAGAIN:
        assert "另一个窗口里正在运行" in stderr
    else:
        assert "另一个窗口里正在运行" not in stderr
        assert str(error) in stderr


def test_a_real_run_is_refused_while_the_first_dry_run_is_going(repo):
    target, file = outside(repo), repo.parent / "issues.json"
    issues_text = file.read_text(encoding="utf-8")
    file.unlink()
    os.mkfifo(file)  # the dry run stops where it reads the issues
    run = subprocess.Popen([sys.executable, str(APPLY), str(target), "--repo", str(repo), "--issues", str(file), "--dry-run"],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    with file.open("w", encoding="utf-8") as feed:  # opens when the dry run does
        second = apply(repo, None)
        made = (repo / "docs/state").exists()
        feed.write(issues_text)
    assert "只是演练" in run.communicate(timeout=60)[0]
    assert "正在运行" in second and not made


def test_a_changed_reference_stops_it(repo):
    target = scan(repo)
    confirm(target, "raw/long.md", "raw/index.html")
    put(repo, f"{F}/design/demo-design.md", DESIGN + "\n[x](../raw/long.md#part-9) and `../raw/index.html`\n")
    out = apply(repo, target, 2)
    assert "引用和扫描时不一样" in out and "已被引用" in out and here(repo, "raw/index.html")
    assert "## Part 9\n" in (repo / F / "raw/long.md").read_text()


def test_a_second_citation_in_the_same_text_stops_it(repo):
    more = put(repo, f"{F}/design/more.md", "Cost: raw/long.md, part 3\n")
    target = scan(repo)
    confirm(target, "raw/long.md", 保留="21-30")
    confirm(target, "raw/index.html")
    more.write_text("Cost: raw/long.md, part 3\nProof of the limit: raw/long.md, part 9\n")
    put(repo, f"{F}/design/demo-design.md", DESIGN + "\nThe only proof of X is index.html.\n")
    out = apply(repo, target, 2)
    assert out.count("引用和扫描时不一样") == 2 and here(repo, "raw/index.html")
    assert "## Part 9\n" in (repo / F / "raw/long.md").read_text()


def test_another_category_does_not_free_a_cited_file(repo):
    for kind in ("整份可删", "可能被引用"):
        target = scan(repo)
        confirm(target, "raw/long.md", 类别=kind)
        assert "已被引用" in apply(repo, target, 1) and here(repo, "raw/long.md")


def test_references_elsewhere_are_checked_again(repo):
    target = scan(repo)
    confirm(target, "raw/a.md", "raw/f.md")
    put(repo.parent / "side", "docs/draft2.md", "raw/a.md\n")
    data = json.loads((repo.parent / "issues.json").read_text(encoding="utf-8"))
    data[1]["body"] = "see raw/f.md"
    (repo.parent / "issues.json").write_text(json.dumps(data), encoding="utf-8")
    assert apply(repo, target, 2).count("已被引用") == 2 and here(repo, "raw/a.md") and here(repo, "raw/f.md")


def test_the_tracker_is_the_one_of_the_list(repo):
    log = repo.parent / "asked"
    (repo.parent / "bin").mkdir()
    gh = repo.parent / "bin/gh"
    gh.write_text(f'#!/bin/sh\necho "$@" >> {log}\necho "[[]]"\n')
    gh.chmod(0o755)
    env = {"PATH": f"{gh.parent}:{os.environ['PATH']}", "HOME": str(repo.parent), "CLAUDE_PROJECT_DIR": ""}
    target = scan(repo, "--tracker", "mine/tracker", env=env)
    confirm(target, "raw/a.md")
    assert "不是" in apply(repo, target, 1) and here(repo, "raw/a.md")  # --issues names something else
    main, side = pty.openpty()
    os.write(main, b"1\n")
    subprocess.run([sys.executable, str(APPLY), str(target)], stdin=side, capture_output=True, env={**os.environ, **env})
    assert not here(repo, "raw/a.md") and "repos/mine/tracker/" in log.read_text()
    assert set(re.findall(r"repos/(\S+?/\S+?)/", log.read_text())) == {"mine/tracker"}
    again = scan(repo, "--tracker", "mine/tracker", env=env)
    confirm(again, "raw/f.md")
    gh.write_text("#!/bin/sh\nexit 1\n")
    run = subprocess.run([sys.executable, str(APPLY), str(again), "--dry-run"], capture_output=True, text=True, env={**os.environ, **env})
    assert run.returncode and "查不到 tracker" in run.stderr  # TST-M


def test_uncommitted_changes_stay(repo):
    put(repo, f"{F}/research/h.md", "changed, not committed\n")
    target = scan(repo)
    confirm(target, "research/h.md")
    assert "没提交的改动" in apply(repo, target, 1) and here(repo, "research/h.md")


def test_an_error_half_way_puts_everything_back(repo):
    put(repo, f"{F}/raw/old-site/sub/b.css", "b{}")
    target = scan(repo)
    confirm(target, "raw/old-site")
    folder = repo / F / "raw/old-site/sub"
    folder.chmod(0o555)
    out = apply(repo, target, 1)
    folder.chmod(0o755)
    assert "跳过" in out and all(here(repo, f"raw/old-site/{n}") for n in ("look.css", "start.html", "sub/b.css"))


def test_a_folder_that_cannot_go_is_no_error(repo):
    put(repo, f"{F}/raw/deep/x/one.txt", "x\n")
    target = scan(repo)
    confirm(target, "raw/deep/x/one.txt")
    (repo / F / "raw/deep").chmod(0o555)
    out = apply(repo, target, 1)
    (repo / F / "raw/deep").chmod(0o755)
    assert "移到了" in out and "跳过" not in out and not here(repo, "raw/deep/x/one.txt")


def test_the_file_list_of_a_folder_row_cannot_be_edited(repo):
    target, page = scan(repo), repo / F / "raw/old-site/look.css"
    confirm(target, "raw/old-site")
    old = hashlib.sha256(page.read_bytes()).hexdigest()
    page.write_text("changed")
    target.write_text(target.read_text(encoding="utf-8").replace(old, hashlib.sha256(b"changed").hexdigest()), encoding="utf-8")
    assert "扫描以后改过" in apply(repo, target, 1) and page.exists()


def test_names_with_odd_characters(repo):
    names = ["-dash.txt", "a|b.txt", "back\\slash.txt", "tick`s.txt", "star*[1].txt", "中 文.txt", "$(x).txt"]
    for name in names:
        put(repo, f"{F}/raw/odd/{name}", f"text of {name}\n")
    put(repo, f"{F}/raw/odd/starX1.txt", "stays\n")
    target = scan(repo)
    text = target.read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(text):
        if "/raw/odd/" in line and line.startswith("| 整份可删") and "starX1" not in line:
            text[i] = re.sub(r"\|\s*\|$", "| 确认 |", line)
    target.write_text("\n".join(text) + "\n", encoding="utf-8")
    out = apply(repo, target, len(names))
    assert sorted(p.name for p in (repo / F / "raw/odd").iterdir()) == ["starX1.txt"], out
    log = (repo / "docs/state/spec-cleanup/log.md").read_text(encoding="utf-8")
    assert all(f"处理 `{F}/raw/odd/{n}`" in log for n in names)


def test_an_unclear_row_can_still_be_confirmed(repo):
    target = scan(repo)
    confirm(target, "raw/index.html")
    apply(repo, target, 1)
    assert not here(repo, "raw/index.html") and here(repo, "raw/more/index.html")


def test_unread_and_not_yet_moved_content_stays(repo):
    target = scan(repo)
    confirm(target, "raw/conclusion.md", 类别="先搬再清")
    confirm(target, "raw/f.md", 内容已读="")
    confirm(target, "raw/pic.png")
    out = apply(repo, target, 1)  # the right number: only the picture goes
    assert "先搬进 spec" in out and "“内容已读”栏是空的" in out and not here(repo, "raw/pic.png")
    assert here(repo, "raw/conclusion.md") and here(repo, "raw/f.md")  # TST-Y


def test_a_folder_row_is_checked_file_by_file(repo):
    site = repo / F / "raw/old-site"
    target = scan(repo)
    confirm(target, "raw/old-site")
    extra = put(repo, f"{F}/raw/old-site/extra.js", "x")
    assert "不一样" in apply(repo, target, 1) and site.exists()
    extra.unlink()
    old = (site / "look.css").read_text()
    (site / "look.css").write_text("changed")
    assert "改过" in apply(repo, target, 1) and (site / "start.html").exists()
    (site / "look.css").write_text(old)
    apply(repo, target, 1)
    assert not site.exists()  # TST-AH


def test_a_duplicate_stays_when_the_other_copy_changed(repo):
    target = scan(repo)
    confirm(target, "raw/k1.md")
    (repo / F / "raw/k2.md").write_text("changed\n")
    assert "要保留的那一份" in apply(repo, target, 1) and here(repo, "raw/k1.md")  # TST-AI


def test_two_rows_cannot_take_both_copies(repo):
    target = scan(repo)
    row = rows(target)["raw/k1.md"]
    swapped = {"路径": f"{F}/raw/k2.md", "类别": "重复", "校验和": row["校验和"], "保留": f"{F}/raw/k1.md@{row['校验和']}"}
    confirm(target, "raw/k1.md")
    confirm(target, "raw/f.md", **swapped)
    apply(repo, target, 2)
    assert here(repo, "raw/k1.md") != here(repo, "raw/k2.md")


LOCK = "<!-- PROTECTED:CORE -->\nnever change this\n<!-- END PROTECTED:CORE -->\n"


def test_a_file_with_a_protected_block_is_no_candidate(repo):
    """TST-AM. Not as a whole, not in part, not as a copy, not in a page folder."""
    put(repo, f"{F}/raw/f.md", LOCK)
    put(repo, f"{F}/raw/long.md", sections(30) + LOCK)
    put(repo, f"{F}/raw/g1.md", "same\n" + LOCK, NEW)
    put(repo, f"{F}/raw/g2.md", "same\n" + LOCK, NEW)
    put(repo, f"{F}/raw/old-site/start.html", "<link href=look.css>\n" + LOCK)
    put(repo, f"{F}/raw/b2.md", "It tells how `<!-- PROTECTED -->` is written.\n")
    listed = rows(scan(repo))
    assert not {"raw/f.md", "raw/long.md", "raw/g1.md", "raw/g2.md", "raw/old-site"} & set(listed)
    assert "raw/b2.md" in listed  # it only names the marker


def test_a_row_for_a_protected_file_is_skipped(repo):
    """TST-AM. The list is text anyone can edit, or is older than this check."""
    put(repo, f"{F}/raw/f.md", "note f\n" + LOCK.replace("PROTECTED", "OPEN"))
    target = scan(repo)
    old = hashlib.sha256((repo / F / "raw/f.md").read_bytes()).hexdigest()
    put(repo, f"{F}/raw/f.md", "note f\n" + LOCK)
    target.write_text(target.read_text().replace(old, hashlib.sha256((repo / F / "raw/f.md").read_bytes()).hexdigest()))
    confirm(target, "raw/f.md")
    assert "PROTECTED" in apply(repo, target)
    assert here(repo, "raw/f.md")


def test_cutting_a_long_file_keeps_the_whole_one_in_the_trash(repo):
    """TST-AJ, TST-AT."""
    target = scan(repo)
    old = (repo / F / "raw/long.md").read_text()
    neighbor = put(repo, f"{F}/raw/long.md.spec-cleanup-part", "independent file\n")
    confirm(target, "raw/long.md")
    apply(repo, target, 1)
    text = (repo / F / "raw/long.md").read_text()
    assert text.startswith("> ") and "1-20, 31-300" in text.splitlines()[0]
    assert "## Part 3\n" in text and "Part 2\n" not in text and "Part 4" not in text
    assert next((repo / "docs/state/spec-cleanup/trash").glob(f"*/{F}/raw/long.md")).read_text() == old  # TST-AJ
    assert neighbor.read_text() == "independent file\n"


@pytest.fixture
def cut_example(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(TOOLS))
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    from spec_cleanup_apply import cut

    path = put(tmp_path, "demo.md", "one\ntwo\nthree\n")
    return path, lambda: cut(tmp_path, {"路径": path.name, "保留": "1-2"})


def test_cut_uses_a_separate_temporary_file_for_each_call(cut_example, monkeypatch):
    """TST-AT."""
    path, cut = cut_example
    replace = os.replace
    waiting = Barrier(2, timeout=5)
    parts = []

    def meet_before_replace(source, target):
        parts.append(Path(source))
        waiting.wait()
        assert len(set(parts)) == 2
        replace(source, target)

    monkeypatch.setattr(os, "replace", meet_before_replace)
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(cut) for _ in range(2)]
        for job in jobs:
            job.result()
    assert {part.parent for part in parts} == {path.parent}
    assert list(path.parent.iterdir()) == [path]
    assert path.read_text().endswith("\none\ntwo\n")


def test_cut_removes_its_temporary_file_when_replace_fails(cut_example, monkeypatch):
    """TST-AT."""
    path, cut = cut_example
    neighbor = put(path.parent, "demo.md.spec-cleanup-part", "independent file\n")
    original = path.read_bytes()

    def fail_replace(source, target):
        raise OSError("simulated replace failure")

    monkeypatch.setattr(os, "replace", fail_replace)
    with pytest.raises(OSError, match="simulated replace failure"):
        cut()
    assert path.read_bytes() == original
    assert neighbor.read_text() == "independent file\n"
    assert set(path.parent.iterdir()) == {path, neighbor}


def test_the_trash_is_emptied_after_30_days_and_a_second_yes(repo):
    def batch(days):
        name = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d-120000")
        return put(repo, f"docs/state/spec-cleanup/trash/{name}/{F}/raw/z{days}.md", "z\n")
    fresh, due = batch(29), batch(31)
    out = apply(repo, None, 5)
    assert "z31.md" in out and "z29.md" not in out and due.exists()
    run = subprocess.run([sys.executable, str(APPLY), "--repo", str(repo)], input="1\n", capture_output=True, text=True)
    assert run.returncode and due.exists()
    apply(repo, None, 1)
    assert not due.exists() and fresh.exists()  # TST-AK
    assert "z31.md" in (repo / "docs/state/spec-cleanup/log.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("change", ["add", "replace"])
def test_empty_trash_only_deletes_confirmed_files(repo, monkeypatch, capsys, change):
    monkeypatch.syspath_prepend(str(TOOLS))
    monkeypatch.setattr(sys, "dont_write_bytecode", sys.dont_write_bytecode)
    import spec_cleanup_apply as cleanup

    trash = Path("docs/state/spec-cleanup/trash")
    due = (datetime.now() - timedelta(days=31)).strftime("%Y-%m-%d-120000")
    another = put(repo, trash / (due + "-1") / "other.md", "other")
    listed = put(repo, trash / due / "nested" / "listed.md", "listed")
    added = listed.with_name("added.md")

    def confirm_trash(question, count):
        assert count == 2
        if change == "replace":
            listed.unlink()
            listed.write_text("replacement")
        else:
            added.write_text("added during confirmation")
        return True

    monkeypatch.setattr(cleanup, "ask", confirm_trash)
    cleanup.empty_trash(repo, False)

    assert not another.parent.exists()
    out = capsys.readouterr().out
    log = (repo / trash.parent / "log.md").read_text()
    removed = 2 if change == "add" else 1
    assert f"彻底删除了 {removed} 个文件" in out
    assert f"彻底删除 `{another.relative_to(repo)}`" in log
    if change == "add":
        assert added.read_text() == "added during confirmation"
        assert not listed.exists()
        assert f"彻底删除 `{listed.relative_to(repo)}`" in log
        assert added.name not in log
    else:
        assert listed.read_text() == "replacement"
        assert f"彻底删除 `{listed.relative_to(repo)}`" not in log
        assert f"跳过 `{listed.relative_to(repo)}`" in log


def test_no_option_skips_the_question():
    text = APPLY.read_text(encoding="utf-8")
    assert set(re.findall(r'add_argument\("(--[a-z-]+)"', text)) == {"--repo", "--dry-run", "--issues"}
    assert re.findall(r".*(?:environ|getenv).*", text) == ['        env = {**os.environ, "GIT_INDEX_FILE": f"{folder}/index", "GIT_OPTIONAL_LOCKS": "0", "EMPTY": ""}']  # for git; none is asked


def test_the_trash_must_be_ignored_by_git(repo):
    target = scan(repo)
    confirm(target, "raw/a.md")
    put(repo, ".gitignore", "raw/\n")
    assert "没有忽略" in apply(repo, target, 1) and here(repo, "raw/a.md")


def test_the_standard_starts_trimming_with_the_cleanup():
    steps = re.split(r"(?m)^\d\. ", (TOOLS / "CONTENT-PRIORITY.md").read_text(encoding="utf-8").split("## Trimming procedure")[1])
    assert "`raw/` and `research/`" in steps[1] and "90 days" in steps[1] and "(CLEANUP.md)" in steps[1] and "docs/features" not in steps[1]
    assert not any("comes first" in " ".join(s.split()) for s in steps)
    assert any("gitignored scratch" in " ".join(s.split()) and "90 days" in s for s in steps[2:])
    health = (TOOLS / "SPEC-HEALTH.md").read_text(encoding="utf-8").split("## Duplication")[1].split("\n## ")[0]
    assert "(CLEANUP.md#steps)" in health and "docs/features" not in health  # TST-R
    assert "`CLEANUP.md`" in (TOOLS / "SKILL.md").read_text(encoding="utf-8")
