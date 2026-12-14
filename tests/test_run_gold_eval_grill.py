"""TST-J: a skill named in --grill is read into the prompt, or the run stops."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import run_gold_eval  # noqa: E402


def test_method_file_is_injected():
    prompt = run_gold_eval.build_prompt(["research/INTERVIEW"])
    assert "ADDITIONAL SKILL `research/INTERVIEW`" in prompt
    assert "## How deep to go" in prompt


def test_whole_skill_is_injected():
    prompt = run_gold_eval.build_prompt(["wayfinder"])
    assert "ADDITIONAL SKILL `wayfinder`" in prompt


def test_unknown_name_stops_the_run():
    with pytest.raises(SystemExit):
        run_gold_eval.build_prompt(["grill-with-docs-gone"])
