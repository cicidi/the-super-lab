#!/usr/bin/env python3
"""Compare the skills in import-skills/ with the repositories they came from (skill-builder DSGN-F).

usage: update_imported_skills.py check [NAME ...]   which skills changed at the source since our version
       update_imported_skills.py diff NAME          what the source changed, and the commit it was read at
       update_imported_skills.py merge NAME SHA     merge the source's changes up to SHA into our copy
       update_imported_skills.py pin NAME SHA       record SHA as reviewed, taking none of its changes

`source_url` in each SKILL.md names the source file at one commit: the version our copy was last compared
with. `merge` and `pin` take the commit that `diff` printed, so nothing enters that nobody has read.
`merge` merges the body of SKILL.md and the files beside it. It leaves our frontmatter alone, and prints
what the source changed in its own frontmatter, its file list and its licence, to be carried over by hand.
Exit 0: nothing to do, or merged cleanly. 1: the source changed, or the merge left conflicts. 2: an error.
"""
import difflib
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
IMPORTS = ROOT / "import-skills"
SOURCE = re.compile(r"https://github\.com/([\w.-]+/[\w.-]+)/blob/([0-9a-f]{40})/([^\s\"']+)")
LICENCE = re.compile(r"(licen[sc]e|copying)([-.].*)?", re.I)


class Failure(Exception):
    pass


def clone_url(repo):
    return f"https://github.com/{repo}.git"


def git(*args, cwd=None):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    if r.returncode:
        raise Failure(f"git {args[0]}: {r.stderr.decode(errors='replace').strip()}")
    return r.stdout.decode("utf-8", errors="replace")


def split(text):
    """(frontmatter with its fences, body)"""
    if text.startswith("---\n") and "\n---\n" in text:
        head, body = text.split("\n---\n", 1)
        return head + "\n---\n", body
    return "", text


class Skill:
    """One imported skill, and its source at two commits: ours (`pin`) and `new`."""

    def __init__(self, name, tmp, new=None):
        self.name, self.dir = name, IMPORTS / name
        self.file = self.dir / "SKILL.md"
        if not self.file.is_file():
            raise Failure(f"no import-skills/{name}/SKILL.md")
        try:
            meta = (yaml.safe_load(split(self.file.read_text(encoding="utf-8"))[0].strip("-\n")) or {}).get("metadata")
        except yaml.YAMLError as e:
            raise Failure(f"frontmatter: {e}") from e
        m = SOURCE.fullmatch(str((meta or {}).get("source_url", "")))
        if not m:
            raise Failure("source_url does not name a file on GitHub at a full commit sha")
        self.repo, self.pin, path = m.groups()
        self.folder = path.rpartition("/")[0]
        self.git_dir = Path(tmp) / self.repo.replace("/", "__")
        if not self.git_dir.exists():
            git("init", "-q", "--bare", str(self.git_dir))
        url = clone_url(self.repo)
        self.new = new or git("ls-remote", url, "HEAD").split()[0]
        git("fetch", "-q", "--depth=1", url, self.pin, self.new, cwd=self.git_dir)
        self.old_files, self.new_files = self.files(self.pin), self.files(self.new)
        if "SKILL.md" not in self.old_files:
            raise Failure(f"{path} is not in {self.repo} at {self.pin[:12]}")
        # The files we keep a copy of. A file of ours that the source never had is not compared.
        self.ours = sorted(p.relative_to(self.dir).as_posix() for p in self.dir.rglob("*") if p.is_file())
        self.ours = [f for f in self.ours if f != "LICENSE" and f in self.old_files]

    def files(self, sha):
        """Files of the source's skill folder. At the root of a repository, only the top level."""
        if self.folder:
            out = git("ls-tree", "-r", "-z", "--name-only", f"{sha}:{self.folder}", cwd=self.git_dir) \
                if git("ls-tree", sha, self.folder, cwd=self.git_dir) else ""
        else:
            out = git("ls-tree", "-z", "--name-only", sha, cwd=self.git_dir)
        return set(out.split("\0")) - {""}  # -z: git quotes a name that is not ASCII otherwise

    def licence(self, sha):
        """The text of the source's licence files; empty when it has none."""
        top = git("ls-tree", "-z", "--name-only", sha, cwd=self.git_dir).split("\0")
        return "".join(git("show", f"{sha}:{f}", cwd=self.git_dir) for f in sorted(top) if LICENCE.fullmatch(f))

    def read(self, sha, file):
        path = f"{self.folder}/{file}" if self.folder else file
        return git("show", f"{sha}:{path}", cwd=self.git_dir)

    def changed(self):
        return [f for f in self.ours if f in self.new_files and self.read(self.pin, f) != self.read(self.new, f)]

    def by_hand(self):
        """What a merge does not do."""
        out = [f"removed at the source: {f}" for f in self.ours if f not in self.new_files]
        out += [f"new at the source: {f}" for f in sorted(self.new_files - self.old_files)]
        # Compared with our version of the source, so a reviewed change of the licence stays quiet after `pin`.
        old, new = self.licence(self.pin), self.licence(self.new)
        if not new and (old or out or self.changed()):
            out.append("licence: the source has no licence file, so its new text cannot be taken")
        elif new != old:
            out.append("licence: the source's licence file changed")
        return out

    def set_pin(self):
        text = self.file.read_text(encoding="utf-8")
        head, body = split(text)
        self.file.write_text(head.replace(f"/blob/{self.pin}/", f"/blob/{self.new}/") + body, encoding="utf-8")


def unified(old, new, name):
    return "".join(difflib.unified_diff(old.splitlines(True), new.splitlines(True), f"ours was/{name}", f"source now/{name}"))


def check(names, tmp):
    code = 0
    for name in names:
        try:
            s = Skill(name, tmp)
            what = [f"changed at the source: {f}" for f in s.changed()] + s.by_hand()
        except Failure as e:
            print(f"ERROR   {name}: {e}")
            code = 2
            continue
        print(f"{'CHANGED' if what else 'same   '} {name}  {s.repo}  {s.pin[:12]} -> {s.new[:12]}")
        for line in what:
            print(f"          {line}")
        if what:
            code = max(code, 1)
    return code


def diff(name, tmp):
    s = Skill(name, tmp)
    changed, hand = s.changed(), s.by_hand()
    for f in changed:
        print(unified(s.read(s.pin, f), s.read(s.new, f), f))
    for f in sorted(s.new_files - s.old_files):
        print(f"=== new at the source: {f}\n{s.read(s.new, f)}")
    print("\n".join(hand))
    print(f"# read at {s.new}")
    return 1 if changed or hand else 0


def merge(name, sha, tmp):
    s = Skill(name, tmp, sha)
    conflicts = 0
    for f in s.changed():
        old, new, target = s.read(s.pin, f), s.read(s.new, f), s.dir / f
        head, ours = "", target.read_text(encoding="utf-8")
        if f == "SKILL.md":
            head, ours = split(ours)
            (old_head, old), (new_head, new) = split(old), split(new)
            if old_head != new_head:
                print("frontmatter changed at the source; carry over by hand what applies:")
                print(unified(old_head, new_head, f))
        parts = []
        for label, text in (("ours", ours), ("base", old), ("source", new)):
            parts.append(Path(tmp) / label)
            parts[-1].write_text(text, encoding="utf-8")
        r = subprocess.run(["git", "merge-file", "-p", "-L", "ours", "-L", "our version of the source", "-L", "source now",
                            *map(str, parts)], capture_output=True)
        if not 0 <= r.returncode < 128:
            raise Failure(f"git merge-file {f}: {r.stderr.decode(errors='replace').strip()}")
        target.write_text(head + r.stdout.decode("utf-8"), encoding="utf-8")
        conflicts += r.returncode
        print(f"merged {f}" + (f", {r.returncode} conflicts to resolve" if r.returncode else ""))
    print("\n".join(s.by_hand()))
    s.set_pin()
    print(f"# {name} is now compared with {s.new}")
    return 1 if conflicts else 0


def pin(name, sha, tmp):
    s = Skill(name, tmp, sha)
    s.set_pin()
    print(f"# {name}: {s.pin[:12]} -> {s.new[:12]}, no text taken")
    return 0


def main(argv):
    with tempfile.TemporaryDirectory() as tmp:
        try:
            if argv[:1] == ["check"]:
                return check(argv[1:] or sorted(p.parent.name for p in IMPORTS.glob("*/SKILL.md")), tmp)
            if argv[:1] == ["diff"] and len(argv) == 2:
                return diff(argv[1], tmp)
            if argv[:1] in (["merge"], ["pin"]) and len(argv) == 3:
                if not re.fullmatch(r"[0-9a-f]{40}", argv[2]):
                    raise Failure("SHA must be the full 40-character commit that `diff` printed")
                return (merge if argv[0] == "merge" else pin)(argv[1], argv[2], tmp)
        except Failure as e:
            print(f"ERROR   {e}", file=sys.stderr)
            return 2
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    import cli_help

    cli_help.show(__doc__)
    sys.exit(main(sys.argv[1:]))
