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


def test_the_prompt_carries_the_skill_under_test():
    assert run_gold_eval.SKILL.read_text(encoding="utf-8") in run_gold_eval.build_prompt()


def test_the_prompt_stands_in_for_the_scripts_the_model_cannot_run():
    prompt = run_gold_eval.build_prompt()
    assert run_gold_eval.NO_TOOLS in prompt
    for kind in ("prd", "design", "decision-history", "impl-plan", "test-plan"):
        assert run_gold_eval.spec.template("iphone-purchase", kind, "") in prompt, kind


def test_findings_go_back_to_the_model_for_two_rounds_at_most(monkeypatch, tmp_path):
    prompts = []
    monkeypatch.setattr(run_gold_eval, "call", lambda prompt: prompts.append(prompt) or {"prd": "# no frontmatter\n"})
    _, found, rounds = run_gold_eval.generate("PROMPT", tmp_path, run_gold_eval.REPAIRS)
    assert rounds == 2 and len(prompts) == 3
    assert found and all(line in prompts[1] for line in found)


def test_a_prd_id_the_design_never_cites_is_sent_back(tmp_path):
    exemplar = ROOT / "skills/spec-organize/tests/gold/v1/exemplar/iphone-purchase"
    docs = {k: (exemplar / rel).read_text(encoding="utf-8") for k, rel in run_gold_eval.DOCS.items()}
    run_gold_eval.write_run(tmp_path, docs)
    assert run_gold_eval.findings(tmp_path) == []
    run_gold_eval.write_run(tmp_path, {**docs, "design": docs["design"].replace("PRD-H", "that")})
    assert [f for f in run_gold_eval.findings(tmp_path) if "prd_anchor" in f and "PRD-H" in f]
