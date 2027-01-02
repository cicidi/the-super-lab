---
name: import-media
description: |
  Use when new photos or videos on a GoPro camera or in Google Takeout packages
  on Google Drive need to be brought onto the local photo disk, or when the
  user asks for the regular camera or Takeout import. The sources are only
  read; nothing is deleted from the camera or from Drive.
license: MIT
compatibility: claude-code
metadata:
  triggers:
    - import media
    - import gopro
    - import takeout
    - download gopro
    - 导入照片
    - 导入视频
    - 导入 GoPro
    - 下载 GoPro
    - 下载 Takeout
    - 定期导入
---

# import-media

Copy new files from a GoPro and from Google Takeout packages on Drive onto the
photo disk, check every copy (camera files by size, Takeout files by sha256),
and record the sha256 of each file and where it came from.
The import only adds files: it never overwrites, renames, deletes or converts
anything, on the sources or on the disk. Sorting and deduplication belong to
the photo library project, which reads the directories this skill fills.

Spec: `docs/features/skill-factory/features/import-media/design/import-media-design.md` in the the-super-lab repository (flow diagrams: its `Flow` section). To change this skill, change the spec there first, then this file.

In Codex resolve symlinks on the installed SKILL.md. Read local files beside it and substitute the parent of its skill folder for `${CLAUDE_PLUGIN_ROOT}` in commands.

Before outbound work (including downloads, connectors and delegated searches), check separately and wait. Read the first `offline:` line in order from the project root’s `AGENTS.local.md`, `CLAUDE.local.md`, then `~/.claude/CLAUDE.md`. Match case-insensitively. No line or a trimmed value of false permits online work. Otherwise use local resources only. Pass that limit to delegates and report skipped steps. Use the documented fallback for missing tools or services, otherwise stop at the affected step and report the dependency.

## When to Use

- The user has connected a GoPro and wants its files on the disk
- A new Google Takeout package has arrived in Drive
- The user asks for the periodic photo and video import

## When NOT to Use

- Sorting, deduplicating or renaming the photo library: that is the photo library project
- Freeing space on the camera or in Drive: this skill never deletes
- Importing from a phone or another camera: only GoPro and Takeout are supported

## Where things go

| What | Path |
|---|---|
| GoPro files | `$IMPORT_MEDIA_DATA/gopro/import-<YYYY-MM-DD>/DCIM/...` |
| Takeout zips | `$IMPORT_MEDIA_DATA/google-takeout/zips/` |
| Takeout contents | `$IMPORT_MEDIA_DATA/google-takeout/takeout-<export time>/Takeout/...` |
| Run log | `$IMPORT_MEDIA_LOGS/import-<YYYY-MM-DD>.log` |
| Manifest (one row per copied file, with sha256) | `$IMPORT_MEDIA_LOGS/import-manifest.tsv` |

`IMPORT_MEDIA_DATA` is the data directory on the photo disk and
`IMPORT_MEDIA_LOGS` is the log directory. Both belong to one machine, so the
script has no default for them: it reads them from the environment, or from
`NAME=value` lines in `~/.config/import-media/env`, and stops when one is
missing. `IMPORT_MEDIA_REMOTE` is the Drive folder (default `gdrive:Takeout`).

Each GoPro run gets its own `import-<date>` directory because the camera reuses
file names after the card is cleared. Files already present anywhere under
`data/gopro` (same name, same size, same first MiB) are skipped, so files left
on the card are not copied twice.

## Process

The script is `import_media.py` in this skill's directory
(`${CLAUDE_PLUGIN_ROOT}/import-media/import_media.py`). `${CLAUDE_PLUGIN_ROOT}` is the
folder that holds this plugin's skill folders; Claude Code fills it in. Where it is
left as written (a copied install), use the folder the skills were copied into.

Run only the source the user names. When the user asks for the regular import and
names no source, run both: GoPro first, then Takeout.

Finding and reading the camera over USB works on Linux only (`gio`). On another system, such as
macOS, put the card in a card reader and use `--source <mount point of the card>`; the rest is the same.

When the script stops with `gio is not installed` or `rclone is not installed`, tell the user
which program is missing and stop.

### 1. Check the destination

Run `findmnt --target <IMPORT_MEDIA_DATA>`, with the data directory from the
environment or the config file, and confirm the options start with `rw`. macOS has no
`findmnt`: take the disk from `df <IMPORT_MEDIA_DATA>` and see that its line in `mount` does not say `read-only`.
If the disk is missing or read-only, stop and tell the user.

### 2. GoPro

1. Ask the user to turn the camera on and connect it by USB. On the camera,
   Connections > USB Connection must be set to MTP.
2. Dry run: `python3 "${CLAUDE_PLUGIN_ROOT}/import-media/import_media.py" gopro --dry-run`.
   If it reports that no camera was found, check `lsusb` for a GoPro device
   (vendor id `2672`). No device means the camera is off, the cable carries
   power only, or the camera is in a different USB mode. A card in a card
   reader works with `--source <mount point of the card>`.
   When `lsusb` does list a GoPro, the camera is connected but not mounted: ask the
   user to check that the USB Connection is MTP and to plug it in again.
   In both cases tell the user what was found and ask: try again, use a card reader,
   or leave the GoPro out this time. Repeat the dry run only after the answer.
3. Show the user the last line of the dry run: files to copy, total size,
   free space.
4. Real run: the same command without `--dry-run`. Start it in the background
   when the total is more than a few gigabytes. About 30 MB/s was measured over
   USB 2, so 100 GB takes about an hour.
5. Read the last line of the run. `failed=0` is required before reporting
   success.

### 3. Google Takeout

One-time setup, done by the user:

1. In Google Takeout select Google Photos only, delivery method "Add to
   Drive", file type `.zip`. The scheduled option (every 2 months for 1 year)
   makes new packages arrive without further action.
2. Create a personal OAuth client in the Google Cloud console (a project with
   the Google Drive API enabled, an OAuth consent screen with audience
   "External" and published, a credential of type "Desktop app"). rclone's
   shared client is being retired; on 2026-12-12 Google refused a sign-in
   through it with `Error 403: rate_limit_exceeded`.
3. Create the read-only Drive remote with that client:
   `rclone config create gdrive drive scope=drive.readonly client_id=<id> client_secret=<secret>`.
   This opens a browser for the Google sign-in; the user must run it, in their
   own terminal so the secret stays out of the conversation. When the remote
   exists without a token, `rclone config reconnect gdrive:` repeats the sign-in.

Each run:

1. Dry run: `python3 "${CLAUDE_PLUGIN_ROOT}/import-media/import_media.py" takeout --dry-run`.
   It lists the packages not yet downloaded and their total size. Show the user
   this summary.
2. Compare the size with the free space. The zips are kept after extraction,
   so a package needs about twice its size. If the space is too small, do not start
   the real run: tell the user how much is needed and how much is free, delete
   nothing, and go to step 4.
3. Real run in the background: the same command without `--dry-run`. It
   downloads the new zips, then extracts each one once (a `.extracted` marker
   is written next to a zip that extracted without failures).
4. Read the last line of the run. `failed_files=0` is required before
   reporting success. A zip that is damaged is not downloaded again while it is in
   `zips/`: ask the user to move it away, then run again.

### 4. Report

Tell the user, from the run log: files copied, files skipped, failures with
their reason, bytes copied, free space left, and the paths of the log and the
manifest. Say that the photo library's catalog has to rescan `data/gopro` and
`data/google-takeout` before the new files appear in the library.

## Quality Gates

- MUST run the dry run and show its summary before the real run
- MUST NOT delete, move or rename anything on the camera, in Drive or on the disk
- MUST NOT say the card can be erased unless the run ended with `failed=0`
- MUST report every `FAILED` line from the log to the user
- NICE: after a GoPro run, start a second dry run and confirm it reports nothing left to copy

## Anti-Patterns

- Copying with `cp` or `rsync` by hand: the manifest is skipped
- Writing into an existing directory such as `data/gopro/DCIM`: those files are
  sources of the photo library project and must stay as they are
- Extracting a Takeout zip with `unzip`: the manifest rows and the `.extracted` marker are skipped
