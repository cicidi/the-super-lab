"""check_skills.py reads the method files beside a SKILL.md, not only SKILL.md."""
import sys
from pathlib import Path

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


def test_retired_name_is_reported_except_under_a_history_heading(tmp_path, capsys):
    d = make(tmp_path, "# Method\n\nUse `to-spec` first.\n")
    assert check_skills.main([str(d)]) == 1
    assert "METHOD.md:3 retired: to-spec" in capsys.readouterr().out
    (d / "METHOD.md").write_text("# Method\n\n## Upstream notice\n\nAdapted from\n`to-spec` in that repo.\n", encoding="utf-8")
    assert check_skills.main([str(d)]) == 0
