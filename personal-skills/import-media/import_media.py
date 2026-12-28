#!/usr/bin/env python3
"""Import new photos and videos from a GoPro (USB) or from Google Takeout zips on Drive.

usage: import_media.py gopro   [--source DIR] [--dry-run]
       import_media.py takeout [--dry-run]

Copies only. It never overwrites, renames or deletes a file that already exists;
the one thing it removes is its own unfinished `.importing.part` file after a failed copy.
Every copied file is recorded in the manifest with its sha256. Camera files are
checked by size; files taken out of a Takeout zip are checked by sha256.
"""
import argparse
import datetime
import hashlib
import os
import re
import shutil
import subprocess
import sys
import time
import zipfile
import zlib
from pathlib import Path

CONFIG = Path.home() / ".config" / "import-media" / "env"


def read_config(path):
    """IMPORT_MEDIA_* lines of the form NAME=value from the config file, if it exists."""
    if not path.is_file():
        return {}
    found = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s*(?:export\s+)?(IMPORT_MEDIA_[A-Z]+)\s*=\s*(\S.*?)\s*$", line)
        if m:
            quoted = re.fullmatch(r"""(["'])(.*)\1""", m[2])
            found[m[1]] = quoted[2] if quoted else m[2]
    return found


def setting(name, env, config, default=None):
    """The environment wins, then the config file, then the default."""
    return env.get(name) or config.get(name) or default


_CONFIG = read_config(CONFIG)
# The disk and the log directory belong to one machine, so they have no default here.
CONFIGURED = bool(setting("IMPORT_MEDIA_DATA", os.environ, _CONFIG)
                  and setting("IMPORT_MEDIA_LOGS", os.environ, _CONFIG))
DATA = Path(setting("IMPORT_MEDIA_DATA", os.environ, _CONFIG, ""))
LOGS = Path(setting("IMPORT_MEDIA_LOGS", os.environ, _CONFIG, ""))
REMOTE = setting("IMPORT_MEDIA_REMOTE", os.environ, _CONFIG, "gdrive:Takeout")
GOPRO_DEST = DATA / "gopro"
TAKEOUT_DEST = DATA / "google-takeout"
MANIFEST = LOGS / "import-manifest.tsv"
MANIFEST_HEADER = "imported_at\tsource\tsrc_path\tdest_path\tsize\tmtime\tsha256\n"
CHUNK = 4 << 20
HEAD = 1 << 20
MARGIN = 2 << 30  # keep this much free on the destination disk
PART = ".importing.part"  # end of the name of an unfinished copy; no camera or Takeout file is called that
# What the zipfile module raises for a damaged zip
BAD_ZIP = (OSError, EOFError, ValueError, RuntimeError, zipfile.BadZipFile, zlib.error)
TODAY = datetime.date.today().isoformat()


def log(msg):
    line = f"[{datetime.datetime.now():%Y-%m-%d %H:%M:%S}] {msg}"
    print(line, flush=True)
    with open(LOGS / f"import-{TODAY}.log", "a", encoding="utf-8", errors="backslashreplace") as f:
        f.write(line + "\n")


def record(source, src_path, dest, size, mtime, sha):
    new = not MANIFEST.exists()
    with open(MANIFEST, "a", encoding="utf-8", errors="backslashreplace") as f:
        if new:
            f.write(MANIFEST_HEADER)
        now = datetime.datetime.now().isoformat(timespec="seconds")
        f.write(f"{now}\t{source}\t{src_path}\t{dest}\t{size}\t{int(mtime)}\t{sha}\n")


def sha256_file(path, limit=None):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        left = limit
        while left is None or left > 0:
            block = f.read(CHUNK if left is None else min(CHUNK, left))
            if not block:
                break
            h.update(block)
            if left is not None:
                left -= len(block)
    return h.hexdigest()


def crc32_file(path):
    crc = 0
    with open(path, "rb") as f:
        while block := f.read(CHUNK):
            crc = zlib.crc32(block, crc)
    return crc


def keep(part, dest, source, src_path, size, mtime, sha):
    """Give a checked copy its final name. The manifest row comes first: a file without one would be skipped next time."""
    os.utime(part, (mtime, mtime))
    record(source, src_path, dest, size, mtime, sha)
    part.rename(dest)


def copy_verified(fsrc, dest, size, mtime, src_path):
    """Stream fsrc to dest, hashing on the way, then read dest back and compare."""
    if shutil.disk_usage(dest.parent).free < size + MARGIN:
        raise OSError(f"not enough free space for {size} bytes")
    part = dest.with_name(dest.name + PART)
    h = hashlib.sha256()
    try:
        with open(part, "wb") as out:
            while block := fsrc.read(CHUNK):
                h.update(block)
                out.write(block)
            out.flush()
            os.fsync(out.fileno())
        sha = h.hexdigest()
        if part.stat().st_size != size or sha256_file(part) != sha:
            raise OSError("copy does not match the source")
        keep(part, dest, "takeout", src_path, size, mtime, sha)
    except BaseException:  # damaged data in the zip, a full disk, Ctrl-C
        part.unlink(missing_ok=True)
        raise


# ---------- GoPro ----------

def on_camera(path):
    """Whether the path is on a camera that gio mounted, and not in a plain folder, such as a card in a reader."""
    return "gvfs" in Path(path).parts


def copy_gopro_verified(src, dest, size, mtime):
    """Copy one file, from a camera with `gio copy`, check its size, return the sha256 of the copy.

    gio transfers the whole file in one MTP request. Reading the same file through
    the mounted path was measured about 20 times slower (1.7 against 34 MB/s).
    gio overwrites its target, so the target is always the unfinished name.
    """
    if shutil.disk_usage(dest.parent).free < size + MARGIN:
        raise OSError(f"not enough free space for {size} bytes")
    part = dest.with_name(dest.name + PART)
    try:
        if on_camera(src):
            r = subprocess.run(["gio", "copy", str(src), str(part)], capture_output=True, text=True, errors="replace")
            if r.returncode:
                raise OSError(r.stderr.strip() or "gio copy failed")
        else:
            shutil.copyfile(src, part)
        if part.stat().st_size != size:
            raise OSError("copy has a different size from the source")
        sha = sha256_file(part)
        keep(part, dest, "gopro", src, size, mtime, sha)
    except BaseException:  # also Ctrl-C
        part.unlink(missing_ok=True)
        raise
    return sha


def find_gopro():
    """Return the mounted camera root (the directory that holds DCIM), or None."""
    listing = subprocess.run(["gio", "mount", "-li"], capture_output=True, text=True).stdout
    for uri in set(re.findall(r"activation_root=((?:mtp|gphoto2)://\S+)", listing)):
        subprocess.run(["gio", "mount", uri], capture_output=True)  # no-op when mounted
    gvfs = Path(f"/run/user/{os.getuid()}/gvfs")
    for _ in range(10):  # the mount shows up a moment after gio returns
        hits = [p.parent for pat in ("*/DCIM", "*/*/DCIM") for p in gvfs.glob(pat)
                if "gopro" in str(p).lower()]
        if hits:
            return hits[0]
        time.sleep(1)
    return None


def have_index(root):
    """Map (file name, size) to the copies already under root."""
    index = {}
    for dirpath, _, names in os.walk(root):
        for n in names:
            p = Path(dirpath, n)
            if p.is_file():  # not a link that leads nowhere
                index.setdefault((n, p.stat().st_size), []).append(p)
    return index


def files_under(top, unreadable):
    """Every file under top, in order. The errors of folders that cannot be read go to unreadable."""
    return sorted(Path(d, n) for d, _, names in os.walk(top, onerror=unreadable.append) for n in names)


def run_gopro(source, dry):
    root = Path(source) if source else find_gopro()
    if not root or not (root / "DCIM").is_dir():
        log("gopro: no camera found (no DCIM directory). Turn the camera on, connect it "
            "over USB with the connection mode set to MTP, or pass --source DIR.")
        return 1
    batch = GOPRO_DEST / f"import-{TODAY}"
    index = have_index(GOPRO_DEST)
    log(f"gopro run: source={root} dest={batch} dry_run={dry} known_files={sum(map(len, index.values()))}")
    copied = skipped = failed = nbytes = 0
    unreadable = []
    files = files_under(root / "DCIM", unreadable)
    for e in unreadable:
        failed += 1
        log(f"  FAILED {e.filename}: the folder cannot be read ({e.strerror})")
    for src in files:
        rel = src.relative_to(root)
        try:
            st = src.stat()
            head = None
            same = None
            for old in index.get((src.name, st.st_size), []):
                head = head or sha256_file(src, HEAD)
                if sha256_file(old, HEAD) == head:
                    same = old
                    break
            if same:
                skipped += 1
                log(f"  skip {rel} (already at {same})")
                continue
            dest = batch / rel
            if os.path.lexists(dest):
                failed += 1
                log(f"  FAILED {rel}: {dest} exists with different content; not overwritten")
                continue
            if dry:
                copied += 1
                nbytes += st.st_size
                log(f"  would copy {rel} ({st.st_size} bytes)")
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            sha = copy_gopro_verified(src, dest, st.st_size, st.st_mtime)
            index.setdefault((src.name, st.st_size), []).append(dest)
            copied += 1
            nbytes += st.st_size
            log(f"  copied {rel} -> {dest} sha256={sha}")
        except OSError as e:
            failed += 1
            log(f"  FAILED {rel}: {e}")
    free = shutil.disk_usage(DATA).free  # GOPRO_DEST is not there before the first copy
    log(f"gopro done: {'would copy' if dry else 'copied'}={copied} ({nbytes / 1e9:.1f}G) "
        f"skipped={skipped} failed={failed} free={free / 1e9:.0f}G")
    return 1 if failed else 0


# ---------- Google Takeout ----------

def load_drive_client():
    """rclone takes the OAuth client from RCLONE_DRIVE_CLIENT_ID and _SECRET.

    They live in ~/.zshrc.secrets; read them from there when this process was
    not started from a shell that exports them.
    """
    secrets = Path.home() / ".zshrc.secrets"
    if os.environ.get("RCLONE_DRIVE_CLIENT_ID") or not secrets.is_file():
        return
    for line in secrets.read_text(encoding="utf-8").splitlines():
        m = re.match(r"(RCLONE_DRIVE_CLIENT_(?:ID|SECRET))=(\S+)", line)
        if m:
            os.environ[m[1]] = m[2]


def rclone(*args, live=False):
    """Run rclone; return (exit code, output lines). live=True also logs each line as it arrives."""
    proc = subprocess.Popen(["rclone", *args], stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True)
    lines = []
    for line in proc.stdout:
        lines.append(line.rstrip())
        if live:
            log(f"  rclone: {lines[-1]}")
    return proc.wait(), lines


def extract(zpath, out_root, src_label):
    copied = skipped = failed = 0
    with zipfile.ZipFile(zpath) as z:
        for info in z.infolist():
            rel = Path(info.filename)
            if info.is_dir():
                continue
            if rel.is_absolute() or ".." in rel.parts:
                failed += 1
                log(f"  FAILED {info.filename}: unsafe path in zip")
                continue
            dest = out_root / rel
            try:
                if os.path.lexists(dest):
                    # The packages of one export can hold the same path; only the same content may be skipped.
                    if dest.is_file() and dest.stat().st_size == info.file_size and crc32_file(dest) == info.CRC:
                        skipped += 1
                    else:
                        failed += 1
                        log(f"  FAILED {rel}: {dest} exists with different content; not overwritten")
                    continue
                dest.parent.mkdir(parents=True, exist_ok=True)
                try:
                    mtime = datetime.datetime(*info.date_time).timestamp()
                except ValueError:  # the zip gives no date
                    mtime = datetime.datetime(1980, 1, 1).timestamp()
                with z.open(info) as f:
                    copy_verified(f, dest, info.file_size, mtime, f"{src_label}!{info.filename}")
                copied += 1
            except BAD_ZIP as e:
                failed += 1
                log(f"  FAILED {rel}: {e}")
    return copied, skipped, failed


def run_takeout(dry):
    zips = TAKEOUT_DEST / "zips"
    load_drive_client()
    code, names = rclone("lsf", "--files-only", REMOTE)
    if code:
        log(f"takeout: cannot list {REMOTE}: {' | '.join(names[-3:])}")
        return 1
    wanted = [n for n in names if re.fullmatch(r"takeout-.*\.zip", n)]
    other = [n for n in names if n.endswith((".tgz", ".tar.gz"))]
    log(f"takeout run: remote={REMOTE} dest={TAKEOUT_DEST} dry_run={dry} zips_on_drive={len(wanted)}")
    if other:
        log(f"  WARNING {len(other)} .tgz files are ignored; export Takeout as .zip")
    todo = [n for n in wanted if not (zips / n).exists()]
    only_todo = [arg for n in todo for arg in ("--include", f"/{n}")]
    if dry:
        sizes = rclone("size", REMOTE, *only_todo)[1] if todo else ["nothing"]
        for n in todo:
            log(f"  would download {n}")
        log(f"takeout done (dry run): would download={len(todo)} of {len(wanted)}; "
            f"size to download: {' '.join(sizes[-2:])}")
        return 0
    zips.mkdir(parents=True, exist_ok=True)
    code = 0
    if todo:  # without a filter rclone would copy the whole folder
        code, _ = rclone("copy", REMOTE, str(zips), *only_todo,
                         "--immutable", "--stats", "60s", "--stats-one-line", "-v", live=True)
    if code:
        log(f"takeout: rclone copy failed with exit code {code}")
        return 1
    missing = [n for n in todo if not (zips / n).exists()]
    for n in missing:
        log(f"  FAILED {n}: rclone reported success, but the package is not in {zips}")
    failed_total = len(missing)
    for z in sorted(zips.glob("takeout-*.zip")):
        marker = z.with_name(z.name + ".extracted")
        if marker.exists():
            continue
        out_root = TAKEOUT_DEST / re.sub(r"-\d+\.zip$", "", z.name)
        try:
            copied, skipped, failed = extract(z, out_root, f"{REMOTE}/{z.name}")
        except BAD_ZIP as e:
            failed_total += 1
            log(f"  FAILED {z.name}: the zip cannot be read ({e}). To download it again, move {z} away first")
            continue
        log(f"  extracted {z.name} -> {out_root}: copied={copied} skipped={skipped} failed={failed}")
        failed_total += failed
        if not failed:
            marker.touch()
    free = shutil.disk_usage(TAKEOUT_DEST).free
    log(f"takeout done: downloaded={len(todo) - len(missing)} failed_files={failed_total} free={free / 1e9:.0f}G")
    return 1 if failed_total else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", choices=["gopro", "takeout"])
    ap.add_argument("--source", help="gopro only: directory that holds DCIM (skips auto-detect)")
    ap.add_argument("--dry-run", action="store_true", help="list what would be copied; write nothing but the log")
    args = ap.parse_args()
    sys.stdout.reconfigure(errors="backslashreplace")  # a file name need not be valid UTF-8
    if not CONFIGURED:
        sys.exit(f"set IMPORT_MEDIA_DATA and IMPORT_MEDIA_LOGS, in the environment or in {CONFIG}")
    if not DATA.is_dir() or not LOGS.is_dir():
        sys.exit(f"missing {DATA} or {LOGS}: is the destination disk mounted?")
    program = "gio" if args.what == "gopro" else "rclone"
    from_folder = args.what == "gopro" and args.source and (args.dry_run or not on_camera(args.source))  # needs no program
    if not from_folder and not shutil.which(program):
        sys.exit(f"{program} is not installed")
    if args.what == "gopro":
        return run_gopro(args.source, args.dry_run)
    return run_takeout(args.dry_run)


if __name__ == "__main__":
    sys.exit(main())
