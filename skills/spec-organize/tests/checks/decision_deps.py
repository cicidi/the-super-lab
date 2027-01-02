"""Decisions that rest on a decision that was struck or changed (ARD-DO).

The appendix entry of an ARD says which decisions it rests on: `**Depends on:** ARD-X, other-feature/ARD-Y`,
or 无. When one of those is struck, or differs from the version it is compared with (git HEAD), every
decision that rests on it, directly or through others, is named until its own entry records what was
decided: `**Dependency review:** ARD-X 2026-12-28 keep: <reason>`. All findings are reminders (NICE).
"""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from checks.decision_log import _DATE, _ID_CELL
from checks.frontmatter import Finding, _parse_frontmatter, without_fences

FEATURES = "docs/features"
# Decisions from this day on need the line; an older one may have it.
LINE_FROM = "2026-12-27"
_HEAD = re.compile(r"(?m)^(#{2,4})[ \t]+(?:~~)?(ARD-[A-Z]+)(?![-A-Za-z0-9])(?:~~)?[ \t—-]*(.*)$")
_DEPS = re.compile(r"(?m)^[ \t*-]*(?:依赖|Depends on)[ \t*]*[：:][ \t*]*(.*)$")
_OUTCOME = re.compile(r"(?m)^[ \t*-]*(?:依赖复核|Dependency review)[ \t*]*[：:][ \t*]*(.*)$")
_CHALLENGED = re.compile(r"(?m)^[ \t*-]*(?:复议|Challenged)[。.][ \t*]*.*$")  # a kept challenge is no change (ARD-EC)
_CHOICE = re.compile(r"(\d{4}-\d{2}-\d{2})[ \t]+(保留|改|作废|keep|change|drop)")
_REF = re.compile(r"(?:([a-z0-9][a-z0-9-]*)/)?(ARD-[A-Z]+)(?![-A-Za-z0-9])")
_ANCHOR = re.compile(r"(?m)^<a id=.*$")

Key = tuple[str, str]  # feature, id


@dataclass
class Decision:
    path: str
    date: str
    struck: bool
    replaced_by: list[Key]
    title: str = ""
    deps: list[Key] | None = None  # None: no dependency line
    deps_text: str = ""
    outcomes: list[tuple[set[Key], str, str, str]] = field(default_factory=list)  # decisions, date, choice, line
    content: str = ""  # what was decided and why, without the lines above


def _refs(text: str, feature: str) -> list[Key]:
    return [(f or feature, i) for f, i in _REF.findall(text)]


def _entries(text: str) -> dict[str, tuple[str, str]]:
    """id -> (title, body) of each appendix entry."""
    out = {}
    for m in _HEAD.finditer(text):
        body = re.split(rf"(?m)^#{{1,{len(m.group(1))}}}[ \t]+", text[m.end():], maxsplit=1)[0]
        out.setdefault(m.group(2), (m.group(3).strip(), body))
    return out


def read_decisions(texts: dict[str, str]) -> dict[Key, Decision]:
    """All decisions in the given decision-history files (path -> text)."""
    out: dict[Key, Decision] = {}
    for path, raw in texts.items():
        front = _parse_frontmatter(raw) or {}
        if front.get("type") != "decision-history":
            continue
        feature, text = front.get("feature", ""), without_fences(raw)
        log = re.search(r"(?ms)^## Decision Log[^\n]*\n(.*?)(?=^## |\Z)", text)
        entries = _entries(text)
        for line in log.group(1).splitlines() if log else []:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            found = _ID_CELL.fullmatch(cells[0])
            if not found or len(cells) < 3:
                continue
            struck, ident = bool(found.group(1)), found.group(2)
            title, body = entries.get(ident, ("", ""))
            date = _DATE.search(cells[1])
            choice = "|".join(cells[2:])
            one = Decision(path, date.group(0) if date else "", struck,
                           _refs(choice.rsplit("~~", 1)[-1], feature) if struck else [], title)
            deps = _DEPS.search(body)
            if deps:
                one.deps_text, one.deps = deps.group(1), _refs(deps.group(1), feature)
            for m in _OUTCOME.finditer(body):
                said = _CHOICE.search(m.group(1))
                if said:
                    named = set(_refs(m.group(1)[: said.start()], feature))
                    one.outcomes.append((named, said.group(1), said.group(2), m.group(1).strip()))
            rest = _ANCHOR.sub("", _CHALLENGED.sub("", _OUTCOME.sub("", _DEPS.sub("", body))))
            one.content = " ".join(f"{choice} {title} {rest}".split())
            out[(feature, ident)] = one
    return out


def dependency_findings(now: dict[Key, Decision], before: dict[Key, Decision]) -> list[Finding]:
    findings: list[Finding] = []
    dependents: dict[Key, list[Key]] = {}
    for key, one in now.items():
        name = _name(key, one)
        if one.deps is None:
            if not one.struck and one.date >= LINE_FROM:
                findings.append(Finding("decision_deps", one.path, f"{name} has no dependency line; write **Depends on:** with the decisions it rests on, or none", "nice"))
            continue
        if not one.deps and not re.fullmatch(r"(?:无|none)[。.]?", one.deps_text.strip(), re.IGNORECASE):
            findings.append(Finding("decision_deps", one.path, f"{name}: the dependency line names no decision and does not say none", "nice"))
        for dep in dict.fromkeys(one.deps):
            dependents.setdefault(dep, []).append(key)
            if dep not in now:
                findings.append(Finding("decision_deps", one.path, f"{name} depends on {_short(dep, key)}, which is in no Decision Log", "nice"))

    to_decide: dict[Key, list[str]] = {}
    roots: dict[Key, list[Key]] = {}
    for root, changed in now.items():
        old = before.get(root)
        if not changed.struck and (old is None or old.content == changed.content):
            continue
        since = max((now[r].date for r in changed.replaced_by if r in now), default="")
        seen, queue = {root}, [(root, k) for k in dependents.get(root, [])]
        while queue:
            via, key = queue.pop(0)
            one = now[key]
            # A struck decision answers for its own dependents.
            if key in seen or one.struck:
                continue
            seen.add(key)
            # Written together with the change, so written knowing it.
            if not changed.struck and key not in before:
                continue
            earlier = {line for *_, line in before[key].outcomes} if key in before and not changed.struck else set()
            choices = [c for named, date, c, line in one.outcomes if root in named and date >= since and line not in earlier]
            if not choices:
                path = "" if via == root else f"through {_short(via, key)} "
                how = "struck" if changed.struck else "changed since the last commit"
                to_decide.setdefault(key, []).append(f"depends {path}on {_short(root, key)}, which is {how}")
                roots.setdefault(key, []).append(root)
            elif choices[-1] in ("保留", "keep"):
                continue  # it stays as it was, so what rests on it is not touched
            queue += [(key, k) for k in dependents.get(key, [])]
    for key, reasons in to_decide.items():
        named = "、".join(_short(r, key) for r in roots[key])
        findings.append(Finding(
            "decision_deps", now[key].path,
            f"{_name(key, now[key])} {'; '.join(reasons)}. Decide keep, change or drop and write it in its "
            f"appendix entry: **Dependency review:** {named} <date> keep: <reason>", "nice"))
    return findings


def _name(key: Key, one: Decision) -> str:
    return f"{key[0]}/{key[1]}" + (f" ({one.title})" if one.title else "")


def _short(key: Key, seen_from: Key) -> str:
    return key[1] if key[0] == seen_from[0] else f"{key[0]}/{key[1]}"


class GitReadError(Exception):
    """git could not say what is in the repository, which is not the same as nothing being there."""


def _run(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, encoding="utf-8", errors="surrogateescape")


def _git(root: Path, *args: str) -> str | None:
    done = _run(root, *args)
    return done.stdout if done.returncode == 0 else None


def _printable(text: str) -> str:
    """Bytes that are no UTF-8 become what they become in a file read from disk."""
    return text.encode("utf-8", "surrogateescape").decode("utf-8", "replace")


def _read(root: Path, *args: str) -> str:
    try:
        done = _run(root, *args)
    except OSError as error:  # no git on this machine
        raise GitReadError(_printable(f"git {' '.join(args)}: {error}")) from error
    if done.returncode != 0:
        why = " ".join(done.stderr.split()) or f"exit code {done.returncode}"
        raise GitReadError(_printable(f"git {' '.join(args)} failed: {why}"))
    return done.stdout


def _no_commit_yet(root: Path) -> bool:
    """HEAD names a branch that does not exist yet. With a damaged branch or HEAD, git fails in another way."""
    try:
        return _run(root, "symbolic-ref", "-q", "HEAD").returncode == 0 and _run(root, "rev-parse", "-q", "--verify", "HEAD").returncode == 1
    except OSError:  # no git on this machine
        return False


def texts_in_git(root: Path, ref: str) -> dict[str, str]:
    """Every decision-history under docs/features at `ref`; an empty ref is the index.

    All of them or a GitReadError. HEAD before the first commit has none.
    """
    listing = ("ls-tree", "-r", "-z", "--name-only", ref, "--", FEATURES) if ref else ("ls-files", "-z", "--", FEATURES)
    try:
        names = _read(root, *listing).split("\0")
    except GitReadError:
        if ref == "HEAD" and _no_commit_yet(root):
            return {}
        raise
    return {n: _printable(_read(root, "show", f"{ref}:{n}")) for n in names if n.endswith(".md") and "/decision-history/" in n}


def _is_top(root: Path) -> bool:
    """`root` is the top of a git checkout."""
    try:
        return Path(_read(root, "rev-parse", "--show-toplevel").strip()).resolve() == root.resolve()
    except GitReadError:
        if (root / ".git").exists():
            raise
        return False


def _unread(error: GitReadError, effect: str) -> Finding:
    return Finding("decision_deps", FEATURES, f"{effect}, because git could not be read: {error}", "nice")


def _compared_with_head(root: Path, now: dict[Key, Decision]) -> list[Finding]:
    try:
        before = read_decisions(texts_in_git(root, "HEAD")) if _is_top(root) else {}
    except GitReadError as error:
        # Without a baseline no decision counts as changed; a struck one is found without it.
        return [_unread(error, "the decisions were not compared with the last commit"), *dependency_findings(now, {})]
    return dependency_findings(now, before)


def check_decision_deps(repo_root: Path) -> list[Finding]:
    """The files on disk, compared with HEAD when `repo_root` is the top of a git checkout."""
    texts = {
        str(p): p.read_text(encoding="utf-8", errors="replace")
        for p in sorted((repo_root / FEATURES).rglob("decision-history/*.md"))
        if "raw" not in p.relative_to(repo_root).parts and not p.name.startswith("._") and p.is_file()
    }
    return _compared_with_head(repo_root, read_decisions(texts))


def check_staged_decision_deps(repo_root: Path) -> list[Finding]:
    """The staged files compared with HEAD, for the commit-msg hook."""
    try:
        now = read_decisions(texts_in_git(repo_root, ""))
    except GitReadError as error:
        return [_unread(error, "the staged decisions were not checked")]
    return _compared_with_head(repo_root, now)
