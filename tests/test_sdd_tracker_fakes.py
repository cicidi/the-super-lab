"""The temporary repository, gh and ww that the tests of tools/sdd_tracker.py run against. No test asks GitHub."""

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import sdd_tracker  # noqa: E402

GH = r'''#!%s
import json, os, sys, time
from pathlib import Path
at = Path(os.environ["FAKES"], "gh.json")
db, argv = json.loads(at.read_text()), sys.argv[1:]
db["calls"].append(argv)

def opt(name, every=False):
    found = [argv[i + 1] for i, a in enumerate(argv) if a == name]
    return found if every else (found or [""])[0]

def stamp(): return time.strftime("%%Y-%%m-%%dT%%H:%%M:%%SZ", time.gmtime())

def end(text="", code=0):
    at.write_text(json.dumps(db))
    (sys.stderr if code else sys.stdout).write(text)
    sys.exit(code)

def node(n):
    i = db["issues"][n]
    small = lambda k: {"number": int(k), "title": db["issues"][k]["title"], "state": db["issues"][k]["state"], "stateReason": db["issues"][k]["reason"]}
    return {"id": f"I_{n}", "number": int(n), "title": i["title"], "url": f"https://github.com/me/tracker/issues/{n}", "state": i["state"],
            "stateReason": i["reason"], "body": i["body"], "labels": {"nodes": [{"name": x} for x in i["labels"]]},
            "parent": {"number": int(i["parent"])} if i["parent"] else None,
            "blockedBy": {"nodes": [small(k) for k in i["waits"]]},
            "blocking": {"nodes": [small(k) for k, x in db["issues"].items() if n in x["waits"]]},
            "comments": {"nodes": [{"createdAt": t, "body": b} for t, b in i["comments"]]}}

def comment(n, body):
    db["issues"][n]["comments"].append([stamp(), body])
    if db["rival"] and body.startswith("claimed-by:"):  # another session was a moment earlier
        db["issues"][n]["comments"].insert(-1, [stamp(), db.pop("rival")])
        db["rival"] = ""

new = [a for a in argv if a in ("--parent", "--blocked-by", "--add-blocked-by")]
if db["old"] and new:  # as gh 2.93.0 says it, before it sends anything
    end(f"unknown flag: {new[0]}\n\nUsage:  gh issue {argv[1]} [flags]\n", 1)
if db["down"] and argv[0] != "repo":
    end("could not connect", 1)
body = sys.stdin.read() if opt("--body-file") == "-" else opt("--body")
if argv[:2] == ["repo", "view"]:
    code = len(argv) < 3 or argv[2].startswith("-")
    if code and not db["code"]: end("no git remotes found", 1)
    end(json.dumps({"nameWithOwner": db["code"] if code else argv[2], "visibility": db["visibility"], "defaultBranchRef": {"name": "main"}}))
if argv[:2] == ["label", "list"]: end(json.dumps([{"name": x} for x in db["labels"]]))
if argv[:2] == ["label", "create"]: db["labels"].append(argv[2]); end()
if argv[:2] == ["pr", "list"]: end(json.dumps([{"url": u} for u in db["prs"] if opt("--head") in ("", "work")]))  # no name: no filter
if argv[:2] == ["issue", "create"]:
    if db["refuses"] == "create": end("could not connect", 1)
    n = str(max(map(int, db["issues"]), default=0) + 1)
    missing = set(opt("--label", True)) - set(db["labels"])
    if missing: end(f"could not add label: {missing} not found", 1)
    db["issues"][n] = {"title": opt("--title"), "body": body, "labels": opt("--label", True), "state": "OPEN", "reason": None,
                       "parent": opt("--parent"), "waits": [x for x in opt("--blocked-by").split(",") if x], "comments": []}
    end(f"https://github.com/me/tracker/issues/{n}\n")
if argv[1] == db["refuses"]: end("could not connect", 1)
if argv[:2] == ["issue", "view"] and opt("--json") == "id" and opt("-q") == ".id": end(node(argv[2])["id"] + "\n")
if argv[:2] == ["issue", "comment"]: comment(argv[2], body); end()
if argv[:2] == ["issue", "close"]:
    db["issues"][argv[2]].update(state="CLOSED", reason="NOT_PLANNED" if opt("--reason") == "not planned" else "COMPLETED"); end()
if argv[:2] == ["issue", "edit"]:
    i = db["issues"][argv[2]]
    i["labels"] = [x for x in i["labels"] if x not in opt("--remove-label", True)] + opt("--add-label", True)
    i["waits"] += opt("--add-blocked-by", True)
    if "--body-file" in argv: i["body"] = body
    end()
if argv[:2] == ["api", "graphql"]:
    given = dict(x.split("=", 1) for x in opt("-f", True) + opt("-F", True))
    if db["refuses"] and db["refuses"] + "(" in given["query"]: end("could not connect", 1)
    if given["query"].startswith("mutation"):
        i, other = db["issues"][given["issue"].removeprefix("I_")], given["other"].removeprefix("I_")
        if "addBlockedBy(input:{issueId:$issue,blockingIssueId:$other}" in given["query"]:
            if other in i["waits"]:  # GitHub's own words
                end("gh: An error occurred while adding the blocking issue to the issue. Validation failed: Target issue has already been taken", 1)
            i["waits"].append(other); end("{}")
        if "addSubIssue(input:{issueId:$other,subIssueId:$issue}" in given["query"]: i["parent"] = other; end("{}")
    key = "subIssues" if "subIssues(" in given["query"] else "issues" if "issues(" in given["query"] else ""
    if not key:
        if given["number"] not in db["issues"]: end("gh: Could not resolve to an Issue with the number of " + given["number"], 1)
        end(json.dumps({"data": {"repository": {"issue": node(given["number"])}}}))
    if key == "issues" and db["lag"]: db["lag"] -= 1; found = []
    else: found = [node(n) for n, i in db["issues"].items() if (i["parent"] == given.get("number") if key == "subIssues" else given["label"] in i["labels"])]
    pages = [{key: {"pageInfo": {}, "nodes": found[k:k + 50]}} for k in range(0, len(found) or 1, 50)]
    pages = [{"data": {"repository": {"issue": p} if key == "subIssues" else p}} for p in pages]
    end(json.dumps(pages if "--paginate" in argv and "--slurp" in argv else pages[0]))
end(f"fake gh does not know {argv}", 1)
'''

WW = r'''#!%s
import json, os, sys
from pathlib import Path
at = Path(os.environ["FAKES"], "ww.json")
db, argv = json.loads(at.read_text()), sys.argv[1:]
db["calls"].append(argv)
code, said = 0, ""
if argv[:2] == ["tracker", "resolve"]: said = json.dumps(db["tracker"]) if db["tracker"] else "No such command"; code = 0 if db["tracker"] else 2
elif argv[:2] == ["handoff", "write"]: db["handoffs"].append(Path(argv[argv.index("-f") + 1]).read_text()); code = db["fails"]; said = "" if code else db["sent"]
elif argv[:2] == ["handoff", "show"]: said = db["show"]
elif argv[:2] == ["feature", "facts"]: said = "Fixed facts"
at.write_text(json.dumps(db))
print(said)
sys.exit(code)
'''


def ago(hours: float) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - hours * 3600))


class World:
    """A code repository on branch `work` in the folder `code`, and what the fakes know."""

    def __init__(self, base: Path):
        self.base, self.repo = base, base / "code"
        self.gh_file, self.ww_file = base / "gh.json", base / "ww.json"
        self.local = base / "home/.ww/tracker/demo"
        self.set(self.gh_file, issues={}, labels=["ready-for-agent"], calls=[], prs=[], visibility="PRIVATE", code="me/code", rival="",
                 lag=0, down=False, refuses="", old=False)
        self.set(self.ww_file, calls=[], handoffs=[], fails=0, sent="On the tracker: me/tracker#1", show="Last handoff",
                 tracker={"kind": "github", "repo": "me/tracker", "path": str(self.local.parent), "host_label": "host:box", "message": ""})

    def set(self, file: Path, **values):
        old = json.loads(file.read_text()) if file.exists() else {}
        file.write_text(json.dumps({**old, **values}))

    def use_local(self):
        self.set(self.ww_file, tracker={"kind": "local", "repo": "", "path": str(self.local.parent), "host_label": "host:box", "message": ""})

    def issue(self, title: str, *labels: str, state="OPEN", reason=None, parent="", waits=(), body="", comments=()) -> str:
        db = json.loads(self.gh_file.read_text())
        n = str(len(db["issues"]) + 1)
        db["issues"][n] = {"title": title, "labels": ["feature:demo", *labels], "state": state, "reason": reason, "parent": parent,
                           "waits": list(waits), "body": body, "comments": [list(c) for c in comments]}
        self.set(self.gh_file, **db)
        return n

    def issues(self) -> dict:
        return json.loads(self.gh_file.read_text())["issues"]

    def said(self, n: str) -> list[str]:
        return [body for _, body in self.issues()[n]["comments"]]

    def gh_calls(self) -> list[list[str]]:
        return json.loads(self.gh_file.read_text())["calls"]

    def writes(self) -> list[list[str]]:
        """The calls of gh that change something."""
        return [c for c in self.gh_calls() if c[1] in ("create", "edit", "close", "comment")]

    def ww(self, key: str):
        return json.loads(self.ww_file.read_text())[key]

    def git(self, *args: str) -> str:
        return subprocess.run(["git", *args], cwd=self.repo, check=True, capture_output=True, text=True).stdout.strip()

    def file(self, name: str, text: str) -> Path:
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path


@pytest.fixture
def world(tmp_path, monkeypatch) -> World:
    for name, text in (("gh", GH), ("ww", WW)):
        program = tmp_path / "bin" / name
        program.parent.mkdir(exist_ok=True)
        program.write_text(text % sys.executable, encoding="utf-8")
        program.chmod(0o755)
    (tmp_path / "home/.ww").mkdir(parents=True)
    for name, value in {"HOME": tmp_path / "home", "PATH": f"{tmp_path / 'bin'}:/usr/bin:/bin", "FAKES": tmp_path, "GIT_CONFIG_GLOBAL": os.devnull,
                        "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com", "GIT_COMMITTER_NAME": "t",
                        "GIT_COMMITTER_EMAIL": "t@example.com", "CLAUDE_CODE_SESSION_ID": "s-1"}.items():
        monkeypatch.setenv(name, str(value))
    monkeypatch.delenv("CODEX_THREAD_ID", raising=False)
    monkeypatch.delenv("SDD_SESSION_ID", raising=False)
    monkeypatch.delenv("CLAUDE_PROJECT_DIR", raising=False)  # its private files count for `offline:`
    here = World(tmp_path)
    here.repo.mkdir()
    here.git("init", "-qb", "work")
    here.file("a.txt", "a\n")
    here.file(".gitignore", "raw/\nCLAUDE.local.md\n")
    here.git("add", ".")
    here.git("commit", "-qm", "first thing")
    here.file("CLAUDE.local.md", "## Active Feature: demo\n")
    monkeypatch.chdir(here.repo)
    monkeypatch.setattr("time.sleep", lambda _: None)
    return here


@pytest.fixture
def run(capsys):
    """Run the tool: (exit code, everything it said)."""
    def call(*args: str) -> tuple[int, str]:
        code = 0
        try:
            sdd_tracker.main(list(args))
        except SystemExit as stop:
            code = stop.code if isinstance(stop.code, int) else 1
            if not isinstance(stop.code, int) and stop.code:
                print(stop.code)
        out = capsys.readouterr()
        return code, out.out + out.err
    return call
