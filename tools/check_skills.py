#!/usr/bin/env python3
"""Static check for SKILL.md files (skill design, ARD-K).

usage: check_skills.py [SKILL_DIR ...]     (default: every skill in skills/, import-skills/ and personal-skills/)

Checks each SKILL.md, and every other top-level `.md` file beside it (method files, standards;
these need no frontmatter), for:
  frontmatter  YAML parses; `name` equals the directory name; `description` is set and starts with
               "Use when"; the skills in REFERENCE_ONLY start with "Not an entry skill" instead (SKILL.md only)
  skill-ref    every `/name` in backticks names a skill that exists
  link         every relative markdown link resolves to a file; when that file is markdown in the skill's folder,
               its `#fragment` is a heading or an `<a id>` of the file
  repo-path    every `skills/...`, `import-skills/...`, `personal-skills/...`, `tools/...` path in backticks exists
  plugin-path  every `${CLAUDE_PLUGIN_ROOT}/...` path exists in the plugin the file ships in: the repo root for
               skills/, and their own folder for import-skills/ and personal-skills/ (skill-factory ARD-I).
               From skills/ no path goes into import-skills/ or personal-skills/: those are other plugins
  escape       no relative link leaves the skill's folder: Claude Code copies a plugin into its cache, so a
               path to another skill or repo file is written `${CLAUDE_PLUGIN_ROOT}/...` (install-and-uninstall
               DSGN-A of walter-worker)
  import       a skill in import-skills/ has `source_author`, `imported` (the date), `source_url` (a GitHub file at a full commit sha,
               so tools/update_imported_skills.py can compare it), the author's LICENSE file, and the sections
               `## When to Use` and `## When NOT to Use` (skill-builder ARD-P);
               a skill elsewhere has no `source_author` other than this repo's owner
  conflict     no conflict mark that `git` or `update_imported_skills.py merge` left
  home-path    no `/home/<user>/` or `/Users/<user>/` path (the repo is public)
  retired      no name of a skill that no longer exists, outside history sections
  spec         every skill has a `Spec:` line that names an existing design
  readme       README.md lists every skill and nothing else (only when no SKILL_DIR is given)
  client       inventory matches the installed packages and handoffs use portable loading
  duplicate    no two skill folders have the same name (they install to one place)
Exit 0 when nothing is found.
"""
import re
import sys
from pathlib import Path
from urllib.parse import unquote

import yaml

from update_imported_skills import SOURCE

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills/spec-organize/tests"))
from checks.anchors import _ids as fragments_of  # noqa: E402  the headings and `<a id>` of a markdown text, as the spec checks read them
IMPORT_ROOT = "import-skills"  # skills by other authors (skill ARD-N)
OWNER = "cicidi"
SKILL_ROOTS = ("skills", IMPORT_ROOT, "personal-skills")
# Skills that live outside this repo: walter-worker skills and Claude Code built-ins.
EXTERNAL = {
    "commit", "dashboard", "feature", "init", "knowledge", "matt-code-review", "memory",
    "project", "status", "add-mcp-skill", "walter-worker-fix", "walter-worker-upgrade",
    "walter-worker-setup-in-project", "walter-worker-setup-graphify", "write-doc", "graphify",
    "code-review", "simplify", "loop", "schedule", "review", "security-review",
}
# Skills that are read, never started: their description starts with "Not an entry skill".
REFERENCE_ONLY = {"spec-organize", "spec-pipeline"}
SKILL_REF = re.compile(r"(?<![\w.~/:<-])/([a-z][a-z0-9-]*[a-z0-9])(?![\w/.-])")
LINK = re.compile(r"""\]\(\s*(?:<([^<>]+)>|([^)\s<]+))(?:\s+(?:"[^"]*"|'[^']*'))?\s*\)""")  # [x](a.md), (<a b.md>), (a.md "title")
REPO_PATH = re.compile(r"`((?:skills|import-skills|personal-skills|tools)/[^`\s*<>{}]+)`")
PLUGIN_PATH = re.compile(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^`\s*<>{}\"')]+)")
HOME_PATH = re.compile(r"/(?:home|Users)/[a-z][\w.-]*/")
README_ROW = re.compile(r"^\| \[[^\]]+\]\(((?:[a-z]+-)?skills/[a-z0-9-]+)/\)", re.M)
CONFLICT = re.compile(r"(<{7}|>{7}) ")
FENCE = re.compile(r"^(`{3,}|~{3,})(.*)")
# Sections that may name old skills on purpose (where a skill came from).
HISTORY_SECTIONS = {"sources", "provenance", "change log", "changelog", "history", "upstream notice"}
# A line that says where something came from may name an old skill or an old repo path. Its links must work.
PROVENANCE = re.compile(r"absorbed|restored from|upstream|inspired|renamed|merged|replac|formerly|source_", re.I)
# Old skill names that are also ordinary words in this repo.
GENERIC = {"initiative", "grilling", "skill"}
# `/name` examples that are URL routes, not skills.
NOT_SKILLS = {"settings"}


def skill_names():
    return {p.parent.name for r in SKILL_ROOTS for p in (ROOT / r).glob("*/SKILL.md")}


def retired_names(known):
    """Skill directories that existed in git history and are gone now."""
    import subprocess
    log = subprocess.run(["git", "-C", str(ROOT), "log", "--all", "--name-only", "--format="],
                         capture_output=True, text=True).stdout
    seen = set(re.findall(r"^[a-z-]+/([a-z0-9-]+)/SKILL\.md$", log, re.M))
    return seen - known - EXTERNAL - GENERIC


def body_lines(text):
    """Yield (line_no, line) outside fenced code blocks."""
    fence = ""  # the open block's marker; only a bare one of the same sign, as long or longer, closes it
    for no, line in enumerate(text.splitlines(), 1):
        mark = FENCE.match(line.strip())
        if fence:
            if mark and mark[1].startswith(fence) and not mark[2].strip():
                fence = ""
        elif mark and not (mark[1][0] == "`" and "`" in mark[2]):
            fence = mark[1]
        else:
            yield no, line


def check_frontmatter(path, text):
    if not text.startswith("---\n"):
        return [f"{path}:1 frontmatter: missing"]
    head = text[4:].split("\n---", 1)[0]
    try:
        meta = yaml.safe_load(head) or {}
    except yaml.YAMLError as e:
        return [f"{path}:1 frontmatter: YAML error: {e}".splitlines()[0]]
    if not isinstance(meta, dict):
        return [f"{path}:1 frontmatter: not a list of `key: value` lines"]
    out = []
    if meta.get("name") != path.parent.name:
        out.append(f"{path}:1 frontmatter: name {meta.get('name')!r} != directory {path.parent.name!r}")
    start = "Not an entry skill" if path.parent.name in REFERENCE_ONLY else "Use when"
    if not meta.get("description"):
        out.append(f"{path}:1 frontmatter: description missing")
    elif not str(meta["description"]).startswith(start):
        out.append(f"{path}:1 frontmatter: description does not start with {start!r} (CONVENTIONS.md, Description rules)")
    return out


def check_import(path, folder, text):
    """Another author's skill lives in import-skills/ with its source and licence (skill ARD-N)."""
    head = text[4:].split("\n---", 1)[0] if text.startswith("---\n") else ""
    try:
        meta = (yaml.safe_load(head) or {}).get("metadata")
    except (yaml.YAMLError, AttributeError):
        return []  # check_frontmatter reports it
    meta = meta if isinstance(meta, dict) else {}
    if folder.parent.name != IMPORT_ROOT:
        author = meta.get("source_author", OWNER)
        return [] if author == OWNER else [f"{path}:1 import: by {author}, so it belongs in {IMPORT_ROOT}/"]
    out = [f"{path}:1 import: metadata.{key} missing" for key in ("source_author", "source_url", "imported") if not meta.get(key)]
    if meta.get("source_url") and not SOURCE.fullmatch(str(meta["source_url"])):
        out.append(f"{path}:1 import: metadata.source_url does not name a GitHub file at a full commit sha")
    licence, own = folder / "LICENSE", ROOT / "LICENSE"
    body, text = text, licence.read_text(encoding="utf-8") if licence.is_file() else ""
    if not text.strip() or (own.is_file() and text == own.read_text(encoding="utf-8")):
        out.append(f"{path}:1 import: LICENSE missing (copy the author's licence file beside SKILL.md)")
    headings = {line.strip() for _, line in body_lines(body)}
    out += [f"{path}:1 import: no `{h}` section (CONVENTIONS.md, Body Structure)"
            for h in ("## When to Use", "## When NOT to Use") if h not in headings]
    return out


SPEC_LINE = re.compile(r"^Spec: `(?:\$\{CLAUDE_PLUGIN_ROOT\}/)?([^`\s]+)`", re.M)


def check_spec(path, folder, text):
    """A skill names its SDD spec, and that design draws the flow (skill-factory ARD-J)."""
    m = SPEC_LINE.search(text)
    if not m:
        # A skill written here needs the line; an imported one gets it with its first change.
        own = folder.is_relative_to(ROOT) and folder.parent.name in SKILL_ROOTS and folder.parent.name != IMPORT_ROOT
        return [f"{path}:1 spec: no `Spec:` line (CONVENTIONS.md, Spec)"] if own else []
    line = text.count("\n", 0, m.start()) + 1
    target = ROOT / m.group(1)
    if not target.is_file():
        return [f"{path}:{line} spec: {m.group(1)} does not exist"]
    if not re.search(r"^## Flow$", target.read_text(encoding="utf-8"), re.M):
        return [f"{path}:{line} spec: {m.group(1)} has no `## Flow` section"]
    return []


def dead_fragment(dest, frag, seen):
    """True when `frag` is no heading and no `<a id>` of the markdown file `dest`. `seen` keeps the files read."""
    if not frag or dest.suffix != ".md":
        return False
    if dest not in seen:
        seen[dest] = fragments_of(dest.read_text(encoding="utf-8", errors="replace"))
    return unquote(frag) not in seen[dest]


def check_body(path, text, known, retired_re):
    out = []
    seen = {}
    folder = (ROOT / path).parent.resolve()
    skill_dir = folder
    in_skill = folder.parent.name in SKILL_ROOTS and folder.parent.parent == ROOT.resolve()
    # A plugin rooted at the repo root always carries skills/, so the other two are rooted at their own folder.
    plugin_root = ROOT if folder.parent.name == "skills" else ROOT / folder.parent.name
    for no, line in enumerate(text.splitlines(), 1):
        for found in HOME_PATH.findall(line):
            out.append(f"{path}:{no} home-path: {found} is a path on one machine")
        if CONFLICT.match(line):
            out.append(f"{path}:{no} conflict: a merge conflict is not resolved")
    section = ""
    in_front = text.startswith("---\n")
    for no, line in body_lines(text):
        if in_front and no > 1 and line.strip() == "---":
            in_front = False
        if line.startswith("## "):
            section = line[3:].strip().lower()
        old_names = PROVENANCE.search(line)
        for name in [] if old_names else SKILL_REF.findall(line):
            if name not in known and name not in EXTERNAL and name not in NOT_SKILLS:
                out.append(f"{path}:{no} skill-ref: /{name} is not a known skill")
        trigger_item = in_front and line.lstrip().startswith("- ")
        if retired_re and not old_names and not trigger_item and section not in HISTORY_SECTIONS:
            for name in sorted(set(retired_re.findall(line))):
                out.append(f"{path}:{no} retired: {name} was a skill and no longer exists")
        for target in (a or b for a, b in LINK.findall(line)):
            if re.match(r"^(https?:|mailto:|~|/)", target):
                continue
            file, _, frag = target.partition("#")
            dest = ROOT / path.parent / file if file else ROOT / path  # `#fragment` alone: this file
            if not dest.exists():
                out.append(f"{path}:{no} link: {target} does not resolve")
            elif not dest.resolve().is_relative_to(skill_dir):
                if in_skill:
                    out.append(f"{path}:{no} escape: {target} leaves the skill folder; write ${{CLAUDE_PLUGIN_ROOT}}/...")
            elif dead_fragment(dest, frag, seen):
                out.append(f"{path}:{no} link: {target} does not resolve: {dest.name} has no heading or anchor `{frag}`")
        for rel in PLUGIN_PATH.findall(line):
            rel = rel.split("#", 1)[0].rstrip(".,;:")
            if plugin_root == ROOT and rel.split("/", 1)[0] in SKILL_ROOTS[1:]:
                out.append(f"{path}:{no} plugin-path: {rel} is in another plugin; name the skill instead")
            elif not (plugin_root / rel).exists():
                out.append(f"{path}:{no} plugin-path: {rel} does not exist under {plugin_root.relative_to(ROOT) or '.'}/")
        for rel in [] if old_names else REPO_PATH.findall(line):
            rel = rel.split("#", 1)[0].split(":", 1)[0].rstrip(".,)")
            if not (ROOT / rel).exists():
                out.append(f"{path}:{no} repo-path: {rel} does not exist")
    return out


def check_clients(files, table):
    """A package determines how a client finds sibling files and calls another skill."""
    rows = {}
    out = []
    for line in table.splitlines():
        if not line.startswith("| ") or line.startswith("| Skill |"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) != 6 or not all(cells) or cells[0] in rows:
            out.append(f"CLIENTS.md:1 client: incomplete or duplicate row {line}")
            continue
        rows[cells[0]] = cells[1]
    for path in files:
        name = path.parent.name
        package = {"skills": "S", "personal-skills": "P"}.get(
            path.parent.parent.name, {"humanizer": "H", "humanizer-zh": "Z"}.get(name, "M"))
        if rows.pop(name, None) != package:
            out.append(f"CLIENTS.md:1 client: expected {name} in {package}")
        if package == "S":
            body = path.read_text(encoding="utf-8")
            if "Client workflow and Offline" not in body or "call the skill tool" in body.lower():
                out.append(f"{path}:1 client: use portable loading and cite Client workflow and Offline")
    return out + [f"CLIENTS.md:1 client: unknown skill {name}" for name in sorted(rows)]


def main(argv):
    known = skill_names()
    retired = retired_names(known)
    retired_re = re.compile(r"(?<![\w/.-])(" + "|".join(sorted(retired, key=len, reverse=True))
                            + r")(?![\w-]|/(?![A-Z]))") if retired else None
    if argv:
        files = [Path(a).resolve() / "SKILL.md" for a in argv]
    else:
        files = sorted(p for r in SKILL_ROOTS for p in (ROOT / r).glob("*/SKILL.md"))
    findings = []
    if not argv:
        seen = {}
        for f in files:
            name = f.parent.name
            if name in seen:
                findings.append(f"{f.relative_to(ROOT)}:1 duplicate: {name} is also in {seen[name]}/")
            seen[name] = f.parent.parent.name
        clients = ROOT / "CLIENTS.md"
        findings += check_clients(files, clients.read_text(encoding="utf-8") if clients.is_file() else "")
        readme = ROOT / "README.md"
        listed = set(README_ROW.findall(readme.read_text(encoding="utf-8"))) if readme.is_file() else set()
        real = {f.parent.relative_to(ROOT).as_posix() for f in files}
        findings += [f"README.md:1 readme: {r} is not listed" for r in sorted(real - listed)]
        findings += [f"README.md:1 readme: {r} is listed but does not exist" for r in sorted(listed - real)]
    for f in files:
        if not f.is_file():
            findings.append(f"{f}:1 frontmatter: no SKILL.md")
            continue
        text = f.read_text(encoding="utf-8")
        rel = f.relative_to(ROOT) if f.is_relative_to(ROOT) else f
        findings += check_frontmatter(rel, text) + check_body(rel, text, known, retired_re)
        findings += check_import(rel, f.parent, text)
        findings += check_spec(rel, f.parent, text)
        for sib in sorted(f.parent.glob("*.md")):
            if sib.name != "SKILL.md":
                srel = sib.relative_to(ROOT) if sib.is_relative_to(ROOT) else sib
                findings += check_body(srel, sib.read_text(encoding="utf-8"), known, retired_re)
    print("\n".join(findings))
    print(f"# skills: {len(files)}  findings: {len(findings)}")
    return 1 if findings else 0


if __name__ == "__main__":
    import cli_help

    cli_help.show(__doc__)
    sys.exit(main(sys.argv[1:]))
