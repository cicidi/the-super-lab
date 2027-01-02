#!/usr/bin/env python3
"""List old, uncited files under raw/ and research/ as candidates for a cleanup (spec-cleanup DSGN-A).

usage: spec_cleanup_scan.py [REPO] [--tracker OWNER/REPO|FOLDER] [--issues FILE]

Reads only. The one thing it writes is the candidate list of each worktree:
docs/state/spec-cleanup/<date>-candidates.md. Nothing in a list takes effect until a
person confirms rows and runs spec_cleanup_apply.py in a terminal.
Without --tracker the tracker is the one spec-ticket works with (GitHub issues or local files).
--issues reads the open issues from a JSON file instead of asking GitHub (used by the tests).
"""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import html
import io
import json
import os
import re
import subprocess
import sys
import unicodedata
from contextlib import redirect_stdout
from datetime import datetime
from pathlib import Path, PurePosixPath
from urllib.parse import unquote

MAX_AGE_DAYS = 90  # DSGN-C
PARTIAL_MIN_LINES = 200  # DSGN-F
STATE = "docs/state/spec-cleanup"
ZONES = ("raw", "research")
ASSETS = {".css", ".js", ".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".ico", ".woff", ".woff2", ".ttf", ".map"}
PAGES = {".html", ".htm"}
PROSE = {".md", ".markdown", ".txt", ".rst", ".org", ".csv", ".log"}  # to be read even when the encoding is unknown
# Ignored folders and files that hold no notes of ours; never applied to a committed file. A live worktree is
# searched on its own; what is left of an old one is a stale copy.
SKIP = re.compile(r"(?:^|/)(?:\.git|\.worktrees|\.claude/worktrees|node_modules|\.?venv|site-packages|__pycache__|\.[a-z]+_cache|\.env[^/]*)(?:/|$)")
# Characters that end a path inside prose, a table, a link or a quote.
STOP = set(" \t\r\n()<>[]{}\"'`|*,;:!?#=，。、；：！？（）《》「」“”‘’【】")

WHOLE, PART, DUP, MOVE, MAYBE = "整份可删", "部分清理", "重复", "先搬再清", "可能被引用"
COLUMNS = ("类别", "路径", "大小", "最后改动", "为什么", "引用", "引用校验", "提到它的那句话", "建议", "保留", "校验和", "内容已读", "确认")
NO_TRACKER = "没有查 tracker"
NO_FOLDER = "还没有这个文件夹"
ALSO = "；另加 "  # before the folder of local tickets that was read next to GitHub
OWN = "spec-cleanup"
OWN_LABEL = f"feature:{OWN}"  # this feature's own issues name the candidates; that is no reason to keep them


def git(cwd: Path, *args: str) -> str:
    out = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, check=True)
    return out.stdout.decode("utf-8", "replace")


def worktrees(repo: Path) -> list[Path]:
    """Every checkout of the repo; the first one is the main checkout."""
    found = [Path(line[9:]) for line in git(repo, "worktree", "list", "--porcelain").splitlines()
             if line.startswith("worktree ")]
    return [p for p in found if (p / ".git").exists()]


def zone_of(rel: str) -> str | None:
    """`docs/features/.../raw` for a path inside a raw/ or research/ folder of a feature, else None.

    A feature that is itself called `raw` or `research` sits right under a `features/`
    folder; that folder holds its specs and is not a zone."""
    parts = PurePosixPath(rel).parts
    if parts[:2] != ("docs", "features"):
        return None
    for i in range(2, len(parts) - 1):
        if parts[i] in ZONES and parts[i - 1] != "features":
            return "/".join(parts[: i + 1])
    return None


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def readings(path: Path) -> list[str]:
    """The text of a file; several readings when the encoding is unclear, none for a binary file."""
    link = [os.readlink(path)] if path.is_symlink() else []  # a link cites what it points at
    try:
        data = path.read_bytes()
    except OSError:
        return link
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return link + [data.decode("utf-16", "replace")]
    if b"\0" in data[:8192]:
        candidates = []
        for code in ("utf-16-le", "utf-16-be"):
            start = data[:8192].decode(code, "replace")
            if sum(c.isprintable() and c != "\ufffd" or c in "\r\n\t" for c in start) > 0.95 * len(start):
                candidates.append(data.decode(code, "replace"))
        return link + candidates
    try:
        return link + [data.decode("utf-8")]
    except UnicodeDecodeError:
        # GB18030, or UTF-8 with a damaged byte, which can look like it.
        return link + [data.decode("gb18030", "replace"), data.decode("utf-8", "replace")]


def read_text(path: Path) -> str | None:
    return "\n".join(readings(path)[:2]) or None if path.is_symlink() else next(iter(readings(path)), None)


def norm(text: str) -> str:
    """Names are compared in lower case, with accents as one character (macOS splits them)."""
    return unicodedata.normalize("NFC", text.lower())


def lines_of(path: Path) -> list[str] | None:
    """The lines as an editor counts them, each with its line end; None when the file is not UTF-8."""
    try:
        lines = path.read_bytes().decode("utf-8").split("\n")
    except UnicodeDecodeError:
        return None
    return [line + "\n" for line in lines[:-1]] + ([lines[-1]] if lines[-1] else [])


def protected(path: Path) -> bool:
    """Whether a line of the file opens a PROTECTED block: only a person may change what is in it (DSGN-C)."""
    return any(re.search(r"(?m)^\ufeff?\s*<!--\s*PROTECTED\b", text) for text in readings(path))  # a UTF-8 BOM keeps U+FEFF, which \s does not match


def is_prose(rel: str, path: Path) -> bool:
    """A text file an agent can read for conclusions. An exported page is not one (DSGN-G)."""
    suffix = PurePosixPath(rel).suffix.lower()
    return suffix in PROSE or suffix not in ASSETS | PAGES and read_text(path) is not None


# --- files of one checkout ----------------------------------------------------------------


class Checkout:
    def __init__(self, root: Path, main: bool):
        self.root, self.main = root, main
        self.tracked = {p for p in git(root, "ls-files", "-z").split("\0") if p}
        self.changed = {p for p in git(root, "diff", "HEAD", "--name-only", "-z").split("\0") if p}
        self.files: dict[str, Path] = {}
        self.odd: list[str] = []
        for folder, dirs, names in os.walk(root / "docs/features"):
            # A clone or a worktree inside raw/ is a repository of its own.
            dirs[:] = [d for d in dirs if not (Path(folder) / d).is_symlink() and not (Path(folder) / d / ".git").exists()]
            for name in names:
                path = Path(folder) / name
                rel = path.relative_to(root).as_posix()
                if zone_of(rel) and path.is_file() and not path.is_symlink():
                    try:
                        rel.encode()
                    except UnicodeEncodeError:
                        self.odd.append(repr(rel))  # the list could not name it
                        continue
                    self.files[rel] = path
        self._committed: dict[str, int] | None = None

    def mine(self, rel: str) -> bool:
        """A committed file is in every checkout; only the main one lists it (DSGN-B). None lists a protected one."""
        return (self.main or rel not in self.tracked) and not protected(self.files[rel])

    def time(self, rel: str) -> float:
        """Last change: the commit time of a committed file, else the modification time (DSGN-C)."""
        if rel not in self.tracked or rel in self.changed:
            return self.files[rel].stat().st_mtime
        if self._committed is None:
            self._committed, when = {}, 0
            wanted = [r for r in self.files if r in self.tracked]
            for field in git(self.root, "log", "--no-show-signature", "--format=%x01%ct", "--name-only", "-z", "--", *wanted).split("\0"):
                if field.startswith("\x01"):
                    when = int(field[1:])
                elif field:
                    # Git prefixes the first path after the timestamp with a newline.
                    self._committed.setdefault(field.removeprefix("\n"), when)
        return float(self._committed.get(rel, self.files[rel].stat().st_mtime))

    def site_of(self, rel: str) -> str | None:
        """The exported web page folder this file belongs to: the topmost folder below the zone
        that holds a page, with a style, script or picture somewhere in it (DSGN-D)."""
        zone = zone_of(rel)
        parts = PurePosixPath(rel).parts
        for i in range(len(PurePosixPath(zone).parts) + 1, len(parts)):
            folder = "/".join(parts[:i])
            if folder in self.sites:
                return folder
        return None

    @property
    def sites(self) -> set[str]:
        if not hasattr(self, "_sites"):
            pages = {str(PurePosixPath(r).parent) for r in self.files if PurePosixPath(r).suffix.lower() in PAGES}
            assets = [r for r in self.files if PurePosixPath(r).suffix.lower() in ASSETS]
            self._sites = {d for d in pages if zone_of(d + "/x") != d and any(a.startswith(d + "/") for a in assets)}
        return self._sites


# --- references ---------------------------------------------------------------------------


def spec_ticket():
    """The part of spec-ticket's script that knows the tracker and the offline setting. It works on the folder it is called in.
    None when this skill's folder was copied without the rest of the-super-lab."""
    tools = Path(__file__).resolve().parents[2] / "tools"
    sys.path.insert(0, str(tools))
    try:
        import sdd_tracker_store
    except ImportError:
        print(f"{tools} 里没有 spec-ticket 的脚本，不知道 tracker 是哪个，也不知道能不能联网；"
              "请运行装好的 the-super-lab 里的这个脚本；本地的 tracker 也可以用 --tracker <文件夹> 指定", file=sys.stderr)
        return None
    return sdd_tracker_store


def kept_here() -> Path:
    """Where walter-worker keeps tickets on this machine, also those of a GitHub tracker while gh is not logged in."""
    return spec_ticket().ww_folder.folder() / "tracker"


def github_allowed(checkouts: tuple[Path, ...]) -> bool:
    """Whether GitHub may be asked for work in these checkouts (CONVENTIONS.md, Offline). When not, why is said on stderr."""
    store, here = spec_ticket(), Path.cwd()
    try:
        for root in checkouts if store else ():
            os.chdir(root)
            if file := store.offline():
                print(f"{file} 里的 `offline:` 行不让这台机器联网，所以没有问 GitHub", file=sys.stderr)
                return False
    finally:
        os.chdir(here)
    return bool(store)


def tracker_name(repo: Path, asked_in: Path | None = None, beside_github: bool = False) -> str | None:
    """The tracker spec-ticket works with in this checkout (DSGN-D): owner/repo, or the folder of the local tickets.
    None when it cannot be reached or is not certain; why is said on stderr. `asked_in`: the checkout that is cleaned,
    when it is another one of the same repository; an `offline:` line there counts too. `beside_github`: this is a linked
    checkout and the main one is on GitHub, so the local tickets are read anyway."""
    store, here, said, project = spec_ticket(), Path.cwd(), io.StringIO(), os.environ.get("CLAUDE_PROJECT_DIR")
    if not store:
        return None
    try:
        os.chdir(asked_in or repo)
        offline = store.offline()
        os.chdir(repo)
        if offline and not store.offline():
            os.environ["CLAUDE_PROJECT_DIR"] = str(asked_in)  # offline() reads the files of this folder after those of the current one
            if not store.offline():
                sys.exit(f"The line `offline:` in {offline} keeps this machine offline, and {repo} says that it is not.")
        with redirect_stdout(said):
            found = store.open_tracker(OWN)
            # walter-worker does not read AGENTS.local.md yet and skips a line with text after the value. A line that it would have
            # taken before the place its answer comes from, and that names another tracker, was not read: then nothing is certain.
            asked = store.run("ww", "tracker", "resolve", "--project", str(repo))
            try:
                source = json.loads(asked.stdout).get("source")
            except (ValueError, AttributeError):
                source = None
            files = (*store.private_files(repo), Path.home() / ".claude/CLAUDE.md")
            files = files[:{"project-settings": 1, "project": 2, "settings": 2}.get(source, 3)]
            for file in files:
                try:
                    file.read_bytes()
                except (FileNotFoundError, NotADirectoryError):
                    pass
                except OSError as why:
                    sys.exit(f"A `tracker:` line may stand in a file that cannot be read: {why}")
            if any(re.search(r"(?m)^tracker:[ \t]*\S", store._COMMENT.sub("", store.without_fences(read_text(f) or ""))) for f in files):
                line = store._from_line(repo)
                if line["kind"] != ("github" if found.repo else "local") or found.repo and store.GitHub(line["repo"], "", "").repo != found.repo:
                    sys.exit(f"`ww tracker resolve` answers {found.repo or 'local files'}, but the first `tracker:` line of AGENTS.local.md, "
                             f"CLAUDE.local.md and ~/.claude/CLAUDE.md says {line['kind']} {line['repo']}. Name the right one with --tracker.")
        # Local files also stand in for a GitHub tracker that was refused or not found; then something is said about it.
        # Beside GitHub it is enough that no line names a tracker, when walter-worker, which could name one, is not installed.
        known = ("Warning: ", "`ww tracker resolve` gave no answer") if beside_github and asked.returncode == 127 else "Warning: "
        if not found.repo and any(not line.startswith(known) for line in said.getvalue().splitlines()):
            return None
        return found.repo or str(found.dir.parent)
    except SystemExit as why:
        said.write(f"{why}\n")
        return None
    finally:
        os.chdir(here)
        if project is None:
            os.environ.pop("CLAUDE_PROJECT_DIR", None)
        else:
            os.environ["CLAUDE_PROJECT_DIR"] = project
        print(said.getvalue(), end="", file=sys.stderr)


def local_issues(folder: Path) -> list[tuple[str, str]]:
    """[(name, text)] of the open tickets, briefs and maps of a local tracker, each a file that holds its comments.
    An OSError says that something in it cannot be read."""
    def stop(error: OSError):
        raise error
    texts = []
    for at, dirs, names in os.walk(folder, onerror=stop, followlinks=True):
        if Path(at) == folder:
            dirs[:] = [d for d in dirs if d != OWN]
        for path in [Path(at) / name for name in sorted(names)]:
            path.stat()  # a link that leads nowhere stands among the files, also when it stood for a folder
            if path.suffix != ".md":
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            if not re.search(r"(?m)^Status:[ \t]*(?:done|resolved|out-of-scope)\b", "".join(text.split("\n\n")[1:2])):
                texts.append((f"issue {path.relative_to(folder).as_posix()}", text))
    return texts


def load_issues(tracker: str | None, issues_file: Path | None, checkouts: tuple[Path, ...],
                may_lack: bool = False) -> tuple[list[tuple[str, str]], str] | None:
    """([(name, text of one open issue with its comments)], a line for the list); None when unreachable, and why is said on stderr.
    `checkouts`: an `offline:` line in one of them keeps GitHub from being asked. `may_lack`: walter-worker names this folder, so when it is not there, no ticket was made yet."""
    if issues_file:
        where = str(issues_file)
        try:
            items = json.loads(issues_file.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as why:
            print(f"读不了工单文件 {where}：{why}", file=sys.stderr)
            return None
        data = [i for i in items if i.get("state", "open").lower() == "open"]
    else:
        if not tracker:
            return None
        if os.path.isabs(tracker):
            folder = Path(tracker)
            try:
                if may_lack and folder.parent.is_dir() and not folder.is_symlink() and not folder.exists():
                    return [], f"{tracker}，读了 0 个没有关闭的 issue（{NO_FOLDER}）"
                found = local_issues(folder)
            except OSError as why:
                print(f"读不了本地的 tracker：{why}", file=sys.stderr)
                return None
            return found, f"{tracker}，读了 {len(found)} 个没有关闭的 issue"
        if not github_allowed(checkouts):
            return None
        try:
            pages = [json.loads(subprocess.run(
                ["gh", "api", "--paginate", "--slurp", f"repos/{tracker}/{what}"],
                capture_output=True, check=True, timeout=300).stdout)
                for what in ("issues?state=open&per_page=100", "issues/comments?per_page=100")]
        except (OSError, subprocess.SubprocessError, ValueError) as why:
            said = (getattr(why, "stderr", None) or b"").decode("utf-8", "replace").strip()
            print(f"gh 没有给出 {tracker} 的 issue：{said or why}", file=sys.stderr)
            return None
        data = [i for page in pages[0] for i in page]
        by_number: dict[int, list] = {}
        for comment in (c for page in pages[1] for c in page):
            by_number.setdefault(int(comment["issue_url"].rsplit("/", 1)[1]), []).append(comment)
        for issue in data:
            issue["comments"] = by_number.get(issue["number"], [])
        where = tracker
    data = [i for i in data if OWN_LABEL not in [label["name"] for label in i.get("labels") or []]]
    texts = [(f"issue #{i['number']}", "\n".join([i.get("title") or "", i.get("body") or ""]
              + [c.get("body") or "" for c in i.get("comments") or []])) for i in data]
    count, more = sum(len(i.get("comments") or []) for i in data), ""
    if not issues_file:
        folder = kept_here()
        try:
            if folder.is_symlink() or folder.exists():
                kept = local_issues(folder)
                texts, more = texts + kept, f"{ALSO}{folder} 里的 {len(kept)} 个"
        except OSError as why:
            print(f"读不了留在本地的工单：{why}", file=sys.stderr)
            return None
    return texts, f"{where}，读了 {len(data)} 个没有关闭的 issue、{count} 条评论{more}"


def citing_texts(checkouts: list[Checkout]) -> dict[str, list[tuple[str, str]]]:
    """{name: [(folder of the text, its content)]} of every text that can cite a file, issues excluded."""
    texts: dict[str, list[tuple[str, str]]] = {}
    seen: set[tuple[str, str]] = set()
    for co in checkouts:
        listed = git(co.root, "ls-files", "-z", "--cached", "--others", "--exclude-standard").split("\0")
        ignored = {p for p in git(co.root, "ls-files", "-z", "--others").split("\0") if not SKIP.search(p)}  # these notes cite material too
        for rel in sorted({p for p in listed if p} | ignored - {""}):
            if zone_of(rel) or rel.startswith(STATE + "/"):
                continue
            for text in readings(co.root / rel):
                key = (rel, hashlib.sha256(text.encode("utf-8", "replace")).hexdigest())
                if key not in seen:
                    seen.add(key)
                    texts.setdefault(rel, []).append((str(PurePosixPath(rel).parent), text))
    for entry in git(checkouts[0].root, "log", "--no-show-signature", "--all", "--format=%h%x00%B%x01").split("\x01"):
        commit, _, message = entry.strip().partition("\0")
        if commit:
            texts.setdefault(f"提交 {commit}", []).append((".", message))
    return texts


class Refs:
    """What cites each file: `sure[rel]` and `maybe[rel]` map a citing text to (sentences, parts, lines).

    `parts` is a set of anchors and line ranges; None in it means the whole file. `lines` is
    every line that cites it: a second citation in the same text is a change too. When a written name can mean several files, or may
    mean this one, it goes to `maybe`: a person then reads the sentence (DSGN-D)."""

    def __init__(self, checkouts: list[Checkout], issues: list[tuple[str, str]]):
        self.sure: dict[str, dict[str, tuple[list, set, set]]] = {}
        self.maybe: dict[str, dict[str, tuple[list, set, set]]] = {}
        self.real: dict[str, set[str]] = {}  # normalised name -> the files
        for rel in set().union(*(set(c.files) for c in checkouts)):
            self.real.setdefault(norm(rel), set()).add(rel)
        self.names: dict[str, set[str]] = {}
        for low in {norm(r) for c in checkouts for r in c.tracked} | set(self.real):
            self.names.setdefault(PurePosixPath(low).name, set()).add(low)
        self.below: dict[str, set[str]] = {}
        stems: dict[str, set[str]] = {}
        for low in self.real:
            zone = zone_of(low)
            for parent in PurePosixPath(low).parents:
                if str(parent) == zone:
                    break
                self.below.setdefault(str(parent), set()).add(low)
            plain = PurePosixPath(low).with_suffix("")
            if plain.name != PurePosixPath(low).name:
                stems.setdefault(plain.name, set()).add(str(plain))
        self.stem_files: dict[str, set[str]] = {}
        for low in self.real:
            self.stem_files.setdefault(str(PurePosixPath(low).with_suffix("")), set()).add(low)
        dirs: dict[str, set[str]] = {}
        for folder in self.below:
            dirs.setdefault(PurePosixPath(folder).name, set()).add(folder)
        texts = citing_texts(checkouts)
        for name, text in issues:
            texts.setdefault(name, []).append((".", text))
        names = sorted({PurePosixPath(low).name for low in self.real})
        for source, versions in texts.items():
            for folder, written in versions:
                folder = norm(folder)
                for text in self._spellings(written):
                    low = norm(text)
                    if len(low) != len(text):
                        text = low
                    self._patterns(source, text, low)
                    for name in names:
                        if name in low:
                            self._files(source, folder, text, low, name)
                    for name, folders in dirs.items():
                        if name in low:
                            self._folders(source, folder, text, low, name, folders)
                    for name, plain in stems.items():
                        if name in low:
                            self._stems(source, folder, text, low, name, plain)
        for co in checkouts:
            self._assets(co)

    def _spellings(self, text: str) -> set[str]:
        """The text as written, and with every way of writing a character as a code resolved."""
        text = unicodedata.normalize("NFC", text)
        plain = re.sub(r"(?:\\u[0-9a-fA-F]{4})+", lambda m: json.loads(f'"{m[0]}"'), text)  # JSON
        plain = re.sub(r"(?:\\[0-3][0-7]{2})+", lambda m: bytes(int(o, 8) for o in m[0][1:].split("\\")).decode("utf-8", "replace"), plain)  # git
        plain = html.unescape(unquote(plain))
        plain = re.sub(r"\\([!-/:-@\[-`{-~])", r"\1", plain).replace("\\", "/")
        found = {text, unicodedata.normalize("NFC", plain)}
        if any(" " in low for low in self.real) and re.search(r"\w\+\w", plain):
            found.add(plain.replace("+", " "))
        return found

    def _patterns(self, source, text, low) -> None:
        """`raw/shot-*.png`, `raw/{one,two}.md`: never certain. `raw/*` alone says nothing."""
        char = "[^" + re.escape("".join(STOP - {"*"})) + "]"
        for hit in re.finditer(r"(?<![a-z0-9])(?:raw|research)/(?:\{[^{}\s]*\}|" + char + ")+", low):
            if not re.search(r"[*{]", hit[0]) or not re.search(r"\w", hit[0].split("/", 1)[1]):
                continue
            forms = [hit[0].rstrip(".").replace("[", "[[]")]
            forms += [m[1] for m in [re.match(r"(.*\.[a-z0-9]+)[^\x00-\x7f]", forms[0])] if m]  # Chinese right after it
            while any(re.search(r"\{[^{}]*\}", f) for f in forms):
                forms = [f.replace(b[0], one, 1) for f in forms for b in [re.search(r"\{([^{}]*)\}", f)] if b for one in b[1].split(",")] \
                    + [f for f in forms if not re.search(r"\{[^{}]*\}", f)]
            for file in self.real:
                if any(fnmatch.fnmatchcase(file, "*/" + f) or fnmatch.fnmatchcase(file, "*/" + f.rstrip("/") + "/*") for f in forms):
                    self._add(False, file, source, text, hit.start(), None)

    @staticmethod
    def _hits(low: str, name: str, file: bool = False):
        """Where the name stands on its own, not as a piece of a longer name."""
        def joins(char: str, beyond: str) -> bool:
            # `_note.md_` is emphasis; `my_note.md` is another name.
            return char.isascii() and (char.isalnum() or char == "-" or char == "_" and beyond.isascii() and beyond.isalnum())
        for hit in re.finditer(re.escape(name), low):
            at, end = hit.span()
            if low[at - 2:at] == "</" and low[end:end + 1] == ">":
                continue  # an HTML tag
            if at and (joins(low[at - 1], low[at - 2:at - 1]) or low[at - 1] == "."):
                continue
            if end < len(low) and joins(low[end], low[end + 1:end + 2]) and not (file and low[end] == "-"):  # `note.md-based`
                continue
            yield at, end

    @staticmethod
    def _token(low: str, at: int, end: int) -> str:
        start = at
        while start and low[start - 1] not in STOP:
            start -= 1
        return low[start:end]

    @staticmethod
    def _line(text: str, at: int) -> tuple[str, int]:
        start, end = text.rfind("\n", 0, at) + 1, text.find("\n", at)
        return text[start:end if end != -1 else len(text)], at - start

    @staticmethod
    def _match(token: str, folder: str, known: set[str]) -> tuple[set[str], bool]:
        """(the known paths a written path can mean, whether that is certain)."""
        if "docs/features/" in token:  # absolute path, URL, or path from the repo root
            token = token[token.rindex("docs/features/"):]
            if os.path.normpath(token) in known:
                return {os.path.normpath(token)}, True
        elif folder != ".":
            exact = os.path.normpath(os.path.join(folder, token))
            if exact in known:
                return {exact}, True  # relative to the text itself
        tail = os.path.normpath(token).lstrip("/")
        while tail.startswith("../"):
            tail = tail[3:]
        # A space inside a folder name cuts the token short, so such a character may stand before it too.
        found = {k for k in known if k == tail or k.endswith(tail) and (k[-len(tail) - 1] == "/" or k[-len(tail) - 1] in STOP)}
        return found, len(found) == 1 and "/" in tail  # `"$ROOT"/notes/` says no more than `notes/`

    def _path(self, token: str, folder: str, known: set[str]) -> tuple[set[str], bool]:
        """(the paths a written path can mean, whether that is certain)."""
        zone = re.search(r"(?<![a-z0-9])(?:raw|research)/", token)
        # Chinese can stand right before a path, without a space.
        for part in (token, token.lstrip("_~"), re.search(r"[\x21-\x7e]*$", token)[0], token[zone.start():] if zone else ""):
            found, sure = self._match(part, folder, known) if part else (set(), False)
            if found:
                return found, sure
        # A path to a raw/ or research/ folder that is not there (the feature got a new name): any may be meant.
        # Any other path that fits none of them is about something else.
        return (known if zone else set()), False

    def _add(self, sure: bool, low: str, source: str, text: str, at: int, part) -> None:
        line, at = self._line(text, at)
        for rel in self.real.get(low, ()):
            into = (self.sure if sure else self.maybe).setdefault(rel, {})
            sentences, parts, lines = into.get(source) or ([], set(), set())
            if line.strip() not in lines:
                sentences = sentences + [line[max(0, at - 60):at + 60].strip()]
            into[source] = (sentences, parts | {part}, lines | {line.strip()})

    def _files(self, source, folder, text, low, name) -> None:
        same_name = self.names[name]
        for at, end in self._hits(low, name, file=True):
            token = self._token(low, at, end)
            if len(same_name) == 1 or "/" not in token:
                meant, sure = same_name, len(same_name) == 1
            else:
                meant, sure = self._path(token, folder, same_name)
            where, after = None, low[end:end + 200]
            part = re.match(r"#l?(\d+)(?:-l?(\d+))?(?![\w-])|:(\d+)(?:-(\d+))?\b|#([^\s)>\]\"'`|]+)", after)
            # Another number or anchor in the same sentence may name a second place: then the agent fills in the lines.
            if part and not re.search(r"[\d#]", re.split(r"\n|。|\. ", low[end + part.end():end + part.end() + 400])[0]):
                first, last = part[1] or part[3], part[2] or part[4]
                where = (int(first), int(last or first)) if first else part[5]
            for one in meant:
                self._add(sure, one, source, text, at, where)

    def _folders(self, source, folder, text, low, name, folders) -> None:
        for at, end in self._hits(low, name):
            if re.match(r"\.[a-z0-9]", low[end:end + 2]):
                continue  # a file name
            token, slash = self._token(low, at, end), low[end:end + 1] == "/"
            if "/" in token:
                meant, sure = self._path(token, folder, folders)
            elif slash:
                meant, sure = folders, False
            else:
                continue  # an ordinary word
            stop = end + 1
            while slash and stop < len(low) and low[stop] not in STOP:
                stop += 1
            rest = low[end + 1:stop].strip("./_~") if slash else ""
            if rest and rest[0].isascii() and low[stop:stop + 1] != "*":
                # A path to something deeper, which has its own match. One that fits nothing here may mean the folder.
                rest = re.match(r"[\x21-\x7e]*", rest)[0].rstrip("./_~")
                if "/" not in token or any(p == f"{one}/{rest}" or p.startswith(f"{one}/{rest}/") for one in meant for p in self.below[one]):
                    continue
                sure = False
            for one in meant:
                for file in self.below[one]:
                    self._add(sure, file, source, text, at, None)

    def _stems(self, source, folder, text, low, name, plain) -> None:
        """A name written without its extension: `raw/2026-note`, `[[2026-note]]`. Never certain."""
        for at, end in self._hits(low, name):
            if re.match(r"\.(?!html?\b)[a-z0-9]", low[end:end + 6]):
                continue  # another file; `.html` can be its published page
            token = self._token(low, at, end)
            if "/" in token:
                meant = self._path(token, folder, plain)[0]
            elif low[at - 2:at] == "[[" or len(name) > 7 and re.search(r"[\d_-]", name):
                meant = plain
            else:
                continue  # an ordinary word
            for one in meant:
                for file in self.stem_files[one]:
                    self._add(False, file, source, text, at, None)

    def _assets(self, co: Checkout) -> None:
        """What a page uses stays as long as the page: the style, script or picture a link leads to; when it leads
        nowhere, one of that name in the same raw/ folder. A folder of pages goes as a whole, so what is in the
        page's own folder is left out here, and a name never reaches into another folder of pages (DSGN-D)."""
        assets: dict[str, dict[str, str]] = {}
        for rel in co.files:
            if PurePosixPath(rel).suffix.lower() in ASSETS:
                assets.setdefault(norm(PurePosixPath(rel).name), {})[norm(rel)] = rel
        used_by: dict[str, set[str]] = {}

        def named(rel: str) -> set[str]:
            if rel not in used_by:
                used_by[rel], folder = set(), norm(str(PurePosixPath(rel).parent))
                spellings = (spelling for text in readings(co.files[rel]) for spelling in self._spellings(text))
                for low in map(norm, spellings):
                    for name, group in assets.items():
                        for at, end in self._hits(low, name, file=True) if name in low else ():
                            to = os.path.normpath(os.path.join(folder, self._token(low, at, end)))
                            used_by[rel] |= {group[to]} if to in group else {
                                a for a in group.values() if zone_of(a) == zone_of(rel) and co.site_of(a) in (None, co.site_of(rel))}
            return used_by[rel]

        for page in co.files:
            if PurePosixPath(page).suffix.lower() not in PAGES:
                continue
            saved = str(PurePosixPath(page).with_suffix("")) + "_files/"  # how a browser saves a page
            used, todo = set(), [a for group in assets.values() for a in group.values() if a.startswith(saved)] + [page]
            while todo:
                one = todo.pop()
                if one not in used:
                    used.add(one)
                    if PurePosixPath(one).suffix.lower() in PAGES | {".css", ".js", ".svg"}:
                        todo += named(one)
            for one in used - {page}:
                if co.site_of(one) is None or co.site_of(one) != co.site_of(page):
                    self._add(True, norm(one), page, "网页用到它", 0, None)

    def mark(self, files) -> str:
        """A checksum of every reference to these files: who, how certain, which parts, each line. `无` without any."""
        found = sorted(f"{rel}|{kind}|{source}|{sorted(map(str, parts))}|{sorted(lines)}" for rel in files
                       for kind, into in (("sure", self.sure), ("maybe", self.maybe))
                       for source, (_, parts, lines) in into.get(rel, {}).items())
        return hashlib.sha256("\n".join(found).encode("utf-8", "replace")).hexdigest()[:16] if found else "无"


# --- classification -----------------------------------------------------------------------


def slug(title: str) -> str:
    return re.sub(r"\s", "-", re.sub(r"[^\w\s-]", "", title.strip().lower()))


def kept_lines(lines: list[str], parts: set) -> str:
    """`3-20, 41-60`: the sections the references point at; empty when one of them cannot be placed."""
    heads, fenced = [], ""
    for no, line in enumerate(lines, 1):
        fence = re.match(r"`{3,}|~{3,}", line)
        if fence and not fenced:
            fenced = fence[0]
        elif fence and fence[0].startswith(fenced) and not line[fence.end():].strip():
            fenced = ""
        match = None if fenced else re.match(r"(#{1,6})[ \t]+(\S.*)", line)
        if match:
            heads.append((no, len(match[1]), match[2]))

    def section(no: int) -> tuple[int, int]:
        at = max((i for i, h in enumerate(heads) if h[0] <= no), default=None)
        if at is None:
            return 1, (heads[0][0] - 1 if heads else len(lines))
        end = next((h[0] - 1 for h in heads[at + 1:] if h[1] <= heads[at][1]), len(lines))
        return heads[at][0], end

    ranges = []
    for part in parts:
        if isinstance(part, tuple) and 0 < part[0] <= part[1] <= len(lines):
            (first, one), (_, two) = section(part[0]), section(part[1])
            ranges.append((first, max(one, two)))
            continue
        same = [h[0] for h in heads if slug(h[2]) == part][:1] or [h[0] for h in heads if h[2].split()[0].lower() == part]
        if len(same) != 1:
            return ""
        ranges.append(section(same[0]))
    merged: list[list[int]] = []
    for first, last in sorted(ranges):
        if merged and first <= merged[-1][1] + 1:
            merged[-1][1] = max(merged[-1][1], last)
        else:
            merged.append([first, last])
    return ", ".join(f"{a}-{b}" for a, b in merged)


def folder_sum(files: dict[str, str]) -> str:
    """One checksum for a folder: of the sorted `checksum  path` lines of its files."""
    return hashlib.sha256("".join(f"{s}  {r}\n" for r, s in sorted(files.items())).encode()).hexdigest()


def cell_refs(refs: dict) -> str:
    return "；".join(sorted(refs)) or "无"


def cell_sentences(refs: dict, sure=()) -> str:
    """The certain citations first, then documents and commits, then pages: none of them may go unseen."""
    cells = []
    for name in sorted(refs, key=lambda s: (s not in sure, s.endswith((".html", ".htm")), s)):
        said = refs[name][0]
        cells.append(("确定 " if name in sure else "") + f"{name}：" + "".join(f"「{s}」" for s in said[:3])
                     + (f"还有 {len(said) - 3} 句" if len(said) > 3 else ""))
    return "；".join(cells[:8]) + (f"；还有 {len(cells) - 8} 处，见“引用”栏" if len(cells) > 8 else "")


def classify(co: Checkout, refs: Refs, now: datetime) -> tuple[list[dict], list[tuple[str, str]], dict[str, dict]]:
    """(rows, similar pairs, files of each folder row)."""
    rows, folder_files = [], {}

    def old(rel: str) -> bool:
        return now.timestamp() - co.time(rel) > MAX_AGE_DAYS * 86400

    def row(kind: str, rel: str, why: str, cited: dict, advice: str, keep="", check="", size=None, when=None, prose=None):
        path = co.root / rel
        prose = is_prose(rel, path) if prose is None else prose
        rows.append({
            "类别": kind, "路径": rel, "大小": f"{path.stat().st_size if size is None else size} B",
            "最后改动": datetime.fromtimestamp(when or co.time(rel)).strftime("%Y-%m-%d %H:%M:%S"),
            "为什么": why, "引用": cell_refs(cited), "引用校验": refs.mark(folder_files.get(rel, [rel])), "提到它的那句话": cell_sentences(cited, refs.sure.get(rel, ())), "建议": advice, "保留": keep,
            "校验和": check or sha(path), "内容已读": "" if prose else "不适用", "确认": ""})

    single = {}
    for rel in co.files:
        site = co.site_of(rel)
        if site:
            folder_files.setdefault(site, {})[rel] = ""
        else:
            single[rel] = co.files[rel]

    # Exported pages: the folder stays or goes as a whole (DSGN-D).
    for site, files in sorted(folder_files.items()):
        if not all(co.mine(r) and old(r) for r in files) or any(refs.sure.get(r) for r in files):
            continue
        for rel in files:
            files[rel] = sha(co.files[rel])
        cited: dict[str, tuple] = {}
        for r in files:
            for s, (sentences, _, _) in refs.maybe.get(r, {}).items():
                cited[s] = (list(dict.fromkeys(cited.get(s, ([],))[0] + sentences)),)
        row(MAYBE if cited else WHOLE, site, f"网页目录，{len(files)} 个文件都超过 {MAX_AGE_DAYS} 天"
            + ("，有一处写法分不清是不是指它" if cited else "，没有引用"), cited, "" if cited else "整个目录删除",
            check=folder_sum(files), size=sum(co.files[r].stat().st_size for r in files),
            when=max(co.time(r) for r in files), prose=any(is_prose(r, co.files[r]) for r in files))
    folder_files = {r["路径"]: folder_files[r["路径"]] for r in rows}

    # Identical files, whatever their age (DSGN-H).
    sums: dict[str, list[str]] = {}
    for rel, path in single.items():
        if path.stat().st_size:
            sums.setdefault(sha(path), []).append(rel)
    settled = set()
    for digest, same in sorted(sums.items()):
        if len(same) < 2:
            continue
        cited = [r for r in same if refs.sure.get(r) or refs.maybe.get(r)]
        # What git does not hold as it is now, is on this machine only.
        keep = max(cited or same, key=lambda r: (r in co.tracked and r not in co.changed, co.time(r), r))
        settled.add(keep)
        for rel in sorted(set(same) - set(cited) - {keep}):
            if co.mine(rel):
                settled.add(rel)
                row(DUP, rel, f"和 {keep} 内容完全相同", {}, f"删除，留 {keep}", keep=f"{keep}@{digest}")
                rows[-1]["内容已读"] = "不用读：内容和保留的那一份相同"

    for rel in sorted(set(single) - settled):
        if not co.mine(rel) or not old(rel):
            continue
        sure, maybe = refs.sure.get(rel, {}), refs.maybe.get(rel, {})
        if sure:
            lines = lines_of(single[rel]) if is_prose(rel, single[rel]) else None
            if lines is None or len(lines) <= PARTIAL_MIN_LINES:
                continue
            parts = set().union(*(v[1] for v in sure.values()), *(v[1] for v in maybe.values()))
            keep = "" if None in parts else kept_lines(lines, parts)
            if keep == f"1-{len(lines)}":
                continue
            row(PART, rel, f"超过 {MAX_AGE_DAYS} 天，{len(lines)} 行，有引用", {**maybe, **sure},
                f"保留第 {keep} 行，其余删除" if keep else "引用没有指明哪一节：agent 读引用它的那句话，填“保留”栏", keep=keep)
        elif maybe:
            row(MAYBE, rel, f"超过 {MAX_AGE_DAYS} 天，有一处写法分不清是不是指它", maybe, "")
        else:
            row(WHOLE, rel, f"超过 {MAX_AGE_DAYS} 天，没有引用", {}, "删除")

    # Nearly the same: for a person to look at, no advice (DSGN-H).
    similar, loose, named = [], {}, {}
    for rel in sorted(single):
        text = read_text(single[rel]) if is_prose(rel, single[rel]) else None
        if text and text.strip():
            loose.setdefault("".join(text.split()), []).append(rel)
            named.setdefault(PurePosixPath(rel).name, []).append(rel)
    for why, groups in (("去掉空白以后相同", loose), ("名字相同，内容不同", named)):
        for same in groups.values():
            if len({sha(single[r]) for r in same}) > 1:
                similar.append((why, "、".join(f"`{r}`" for r in same)))
    return rows, similar, folder_files


# --- the list -----------------------------------------------------------------------------


def table(rows: list[dict]) -> str:
    def cell(value: str) -> str:
        return " ".join(value.replace("\\", "\\\\").replace("|", "\\|").split())
    lines = ["| " + " | ".join(COLUMNS) + " |", "|" + "---|" * len(COLUMNS)]
    return "\n".join(lines + ["| " + " | ".join(cell(r[c]) for c in COLUMNS) + " |" for r in rows])


def render(root: Path, tracker: str | None, rows, similar, folder_files, now: datetime) -> str:
    sure, maybe = [r for r in rows if r["类别"] != MAYBE], [r for r in rows if r["类别"] == MAYBE]
    out = [
        "# 清理候选清单", "",
        f"- 生成时间：{now.strftime('%Y-%m-%d %H:%M:%S')}",
        f"- 工作目录：{root}",
        f"- tracker：{tracker or NO_TRACKER}", "",
        "这份清单 7 天内有效。在“确认”栏写上“确认”的行才会被处理，其余的一律不动。",
        "文本文件的“内容已读”栏空着时不会被删：先由 agent 按 `CLEANUP.md` 读过内容。",
        "确认以后，由你自己在终端里运行 `spec_cleanup_apply.py <这份清单>`。被 git 忽略的文件先移到回收目录，30 天后再删。", "",
        "## 候选", "", table(sure) if sure else "没有。", "",
        "## 可能被引用", "", "这些文件的名字在别处出现过，但分不清指的是不是它。脚本不给建议，由人看过那句话再定。", "",
        table(maybe) if maybe else "没有。", "",
        "## 网页目录里的文件", ""]
    for folder, files in folder_files.items():
        out += [f"### {folder}", ""] + [f"- `{s}` {r}" for r, s in sorted(files.items())] + [""]
    out += [] if folder_files else ["没有。", ""]
    out += ["## 相近", "", "只列出来给人看，不处理。", ""]
    out += [f"- {why}：{same}" for why, same in similar] or ["没有。"]
    return "\n".join(out) + "\n"


def scan(repo: Path, tracker: str | None = None, issues_file: Path | None = None) -> list[Path]:
    repo = Path(git(repo, "rev-parse", "--show-toplevel").strip())
    checkouts = [Checkout(p, i == 0) for i, p in enumerate(worktrees(repo))]
    main, by_hand = checkouts[0].root, tracker or issues_file
    name = tracker or (None if issues_file else tracker_name(main, repo))
    issues = load_issues(name, issues_file, (repo, main), may_lack=not tracker)
    # The issues are those of the main checkout's tracker. A linked checkout may name another one, whose issues nobody read.
    unread = False
    for co in checkouts[1:] if issues and not by_hand else ():
        own = tracker_name(co.root, beside_github=not os.path.isabs(name))
        if own not in (name, str(kept_here())):
            unread = True
            print(f"{co.root} 的 tracker 是 {own or '不能确定的'}，主工作目录的是 {name}，只读了后一个；"
                  "请用 --tracker 写明要查哪一个", file=sys.stderr)
    if unread:
        issues = None
    refs = Refs(checkouts, issues[0] if issues else [])
    now, written = datetime.now(), []
    for co in checkouts:
        rows, similar, folder_files = classify(co, refs, now)
        if co.odd:
            print(f"{co.root}  这些文件名不是 UTF-8，没有列进清单：{'、'.join(co.odd)}", file=sys.stderr)
        folder = co.root / STATE
        folder.mkdir(parents=True, exist_ok=True)
        # A second scan on one day must not replace a list that already has confirmations.
        target, n = folder / f"{now:%Y-%m-%d}-candidates.md", 2
        while target.exists():
            target, n = folder / f"{now:%Y-%m-%d}-{n}-candidates.md", n + 1
        target.write_text(render(co.root, issues and issues[1], rows, similar, folder_files, now), encoding="utf-8")
        written.append(target)
        print(f"{target}  候选 {len(rows)} 项")
        if subprocess.run(["git", "-C", str(co.root), "check-ignore", "-q", str(target)]).returncode:
            print(f"  注意：git 没有忽略 {STATE}/，不要提交这份清单", file=sys.stderr)
    if not issues:
        print(f"{NO_TRACKER}：这份清单只能看，不能用来删除", file=sys.stderr)
    return written


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("repo", nargs="?", type=Path, default=Path.cwd())
    parser.add_argument("--tracker", help="repo, or folder of local tickets, whose open issues count as references")
    parser.add_argument("--issues", type=Path, help="JSON file with the issues, instead of GitHub")
    args = parser.parse_args()
    scan(args.repo, args.tracker, args.issues)
    return 0


if __name__ == "__main__":
    sys.exit(main())
