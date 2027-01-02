"""check_skills.py reads the method files beside a SKILL.md, not only SKILL.md."""
import re
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import check_skills  # noqa: E402

SKILL = "---\nname: demo\ndescription: Use when testing.\n---\n\n# demo\n\nRead [the method](METHOD.md).\n"


def make(tmp_path, method_text):
    d = tmp_path / "demo"
    d.mkdir()
    (d / "SKILL.md").write_text(SKILL, encoding="utf-8")
    (d / "METHOD.md").write_text(method_text, encoding="utf-8")
    return d


def test_dead_link_in_a_method_file_is_reported(tmp_path, capsys):
    d = make(tmp_path, "# Method\n\nSee [the notes](missing.md).\n")
    assert check_skills.main([str(d)]) == 1
    out = capsys.readouterr().out
    assert "METHOD.md:3 link: missing.md does not resolve" in out


def test_unknown_skill_in_a_method_file_is_reported(tmp_path, capsys):
    d = make(tmp_path, "# Method\n\nThen run `/no-such-skill-here`.\n")
    assert check_skills.main([str(d)]) == 1
    assert "METHOD.md:3 skill-ref: /no-such-skill-here" in capsys.readouterr().out


def test_clean_method_file_passes_and_needs_no_frontmatter(tmp_path, capsys):
    d = make(tmp_path, "# Method\n\nBack to [the entry](SKILL.md).\n")
    assert check_skills.main([str(d)]) == 0
    assert "findings: 0" in capsys.readouterr().out


def test_a_description_starts_with_use_when(tmp_path, capsys):
    d = make(tmp_path, "# Method\n")
    said = "frontmatter: description does not start with"
    for wrong in ("Load this FIRST, whenever something is tested.", "Testing. Use when testing.",
                  "Not an entry skill. Use demo-write."):  # only the skills in REFERENCE_ONLY may say this
        (d / "SKILL.md").write_text(SKILL.replace("Use when testing.", wrong), encoding="utf-8")
        assert check_skills.main([str(d)]) == 1, wrong
        assert said in capsys.readouterr().out, wrong
    d = d.rename(tmp_path / "spec-pipeline")
    text = SKILL.replace("name: demo", "name: spec-pipeline")
    for description, code in (("Not an entry skill. Use spec-write.", 0), ("Holds the standard. Not an entry skill.", 1)):
        (d / "SKILL.md").write_text(text.replace("Use when testing.", description), encoding="utf-8")
        assert check_skills.main([str(d)]) == code, description
        assert (said in capsys.readouterr().out) == bool(code), description


def test_a_conflict_left_by_a_merge_is_reported(tmp_path, capsys):
    # `update_imported_skills.py merge` records the new commit, so its `check` says nothing about the marks.
    d = make(tmp_path, "# Method\n\n```\n<<<<<<< ours\na\n=======\nb\n>>>>>>> source now\n```\n")
    assert check_skills.main([str(d)]) == 1
    out = capsys.readouterr().out
    assert "METHOD.md:4 conflict:" in out and "METHOD.md:8 conflict:" in out
    (d / "METHOD.md").write_text("Title\n=======\n\n```\ncat <<<<<<< x\n```\n", encoding="utf-8")
    assert check_skills.main([str(d)]) == 0


def test_retired_name_is_reported_except_under_a_history_heading(tmp_path, capsys):
    d = make(tmp_path, "# Method\n\nUse `to-spec` first.\n")
    assert check_skills.main([str(d)]) == 1
    assert "METHOD.md:3 retired: to-spec" in capsys.readouterr().out
    (d / "METHOD.md").write_text("# Method\n\n## Upstream notice\n\nAdapted from\n`to-spec` in that repo.\n", encoding="utf-8")
    assert check_skills.main([str(d)]) == 0


def test_imported_skill_needs_its_source_and_the_authors_licence(tmp_path, capsys):
    d = tmp_path / "import-skills" / "demo"
    d.mkdir(parents=True)
    (d / "METHOD.md").write_text("# Method\n", encoding="utf-8")
    (d / "SKILL.md").write_text(SKILL, encoding="utf-8")
    assert check_skills.main([str(d)]) == 1
    out = capsys.readouterr().out
    for what in ("metadata.source_author missing", "metadata.source_url missing", "metadata.imported missing", "LICENSE missing",
                 "no `## When to Use` section", "no `## When NOT to Use` section"):
        assert what in out

    (d / "SKILL.md").write_text(SKILL.replace(
        "testing.\n---", "testing.\nmetadata:\n  source_author: someone\n  source_url: https://github.com/a/b/blob/main/SKILL.md\n  imported: '2026-01-02'\n---")
        + "\n## When to Use\n\n```\n## When NOT to Use\n```\n", encoding="utf-8")
    (d / "LICENSE").write_text("Copyright (c) someone\n", encoding="utf-8")
    assert check_skills.main([str(d)]) == 1  # a heading in a code block is none
    out = capsys.readouterr().out
    assert "no `## When NOT to Use` section" in out and "no `## When to Use` section" not in out
    with (d / "SKILL.md").open("a", encoding="utf-8") as f:
        f.write("\n## When NOT to Use\n\n- Never.\n")
    (d / "LICENSE").write_text("Copyright (c) someone\n", encoding="utf-8")
    assert check_skills.main([str(d)]) == 1  # a branch moves; the version must be a commit
    assert "source_url does not name a GitHub file at a full commit sha" in capsys.readouterr().out
    text = (d / "SKILL.md").read_text(encoding="utf-8")
    (d / "SKILL.md").write_text(text.replace("/main/", f"/{'a' * 40}/"), encoding="utf-8")
    for wrong in ("", (check_skills.ROOT / "LICENSE").read_text(encoding="utf-8")):  # empty, or this repo's own
        (d / "LICENSE").write_text(wrong, encoding="utf-8")
        assert check_skills.main([str(d)]) == 1
    (d / "LICENSE").write_text("Copyright (c) someone\n", encoding="utf-8")
    assert check_skills.main([str(d)]) == 0


def test_another_authors_skill_outside_import_skills_is_reported(tmp_path, capsys):
    d = make(tmp_path, "# Method\n")
    (d / "SKILL.md").write_text(SKILL.replace("testing.\n---", "testing.\nmetadata:\n  source_author: someone\n---"),
                                encoding="utf-8")
    assert check_skills.main([str(d)]) == 1
    assert "import: by someone, so it belongs in import-skills/" in capsys.readouterr().out
    (d / "SKILL.md").write_text(SKILL.replace("testing.\n---", "testing.\nmetadata: {source_author: cicidi}\n---"),
                                encoding="utf-8")
    assert check_skills.main([str(d)]) == 0


def test_the_same_name_in_two_skill_folders_is_reported(tmp_path, capsys, monkeypatch):
    for root in ("skills", "personal-skills"):
        d = tmp_path / root / "demo"
        d.mkdir(parents=True)
        (d / "SKILL.md").write_text(SKILL, encoding="utf-8")
        (d / "METHOD.md").write_text("# Method\n", encoding="utf-8")
    monkeypatch.setattr(check_skills, "ROOT", tmp_path)
    assert check_skills.main([]) == 1
    assert "skills/demo/SKILL.md:1 duplicate: demo is also in personal-skills/" in capsys.readouterr().out


def test_a_path_on_one_machine_is_reported(tmp_path, capsys):
    d = make(tmp_path, "# Method\n\nSee `/home/someone/notes.md`.\n")
    assert check_skills.main([str(d)]) == 1
    assert "METHOD.md:3 home-path: /home/someone/" in capsys.readouterr().out


def test_readme_and_the_folders_must_agree(tmp_path, capsys, monkeypatch):
    d = tmp_path / "skills" / "demo"
    d.mkdir(parents=True)
    (d / "SKILL.md").write_text(SKILL, encoding="utf-8")
    (d / "METHOD.md").write_text("# Method\n", encoding="utf-8")
    (tmp_path / "README.md").write_text("| [gone](personal-skills/gone/) | x |\n", encoding="utf-8")
    monkeypatch.setattr(check_skills, "ROOT", tmp_path)
    assert check_skills.main([]) == 1
    out = capsys.readouterr().out
    assert "skills/demo is not listed" in out and "personal-skills/gone is listed but does not exist" in out
    (tmp_path / "README.md").write_text("| [demo](skills/demo/) | x |\n", encoding="utf-8")
    # A skill written here also names its spec (skill-factory ARD-J).
    (tmp_path / "demo-design.md").write_text("# demo\n\n## Flow\n", encoding="utf-8")
    (d / "SKILL.md").write_text(SKILL + "\nSpec: `demo-design.md` in this repository.\n", encoding="utf-8")
    assert check_skills.main([]) == 1
    assert "expected demo in S" in capsys.readouterr().out
    (tmp_path / "CLIENTS.md").write_text("| demo | S | none | git | Listed | Listed |\n")
    path = d / "SKILL.md"
    path.write_text(path.read_text() + "Client workflow and Offline. Call the Skill tool with demo.\n")
    assert check_skills.main([]) == 1
    assert "portable loading" in capsys.readouterr().out
    path.write_text(path.read_text().replace("Call the Skill tool with", "Load"))
    assert check_skills.main([]) == 0


def _plugin_repo(tmp_path, monkeypatch, root, method_text):
    """A skill in <root>/demo of a fake repo, with one standard file in skills/other/."""
    (tmp_path / "skills/other").mkdir(parents=True)
    (tmp_path / "skills/other/STANDARD.md").write_text("x\n", encoding="utf-8")
    (tmp_path / "personal-skills/tool").mkdir(parents=True)
    (tmp_path / "personal-skills/tool/run.py").write_text("x\n", encoding="utf-8")
    d = tmp_path / root / "demo"
    d.mkdir(parents=True, exist_ok=True)
    # A skill written here names its spec (skill-factory ARD-J).
    (tmp_path / "demo-design.md").write_text("# demo\n\n## Flow\n", encoding="utf-8")
    (d / "SKILL.md").write_text(SKILL + "\nSpec: `demo-design.md` in this repository.\n", encoding="utf-8")
    (d / "METHOD.md").write_text(method_text, encoding="utf-8")
    monkeypatch.setattr(check_skills, "ROOT", tmp_path)
    return d


def test_plugin_root_paths_must_exist_in_the_plugin(tmp_path, capsys, monkeypatch):
    """skills/ ships with the repo root as the plugin root (install-and-uninstall DSGN-A)."""
    d = _plugin_repo(tmp_path, monkeypatch, "skills", "# Method\n\nRead `${CLAUDE_PLUGIN_ROOT}/skills/other/STANDARD.md`.\n")
    assert check_skills.main([str(d)]) == 0
    (d / "METHOD.md").write_text("# Method\n\nRead `${CLAUDE_PLUGIN_ROOT}/skills/other/GONE.md`.\n", encoding="utf-8")
    assert check_skills.main([str(d)]) == 1
    assert "METHOD.md:3 plugin-path: skills/other/GONE.md does not exist" in capsys.readouterr().out


def test_import_skills_cannot_reach_the_repo_root(tmp_path, capsys, monkeypatch):
    """import-skills/ is a plugin of its own, rooted at that folder (skill-factory ARD-I)."""
    d = _plugin_repo(tmp_path, monkeypatch, "import-skills", "# Method\n\nRead `${CLAUDE_PLUGIN_ROOT}/demo/SKILL.md`.\n")
    check_skills.main([str(d)])  # the demo skill has no source metadata, so only the path finding is looked at
    assert "plugin-path" not in capsys.readouterr().out
    (d / "METHOD.md").write_text("# Method\n\nRead `${CLAUDE_PLUGIN_ROOT}/skills/other/STANDARD.md`.\n", encoding="utf-8")
    assert check_skills.main([str(d)]) == 1
    assert "plugin-path: skills/other/STANDARD.md does not exist under import-skills/" in capsys.readouterr().out


def test_personal_skills_have_personal_skills_as_their_plugin_root(tmp_path, capsys, monkeypatch):
    d = _plugin_repo(tmp_path, monkeypatch, "personal-skills", "# Method\n\nRun `${CLAUDE_PLUGIN_ROOT}/tool/run.py`.\n")
    assert check_skills.main([str(d)]) == 0
    (d / "METHOD.md").write_text("# Method\n\nRun `${CLAUDE_PLUGIN_ROOT}/personal-skills/tool/run.py`.\n", encoding="utf-8")
    assert check_skills.main([str(d)]) == 1
    assert "plugin-path: personal-skills/tool/run.py does not exist under personal-skills/" in capsys.readouterr().out


@pytest.mark.parametrize("other", ["import-skills", "personal-skills"])
def test_a_path_into_another_plugin_is_reported_though_the_file_is_here(tmp_path, capsys, monkeypatch, other):
    """The copy beside skills/ is not the one Claude Code loads: the skill is in a plugin of its own, or not installed."""
    d = _plugin_repo(tmp_path, monkeypatch, "skills", f"# Method\n\nUse `${{CLAUDE_PLUGIN_ROOT}}/{other}/wayfinder/`.\n")
    (tmp_path / other / "wayfinder").mkdir(parents=True)
    assert check_skills.main([str(d)]) == 1
    assert f"METHOD.md:3 plugin-path: {other}/wayfinder/ is in another plugin; name the skill instead" in capsys.readouterr().out


def test_a_relative_link_out_of_the_skill_folder_is_reported(tmp_path, capsys, monkeypatch):
    d = _plugin_repo(tmp_path, monkeypatch, "skills", "# Method\n\nSee [the standard](../other/STANDARD.md).\n")
    assert check_skills.main([str(d)]) == 1
    assert "METHOD.md:3 escape: ../other/STANDARD.md leaves the skill folder" in capsys.readouterr().out


SPEC_LINE = "Spec: `{}` in the the-super-lab repository (flow diagrams: its `Flow` section).\n"


def test_spec_line_must_name_a_design_that_has_a_flow_section(tmp_path, capsys):
    d = make(tmp_path, "# Method\n")
    skill = d / "SKILL.md"
    cases = {
        "docs/features/no-such/design/no-such-design.md": "spec: docs/features/no-such/design/no-such-design.md does not exist",
        "docs/features/skill-factory/features/bug/prd/bug-prd.md": "has no `## Flow` section",
    }
    for target, message in cases.items():
        skill.write_text(SKILL + "\n" + SPEC_LINE.format(target), encoding="utf-8")
        assert check_skills.main([str(d)]) == 1
        assert message in capsys.readouterr().out
    skill.write_text(SKILL + "\n" + SPEC_LINE.format("docs/features/skill-factory/features/bug/design/bug-design.md"),
                     encoding="utf-8")
    assert check_skills.main([str(d)]) == 0


def test_spec_line_may_give_the_path_from_the_plugin_root(tmp_path, capsys, monkeypatch):
    d = _plugin_repo(tmp_path, monkeypatch, "skills", "# Method\n")
    (d / "SKILL.md").write_text(SKILL + "\nSpec: `${CLAUDE_PLUGIN_ROOT}/demo-design.md` (flow diagrams).\n", encoding="utf-8")
    assert check_skills.main([str(d)]) == 0
    (tmp_path / "demo-design.md").write_text("# demo\n", encoding="utf-8")
    assert check_skills.main([str(d)]) == 1
    assert "spec: demo-design.md has no `## Flow` section" in capsys.readouterr().out


def test_a_skill_written_here_needs_a_spec_line_and_an_imported_one_does_not(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(check_skills, "ROOT", tmp_path)
    for root in ("skills", "personal-skills", "import-skills"):
        d = tmp_path / root / f"demo-{root}"
        d.mkdir(parents=True)
        (d / "SKILL.md").write_text(SKILL, encoding="utf-8")
        check_skills.main([str(d)])
        out = capsys.readouterr().out
        assert ("spec: no `Spec:` line" in out) == (root != "import-skills"), (root, out)


def test_the_old_name_skill_is_an_ordinary_word_not_a_retired_skill():
    """`skills/skill/` was renamed skill-builder (skill-factory ARD-K); every file still says "skill"."""
    assert "skill" not in check_skills.retired_names(check_skills.skill_names())


def test_a_dead_link_is_reported_on_a_line_about_an_old_name_too(tmp_path, capsys, monkeypatch):
    """Such a line may name a skill that is gone; what it links to is followed like any other link."""
    text = ("# Method\n\nThis replaces `/no-such-skill-here`.\n"
            "The two were merged, see [the notes](missing.md).\n"
            "It replaces `${CLAUDE_PLUGIN_ROOT}/skills/other/GONE.md`.\n")
    d = _plugin_repo(tmp_path, monkeypatch, "skills", text)
    assert check_skills.main([str(d)]) == 1
    out = capsys.readouterr().out
    assert "METHOD.md:4 link: missing.md" in out and "METHOD.md:5 plugin-path: skills/other/GONE.md" in out
    assert "skill-ref" not in out


def test_every_way_to_write_a_link_is_checked(tmp_path, capsys):
    d = make(tmp_path, '# Method\n\n[a](one.md "a title")\n[b](<two words.md>)\n[c](SKILL.md "here")\n[d](<METHOD.md>)\n')
    assert check_skills.main([str(d)]) == 1
    out = capsys.readouterr().out
    assert "METHOD.md:3 link: one.md" in out and "METHOD.md:4 link: two words.md" in out
    assert "findings: 2" in out


def test_a_code_block_ends_only_at_its_own_fence(tmp_path, capsys):
    """A block that shows another fence hid every line after it."""
    for block in ("````md\n```\n````", "```\n~~~\n```", "```md\n```bash\n```", "- step\n  ```\n  [x](in-the-block.md)\n  ```"):
        d = tmp_path / str(len(list(tmp_path.iterdir())))
        d.mkdir()
        make(d, f"# Method\n\n{block}\n\nSee [the notes](missing.md).\n")
        assert check_skills.main([str(d / "demo")]) == 1, block
        out = capsys.readouterr().out
        assert "link: missing.md" in out and "findings: 1" in out, (block, out)


def test_a_broken_skill_is_a_finding_and_not_a_crash(tmp_path, capsys):
    d = make(tmp_path, "# Method\n")
    for head in ("- a", "just words"):
        (d / "SKILL.md").write_text(f"---\n{head}\n---\n\n# demo\n", encoding="utf-8")
        assert check_skills.main([str(d)]) == 1
        assert "frontmatter: not a list of `key: value` lines" in capsys.readouterr().out
    (d / "SKILL.md").unlink()
    assert check_skills.main([str(d)]) == 1
    assert "frontmatter: no SKILL.md" in capsys.readouterr().out


FRAGMENTS = ('# Method\n\n## Step one\n\n<a id="ref-kqt"></a>\n\nA rule.\n\n'
             "[a](SKILL.md#demo) [b](#step-one) [c](METHOD.md#ref-kqt) [d](<SKILL.md#demo>) [e](#) [f](run.py#L3) [g](#step%2Done)\n")


def test_a_fragment_that_is_a_heading_or_an_anchor_of_the_file_passes(tmp_path, capsys):
    d = make(tmp_path, FRAGMENTS)
    (d / "run.py").write_text("x\n", encoding="utf-8")  # only a markdown file is read for its headings
    assert check_skills.main([str(d)]) == 0, capsys.readouterr().out


def test_a_fragment_that_is_no_heading_and_no_anchor_of_the_file_is_reported(tmp_path, capsys):
    d = make(tmp_path, "# Method\n\n```\n## Only in code\n```\n\n[a](SKILL.md#gone) and [b](#step-two)\n[c](#only-in-code)\n")
    assert check_skills.main([str(d)]) == 1
    out = capsys.readouterr().out
    assert "METHOD.md:7 link: SKILL.md#gone does not resolve: SKILL.md has no heading or anchor `gone`" in out
    assert "METHOD.md:7 link: #step-two does not resolve: METHOD.md has no heading or anchor `step-two`" in out
    assert "METHOD.md:8 link: #only-in-code does not resolve" in out
    assert "findings: 3" in out


def test_a_fragment_in_a_file_outside_the_skill_folder_is_not_followed(tmp_path, capsys, monkeypatch):
    d = _plugin_repo(tmp_path, monkeypatch, "skills", "# Method\n\nSee [the standard](../other/STANDARD.md#gone).\n")
    assert check_skills.main([str(d)]) == 1
    out = capsys.readouterr().out
    assert "METHOD.md:3 escape: ../other/STANDARD.md#gone leaves the skill folder" in out and "findings: 1" in out


CITE = "# Method\n\nThe rule: `${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Citing.\n"


def test_conventions_ships_with_the_plugin():
    """Skills cite the rules in CONVENTIONS.md (skill-factory ARD-R). The the-super-lab plugin is this
    repository at master, so the file ships when git tracks it."""
    root = Path(__file__).resolve().parent.parent

    def git(*args):
        return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True).returncode

    assert git("ls-files", "--error-unmatch", "CONVENTIONS.md") == 0, "git does not track CONVENTIONS.md"
    assert git("check-ignore", "-q", "CONVENTIONS.md") == 1, "CONVENTIONS.md is ignored"
    text = (root / "CONVENTIONS.md").read_text(encoding="utf-8")
    assert re.search(r"^## Citing$", text, re.M), "skills cite the section `Citing`"


def test_a_skill_of_the_root_plugin_can_name_conventions(tmp_path, capsys, monkeypatch):
    d = _plugin_repo(tmp_path, monkeypatch, "skills", CITE)
    assert check_skills.main([str(d)]) == 1
    assert "METHOD.md:3 plugin-path: CONVENTIONS.md does not exist under ./" in capsys.readouterr().out
    (tmp_path / "CONVENTIONS.md").write_text("## Citing\n", encoding="utf-8")
    assert check_skills.main([str(d)]) == 0


def test_a_personal_skill_cannot_name_conventions(tmp_path, capsys, monkeypatch):
    d = _plugin_repo(tmp_path, monkeypatch, "personal-skills", CITE)
    (tmp_path / "CONVENTIONS.md").write_text("## Citing\n", encoding="utf-8")
    assert check_skills.main([str(d)]) == 1
    assert "plugin-path: CONVENTIONS.md does not exist under personal-skills/" in capsys.readouterr().out
