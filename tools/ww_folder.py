"""The folder walter-worker keeps its files in: ~/.ww, or ~/.coworker on a machine that has not moved yet.

The same answer as folder() in walter-worker's src/ww/places.py: a ~/.ww without the marker file is not its own.
"""
from __future__ import annotations

import json
from pathlib import Path

NAMES = (".ww", ".coworker")


def folder() -> Path:
    new, old = (Path.home() / name for name in NAMES)
    return new if (new / ".walter-worker").is_file() or not old.exists() else old


def flag_on(name: str, default: bool = True) -> bool:
    """A switch on the walter-worker dashboard's Flags page (flags.json in that folder); `default` when unset."""
    try:
        return json.loads((folder() / "flags.json").read_text(encoding="utf-8")).get(name, default) is True
    except (OSError, ValueError, AttributeError):
        return default
