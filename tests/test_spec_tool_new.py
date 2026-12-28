"""tools/spec.py new, index, id and cite: files, ids and links that pass the checks as they are made."""
import re
import shutil
import subprocess
import sys

import pytest
from test_spec_tool import CASES, ENV, HISTORY, LOG, ROOT, TODAY, doc, git, repo, spec  # noqa: F401

from checks.anchors import check_anchors
from checks.doc_types import RESEARCH_TYPES, SOFTWARE_TYPES
from checks.index_book import check_index_book
from checks.refs import check_refs


def feature(repo, name="demo"):  # noqa: F811
    folder = repo / "docs/features" / name
    folder.mkdir(parents=True)
    return folder


def checks(repo):  # noqa: F811
    return subprocess.run([sys.executable, "-B", str(ROOT / "tools/run_spec_checks.py")], cwd=repo, env=ENV, capture_output=True, text=True).stdout


# new

@pytest.mark.parametrize("types", [SOFTWARE_TYPES, RESEARCH_TYPES], ids=["software", "research"])
def test_every_document_it_makes_passes_the_checks(repo, types):  # noqa: F811
    folder = feature(repo)
    (repo / "docs/INDEX.md").write_text("# Docs Index\n")
    for kind in types:
        spec(repo, "new", "demo", kind)
        assert (folder / kind / f"demo-{kind}.md").is_file()
    for kind, part in zip(types[:2], ("api", "storage")):
        assert f"](demo-{kind}-{part}.md)" in spec(repo, "new", "demo", kind, "--part", part)
    said = checks(repo)
    assert "# findings: 0" in said, said


def test_a_report_and_its_name(repo):  # noqa: F811
    folder = feature(repo)
    assert "--topic" in spec(repo, "new", "demo", "report", code=1)
    spec(repo, "new", "demo", "report", "--topic", "disk-full")
    assert (folder / f"report/demo-report-{TODAY}-disk-full.md").is_file()
    assert "# findings: 0" in checks(repo)


def test_a_feature_without_a_folder_waits_for_the_user(repo):  # noqa: F811
    feature(repo, "payments")
    said = spec(repo, "new", "payment", "prd", code=1)
    assert "ww feature create payment" in said and "confirm" in said and "payments" in said
    assert "mkdir -p docs/features/payment`" in said  # `ww feature create` makes no folder for a name it already knows
    assert not (repo / "docs/features/payment").exists()


def test_a_second_entry_a_wrong_part_and_a_clash_are_refused(repo):  # noqa: F811
    folder = feature(repo)
    assert "first" in spec(repo, "new", "demo", "design", "--part", "api", code=1)
    spec(repo, "new", "demo", "design")
    assert "--part" in spec(repo, "new", "demo", "design", code=1)
    spec(repo, "new", "demo", "impl-plan")
    assert "01-schema" in spec(repo, "new", "demo", "impl-plan", "--part", "schema", code=1)
    spec(repo, "new", "demo", "design", "--part", "api")
    assert "demo-design-api" in spec(repo, "new", "demo", "design", "--part", "apis", code=1)
    assert not (folder / "design/demo-design-apis.md").exists()
    spec(repo, "new", "demo", "design", "--part", "apis", "--clash-accepted")
    assert (folder / "design/demo-design-apis.md").is_file()


def test_a_dry_run_writes_nothing(repo):  # noqa: F811
    folder = feature(repo)
    assert "demo-prd.md" in spec(repo, "new", "demo", "prd", "--dry-run")
    assert not list(folder.iterdir())
    spec(repo, "new", "demo", "sort-table", "--dry-run")
    assert not list(folder.iterdir())


def test_the_sort_table_is_never_committed(repo):  # noqa: F811
    folder = feature(repo, "top/features/demo")
    assert "info/exclude" in spec(repo, "new", "demo", "sort-table")
    first = folder / f"raw/state/spec-ingest/{TODAY}-sort.md"
    assert "Target feature: top/features/demo\n" in first.read_text()
    assert "| Item | Text | Source | Doc type | Target feature |" in first.read_text()
    said = spec(repo, "new", "demo", "sort-table")
    assert f"{TODAY}-sort-2.md" in said and "info/exclude" not in said
    spec(repo, "new", "shed", "sort-table")
    draft = repo / f"docs/state/spec-ingest-shed/{TODAY}-sort.md"
    assert "Target feature: shed (proposed, not confirmed)" in draft.read_text()
    assert subprocess.run(["git", "status", "--porcelain"], cwd=repo, env=ENV, capture_output=True, text=True).stdout == ""
    assert not (repo / ".gitignore").exists()


def test_the_form_of_a_review_follows_what_is_reviewed(repo):  # noqa: F811
    feature(repo, "top/features/demo")
    assert "--topic" in spec(repo, "new", "demo", "review", code=1)
    spec(repo, "new", "demo", "review", "--topic", "limits")
    quick = repo / f"docs/features/top/features/demo/raw/review/{TODAY}-spec-review-limits-gaps.md"
    assert "# Gap Report — limits" in quick.read_text() and "## Worth Discussing (3)" in quick.read_text()
    spec(repo, "new", "top", "review", "--topic", "limits")  # a parent
    full = repo / f"docs/features/top/raw/review/{TODAY}-spec-review-limits.md"
    assert "# Review Report — limits" in full.read_text() and "| Finding | Evidence | Fix |" in full.read_text()
    spec(repo, "new", "demo", "review", "--topic", "limits", "--full")
    assert (quick.parent / f"{TODAY}-spec-review-limits.md").is_file()


@pytest.mark.parametrize("args", [("demo", "review", "--topic", "a/b"), ("demo", "review", "--topic", "../x"), ("../../out", "sort-table")])
def test_a_name_that_is_a_path_is_refused(repo, args):  # noqa: F811
    feature(repo)
    assert "short name" in spec(repo, "new", *args, code=1)
    assert not [p for p in repo.rglob("*.md")]


def test_a_draft_that_git_still_does_not_ignore_is_said(repo):  # noqa: F811
    feature(repo)
    (repo / ".gitignore").write_text("!docs/features/**/raw/\n")  # it goes before info/exclude
    for _ in range(2):
        assert "does not ignore" in spec(repo, "new", "demo", "sort-table")
    assert (repo / ".git/info/exclude").read_text().count("docs/state/") == 1


@pytest.mark.parametrize("name", ["*", "", "..", "/demo", "dem?"])
def test_a_pattern_is_no_name_of_a_feature(repo, name):  # noqa: F811
    folder = feature(repo)
    assert "no feature" in spec(repo, "id", name, "PRD", code=1)
    spec(repo, "new", name, "prd", code=1)
    spec(repo, "new", name, "sort-table", code=1)
    assert not list(folder.iterdir()) and not (repo / "docs/state").exists()


def test_it_works_from_an_installed_plugin_without_gh_or_ww(repo, tmp_path_factory):  # noqa: F811
    feature(repo)
    plugin = tmp_path_factory.mktemp("plugin")
    shutil.copytree(ROOT / "tools", plugin / "tools")
    shutil.copytree(ROOT / "skills/spec-organize/tests/checks", plugin / "skills/spec-organize/tests/checks")
    (repo / "below").mkdir()
    run = subprocess.run([sys.executable, "-B", str(plugin / "tools/spec.py"), "new", "demo", "prd"], cwd=repo / "below",
                         env=ENV | {"PATH": "/usr/bin:/bin"}, capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    assert (repo / "docs/features/demo/prd/demo-prd.md").is_file() and not (plugin / "docs").exists()


# index

def test_a_repository_without_specs_gets_no_index(repo):  # noqa: F811
    spec(repo, "index")
    assert not (repo / "docs").exists()


def test_an_index_grouped_by_type(repo):  # noqa: F811
    doc(repo, "prd", LOG)
    doc(repo, "prd", LOG, feature="top/features/sub", name="sub-prd.md")
    index = repo / "docs/INDEX.md"
    spec(repo, "index")
    assert index.read_text().count("- [") == 2 and not check_index_book(repo)
    doc(repo, "design", LOG)
    doc(repo, "design", LOG, feature="top/features/sub", name="sub-design.md")
    assert "+- [" in spec(repo, "index", "--check", code=1) and "design" not in index.read_text()
    spec(repo, "index")
    assert re.findall(r"^#+ (.*)", index.read_text(), re.M) == ["Docs Index", "demo", "prd", "design", "top", "prd", "design"]
    spec(repo, "index", "--check")


def test_an_index_kept_by_hand_stays_as_it_is_but_for_its_lines(repo):  # noqa: F811
    doc(repo, "prd", LOG)
    doc(repo, "design", LOG, feature="other")
    text = ("# Docs Index\n\nThe order of a book.\n\n## 2. Others\n\n- [other — design](features/other/design/other-design.md)\n\n"
            "## 1. The demo\n\nCovers it.\n\n- [an old title](features/demo/prd/demo-prd.md)\n- [gone](features/demo/how-to/demo-how-to.md)\n\n"
            "## Elsewhere\n\n- [The runbook](runbook.md)\n")
    (repo / "docs/INDEX.md").write_text(text)
    doc(repo, "test-plan", LOG)
    spec(repo, "index")
    assert (repo / "docs/INDEX.md").read_text() == text.replace(
        "[an old title]", "[demo — prd]").replace("- [gone](features/demo/how-to/demo-how-to.md)",
                                                  "- [demo — test-plan](features/demo/test-plan/demo-test-plan.md)")


def test_a_repository_without_an_index_gets_none_unasked(repo):  # noqa: F811
    feature(repo)
    spec(repo, "new", "demo", "prd")
    assert not (repo / "docs/INDEX.md").exists()
    spec(repo, "index", "--check")
    assert not (repo / "docs/INDEX.md").exists()


# id

def test_the_next_id_was_never_used_anywhere(repo):  # noqa: F811
    path = doc(repo, "prd", "\n**PRD-A** a, see spec-checks/PRD-X.\n\n| PRD-B | b |\n\nPRD-Q of another feature.\n")
    assert spec(repo, "id", "demo", "PRD").split()[0] == "PRD-C"
    git(repo, "add", "."), git(repo, "commit", "-qm", "one")
    path.write_text(path.read_text().replace("PRD-B", "PRD-D")), git(repo, "commit", "-qam", "two")
    path.write_text(path.read_text().replace("PRD-D", "PRD-B")), git(repo, "commit", "-qam", "three")
    assert spec(repo, "id", "demo", "PRD").split()[0] == "PRD-E"  # D stands in the history only
    git(repo, "checkout", "-qb", "side")
    doc(repo, "prd", "\n### PRD-Z — z\n", name="demo-prd-part.md")
    git(repo, "add", "."), git(repo, "commit", "-qm", "side"), git(repo, "checkout", "-q", "-")
    git(repo, "update-ref", "refs/remotes/origin/side", "side"), git(repo, "branch", "-qD", "side")
    assert spec(repo, "id", "demo", "PRD").split()[0] == "PRD-AA"  # Z on a remote branch, in a part


def test_an_id_that_only_the_resolution_of_a_merge_holds_counts(repo):  # noqa: F811
    path = doc(repo, "prd", "\n| PRD-A | a |\n")
    git(repo, "add", "."), git(repo, "commit", "-qm", "one"), git(repo, "checkout", "-qb", "side")
    git(repo, "commit", "-q", "--allow-empty", "-m", "side"), git(repo, "checkout", "-q", "-")
    git(repo, "merge", "-q", "--no-ff", "--no-commit", "side")
    path.write_text(path.read_text() + "| PRD-B | b |\n"), git(repo, "add", "."), git(repo, "commit", "-qm", "merge")
    path.write_text(path.read_text().replace("| PRD-B | b |\n", "")), git(repo, "commit", "-qam", "gone")
    assert spec(repo, "id", "demo", "PRD").split()[0] == "PRD-C"


def test_an_id_in_a_nested_list_or_below_an_earlier_folder_counts(repo):  # noqa: F811
    path = doc(repo, "prd", "\n- a group\n  - **PRD-B** nested\n")
    assert spec(repo, "id", "demo", "PRD").split()[0] == "PRD-C"
    path.write_text(path.read_text().replace("PRD-B", "PRD-F"))
    git(repo, "add", "."), git(repo, "commit", "-qm", "one")
    path.write_text(path.read_text().replace("PRD-F", "PRD-B")), git(repo, "commit", "-qam", "two")
    (repo / "docs/features/top/features").mkdir(parents=True)
    git(repo, "mv", "docs/features/demo", "docs/features/top/features/demo"), git(repo, "commit", "-qm", "moved")
    assert spec(repo, "id", "demo", "PRD").split()[0] == "PRD-G"  # F stands only in the history of the old folder


def test_the_first_id_and_an_unknown_prefix(repo):  # noqa: F811
    feature(repo)
    assert spec(repo, "id", "demo", "TST").split()[0] == "TST-A"
    assert re.fullmatch(r"REF-[A-Z]{3}", spec(repo, "id", "demo", "REF").split()[0])
    assert "QUES" in spec(repo, "id", "demo", "OQ", code=1)
    assert "ww feature create" in spec(repo, "id", "nowhere", "PRD", code=1)


# cite

def write_link(path, link):
    path.write_text(path.read_text() + f"\nSee {link}.\n")


def test_a_citation_opens_and_leads_home(repo):  # noqa: F811
    design = doc(repo, "design", "\n### DSGN-A — how\n\nText.\n")
    doc(repo, "decision-history", HISTORY + LOG)
    doc(repo, "test-plan", CASES + LOG)
    doc(repo, "decision-history", HISTORY + LOG, feature="other")
    links = [spec(repo, "cite", str(design), ident).splitlines()[0] for ident in ("ARD-A", "DSGN-A", "TST-A", "other/ARD-B")]
    assert links == ["[ARD-A](../decision-history/demo-decision-history.md#ard-a)", "[DSGN-A](#dsgn-a--how)",
                     "[TST-A](../test-plan/demo-test-plan.md)", "[other/ARD-B](../../other/decision-history/other-decision-history.md#ard-b)"]
    for link in links:
        write_link(design, link)
    assert not check_anchors(design)


def test_a_passage_without_an_id_gets_one_once(repo):  # noqa: F811
    home = doc(repo, "prd", "\n## Overview\n\nA limit holds\nfor all.\n\n- an item\n\n| a | b |\n|---|---|\n| c | d |\n" + LOG)
    design = doc(repo, "design", "\nText.\n")
    lines = home.read_text().splitlines()
    at = lines.index("for all.") + 1
    said = spec(repo, "cite", str(design), f"{home}:{at}")
    link = said.splitlines()[0]
    ident = re.fullmatch(r"\[(REF-[A-Z]{3})\]\(\.\./prd/demo-prd\.md#ref-[a-z]{3}\)", link)[1]
    assert "log" in said and str(home) in said
    assert f'## Overview\n\n<a id="{ident.lower()}"></a>\n\nA limit holds\nfor all.\n' in home.read_text()
    write_link(design, link)
    assert not check_refs(repo / "docs/features") and not check_anchors(design)
    once = home.read_text()
    assert spec(repo, "cite", str(design), f"{home}:{at + 2}").splitlines()[0] == link  # it has one now
    assert spec(repo, "cite", str(design), ident).splitlines()[0] == link
    assert home.read_text() == once
    for line in ("- an item", "| c | d |", "## Overview", ""):
        assert "paragraph" in spec(repo, "cite", str(design), f"{home}:{once.splitlines().index(line) + 1}", code=1)
    assert home.read_text() == once


def test_the_frontmatter_is_no_paragraph(repo):  # noqa: F811
    home, design = doc(repo, "prd", LOG), doc(repo, "design", "\nText.\n")
    before = home.read_text()
    for line in (1, 3, 5):
        assert "paragraph" in spec(repo, "cite", str(design), f"{home}:{line}", code=1)
    assert home.read_text() == before


def test_what_cannot_be_cited_is_refused(repo):  # noqa: F811
    design = doc(repo, "design", "\nText.\n")
    history = doc(repo, "decision-history", HISTORY + LOG)
    assert "ARD-Z" in spec(repo, "cite", str(design), "ARD-Z", code=1)
    spec(repo, "decide", "demo", "--title", "three", "--reason", "r", "--rejected", "x", "--depends-on", "none", "--supersedes", "ARD-A")
    assert "ARD-C" in spec(repo, "cite", str(design), "ARD-A", code=1)
    spec(repo, "cite", str(history), "ARD-A")
    skill = repo / "skills/x/SKILL.md"
    skill.parent.mkdir(parents=True)
    skill.write_text("# x\n")
    assert "docs/features" in spec(repo, "cite", str(skill), "ARD-C", code=1)


def test_a_paragraph_with_an_id_of_its_own_is_cited_by_it(repo):  # noqa: F811
    home = doc(repo, "prd", "\n## Functional Requirements\n\n**PRD-A** a limit\nfor all.\n" + LOG)
    design = doc(repo, "design", "\nText.\n")
    before = home.read_text()
    assert "PRD-A" in spec(repo, "cite", str(design), f"{home}:{before.splitlines().index('for all.') + 1}", code=1)
    assert home.read_text() == before


def test_a_draft_in_raw_is_no_home(repo):  # noqa: F811
    design, draft = doc(repo, "design", "\nText.\n"), doc(repo, "raw", "\nA note.\n", name="n.md")
    before = draft.read_text()
    assert "raw" in spec(repo, "cite", str(design), f"{draft}:9", code=1)
    assert draft.read_text() == before


def test_an_anchor_below_a_code_block_stands_on_a_line_of_its_own(repo):  # noqa: F811
    home, design = doc(repo, "prd", "\n```\ncode\n```\nA limit.\n" + LOG), doc(repo, "design", "\nText.\n")
    write_link(design, spec(repo, "cite", str(design), f"{home}:{home.read_text().splitlines().index('A limit.') + 1}").splitlines()[0])
    assert not check_refs(repo / "docs/features") and not check_anchors(design)


def test_a_setting_that_colors_the_output_of_git_hides_no_used_id(repo):  # noqa: F811
    path = doc(repo, "prd", "\n- **PRD-A** one\n- **PRD-B** two\n")
    git(repo, "add", "."), git(repo, "commit", "-qm", "x")
    path.write_text(path.read_text().replace("- **PRD-B** two\n", ""))
    git(repo, "commit", "-qam", "y"), git(repo, "config", "color.ui", "always")
    assert spec(repo, "id", "demo", "PRD").strip() == "PRD-C"


def test_no_id_is_given_when_the_history_cannot_be_read(repo):  # noqa: F811
    doc(repo, "prd", "\n- **PRD-A** one\n")
    git(repo, "add", "."), git(repo, "commit", "-qm", "x")
    for file in (repo / ".git/objects").glob("??/*"):
        file.unlink()
    assert "history" in spec(repo, "id", "demo", "PRD", code=1)


def test_a_file_in_the_history_that_is_not_utf_8_and_a_numbered_heading(repo):  # noqa: F811
    path = doc(repo, "prd", "")
    path.write_bytes("旧的".encode("gbk"))
    git(repo, "add", "."), git(repo, "commit", "-qm", "x")
    doc(repo, "prd", "\n### 1. PRD-A — first\n")
    assert spec(repo, "id", "demo", "PRD").strip() == "PRD-B"


def test_an_index_with_other_line_ends_is_refused_and_left_alone(repo):  # noqa: F811
    feature(repo)
    path = repo / "docs/INDEX.md"
    path.write_bytes(b"# Docs Index\r\n")
    assert "line end" in spec(repo, "index", code=1)
    assert path.read_bytes() == b"# Docs Index\r\n"
