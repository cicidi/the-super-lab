"""Replay a confirmed local session against separate installed and project trees.

The driver supplies the human choices and prose. Clients do not need model keys.
"""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(params=["codex", "claude"])
def installation(request, tmp_path):
    package = tmp_path / "installed package"
    for folder in ("skills", "tools", "hooks"):
        shutil.copytree(ROOT / folder, package / folder, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(ROOT / "CONVENTIONS.md", package)
    project = tmp_path / "project"
    project.mkdir()
    home = tmp_path / "home"
    home.mkdir()
    env = dict(HOME=str(home), PATH=os.environ["PATH"], GIT_CONFIG_NOSYSTEM="1")
    for binary in ("gh", "ww", "curl"):
        stub = home / binary
        stub.write_text("#!/bin/sh\necho called >> outbound\nexit 1\n")
        stub.chmod(0o755)
    env["PATH"] = str(home) + os.pathsep + env["PATH"]
    if request.param == "claude":
        env["CLAUDE_PLUGIN_ROOT"] = str(package)
    else:
        catalog = home / ".agents/skills"
        catalog.mkdir(parents=True)
        for skill in (package / "skills").glob("*/SKILL.md"):
            (catalog / skill.parent.name).symlink_to(skill.parent)

    def run(*args):
        return subprocess.check_output(args, cwd=project, env=env, text=True, stderr=subprocess.STDOUT)

    def load(name):
        path = (package / "skills" if "CLAUDE_PLUGIN_ROOT" in env else catalog) / name / "SKILL.md"
        body = path.read_text()
        assert yaml.safe_load(body.split("---")[1])["name"] == name
        root = env.get("CLAUDE_PLUGIN_ROOT", str(path.resolve().parents[2]))
        return body.replace("${CLAUDE_PLUGIN_ROOT}", root)

    run("git", "init", "-q")
    return project, load, run, request.param


def helper(body, name):
    return re.search(r'python3 "([^"]+/tools/' + re.escape(name) + r')"', body)[1]


@pytest.mark.parametrize("confirmed_name", ["demo", "local-export"])
def test_confirm_and_request_review(installation, confirmed_name):
    project, load, run, _ = installation
    ingest = load("spec-ingest")
    source = project / "notes.txt"
    source.write_text("Allow local export.")
    table = Path(run(sys.executable, helper(ingest, "spec.py"), "new", "demo", "sort-table").splitlines()[0])
    row = f"| I-1 | {source.read_text()} | UNKNOWN（notes.txt L1） | prd | demo |"
    table.write_text(table.read_text().replace("Inputs: UNKNOWN", "Inputs: notes.txt")
                     .replace("\n\nUNKNOWN: none", "\n" + row + "\n\nUNKNOWN: I-1"))
    assert run("git", "check-ignore", str(table)).strip()
    assert not (project / "docs/features").exists()
    # User confirms the name and classification. The writer consumes that same table.
    table.write_text(table.read_text()
                     .replace("Target feature: demo (proposed, not confirmed)", f"Target feature: {confirmed_name}")
                     .replace("| demo |", f"| {confirmed_name} |"))
    writer = load(re.search(r"Load `([^\x60]+)` in this session", ingest)[1])
    assert "do not call it again for that table" in writer
    _, _, fact, evidence, kind, feature, _ = map(str.strip, row_from(table).split("|"))
    assert feature == confirmed_name
    assert f"Target feature: {feature}\n" in table.read_text()
    target = project / "docs/features" / feature
    target.mkdir(parents=True)
    script = helper(writer, "spec.py")
    for doc in (kind, "design", "decision-history", "impl-plan", "test-plan"):
        run(sys.executable, script, "new", feature, doc)
    prd = target / kind / f"{feature}-{kind}.md"
    prd.write_text(prd.read_text().replace("## Functional Requirements\n\nUNKNOWN",
                                           f"## Functional Requirements\n\n{fact} {evidence}"))
    before = prd.read_bytes()
    assert source.read_text() in prd.read_text() and "UNKNOWN（notes.txt L1）" in prd.read_text()
    review = load(re.search(r"load `([^\x60]+)` on the changed documents", writer)[1])
    for body in (writer, review):
        standard = Path(re.search(r"`([^`]+/SPEC-STANDARD.md)`", body)[1])
        assert "## Required sections" in standard.read_text()
        assert "# findings: 0" in run(sys.executable, helper(body, "run_spec_checks.py"), target)
    result = run(sys.executable, helper(review, "spec.py"), "new", feature, "review", "--topic", "export")
    report = next((target / "raw/review").glob("*.md"))
    assert str(report) in result
    summary = report.read_text().replace("2 independent reviewers", "fixture, mechanical checks only")
    summary = re.sub(r"\{\w+\}", "0", summary).replace("APPROVED / NEEDS REVISION / BLOCKED", "APPROVED")
    report.write_text(summary)
    assert "Spec-Review: " + str(report.relative_to(project)) in run(
        sys.executable, helper(review, "compare_review_report.py"), "--finish", report)
    assert run("git", "check-ignore", str(report)).strip()
    assert prd.read_bytes() == before
    assert list(target.parent.iterdir()) == [target]


def row_from(table):
    return next(line for line in table.read_text().splitlines() if line.startswith("| I-1 "))


def test_no_outbound_calls(installation):
    project, load, run, client = installation
    (project / "AGENTS.local.md").write_text("offline: true\ntracker: github\n")
    package = Path(helper(load("spec-ingest"), "spec.py")).parents[1]
    rule = (package / "CONVENTIONS.md").read_text().split("## Offline\n")[1]
    assert run("bash", "-c", rule.split("```bash\n")[1].split("```")[0]).strip() == "offline: true"
    with pytest.raises(subprocess.CalledProcessError) as failure:
        run(sys.executable, helper(load("spec-ticket"), "sdd_tracker.py"), "resume", "--goal", "demo")
    assert "offline:" in failure.value.output
    assert not (project / "outbound").exists()
    if client == "claude":
        decision = json.loads(run("bash", package / "hooks/offline.sh"))
        assert decision["hookSpecificOutput"]["permissionDecision"] == "deny"


# Non-model smoke boundaries. Each pair identifies the routing condition or
# dependency and the next action. Listing a skill alone cannot satisfy a case.
ROUTES = {
    "auto-tdd": ("Determine Mode", "Red-Green-Refactor"),
    "bug": ("manual logging only", "git check-ignore"),
    "devil-advocate": ("Before round 1", "web was not searched"),
    "github-issue-reporter": ("## Offline", "docs/state/issue-drafts/"),
    "research": ("factual question", "LOOKUP.md"),
    "skill-builder": ("source_url", "tools/update_imported_skills.py check"),
    "spec-ingest": ("Without a confirmation, stop", "Load `spec-write`"),
    "spec-organize": ("Which mode", "run_spec_checks.py"),
    "spec-pipeline": ("Not an entry skill", "SPEC-HTML-STANDARD.md"),
    "spec-publish": ("ww.dashboard.link_specs", "stop and tell the user"),
    "spec-review": ("cannot start subagents", "make both passes yourself"),
    "spec-ticket": ("sdd_tracker.py", "Client workflow and Offline"),
    "spec-write": ("load `humanizer-zh`", "skip it and tell the user"),
    "domain-modeling": ("File structure", "CONTEXT.md"),
    "humanizer": ("Start with the reader", "Keep odd details"),
    "humanizer-zh": ("编辑约束与优先级", "工作流程"),
    "implement": ("review", "stop before commit"),
    "prototype": ("terminal app", "LOGIC-TERMINAL.md"),
    "wayfinder": ("parallel agents", "Leave research briefs pending"),
    "create-video-workflow": ("transcribe-audio", "Stop before audience review"),
    "doc-protect": ("When a check fails", "Undo your own edit"),
    "import-media": ("import_media.py", "gopro --dry-run"),
    "luma-event-scout": ("Luma API", "Stop before ranking"),
    "pic-to-txt": ("ocr.py", "--list"),
    "tmux-status-bar": ("propose.sh", "Show the diff and ask"),
    "transcribe-audio": ("command -v whisper", "only with their consent"),
    "video-production-pip-style": ("Equipment Required", "Minimal Setup"),
    "youtube-research-pipeline": ("Stop before Phase 1", "Never substitute serial work"),
    "youtube-summarize": ("Captions API", "Metadata-only fallback"),
}


@pytest.mark.parametrize("client", ["codex", "claude"])
def test_installed_routes_and_optional_inventory(tmp_path, client):
    installed = tmp_path / "plugins"
    catalog = tmp_path / ".agents/skills"
    catalog.mkdir(parents=True)
    seen = set()
    for group in ("skills", "import-skills", "personal-skills"):
        if group == "personal-skills":
            assert seen.isdisjoint(p.parent.name for p in (ROOT / group).glob("*/SKILL.md"))
        for source in (ROOT / group).glob("*/SKILL.md"):
            name = source.parent.name
            folder = installed / group / name
            shutil.copytree(source.parent, folder)
            if client == "codex":
                (catalog / name).symlink_to(folder)
                folder = catalog / name
            body = (folder / "SKILL.md").read_text()
            assert yaml.safe_load(body.split("---")[1])["name"] == name
            for marker in ROUTES[name]:
                assert marker in body, (name, marker)
            for method in ("LOOKUP.md", "LOGIC-TERMINAL.md"):
                if method in ROUTES[name]:
                    assert len((folder / method).read_text().splitlines()) > 5
            seen.add(name)
    assert seen == ROUTES.keys()


@pytest.mark.parametrize("skill, dependencies", [
    ("spec-ticket", {"spec-organize (Python checks)"}),
    ("domain-modeling", {"spec-write"}),
    ("research", {"domain-modeling", "spec-write"}),
    ("skill-builder", {"spec-write"}),
    ("implement", {"auto-tdd", "spec-ticket", "spec-write", "spec-organize"}),
    ("wayfinder", {"domain-modeling", "prototype", "spec-write", "spec-review", "implement"}),
])
def test_client_table_records_nested_skills(skill, dependencies):
    row, = (line for line in (ROOT / "CLIENTS.md").read_text().splitlines()
            if line.startswith(f"| {skill} |"))
    assert dependencies <= set(row.split("|")[3].strip().split(", "))
