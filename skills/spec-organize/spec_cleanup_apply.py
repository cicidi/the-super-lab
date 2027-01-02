#!/usr/bin/env python3
"""Carry out the confirmed rows of a cleanup list (spec-cleanup DSGN-J, DSGN-N). Run by a person, in a terminal.

usage: spec_cleanup_apply.py [LIST] [--repo REPO] [--dry-run] [--issues FILE]

Checks every confirmed row again, prints what will happen, and asks for the number of rows.
A git-ignored file moves to docs/state/spec-cleanup/trash/; a committed file goes through
`git rm`, uncommitted. Then it lists what has been in the trash for 30 days and asks again
before it deletes that for good. Without LIST it does only this second part.
There is no option that skips a question. Without a terminal it refuses.
--issues is for lists that were scanned with the same --issues file (the tests).
"""

from __future__ import annotations

import argparse
import errno
import fcntl
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from contextlib import suppress
from datetime import datetime
from pathlib import Path

sys.dont_write_bytecode = True  # the repository may be the one this script lies in, and a dry run adds nothing to it
sys.path.insert(0, str(Path(__file__).resolve().parent))
import spec_cleanup_scan as scan  # noqa: E402

LIST_DAYS = 7  # DSGN-I
TRASH_DAYS = 30  # DSGN-N
YES = {"确认", "yes", "y", "ok", "✓", "✅"}
BATCH = re.compile(r"(\d{4}-\d\d-\d\d)-\d{6}(?:-\d+)?")
FILTERED: dict[Path, dict[str, str]] = {}  # of each checkout in a dry run: {committed file: the git filter it goes through}


class Refused(Exception):
    """The whole list is refused."""


def parse(text: str) -> tuple[dict[str, str], list[dict], dict[str, dict[str, str]]]:
    """(header, rows, files of each folder row)."""
    header = dict(re.findall(r"(?m)^- (生成时间|工作目录|tracker)：(.*)$", text))
    rows, folders, folder = [], {}, None
    for line in text.splitlines():
        if line.startswith("| ") and not line.startswith("| 类别 |"):
            # One cell ends at a `|` that has no `\` before it.
            cells = [re.sub(r"\\(.)", r"\1", c.strip()) for c in re.findall(r"((?:\\.|[^|\\])*)\|", line.strip()[1:])]
            if len(cells) == len(scan.COLUMNS):
                rows.append(dict(zip(scan.COLUMNS, cells)))
            elif cells and cells[-1].lower() in YES:
                raise Refused(f"这一行的栏数不对，读不懂：{line[:80]}")
        elif line.startswith("### "):
            folder = folders.setdefault(line[4:].strip(), {})
        elif line.startswith("## "):
            folder = None
        elif folder is not None and (match := re.match(r"- `([0-9a-f]{64})` (.+)$", line)):
            folder[match[2]] = match[1]
    return header, rows, folders


def place_problem(root: Path, rel: str) -> str | None:
    """Why this path may not be touched, or None (DSGN-J, first check)."""
    if not rel or os.path.isabs(rel) or os.path.normpath(rel) != rel or rel.startswith(".."):
        return "路径不在范围内"
    path = root / rel
    if scan.zone_of(rel) is None or scan.zone_of(rel) == rel:
        return "路径不在范围内"
    if path.is_symlink():
        return "不是普通文件"
    if path.resolve() != root.resolve() / rel:
        return "路径不在范围内"
    if not path.exists():
        return "文件已经不在"
    return None


def keep_ranges(value: str, total: int) -> list[tuple[int, int]] | None:
    ranges = []
    for piece in re.split(r"[,，、]\s*", value.strip()):
        match = re.fullmatch(r"(\d+)\s*-\s*(\d+)", piece)
        if not match or not 0 < int(match[1]) <= int(match[2]) <= total:
            return None
        ranges.append((int(match[1]), int(match[2])))
    ranges.sort()
    return ranges if all(a[1] < b[0] for a, b in zip(ranges, ranges[1:])) else None


def row_problem(root: Path, row: dict, folders: dict, co: scan.Checkout, refs: scan.Refs) -> str | None:
    """Why a confirmed row is skipped, or None."""
    rel, kind = row["路径"], row["类别"]
    if kind not in (scan.WHOLE, scan.PART, scan.DUP, scan.MAYBE):
        return "“先搬再清”的内容要先搬进 spec" if kind == scan.MOVE else f"不认得的类别“{kind}”"
    problem = place_problem(root, rel)
    if problem:
        return problem
    path = root / rel
    if path.is_dir():
        if kind not in (scan.WHOLE, scan.MAYBE) or rel not in folders:
            return "不是普通文件"
        listed = folders[rel]
        there = {r for r in co.files if r.startswith(rel + "/")}
        on_disk = {p.relative_to(root).as_posix() for p in path.rglob("*") if p.is_symlink() or not p.is_dir()}
        if not listed or on_disk != set(listed) or there != set(listed):
            return "目录里的文件和清单上的不一样"
        if any(scan.sha(root / r) != s for r, s in listed.items()) or scan.folder_sum(listed) != row["校验和"]:
            return "扫描以后改过"
        if not row["内容已读"] or row["内容已读"] == "不适用" and any(scan.is_prose(r, root / r) for r in listed):
            return "“内容已读”栏是空的"
        files = sorted(listed)
    else:
        if not path.is_file():
            return "不是普通文件"
        if scan.sha(path) != row["校验和"]:
            return "扫描以后改过"
        if scan.is_prose(rel, path) and row["内容已读"] in ("", "不适用"):
            return "“内容已读”栏是空的"
        files = [rel]
    if any(scan.protected(root / r) for r in files):
        return "里面有 PROTECTED 块，只有人能解除保护"
    if any(r in co.changed for r in files):
        return "有没提交的改动"
    sure, maybe = ({s for r in files for s in found.get(r, {})} for found in (refs.sure, refs.maybe))
    if kind in (scan.WHOLE, scan.DUP) and sure | maybe or kind == scan.MAYBE and sure:
        return "已被引用：" + "；".join(sorted(sure or maybe)[:3])
    if refs.mark(files) != row["引用校验"]:
        return "引用和扫描时不一样了：" + "；".join(sorted(sure | maybe)[:3])
    if kind == scan.DUP:
        keep, _, digest = row["保留"].rpartition("@")
        if keep == rel or place_problem(root, keep) or not (root / keep).is_file() or scan.sha(root / keep) != digest \
                or digest != row["校验和"]:
            return "要保留的那一份不在了，或者改过"
    if kind == scan.PART:
        lines = scan.lines_of(path)
        if lines is None or not keep_ranges(row["保留"], len(lines)):
            return "“保留”栏要写行号，例如 3-20, 41-60"
    return None


def log(root: Path, line: str) -> None:
    target = root / scan.STATE / "log.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a", encoding="utf-8") as out:
        out.write(f"- {datetime.now():%Y-%m-%d %H:%M:%S} {line}\n")


def ask(question: str, count: int) -> bool:
    print(question, flush=True)
    return sys.stdin.readline().strip() == str(count)


def new_batch(root: Path) -> Path:
    base = root / scan.STATE / "trash" / f"{datetime.now():%Y-%m-%d-%H%M%S}"
    batch, n = base, 2
    while batch.exists():
        batch, n = base.with_name(f"{base.name}-{n}"), n + 1
    return batch


def to_trash(root: Path, batch: Path, rel: str, copy: bool = False) -> str:
    target = batch / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        raise OSError(f"回收目录里已经有 {target}")
    (shutil.copy2 if copy else shutil.move)(str(root / rel), str(target))
    return target.relative_to(root).as_posix()


def cut(root: Path, row: dict) -> None:
    """Keep the listed lines and say at the top what went (DSGN-F)."""
    path = root / row["路径"]
    lines = scan.lines_of(path)
    ranges = keep_ranges(row["保留"], len(lines))
    gone, at = [], 1
    for first, last in ranges + [(len(lines) + 1, len(lines) + 1)]:
        if at < first:
            gone.append(f"{at}-{first - 1}")
        at = last + 1
    note = f"> {datetime.now():%Y-%m-%d}：spec-cleanup 清掉了原来的第 {', '.join(gone)} 行，只留下被引用的部分。\n\n"
    body = "\n".join("".join(lines[a - 1:b]) for a, b in ranges)
    out = tempfile.NamedTemporaryFile(dir=path.parent, prefix=".spec-cleanup-", delete=False)
    part = Path(out.name)
    try:
        with out:
            out.write((note + body).encode("utf-8"))
        shutil.copymode(path, part)
        os.replace(part, path)
    except BaseException:
        part.unlink(missing_ok=True)
        raise


def drop_empty(root: Path, rel: str) -> None:
    """Folders the row left empty, up to raw/ or research/ itself."""
    zone, folder = root / scan.zone_of(rel), (root / rel).parent
    try:
        while folder != zone and not any(folder.iterdir()):
            folder.rmdir()
            folder = folder.parent
    except OSError:
        pass  # an empty folder that stays does no harm


def carry_out(root: Path, row: dict, folders: dict, co: scan.Checkout, batch: Path) -> dict[str, str]:
    """{file: what was done with it}. On an error nothing of the row stays moved."""
    rel = row["路径"]
    if row["类别"] == scan.PART:
        where = "git 历史里有裁剪前的整份" if rel in co.tracked else f"裁剪前的整份在 {to_trash(root, batch, rel, copy=True)}"
        cut(root, row)
        return {rel: f"留下第 {row['保留']} 行；{where}"}
    files = sorted(folders[rel]) if (root / rel).is_dir() else [rel]
    tracked = [r for r in files if r in co.tracked]
    done = {}
    try:
        for one in files:
            if one not in co.tracked:
                done[one] = to_trash(root, batch, one)
        if tracked:  # all of them or none
            subprocess.run(["git", "--literal-pathspecs", "-C", str(root), "rm", "-q", "--", *tracked],
                           check=True, capture_output=True, text=True)
    except (OSError, subprocess.CalledProcessError):
        for one, where in done.items():
            shutil.move(str(root / where), str(root / one))
        raise
    for one in files:
        if (root / one).parent.exists():
            drop_empty(root, one)
    return {one: f"移到了 {done[one]}" if one in done else "git rm 了，还没有提交" for one in files}


def look(root: Path, tracker: str, issues_file: Path | None, lacked: bool, also: bool) -> tuple[scan.Checkout, scan.Refs]:
    """The checkout and every reference, as they are now. `lacked`: the scan found no folder of local tickets yet.
    `also`: it read such a folder next to GitHub."""
    trees = scan.worktrees(root)
    # It may be missing now only when it was missing then and walter-worker still names it.
    may_lack = lacked and scan.tracker_name(trees[0], root) == tracker
    issues = scan.load_issues(None if issues_file else tracker, issues_file, (root, trees[0]), may_lack)
    if issues is None:
        raise Refused("现在查不到 tracker，没法重新检查引用")
    if also and scan.ALSO not in issues[1]:
        raise Refused("扫描时读过的本地工单文件夹现在不在了，查不到 tracker 的全部工单；请重新扫描")
    checkouts = [scan.Checkout(p, i == 0) for i, p in enumerate(trees)]
    return next(c for c in checkouts if c.root.resolve() == root.resolve()), scan.Refs(checkouts, issues[0])


def apply_list(root: Path, list_file: Path, dry: bool, issues_file: Path | None) -> None:
    header, rows, folders = parse(list_file.read_text(encoding="utf-8"))
    if Path(header.get("工作目录", "")) != root:
        raise Refused(f"清单是给 {header.get('工作目录', '？')} 的，现在的工作目录是 {root}")
    try:
        age = datetime.now() - datetime.strptime(header.get("生成时间", ""), "%Y-%m-%d %H:%M:%S")
    except ValueError:
        raise Refused("清单开头没有生成时间") from None
    if age.days >= LIST_DAYS or age.total_seconds() < 0:
        raise Refused(f"清单过期了（有效期 {LIST_DAYS} 天），请重新扫描")
    tracker, _, read = header.get("tracker", scan.NO_TRACKER).rpartition("，读了 ")
    tracker, lacked = tracker or scan.NO_TRACKER, read.endswith(f"（{scan.NO_FOLDER}）")
    if tracker == scan.NO_TRACKER:
        raise Refused("清单写着没有查 tracker")
    if issues_file and str(issues_file) != tracker:
        raise Refused(f"清单查的是 {tracker}，不是 {issues_file}")
    try:
        scan.git(root, "check-ignore", "-q", f"{scan.STATE}/trash/x")
    except subprocess.CalledProcessError:
        raise Refused(f"git 没有忽略 {scan.STATE}/，回收目录里的文件会被误提交；先在 .gitignore 里加上 docs/state/") from None
    chosen = [r for r in rows if r["确认"].lower() in YES]
    for row in rows:
        if row["确认"] and row not in chosen:
            print(f"没有当成确认：{row['路径']}（“确认”栏写的是“{row['确认']}”）")
    if not chosen:
        print("清单里没有确认过的项，什么都不做。")
        return
    co, refs = look(root, tracker, issues_file, lacked, scan.ALSO in read)
    good, skipped = [], []
    for row in chosen:
        problem = row_problem(root, row, folders, co, refs)
        (skipped.append((row, problem)) if problem else good.append(row))
    unsure = []
    for row in good if dry else ():
        files = folders[row["路径"]] if (root / row["路径"]).is_dir() else [row["路径"]]
        if names := {FILTERED[co.root][r] for r in files if r in FILTERED[co.root]}:
            unsure.append((row, "、".join(sorted(names))))
    good = [row for row in good if row not in [r for r, _ in unsure]]
    print(f"\n将要处理 {len(good)} 项：")
    for row in good:
        print(f"  {row['类别']}  {row['路径']}" + (f"  留下第 {row['保留']} 行" if row["类别"] == scan.PART else ""))
    if skipped:
        print(f"跳过 {len(skipped)} 项：")
        for row, problem in skipped:
            print(f"  {row['路径']}  {problem}")
    if unsure:
        print(f"没有比较 {len(unsure)} 项：")
        for row, names in unsure:
            print(f"  {row['路径']}  要经过 git 过滤器 {names}，演练不启动它；是不是改过还没提交，真正运行时才比较")
    if dry:
        print("\n只是演练，什么都没有动。")
        return
    for row, problem in skipped:
        log(root, f"跳过 `{row['路径']}`，清单 {list_file.name}，校验和 {row['校验和']}：{problem}")
    if not good:
        return
    if not ask(f"\n确定的话，输入将要处理的项数（{len(good)}）：", len(good)):
        print("输入的数不对，什么都没有动。")
        return
    co, refs = look(root, tracker, issues_file, lacked, scan.ALSO in read)  # the question may have waited for a long time
    batch = new_batch(root)
    for row in good:
        co = scan.Checkout(root, co.main)  # an earlier row may have taken the copy this one wants to keep
        problem, about = row_problem(root, row, folders, co, refs), f"清单 {list_file.name}，校验和 {row['校验和']}"
        done = {}
        if not problem:
            log(root, f"开始 `{row['路径']}`，{about}：回收目录 {batch.relative_to(root).as_posix()}")
            try:
                done = carry_out(root, row, folders, co, batch)
            except (OSError, subprocess.CalledProcessError) as error:
                problem = (getattr(error, "stderr", None) or str(error)).strip().replace("\n", " ")
        if problem:
            log(root, f"跳过 `{row['路径']}`，{about}：{problem}")
        for one, what in done.items():
            log(root, f"处理 `{one}`，{about}：{what}")
        said = list(done.values())
        print(f"  {row['路径']}  {'跳过：' + problem if problem else said[0] + (f'；一共 {len(said)} 个文件' if len(said) > 1 else '')}")


def trash_file_stamp(info: os.stat_result) -> tuple[int, ...]:
    return info.st_dev, info.st_ino, info.st_mode, info.st_size, info.st_mtime_ns


def purge_trash_batch(batch: Path, files: dict[Path, tuple[int, ...]], directories: set[Path]) -> dict[Path, str]:
    """Map each confirmed path to its skip reason, or an empty string if unlinked."""
    result = dict.fromkeys(files, "文件已经不在原处")
    try:
        for directory, subdirs, names, fd in os.fwalk(batch, topdown=False, follow_symlinks=False):
            for name in names + subdirs:  # A symlink to a directory is listed under subdirs.
                path = Path(directory) / name
                if path not in files:
                    continue
                try:
                    info = os.stat(name, dir_fd=fd, follow_symlinks=False)
                    if trash_file_stamp(info) != files[path]:
                        result[path] = "确认期间文件发生变化"
                        continue
                    os.unlink(name, dir_fd=fd)
                except OSError as error:
                    result[path] = error.strerror or str(error)
                else:
                    result[path] = ""
            for name in subdirs:
                if Path(directory) / name in directories:
                    with suppress(OSError):
                        os.rmdir(name, dir_fd=fd)
    except OSError as error:
        for path, problem in result.items():
            if problem:
                result[path] = error.strerror or str(error)
    with suppress(OSError):
        batch.rmdir()
    return result


def empty_trash(root: Path, dry: bool) -> None:
    trash = root / scan.STATE / "trash"
    if not trash.is_dir() or trash.resolve() != trash:
        return
    due = []
    for batch in sorted(trash.iterdir()):
        match = BATCH.fullmatch(batch.name)
        if match and batch.is_dir() and not batch.is_symlink() \
                and (datetime.now().date() - datetime.strptime(match[1], "%Y-%m-%d").date()).days >= TRASH_DAYS:
            files, directories = {}, set()
            for path in sorted(batch.rglob("*")):
                try:
                    info = path.lstat()
                except FileNotFoundError:
                    continue
                if stat.S_ISDIR(info.st_mode):
                    directories.add(path)
                else:
                    files[path] = trash_file_stamp(info)
            if files:
                due.append((batch, files, directories))
    count = sum(len(files) for _, files, _ in due)
    if not count:
        return
    print(f"\n回收目录里有 {count} 个文件放满了 {TRASH_DAYS} 天。删了就找不回来：")
    for _, files, _ in due:
        for file in files:
            print(f"  {file.relative_to(trash)}")
    if dry:
        return
    if not ask(f"确定彻底删除的话，输入文件数（{count}）：", count):
        print("输入的数不对，回收目录没有动。")
        return
    if not trash.is_dir() or trash.resolve() != trash:
        print("回收目录的位置发生变化，什么都没有动。")
        return
    removed = 0
    for batch, files, directories in due:
        for file, problem in purge_trash_batch(batch, files, directories).items():
            if problem:
                print(f"  跳过 {file.relative_to(trash)}：{problem}")
                log(root, f"跳过 `{file.relative_to(root)}`：{problem}")
            else:
                removed += 1
                log(root, f"彻底删除 `{file.relative_to(root)}`：在回收目录放满了 {TRASH_DAYS} 天")
    print(f"彻底删除了 {removed} 个文件。")


def dry_git(cwd: Path, *args: str, git=scan.git) -> str:
    """scan.git for a dry run: git reads a copy of the checkout's index, because reading the real one can change it.
    `git diff` notes new file times in it, and a split index gets a new time on its shared part each time it is read."""
    if args[0] == "diff":  # no look into submodules, whatever their own settings say: no candidate lies in one
        args = ("diff", "--ignore-submodules=dirty", *args[1:])
    index, own, common = (cwd / git(cwd, "rev-parse", *what).removesuffix("\n") for what in
                          (("--git-path", "index"), ("--absolute-git-dir",), ("--path-format=absolute", "--git-common-dir")))
    with tempfile.TemporaryDirectory() as folder:
        # No optional locks, and an index that is to be split stays whole here.
        env = {**os.environ, "GIT_INDEX_FILE": f"{folder}/index", "GIT_OPTIONAL_LOCKS": "0", "EMPTY": ""}
        env.pop("GIT_CONFIG", None)  # only `git config` follows it; the filters asked for below are those of `git diff`
        call = ["git", "-C", str(cwd), "-c", "core.splitIndex=false",
                "-c", "core.hooksPath=/dev/null", "-c", "core.fsmonitor=false"]  # programs of the repository, which may write into it
        if index.exists():
            shutil.copy2(index, f"{folder}/index")  # with its time, by which git knows what it has to compare again
        if parts := list(own.glob("sharedindex.*")):  # join them, in a git folder made for it; all else is asked in the real one
            for file in (own / "HEAD", *parts):
                shutil.copy2(file, folder)
            there = {"GIT_DIR": folder, "GIT_COMMON_DIR": str(common), "GIT_WORK_TREE": str(cwd)}
            subprocess.run([*call, "update-index", "--no-split-index"], capture_output=True, check=True, env={**env, **there})

        def run(*words: str, given: bytes | None = None) -> bytes:
            return subprocess.run([*call, *words], input=given, capture_output=True, check=True, env=env).stdout

        if args[0] != "diff":
            return run(*args).decode("utf-8", "replace")
        # `git diff` starts the filter of a file with a new time, and a filter may write, as the one of Git LFS does under .git.
        # Without its filter a file looks changed, so what goes through one is left out of the answer and named in FILTERED.
        try:
            found = run("config", "-z", "--get-regexp", r"^filter\..*\.(clean|process)$").decode("utf-8", "replace")
        except subprocess.CalledProcessError as error:
            if error.returncode != 1:  # 1: there is none
                raise Refused(f"查不到 git 的过滤器设置：{error.stderr.decode('utf-8', 'replace').strip()}") from None
            found = ""
        drivers = {key[7:].rpartition(".")[0] for key, _, value in (entry.partition("\n") for entry in found.split("\0")) if value}
        said = run("check-attr", "-z", "--stdin", "filter", given=run("ls-files", "-z") if drivers else b"").decode("utf-8", "replace").split("\0")
        left_out = FILTERED[cwd] = {path: name for path, name in zip(said[::3], said[2::3])
                                    if name in drivers - {"unspecified", "set", "unset"}}  # said of a file without a named filter
        call += [f"--config-env=filter.{name}.{key}=EMPTY" for name in drivers for key in ("clean", "process", "required")]
        return "\0".join(path for path in run(*args).decode("utf-8", "replace").split("\0") if path not in left_out)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("list", nargs="?", type=Path)
    parser.add_argument("--repo", type=Path, help="default: the checkout the list is in")
    parser.add_argument("--dry-run", action="store_true", help="check and print only; starts no git filter, so a file that goes through one is named and not compared")
    parser.add_argument("--issues", type=Path)
    args = parser.parse_args()
    if not args.dry_run and not sys.stdin.isatty():
        print("拒绝：这个脚本只能由人在终端里运行。", file=sys.stderr)
        return 2
    where = args.repo or (args.list.resolve().parent if args.list else Path.cwd())
    root = Path(scan.git(where, "rev-parse", "--show-toplevel").strip())
    lock = os.open(root, os.O_RDONLY)  # the checkout's own folder: it is always there. Held until the process ends
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError as error:
        os.close(lock)
        if error.errno in {errno.EAGAIN, errno.EWOULDBLOCK}:
            print("拒绝：另一个窗口里正在运行同一个脚本。", file=sys.stderr)
        else:
            print(f"拒绝：无法锁定工作目录：{error}", file=sys.stderr)
        return 2
    if args.dry_run:
        scan.git = dry_git
    else:
        (root / scan.STATE).mkdir(parents=True, exist_ok=True)
    try:
        if args.list:
            apply_list(root, args.list, args.dry_run, args.issues)
    except Refused as why:
        print(f"拒绝这份清单：{why}。什么都没有动。", file=sys.stderr)
        return 2
    empty_trash(root, args.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
