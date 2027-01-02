"""The two trackers sdd_tracker.py works with, GitHub issues and files in ~/.ww/tracker, and how to find the one that counts.

GitHub and Local have the same methods. Both give an issue as a dict: id, ref (what people read), title, url, link (from
the map), body, open, dropped (closed as not planned), labels, parent, blockers (ids), waits [(ref, state)] for blockers that
are not completed, comments [(time, text)].
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import time
from calendar import timegm
from collections.abc import Callable, Iterator
from contextlib import contextmanager, nullcontext
from functools import cache
from pathlib import Path
from stat import S_IMODE
from tempfile import NamedTemporaryFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/spec-organize/tests"))

import ww_folder  # noqa: E402
from checks.anchors import _COMMENT  # noqa: E402
from checks.frontmatter import without_fences  # noqa: E402

BRIEFS = ("research", "prototype", "grilling", "task")
TIME = "%Y-%m-%dT%H:%M:%SZ"
NO_FEATURE = ("No feature is active in AGENTS.local.md (old name: CLAUDE.local.md); a new worktree starts without one. Ask the user which one it is, then run "
              "`ww feature activate <name>` here (with --create when the name is new), or add --feature <name> to every command.")
FIELDS = """number title url state stateReason body labels(first:50){nodes{name}} parent{number}
blockedBy(first:50){nodes{number state stateReason}} blocking(first:50){nodes{number title state}}
comments(last:50){nodes{createdAt body}}"""
PARENT, BLOCKER = "parent", "blocker"
LINKS = {  # what gh sends for --parent, --blocked-by and --add-blocked-by, which it has since 2.94.0
    PARENT: "mutation($issue:ID!,$other:ID!){addSubIssue(input:{issueId:$other,subIssueId:$issue}){issue{number}}}",
    BLOCKER: "mutation($issue:ID!,$other:ID!){addBlockedBy(input:{issueId:$issue,blockingIssueId:$other}){issue{number}}}"}


def run(*args: str, text: str | None = None, cwd: Path | None = None) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(args, capture_output=True, text=True, input=text, cwd=cwd)
    except FileNotFoundError:
        return subprocess.CompletedProcess(args, 127, "", f"{args[0]} is not installed")


def git(*args: str) -> str:
    return run("git", *args).stdout.strip()


def checkout() -> Path:
    return Path(git("rev-parse", "--show-toplevel") or sys.exit(
        "The current folder is in no git repository. Go to the checkout you work in and run it again."))


def private_files(root: Path) -> list[Path]:
    """The project's private context, the new name first: what the first file does not say, the second may (CONVENTIONS.md, Project Files)."""
    return [root / name for name in ("AGENTS.local.md", "CLAUDE.local.md")]


@cache
def _unread(path: Path) -> None:
    """Said once per run, and not on stdout, which holds the form of a handoff."""
    print(f"cannot read {path}: an `offline:` or `tracker:` line in it does not count", file=sys.stderr)


def _text(path: Path) -> str:
    """What the file holds; "" when it is not there or cannot be read, as for hooks/offline.sh and `ww`."""
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except (FileNotFoundError, NotADirectoryError):
        return ""
    except OSError:
        _unread(path)
        return ""


def offline() -> Path | None:
    """The file whose `offline:` line keeps this machine from sending anything out (CONVENTIONS.md, Offline), read as hooks/offline.sh reads it."""
    root = checkout()
    project = Path(os.environ.get("CLAUDE_PROJECT_DIR") or root)
    for path in (*private_files(root), *private_files(project), Path.home() / ".claude/CLAUDE.md"):
        if line := re.search(r"(?im)^offline:(.*)$", _text(path)):
            return path if line[1].strip().lower() != "false" else None
    return None


def who() -> str:
    """Display context for claims and handoffs: the branch and the folder's name, never the full path."""
    return f"{git('branch', '--show-current') or 'no-branch'} @ {checkout().name}"


def session_alias() -> str:
    """A stable public alias, independent of the checkout and branch."""
    codex = os.environ.get("CODEX_THREAD_ID", "").strip()
    claude = os.environ.get("CLAUDE_CODE_SESSION_ID", "").strip()
    if codex and claude:
        client, value = "codex-claude", f"{codex}\0{claude}"
    elif codex:
        client, value = "codex", codex
    elif claude:
        client, value = "claude", claude
    else:
        client, value = "sdd", os.environ.get("SDD_SESSION_ID", "").strip()
    return client + "-" + hashlib.sha256(value.encode()).hexdigest()[:16] if value else ""


def owns(claim: str) -> bool:
    alias = session_alias()
    return bool(alias and re.match(rf"{alias} \S+ @ .+ \S+$", claim))


def code_repo() -> str:
    """The name of the repository the code lives in, the same in each of its worktrees."""
    url = re.search(r"([^/:]+?)(?:\.git)?/?$", git("remote", "get-url", "origin"))
    return url[1] if url else Path(git("rev-parse", "--path-format=absolute", "--git-common-dir")).parent.name


def written(file: str) -> str:
    """The text of a file that the caller wrote for this command."""
    text = Path(file).read_text(encoding="utf-8").strip() if Path(file).is_file() else ""
    return text or sys.exit(f"The file {file} is not there or is empty. Write the text into it and run the command again.")


def now() -> str:
    return time.strftime(TIME, time.gmtime())


def _seconds(text: str) -> int:
    """The time in the text; 0 when it has none."""
    found = re.search(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", text)
    return timegm(time.strptime(found[0], TIME)) if found else 0


# ── which tracker ───────────────────────────────────────────────────────────


def _tracker_line(root: Path) -> str:
    """The value of the first `tracker:` line, else local."""
    for path in (*private_files(root), Path.home() / ".claude/CLAUDE.md"):
        if line := re.search(r"(?m)^tracker:[ \t]*(\S+)", _COMMENT.sub("", without_fences(_text(path)))):
            return line[1]
    return "local"


def _from_line(root: Path) -> dict:
    """The answer of `ww tracker resolve` for a machine without it, from the `tracker:` line."""
    value = _tracker_line(root)
    known = re.fullmatch(r"(github|jira|local)|github:([\w.-]+/[\w.-]+)", value)
    if not known:
        sys.exit(f"The line `tracker: {value}` names no known tracker. Write github, github:<owner>/<repo>, jira or local.")
    machine = ww_folder.folder() / "machine.yaml"
    name = re.search(r"""(?m)^name:[ \t]*["']?([^"'\s]+)""", machine.read_text(encoding="utf-8")) if machine.is_file() else None
    return {"kind": known[1] or "github", "repo": known[2] or "", "path": str(ww_folder.folder() / "tracker"),
            "host_label": f"host:{name[1]}" if name else ""}


def open_tracker(feature: str) -> GitHub | Local:
    """The tracker of this checkout. What the user has to know about it is printed first."""
    root = checkout()
    if feature and not re.fullmatch(r"\w[\w.-]*", feature):
        sys.exit(f"`{feature}` is no feature name. Give the name of its folder under docs/features, such as spec-ticket.")
    file = offline()
    stop = (f"The tracker is on GitHub, and the line `offline:` in {file} keeps this machine offline: this script asked GitHub nothing and sent nothing. "
            "Do not run it again. Tell the user, and write what it would have sent, such as a handoff, into a local file. "
            "Only the user changes that line, or writes `tracker: local` to keep the tickets on this machine (`ww` may not read AGENTS.local.md yet).")
    if file and _tracker_line(root).split(":")[0] == "github":  # before ww, which may ask GitHub for the name of the repository
        sys.exit(stop)
    asked = run("ww", "tracker", "resolve", "--project", str(root))
    try:
        found = json.loads(asked.stdout) if asked.returncode == 0 else None
    except ValueError:
        found = None
    if not isinstance(found, dict):
        print("`ww tracker resolve` gave no answer, so the first `tracker:` line of AGENTS.local.md, CLAUDE.local.md and "
              "~/.claude/CLAUDE.md counts, else the local tracker.")
        found = _from_line(root)
    if found.get("message"):
        print(found["message"])
    if found["kind"] == "github":
        if file:
            sys.exit(stop)
        return GitHub(found["repo"], found["host_label"], feature)
    if found["kind"] == "jira":
        sys.exit("The tracker is Jira, which this script does not write to. Do the step by hand as the Jira part of the spec-ticket skill says.")
    if found["kind"] != "local":
        sys.exit(f"`ww tracker resolve` names the tracker {found['kind']!r}, which this script does not know. Ask the user.")
    if (root / "docs/features/spec-driven-development").is_dir():
        print("Warning: the tickets are on this machine, not in the private tracker SDD expects (ARD-V).")
    if not feature:
        sys.exit(NO_FEATURE)
    return Local(Path(found["path"]) / feature, feature)


# ── GitHub ──────────────────────────────────────────────────────────────────


class Refused(SystemExit):
    """gh ended with an error; `said` is its own text."""

    def __init__(self, why: str, said: str):
        super().__init__(why)
        self.said = said


class Unlinked(SystemExit):
    """The issue `number` is there, without its parent or one of its blockers."""

    def __init__(self, number: str, why: str):
        super().__init__(why)
        self.number = number


class GitHub:
    def __init__(self, repo: str, host: str, feature: str):
        seen = json.loads(self.gh("repo", "view", *([repo] if repo else []), "--json", "nameWithOwner,visibility"))
        self.repo, self.host, self.feature, self.known = seen["nameWithOwner"], host, feature, None
        self.private = seen["visibility"] == "PRIVATE"
        if not self.private:
            print(f"Warning: the tracker {self.repo} is {seen['visibility'].lower()}: others can read what is written there.")

    def gh(self, *args: str, text: str | None = None, older: Callable[[], str] | None = None) -> str:
        """What gh prints. `older` does the same for a gh that lacks the flags of 2.94.0; such a gh stops before it sends anything."""
        done = run("gh", *args, text=text)
        if done.returncode:
            if older and re.match(r"unknown flag: --(parent|blocked-by|add-blocked-by)\b", done.stderr):
                return older()
            old = " This needs gh 2.48.0 or newer." if "unknown flag" in done.stderr else ""
            said = done.stderr.strip() + old
            raise Refused(f"GitHub refused `gh {' '.join(args[:3])}`; the steps after it were not done. It said: {said}", said)
        return done.stdout

    def _issue(self, *args: str, text: str | None = None, older: Callable[[], str] | None = None) -> str:
        return self.gh("issue", *args, "--repo", self.repo, text=text, older=older)

    def _ask(self, query: str, *values: str, pages: bool = False) -> list[dict]:
        """What the query gives for the repository, one entry for each page."""
        owner, name = self.repo.split("/")
        given = [x for value in values for x in ("-F" if value.startswith("number=") else "-f", value)]  # -F: a number
        said = json.loads(self.gh("api", "graphql", *(["--paginate", "--slurp"] if pages else []), "-f", f"owner={owner}", "-f", f"name={name}",
                                  *given, "-f", f"query={query}"))
        return [page["data"]["repository"] for page in (said if pages else [said])]

    def _item(self, node: dict) -> dict:
        blockers = node["blockedBy"]["nodes"]
        return {"id": str(node["number"]), "ref": f"#{node['number']}", "title": node["title"], "url": node["url"], "link": node["url"],
                "body": node["body"].replace("\r\n", "\n"), "open": node["state"] == "OPEN",
                "dropped": node["state"] == "CLOSED" and node["stateReason"] in ("NOT_PLANNED", "DUPLICATE"),
                "labels": {x["name"] for x in node["labels"]["nodes"]}, "parent": str((node["parent"] or {}).get("number", "")),
                "blockers": [str(b["number"]) for b in blockers],
                "waits": [(f"#{b['number']}", b["stateReason"] or b["state"]) for b in blockers if b["stateReason"] != "COMPLETED"],
                "blocks": [f"#{b['number']} {b['title']}" for b in node["blocking"]["nodes"] if b["state"] == "OPEN"],
                "comments": [(_seconds(c["createdAt"]), c["body"]) for c in node["comments"]["nodes"]]}

    def number(self, said: str) -> str:
        found = re.fullmatch(r"(?:(?:https://github\.com/)?([\w.-]+/[\w.-]+)(?:#|/issues/)|#)?(\d+)", said)
        if not found:
            sys.exit(f"`{said}` is no issue. Give its number, such as 12.")
        if found[1] and found[1].lower() != self.repo.lower():
            sys.exit(f"{said} is not in the tracker of this checkout, which is {self.repo}. Go to the checkout it belongs to.")
        return found[2]

    def issue(self, said: str) -> dict:
        return self._item(self._ask("query($owner:String!,$name:String!,$number:Int!){repository(owner:$owner,name:$name){"
                                    f"issue(number:$number){{{FIELDS}}}}}}}", f"number={self.number(said)}")[0]["issue"])

    def items(self) -> list[dict]:
        """The feature's issues, open and closed, without those another machine made."""
        pages = self._ask("query($owner:String!,$name:String!,$label:String!,$endCursor:String){repository(owner:$owner,name:$name){"
                          "issues(first:50,after:$endCursor,labels:[$label],orderBy:{field:CREATED_AT,direction:ASC})"
                          f"{{pageInfo{{hasNextPage endCursor}} nodes{{{FIELDS}}}}}}}}}", f"label=feature:{self.feature}", pages=True)
        found = [self._item(node) for page in pages for node in page["issues"]["nodes"]]
        return [i for i in found if not self.host or self.host in i["labels"] or not any(x.startswith("host:") for x in i["labels"])]

    def children(self, number: str) -> list[dict]:
        pages = self._ask("query($owner:String!,$name:String!,$number:Int!,$endCursor:String){repository(owner:$owner,name:$name){"
                          "issue(number:$number){subIssues(first:50,after:$endCursor)"
                          f"{{pageInfo{{hasNextPage endCursor}} nodes{{{FIELDS}}}}}}}}}}}", f"number={number}", pages=True)
        return [self._item(node) for page in pages for node in page["issue"]["subIssues"]["nodes"]]

    def waiting_for(self, issue: dict) -> list[str]:
        return issue["blocks"]

    def has_label(self, name: str) -> bool:
        if self.known is None:
            self.known = {x["name"].lower() for x in json.loads(self.gh("label", "list", "--repo", self.repo, "--limit", "1000", "--json", "name"))}
        return name.lower() in self.known

    def _labels(self, *names: str) -> list[str]:
        """The names, each made when the repository lacks it."""
        for name in names:
            if not self.has_label(name):
                self.gh("label", "create", name, "--repo", self.repo, "--force")
                self.known.add(name.lower())
        return list(names)

    def create(self, kind: str, title: str, body: str, parent: str = "", blockers: tuple[str, ...] | list[str] = ()) -> str:
        """Open an issue; its id. `kind` is feature (the parent ticket), map, a type of brief, ticket, or a task's IMPL id."""
        own = {"feature": [], "map": ["wayfinder:map"], **{b: [f"wayfinder:{b}"] for b in BRIEFS}}.get(kind, [f"project:{code_repo()}"])
        if kind.startswith("IMPL-") and self.has_label("ready-for-agent"):
            own.append("ready-for-agent")
        if not self.host:
            print("This machine has no name, so the issue gets no `host:` label.")
        labels = self._labels(f"feature:{self.feature}", *([self.host] if self.host else []), *own)
        new = ("create", "--title", title, "--body-file", "-", *(x for name in labels for x in ("--label", name)))
        links = [(PARENT, parent)] * bool(parent) + [(BLOCKER, b) for b in dict.fromkeys(blockers)]  # GitHub refuses the same edge a second time
        url = self._issue(*new, *(["--parent", parent] if parent else []), *(["--blocked-by", ",".join(blockers)] if blockers else []), text=body,
                          older=lambda: self._create_then_link(new, body, links))
        return url.strip().rsplit("/", 1)[-1]

    def _create_then_link(self, new: tuple[str, ...], body: str, links: list[tuple[str, str]]) -> str:
        for _, other in links:
            self._node(other)  # a wrong number stops it here, before the issue is there
        url = self._issue(*new, text=body)
        self._link(url.strip().rsplit("/", 1)[-1], links)
        return url

    def to_map(self, number: str, title: str, body: str) -> None:
        """Turn the parent ticket into the map. It keeps its title, and its links move below the map."""
        links = self.issue(number)["body"].strip()
        self._issue("edit", number, "--add-label", *self._labels("wayfinder:map"), "--body-file", "-", text=f"{body.rstrip()}\n\n## Documents\n\n{links}\n")

    def set_body(self, number: str, body: str) -> None:
        self._issue("edit", number, "--body-file", "-", text=body)

    def comment(self, number: str, text: str) -> None:
        self._issue("comment", number, "--body-file", "-", text=text)

    def mutation(self, _issue: str):
        """GitHub resolves competing claim comments in server order."""
        return nullcontext()

    def claim(self, number: str, claim: str) -> None:
        self._issue("edit", number, "--add-label", *self._labels("claimed"))
        self.comment(number, f"claimed-by: {claim}")

    def lost(self, number: str, me: str) -> None:
        self.comment(number, f"released: {me}")

    def close(self, issue: dict, text: str, how: str = "done") -> None:
        """Finish the issue: `how` is done, resolved (the text is a brief's answer) or out-of-scope. A second run says nothing twice."""
        if text not in [said.replace("\r\n", "\n").strip() for _, said in issue["comments"]]:
            self.comment(issue["id"], text)
        if issue["open"]:
            self._issue("close", issue["id"], *(["--reason", "not planned"] if how == "out-of-scope" else []))
        self.unclaim(issue)

    def unclaim(self, issue: dict) -> None:
        if "claimed" in issue["labels"]:
            self._issue("edit", issue["id"], "--remove-label", "claimed")

    def add_blocker(self, number: str, blocker: str) -> None:
        self._issue("edit", number, "--add-blocked-by", blocker, older=lambda: self._link(number, [(BLOCKER, blocker)]))

    def _node(self, number: str) -> str:
        return self._ask("query($owner:String!,$name:String!,$number:Int!){repository(owner:$owner,name:$name){issue(number:$number){id}}}",
                         f"number={number}")[0]["issue"]["id"]

    def _link(self, number: str, links: list[tuple[str, str]]) -> str:
        """Give an issue that is there its parent and blockers, for a gh before 2.94.0. Each is tried before it stops."""
        failed = []
        for link, other in links:
            try:
                self.gh("api", "graphql", "-f", f"issue={self._node(number)}", "-f", f"other={self._node(other)}", "-f", f"query={LINKS[link]}")
            except Refused as stop:
                failed.append((link, other, stop.said))
        if failed:
            raise Unlinked(number, f"The issue https://github.com/{self.repo}/issues/{number} is there, but GitHub did not add everything:\n"
                           + "\n".join(f"- its {link} #{other}: {said}" for link, other, said in failed)
                           + "\nDo not open it a second time; running this command again does not add what is missing. Run this first, then go on:\n"
                           + "\n".join(f"  {self.by_hand(link, number, other)}" for link, other, _ in failed))
        return ""

    def by_hand(self, link: str, number: str, other: str) -> str:
        """The command that adds a parent or a blocker with any gh."""
        ids = (f'-f {name}="$(gh issue view {n} --repo {self.repo} --json id -q .id)"' for name, n in (("issue", number), ("other", other)))
        return f"gh api graphql {' '.join(ids)} -f query='{LINKS[link]}'"


# ── files ───────────────────────────────────────────────────────────────────


def slug(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def _entry(name: str) -> str:
    """How a `Blocked by:` line names a file: a brief by its number, a ticket by its id and its file."""
    return name[:2] if name[:2].isdigit() else f"{re.match(r'IMPL-[A-Z]+(?:-[A-Z]+)?|TICKET-[0-9]+', name)[0]} ({name}.md)"


class Local:
    """<tracker>/<feature>/map.md and issues/*.md; an id is a file name without .md. A line at the end of a file is its comment."""

    private, host, repo = True, "", ""
    events = re.compile(r"(?m)^(?:(?:handed-off|done|branch):|## Handoff\b).*$")

    def __init__(self, folder: Path, feature: str):
        self.dir, self.feature = folder, feature

    def _path(self, name: str) -> Path:
        return self.dir / "map.md" if name == "map" else self.dir / "issues" / f"{name}.md"

    def _parts(self, name: str) -> tuple[str, str, str]:
        """The title line, the header lines and the rest of the file."""
        return self._split(self._path(name).read_text(encoding="utf-8"))

    @staticmethod
    def _split(text: str) -> tuple[str, str, str]:
        title, header, rest = (text + "\n\n").split("\n\n", 2)
        return title, header, rest.rstrip()

    @contextmanager
    def mutation(self, said: str) -> Iterator[None]:
        """Keep ownership checks and writes under the same feature lock."""
        import fcntl

        self.number(said)
        fd = os.open(self.dir, os.O_RDONLY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            yield
        finally:
            os.close(fd)

    def number(self, said: str) -> str:
        said = said.removesuffix(".md")
        names = [p.stem for p in sorted(self.dir.glob("issues/*.md"))] + ["map"] * (self.dir / "map.md").is_file()
        found = [n for n in names if n == said] or [n for n in names if n.startswith(f"{said}-")]
        if len(found) != 1:
            sys.exit(f"`{said}` is {'more than one file' if found else 'no file'} in {self.dir}/issues. The files are: {', '.join(names) or 'none'}.")
        return found[0]

    def _state(self, name: str) -> str:
        found = re.search(r"(?m)^Status:[ \t]*(\S+)", self._parts(name)[1]) if self._path(name).is_file() else None
        return found[1] if found else "open"

    def issue(self, said: str) -> dict:
        name = self.number(said)
        text = self._path(name).read_text(encoding="utf-8")
        title, header, rest = self._split(text)
        said_later = [(_seconds(line), line) for line in self.events.findall(rest if name not in ("map", "_feature") else text)]
        if name == "map":
            text = re.split(r"(?m)^(?=## Handoff\b)", text)[0]
        fields = dict(re.findall(r"(?m)^([A-Z][\w -]*):[ \t]*(.*)$", header)) if name not in ("map", "_feature") else {}
        blockers = [m[1] or self.number(m[2]) for m in re.finditer(r"\(([^()]+)\.md\)|(?<![\w-])(\d\d)\b", fields.get("Blocked by", ""))]
        found = re.search(r"(?m)^Status:[ \t]*(\S+)", header)
        state = found[1] if found else "open"
        labels = {"claimed"} if state == "claimed" else {"wayfinder:map"} if name == "map" else set()
        if re.match(r"\d\d(-|$)", name):
            labels.add(f"wayfinder:{fields.get('Type', '')}")
        claims = [(_seconds(fields["Claimed-by"]), f"claimed-by: {fields['Claimed-by']}")] if "Claimed-by" in fields else []
        after = fields.get("Claimed-after", "")
        if claims and after.isdecimal():
            # The header holds only the latest claim. Insert it where it was
            # written so an older handoff cannot release it in the same second.
            position = int(after)
            comments = said_later[:position] + claims + said_later[position:]
        else:
            comments = sorted(claims + said_later, key=lambda c: c[0])
        return {"id": name, "ref": name, "title": title.removeprefix("# "), "url": str(self._path(name)), "link": f"issues/{name}.md",
                "body": text.partition("\n\n")[2], "open": state in ("open", "claimed"),
                "dropped": state == "out-of-scope", "labels": labels,
                "parent": "map" if self.is_map() else "_feature",
                "blockers": blockers, "waits": [(b, s) for b in blockers if (s := self._ended(b)) != "COMPLETED"],
                "comments": comments}

    def _ended(self, name: str) -> str:
        return {"done": "COMPLETED", "resolved": "COMPLETED", "out-of-scope": "NOT_PLANNED"}.get(self._state(name), "OPEN")

    def items(self) -> list[dict]:
        return [self.issue(p.stem) for p in sorted(self.dir.glob("issues/*.md")) if p.stem != "_feature"]

    def children(self, _name: str) -> list[dict]:
        return self.items()

    def waiting_for(self, issue: dict) -> list[str]:
        return [f"{i['ref']} {i['title']}" for i in self.items() if i["open"] and issue["id"] in i["blockers"]]

    def is_map(self) -> bool:
        """map.md can hold nothing but handoffs; then it is no map yet."""
        path = self.dir / "map.md"
        return path.is_file() and bool(re.search(r"(?m)^phase:", re.split(r"(?m)^## Handoff\b", path.read_text(encoding="utf-8"))[0]))

    def _write(self, path: Path, text: str, new: bool = False) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        text = text.rstrip() + "\n"
        if new or not path.exists():
            with path.open("x" if new else "w", encoding="utf-8") as file:
                file.write(text)
            return
        # Readers such as `next` can see the old or new file without taking
        # the lock. Replacing the file keeps them from seeing a partial write.
        mode = S_IMODE(path.stat().st_mode)
        with NamedTemporaryFile(dir=path.parent, encoding="utf-8", mode="w", delete=False) as file:
            temp = Path(file.name)
            try:
                file.write(text)
                file.close()
                temp.chmod(mode)
                temp.replace(path)
            finally:
                temp.unlink(missing_ok=True)

    def create(self, kind: str, title: str, body: str, parent: str = "", blockers: tuple[str, ...] | list[str] = ()) -> str:
        if kind == "map":
            self.to_map("", title, body)
            return "map"
        short = slug(title.removeprefix(f"[{self.feature}] ").removeprefix(f"{kind} — "))
        files = ", ".join(map(_entry, blockers)) or "none"
        if kind in BRIEFS:
            header = f"Status: open\nType: {kind}\nBlocked by: {files}"
        elif kind == "ticket":
            header = f"Status: open\nParent: {parent}" + (f"\nBlocked by: {files}" if blockers else "")
        else:
            header = f"Parent: _feature\nBlocked by: {files}\nLabels: ready-for-agent"
        text = f"# {title}\n\n{body}" if kind == "feature" else f"# {title}\n\n{header}\n\n{body}"
        if kind == "feature":
            name = "_feature"
        elif kind == "ticket" or kind in BRIEFS:
            start = "TICKET-" if kind == "ticket" else ""
            used = [int(p.stem[len(start):][:2]) for p in self.dir.glob(f"issues/{start}[0-9][0-9]*.md")]
            name = f"{start}{max(used, default=0) + 1:02}{short and '-' + short}"
        else:
            name = f"{kind}{short and '-' + short}"
        self._write(self._path(name), text, new=True)  # never over a file another session made meanwhile
        return name

    def to_map(self, _name: str, title: str, body: str) -> None:
        path = self.dir / "map.md"
        handoffs = re.split(r"(?m)^(?=## Handoff\b)", path.read_text(encoding="utf-8"), maxsplit=1)[1:] if path.is_file() else []
        self._write(path, "\n\n".join([f"# {title}", body.strip(), *handoffs]))

    def set_body(self, name: str, body: str) -> None:
        self.to_map(name, self._parts(name)[0].removeprefix("# "), body)

    def comment(self, name: str, text: str) -> None:
        path = self._path(name)
        self._write(path, f"{path.read_text(encoding='utf-8').rstrip() if path.is_file() else '# ' + self.feature}\n\n{text}")

    def _mark(self, name: str, state: str, claim: str = "") -> None:
        title, header, rest = self._parts(name)
        lines = [f"Status: {state}"] + [f"Claimed-by: {claim}"] * bool(claim)
        lines += [x for x in header.splitlines() if not x.startswith("Status:") and not (claim and x.startswith(("Claimed-by:", "Claimed-after:")))]
        if claim:
            lines.append(f"Claimed-after: {len(self.events.findall(rest))}")
        self._write(self._path(name), "\n\n".join([title, "\n".join(lines), rest]))

    def claim(self, name: str, claim: str) -> None:
        self._mark(name, "claimed", claim)

    def lost(self, _name: str, _me: str) -> None:
        """The other session's line has replaced this one's."""

    def close(self, issue: dict, text: str, how: str = "done") -> None:
        self._mark(issue["id"], how)
        if f"\n{text}\n" not in f"\n{issue['body']}\n":
            self.comment(issue["id"], f"## Answer\n\n{text}" if how == "resolved" else text)

    def unclaim(self, _issue: dict) -> None:
        """A finished file has another status, so no claim is left on it."""

    def add_blocker(self, name: str, blocker: str) -> None:
        with self.mutation(name):
            self._add_blocker(name, blocker)

    def _add_blocker(self, name: str, blocker: str) -> None:
        title, header, rest = self._parts(name)
        entry = _entry(blocker)
        header = re.sub(r"(?m)^Blocked by:[ \t]*(.*)$", lambda m: f"Blocked by: {entry if m[1] == 'none' else m[1] + ', ' + entry}", header)
        self._write(self._path(name), "\n\n".join([title, header, rest]))
