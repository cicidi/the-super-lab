#!/usr/bin/env python3
"""Ask a Claude model through the `claude` CLI and read a JSON answer (ARD-DG).

The judge, the gold eval and the readability eval call this instead of a
third-party API: it runs on the Claude Code sign-in of whoever runs it, so no
API key is needed. Each call starts from an empty folder with no tools, no
settings, no plugins and no MCP servers, so the user's CLAUDE.md, hooks and
skills cannot change the answer. A sign-in that lives only in settings (apiKeyHelper,
Bedrock or Vertex settings) is not read either; the Claude Code login is.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile

MODEL = "claude-haiku-5-5"
CASE_RUNS = 3  # a test case that a model writes or judges runs this many times (SDD ARD-EJ)
SUITE_PERCENT = 85  # at least this share of the cases of a suite must pass


def case_passes(passes: list[bool]) -> bool:
    """2 of 3 runs; with another number of runs, two thirds of them, rounded up. No run: no pass."""
    return bool(passes) and 3 * sum(passes) >= 2 * len(passes)


def repeat_verdict(runs: dict[str, list[bool]]) -> tuple[dict[str, bool], bool]:
    """(the verdict of each case, the verdict of the suite) from the result of every run of every case.
    The suite passes when at least 85 percent of its cases pass, which below 7 cases is all of them
    (5 of 6 is 83 percent). A run that ended in an error is a False here. An empty suite does not pass."""
    cases = {name: case_passes(passes) for name, passes in runs.items()}
    return cases, bool(cases) and 100 * sum(cases.values()) >= SUITE_PERCENT * len(cases)


def available() -> bool:
    return shutil.which("claude") is not None


def ask(prompt: str, system: str, model: str = MODEL, max_output: int | None = None, timeout: int = 900) -> dict:
    """The first JSON object in the model's answer to `prompt`."""
    cmd = [
        "claude", "-p", "--model", model, "--system-prompt", system,
        "--tools", "", "--setting-sources", "", "--strict-mcp-config",
        "--no-session-persistence", "--output-format", "json",
    ]
    env = dict(os.environ)
    if max_output:
        env["CLAUDE_CODE_MAX_OUTPUT_TOKENS"] = str(max_output)
    with tempfile.TemporaryDirectory() as cwd:
        try:
            run = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=cwd, env=env, timeout=timeout)
        except subprocess.TimeoutExpired:
            raise RuntimeError(f"claude -p gave no answer within {timeout} s") from None
    try:
        reply = json.loads(run.stdout)
    except json.JSONDecodeError:
        raise RuntimeError(f"claude -p failed ({run.returncode}): {run.stderr.strip()[:300]}") from None
    if reply.get("is_error"):
        raise RuntimeError(f"claude -p error: {str(reply.get('result'))[:300]}")
    text = re.sub(r"^```(?:json)?|```$", "", str(reply.get("result", "")).strip(), flags=re.M).strip()
    start = text.find("{")
    if start < 0:
        raise ValueError(f"no JSON object in the answer: {text[:200]!r}")
    # Text after the object (a note, a second fence) must not throw the answer away.
    return json.JSONDecoder().raw_decode(text[start:])[0]
