#!/usr/bin/env python3
"""Import new photos and videos from a GoPro (USB) or from Google Takeout zips on Drive.

usage: import_media.py gopro   [--source DIR] [--dry-run]
       import_media.py takeout [--dry-run]

Copies only. It never overwrites, renames or deletes a file that already exists;
the one thing it removes is its own unfinished `.part` file after a failed copy.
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
            found[m[1]] = m[2]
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
TODAY = datetime.date.today().isoformat()


def log(msg):
    line = f"[{datetime.datetime.now():%Y-%m-%d %H:%M:%S}] {msg}"
    print(line, flush=True)
    with open(LOGS / f"import-{TODAY}.log", "a", encoding="utf-8") as f:
        f.write(line + "\n")


def record(source, src_path, dest, size, mtime, sha):
    new = not MANIFEST.exists()
    with open(MANIFEST, "a", encoding="utf-8") as f:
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


def copy_verified(fsrc, dest, size, mtime):
    """Stream fsrc to dest, hashing on the way, then read dest back and compare."""
    if shutil.disk_usage(dest.parent).free < size + MARGIN:
        raise OSError(f"not enough free space for {size} bytes")
    part = dest.with_name(dest.name + ".part")
    h = hashlib.sha256()
    with open(part, "wb") as out:
        while block := fsrc.read(CHUNK):
            h.update(block)
            out.write(block)
        out.flush()
        os.fsync(out.fileno())
    sha = h.hexdigest()
    if part.stat().st_size != size or sha256_file(part) != sha:
        part.unlink()
        raise OSError("copy does not match the source")
    os.utime(part, (mtime, mtime))
    part.rename(dest)
    return sha


# ---------- GoPro ----------

def gio_copy_verified(src, dest, size, mtime):
    """Copy one camera file with `gio copy`, check its size, return the sha256 of the copy.

    gio transfers the whole file in one MTP request. Reading the same file through
    the mounted path was measured about 20 times slower (1.7 against 34 MB/s).
    gio overwrites its target, so the target is always the `.part` name.
    """
    if shutil.disk_usage(dest.parent).free < size + MARGIN:
        raise OSError(f"not enough free space for {size} bytes")
    part = dest.with_name(dest.name + ".part")
    r = subprocess.run(["gio", "copy", str(src), str(part)], capture_output=True, text=True)
    if r.returncode or part.stat().st_size != size:
        part.unlink(missing_ok=True)
        raise OSError(r.stderr.strip() or "copy has a different size from the source")
    sha = sha256_file(part)
    os.utime(part, (mtime, mtime))
    part.rename(dest)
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
            index.setdefault((n, p.stat().st_size), []).append(p)
    return index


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
    for src in sorted(p for p in (root / "DCIM").rglob("*") if p.is_file()):
        rel = src.relative_to(root)
        st = src.stat()
        try:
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
            if dest.exists():
                failed += 1
                log(f"  FAILED {rel}: {dest} exists with different content; not overwritten")
                continue
            nbytes += st.st_size
            if dry:
                copied += 1
                log(f"  would copy {rel} ({st.st_size} bytes)")
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            sha = gio_copy_verified(src, dest, st.st_size, st.st_mtime)
            record("gopro", src, dest, st.st_size, st.st_mtime, sha)
            index.setdefault((src.name, st.st_size), []).append(dest)
            copied += 1
            log(f"  copied {rel} -> {dest} sha256={sha}")
        except OSError as e:
            failed += 1
            log(f"  FAILED {rel}: {e}")
    free = shutil.disk_usage(GOPRO_DEST).free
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
            if dest.exists():
                if dest.stat().st_size == info.file_size:
                    skipped += 1
                else:
                    failed += 1
                    log(f"  FAILED {rel}: {dest} exists with a different size; not overwritten")
                continue
            try:
                dest.parent.mkdir(parents=True, exist_ok=True)
                mtime = datetime.datetime(*info.date_time).timestamp()
                with z.open(info) as f:
                    sha = copy_verified(f, dest, info.file_size, mtime)
                record("takeout", f"{src_label}!{info.filename}", dest, info.file_size, mtime, sha)
                copied += 1
            except (OSError, zipfile.BadZipFile) as e:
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
    failed_total = 0
    for z in sorted(zips.glob("takeout-*.zip")):
        marker = z.with_name(z.name + ".extracted")
        if marker.exists():
            continue
        out_root = TAKEOUT_DEST / re.sub(r"-\d+\.zip$", "", z.name)
        copied, skipped, failed = extract(z, out_root, f"{REMOTE}/{z.name}")
        log(f"  extracted {z.name} -> {out_root}: copied={copied} skipped={skipped} failed={failed}")
        failed_total += failed
        if not failed:
            marker.touch()
    free = shutil.disk_usage(TAKEOUT_DEST).free
    log(f"takeout done: downloaded={len(todo)} failed_files={failed_total} free={free / 1e9:.0f}G")
    return 1 if failed_total else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("what", choices=["gopro", "takeout"])
    ap.add_argument("--source", help="gopro only: directory that holds DCIM (skips auto-detect)")
    ap.add_argument("--dry-run", action="store_true", help="list what would be copied; write nothing but the log")
    args = ap.parse_args()
    if not CONFIGURED:
        sys.exit(f"set IMPORT_MEDIA_DATA and IMPORT_MEDIA_LOGS, in the environment or in {CONFIG}")
    if not DATA.is_dir() or not LOGS.is_dir():
        sys.exit(f"missing {DATA} or {LOGS}: is the destination disk mounted?")
    if args.what == "gopro":
        return run_gopro(args.source, args.dry_run)
    return run_takeout(args.dry_run)


if __name__ == "__main__":
    sys.exit(main())
