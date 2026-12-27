#!/usr/bin/env python3
"""Put the pictures of a page into the page, so that one HTML file is all a reader needs.

    embed_images.py raw/presentation.html prd/presentation.html

Reads the first file, whose <img src> and CSS url() name picture files relative to it, and writes
the second with each picture inside it. A picture that is not there, or that is on another website,
is named and nothing is written: exit code 1. Links to scripts and fonts stay as they are.
"""
import base64
import html
import mimetypes
import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote

IMG = re.compile(r"""(<img\b[^>]*?\ssrc\s*=\s*)(?:"([^"]*)"|'([^']*)')""", re.I | re.S)
CSS = re.compile(r"""(url\(\s*)(?:"([^")]*)"|'([^')]*)'|([^"')\s]+))(?=\s*\))""", re.I)
STYLE = re.compile(r"""<style\b.*?</style>|\sstyle\s*=\s*(?:"[^"]*"|'[^']*')""", re.I | re.S)


def embed(text: str, folder: Path) -> tuple[str, int, list[str]]:
    """The page with its pictures inside, how many there are, and what is wrong with the others."""
    count, wrong = 0, []

    def data(match: re.Match, css: bool) -> str:
        nonlocal count
        name = html.unescape(next(g for g in match.groups()[1:] if g is not None)).strip()
        if name.startswith(("data:", "#")):
            return match[0]
        if re.match(r"(https?:)?//", name):
            if css:
                return match[0]  # a font or a texture: the page reads without it
            wrong.append(f"[on another website] {name}: save it to screenshots/ first")
            return match[0]
        path = folder / unquote(re.split(r"[?#]", name)[0])
        try:
            raw = path.read_bytes()
        except OSError:
            raw = b""
        kind = mimetypes.guess_type(path.name)[0] or ""
        if not raw or not kind.startswith(("image/", "font/")):
            wrong.append(f"[{'not a picture' if raw else 'missing or empty'}] {name}")
            return match[0]
        count += 1
        uri = f"data:{kind};base64,{base64.b64encode(raw).decode()}"
        return f"{match[1]}{uri}" if css else f'{match[1]}"{uri}"'

    text = STYLE.sub(lambda style: CSS.sub(lambda m: data(m, True), style[0]), text)
    return IMG.sub(lambda m: data(m, False), text), count, wrong


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    source, target = Path(sys.argv[1]), Path(sys.argv[2])
    if source.resolve() == target.resolve():
        print("The two files must differ: the first one stays the page you edit.", file=sys.stderr)
        return 2
    try:
        page, count, wrong = embed(source.read_text(encoding="utf-8"), source.parent)
    except (OSError, UnicodeDecodeError) as error:
        print(f"{source} cannot be read: {error}", file=sys.stderr)
        return 1
    if wrong:
        print("\n".join(wrong) + f"\n{target} is not written.", file=sys.stderr)
        return 1
    target.parent.mkdir(parents=True, exist_ok=True)
    half = target.with_name(target.name + ".part")
    half.write_text(page, encoding="utf-8")
    os.replace(half, target)
    print(f"[save] {target}: {count} picture(s) inside, {target.stat().st_size / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
