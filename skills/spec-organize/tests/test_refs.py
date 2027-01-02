"""TST-BL: `refs` reports a REF id or a citation of one that is written wrongly (ARD-EF)."""

from pathlib import Path

import pytest

from checks.anchors import check_anchors
from checks.ids import check_ids
from checks.refs import check_refs

FIX = Path(__file__).resolve().parent / "fixtures"
HOME = '# Design\n\n<a id="ref-kqt"></a>\n\nA run stops after three failures.\n'
HOME_FILE = "base/design/base-design.md"
USER_FILE = "user/prd/user-prd.md"
CITE = "[REF-KQT](../../base/design/base-design.md#ref-kqt)"


def _tree(tmp_path: Path, files: dict[str, str]) -> Path:
    """Write the files under `docs/features` of a new repository; the folder the check is given."""
    root = tmp_path / "docs/features"
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return root


def _found(root: Path) -> list[tuple[str, str]]:
    """(file inside docs/features:line, message) of every finding."""
    findings = check_refs(root)
    assert all(f.check == "refs" and f.level == "must" for f in findings)
    return [(Path(f.path).relative_to(root).as_posix(), f.message) for f in findings]


def _one(root: Path) -> tuple[str, str]:
    found = _found(root)
    assert len(found) == 1, found
    return found[0]


def test_a_home_and_its_citation_in_another_feature_pass(tmp_path):
    root = _tree(tmp_path, {HOME_FILE: HOME, USER_FILE: f"# PRD\n\nThe limit is in {CITE}.\n"})
    assert _found(root) == []
    assert check_anchors(root / USER_FILE) == []


def test_a_tree_given_by_a_relative_path_is_read_the_same(tmp_path, monkeypatch):
    _tree(tmp_path, {HOME_FILE: HOME, USER_FILE: f"# PRD\n\nThe limit is in {CITE}.\n"})
    monkeypatch.chdir(tmp_path)
    assert check_refs(Path("docs/features")) == []


def test_a_citation_inside_the_home_file_passes(tmp_path):
    root = _tree(tmp_path, {HOME_FILE: HOME + "\nSee [REF-KQT](#ref-kqt) above.\n"})
    assert _found(root) == []


def test_a_home_that_nobody_cites_is_fine(tmp_path):
    assert _found(_tree(tmp_path, {HOME_FILE: HOME})) == []


def test_an_example_in_inline_code_is_not_read(tmp_path):
    text = 'Write `<a id="ref-abc"></a>` and cite it as `[REF-ABC](x.md#ref-abc)`, never as `REF-ABC` or ``REF-12``.\n'
    assert _found(_tree(tmp_path, {HOME_FILE: HOME + "\n" + text})) == []


@pytest.mark.parametrize("example", [
    '```markdown\n<a id="ref-abc"></a>\nNo empty line. REF-ABC, [REF-ABC](x.md#ref-xyz), [REF-12](x.md)\n```\n',
    '- step\n\n  ~~~\n  <a id="ref-kqt"></a>\n  ~~~\n',
    '<!-- <a id="ref-kqt"></a> moved from REF-ABC,\nsee [REF-ABC](x.md) -->\n',
    'An example:\n\n    <a id="ref-kqt"></a>\n    REF-ABC\n',
])
def test_an_example_in_a_code_block_or_a_comment_is_not_read(tmp_path, example):
    assert _found(_tree(tmp_path, {HOME_FILE: HOME + "\n" + example})) == []


def test_two_homes_for_one_id_are_reported_with_both_places(tmp_path):
    root = _tree(tmp_path, {HOME_FILE: HOME, "user/design/user-design.md": "---\nfeature: user\n---\n\n" + HOME})
    assert _one(root) == ("user/design/user-design.md:7", "REF-KQT has a second home; the first is base/design/base-design.md:3")


def test_every_home_after_the_first_is_reported(tmp_path):
    again = '\n<a id="ref-kqt"></a>\n\nAgain.\n'
    found = _found(_tree(tmp_path, {HOME_FILE: HOME + again + again}))
    assert found == [(f"base/design/base-design.md:{n}", "REF-KQT has a second home; the first is base/design/base-design.md:3") for n in (7, 11)]


def test_two_homes_in_one_file_are_reported_too(tmp_path):
    root = _tree(tmp_path, {HOME_FILE: HOME + '\n<a id="ref-kqt"></a>\n\nAgain.\n'})
    assert _one(root) == ("base/design/base-design.md:7", "REF-KQT has a second home; the first is base/design/base-design.md:3")


@pytest.mark.parametrize("home, line, word", [
    ('<a id="ref-kqt"></a> A run stops.\n', 1, "a line of its own"),
    ('A run stops. <a id="ref-kqt"></a>\n\nNext.\n', 1, "a line of its own"),
    ("<a id='ref-kqt'></a>\n\nA run stops.\n", 1, "a line of its own"),
    ('<a name="ref-kqt"></a>\n\nA run stops.\n', 1, "a line of its own"),
    ('<span id="ref-kqt"></span>\n\nA run stops.\n', 1, "a line of its own"),
    ('Before.\n\n<a id="ref-kqt"></a>\nA run stops.\n', 3, "followed by an empty line"),
    ('<a id="ref-kqt"></a>\n```\ncode\n```\n', 1, "followed by an empty line"),
    ('<a id="ref-kqt"></a> <!-- note -->\n\nA run stops.\n', 1, "a line of its own"),  # the line as written, not the prose
    ('Text right above the anchor.\n<a id="ref-kqt"></a>\n\nA run stops.\n', 2, "an empty line above it"),
    ('<!-- a note -->\n<a id="ref-kqt"></a>\n\nA run stops.\n', 2, "an empty line above it"),
    ('## Limits\n<a id="ref-kqt"></a>\nA run stops.\n', 2, "an empty line above it"),  # one anchor, one finding
])
def test_an_anchor_that_the_page_builder_would_not_keep_is_reported(tmp_path, home, line, word):
    place, message = _one(_tree(tmp_path, {HOME_FILE: home}))
    assert place == f"base/design/base-design.md:{line}"
    assert "REF-KQT" in message and word in message


def test_an_anchor_at_the_end_of_the_file_or_beside_another_anchor_is_kept(tmp_path):
    root = _tree(tmp_path, {HOME_FILE: '<a id="glossary"></a><a id="ref-kqt"></a>\n\nA run stops.\n\n<a id="ref-abc"></a>'})
    assert _found(root) == []


@pytest.mark.parametrize("home, line", [
    ('<a id="ref-kqt"></a>\nA run stops.\n', 1),
    ('Text right above the next anchor.\n<a id="ref-kqt"></a>\n\nA user may have five projects.\n', 2),
])
def test_a_wrongly_placed_home_is_still_the_home_of_its_id(tmp_path, home, line):
    """One problem, one finding: the citation of that id is not reported as well."""
    root = _tree(tmp_path, {HOME_FILE: home, USER_FILE: f"See {CITE}.\n"})
    assert [place for place, _ in _found(root)] == [f"base/design/base-design.md:{line}"]


@pytest.mark.parametrize("ident", ["ref-12", "ref-ab", "ref-abcd", "ref-", "REF-KQT", "ref-Kqt", "ref-kqt-a"])
def test_an_anchor_id_that_is_not_ref_and_three_small_letters_is_reported(tmp_path, ident):
    place, message = _one(_tree(tmp_path, {HOME_FILE: f'# Design\n\n<a id="{ident}"></a>\n\nA run stops.\n'}))
    assert place == "base/design/base-design.md:3"
    assert message == f"anchor id `{ident}` is not `ref-` plus three lower-case letters"


def test_other_anchors_are_left_alone(tmp_path):
    text = '<a id="glossary"></a> Words.\n<a id="reference"></a> More.\n<a id="prefs-abc"></a>\n## Ref abc\n\n[Ref abc](#ref-abc)\n'
    assert _found(_tree(tmp_path, {HOME_FILE: text})) == []


@pytest.mark.parametrize("text", [
    "The limit is in REF-KQT.",
    "| ARD-A | see REF-KQT |",
    "## REF-KQT the limit",
    "见REF-KQT。",
    "[the limit, **REF-KQT**](../../base/design/base-design.md#ref-kqt)",
    '<a href="../../base/design/base-design.md#ref-kqt">REF-KQT</a>',
    "\\[REF-KQT](../../base/design/base-design.md#ref-kqt)",  # an escaped bracket opens no link
    "[the notes](<my notes.md>)a REF-KQT b> c",  # the whole target goes, its `<` too
])
def test_an_id_in_running_text_that_is_not_the_label_of_a_link_is_reported(tmp_path, text):
    place, message = _one(_tree(tmp_path, {HOME_FILE: HOME, USER_FILE: f"# PRD\n\n{text}\n"}))
    assert place == "user/prd/user-prd.md:3"
    assert message == "bare REF-KQT: cite it as a link, `[REF-KQT](<relative path>#ref-kqt)`"


def test_each_bare_id_is_one_finding_and_a_longer_token_is_none(tmp_path):
    text = f"REF-KQT and REF-KQT, but {CITE}.\n\nNot ids: REF-KQTX, XREF-KQT, REF-KQT-A, PREF-ABC, REF-kqt.\n"
    found = _found(_tree(tmp_path, {HOME_FILE: HOME, USER_FILE: text}))
    assert [place for place, _ in found] == ["user/prd/user-prd.md:1"] * 2


def test_the_target_of_a_link_is_not_running_text(tmp_path):
    text = 'See [the note](notes/REF-ABC.md), [the same](<my notes/REF-ABC.md>) and [again](notes/REF-ABC.md "REF-ABC").\n'
    assert _found(_tree(tmp_path, {USER_FILE: text})) == []


def test_a_file_that_is_not_utf8_is_read_and_not_a_crash(tmp_path):
    root = _tree(tmp_path, {USER_FILE: ""})
    (root / USER_FILE).write_bytes(b"\xff\xfe REF-KQT")
    assert _one(root) == ("user/prd/user-prd.md:1", "bare REF-KQT: cite it as a link, `[REF-KQT](<relative path>#ref-kqt)`")


@pytest.mark.parametrize("target", [
    "../../base/design/base-design.md#ref-abc",
    "../../base/design/base-design.md",
    "../../base/design/base-design.md#design",
    "../../base/design/base-design.md#pref-kqt",  # ends in the id and is another anchor
    "#",
])
def test_a_citation_whose_fragment_is_missing_or_opens_on_something_else_is_reported(tmp_path, target):
    more = '\n<a id="ref-abc"></a>\n\nMore.\n\n<a id="pref-kqt"></a>\n\nOther.\n'
    root = _tree(tmp_path, {HOME_FILE: HOME + more, USER_FILE: f"# PRD\n\nSee [REF-KQT]({target}).\n"})
    assert check_anchors(root / USER_FILE) == []
    assert _one(root) == ("user/prd/user-prd.md:3", f"[REF-KQT]({target}): the link must end in `#ref-kqt`")


@pytest.mark.parametrize("fragment", ["REF-KQT", "ref-kqx", "a#ref-kqt"])
def test_a_fragment_that_is_not_in_the_file_is_reported_by_anchors_only(tmp_path, fragment):
    """One link, one finding: the fragment does not fit the label, and `anchors` already says that it is dead."""
    root = _tree(tmp_path, {HOME_FILE: HOME, USER_FILE: f"See [REF-KQT](../../base/design/base-design.md#{fragment}).\n"})
    assert [f.message for f in check_anchors(root / USER_FILE)] == [f"dead anchor: {fragment}"]
    assert _found(root) == []


@pytest.mark.parametrize("target", [
    "<../../base/design/base-design.md#ref-kqt>",
    '../../base/design/base-design.md#ref-kqt "the limit"',
    "../../base/design/base-design.md#ref%2Dkqt",
    "../../base/design/base%2Ddesign.md#ref-kqt",
    "../../base/design/base-design.md?plain=1#ref-kqt",
])
def test_every_way_to_write_the_target_is_read(tmp_path, target):
    assert _found(_tree(tmp_path, {HOME_FILE: HOME, USER_FILE: f"See [REF-KQT]({target}).\n"})) == []


OUTSIDE = "../../../guide/RULES.md#ref-kqt"  # docs/guide: outside docs/features, and no skill
INTO = "../../../../skills/demo/RULES.md#ref-kqt"


def test_a_citation_of_a_home_outside_the_tree_has_no_home(tmp_path):
    """The link opens, so `anchors` is silent; the id still has no home under docs/features."""
    root = _tree(tmp_path, {USER_FILE: f"# PRD\n\nSee [REF-KQT]({OUTSIDE}).\n"})
    (tmp_path / "docs/guide").mkdir()
    (tmp_path / "docs/guide/RULES.md").write_text(HOME, encoding="utf-8")
    assert check_anchors(root / USER_FILE) == []
    assert _one(root) == ("user/prd/user-prd.md:3", 'REF-KQT has no home under docs/features: no `<a id="ref-kqt"></a>` there')


@pytest.mark.parametrize("target", [
    OUTSIDE,  # a file outside docs/features that holds the anchor too
    "https://example.com/rules#ref-kqt",
    "../raw/notes.md#ref-kqt",
    "#ref-kqt",  # a heading of the citing file
    "../design/user-design.md#ref-kqt",  # a heading of another file in the tree
    "/docs/features/base/design/base-design.md#ref-kqt",  # the page builder does not read a path from the root
])
def test_a_citation_that_opens_somewhere_else_than_the_home_is_reported(tmp_path, target):
    heading = "## Ref kqt\n\nWords.\n"
    root = _tree(tmp_path, {
        HOME_FILE: HOME, USER_FILE: f"{heading}\nSee [REF-KQT]({target}).\n", "user/raw/notes.md": HOME, "user/design/user-design.md": heading,
    })
    (tmp_path / "docs/guide").mkdir()
    (tmp_path / "docs/guide/RULES.md").write_text(HOME, encoding="utf-8")
    assert check_anchors(root / USER_FILE) == []
    assert _one(root) == ("user/prd/user-prd.md:5", f"[REF-KQT]({target}) does not lead to the home of REF-KQT, base/design/base-design.md:3")


def test_a_citation_of_any_of_two_homes_leads_home(tmp_path):
    """The second home is the finding; the citation of it is not one more."""
    second = "user/design/user-design.md"
    root = _tree(tmp_path, {HOME_FILE: HOME, second: HOME, USER_FILE: "See [REF-KQT](../design/user-design.md#ref-kqt).\n"})
    assert [place for place, _ in _found(root)] == [f"{second}:3"]


@pytest.mark.parametrize("text", [
    "## Ref kqt\n\nSee [REF-KQT](#ref-kqt).\n",  # a heading has that fragment
    "See [REF-KQT](https://example.com/rules#ref-kqt).\n",
    "See [REF-KQT](../raw/notes.md#ref-kqt).\n",
])
def test_a_citation_that_opens_without_a_home_is_reported(tmp_path, text):
    root = _tree(tmp_path, {USER_FILE: text, "user/raw/notes.md": HOME})
    assert check_anchors(root / USER_FILE) == []
    assert [message for _, message in _found(root)] == ['REF-KQT has no home under docs/features: no `<a id="ref-kqt"></a>` there']


@pytest.mark.parametrize("target, says", [
    ("../../base/design/base-design.md#ref-kqt", "dead anchor: ref-kqt"),
    ("../../base/design/gone.md#ref-kqt", "missing anchor file: ../../base/design/gone.md"),
    ("../../base/design/gone.md", "missing linked file: ../../base/design/gone.md"),  # nor about the fragment it lacks
    ("#ref-kqt", "dead anchor: ref-kqt"),
])
def test_a_citation_that_does_not_open_is_reported_by_anchors_only(tmp_path, target, says):
    root = _tree(tmp_path, {HOME_FILE: "# Design\n", USER_FILE: f"See [REF-KQT]({target}).\n"})
    assert [f.message for f in check_anchors(root / USER_FILE)] == [says]
    assert _found(root) == []


def test_a_citation_to_an_anchor_example_is_reported_by_anchors_only(tmp_path):
    text = 'Write `<a id="ref-kqt"></a>` above it.\n\nSee [REF-KQT](#ref-kqt).\n'
    root = _tree(tmp_path, {USER_FILE: text, "user/raw/notes.md": HOME})
    assert [f.message for f in check_anchors(root / USER_FILE)] == ["dead anchor: ref-kqt"]
    assert _found(root) == []


def test_a_citation_of_the_wrong_file_is_reported_by_anchors_only(tmp_path):
    """The id has a home, the link names another file: the fragment is dead there."""
    root = _tree(tmp_path, {HOME_FILE: HOME, "base/prd/base-prd.md": "# PRD\n", USER_FILE: "See [REF-KQT](../../base/prd/base-prd.md#ref-kqt).\n"})
    assert [f.message for f in check_anchors(root / USER_FILE)] == ["dead anchor: ref-kqt"]
    assert _found(root) == []


@pytest.mark.parametrize("label", ["REF-12", "REF-AB", "REF-ABCD", "ref-kqt", "Ref-Kqt", "REF-K1T", "REF-KQT-A", "REF-", "REF-K_T", "REF_KQT"])
def test_a_link_label_that_looks_like_an_id_and_is_none_is_reported(tmp_path, label):
    root = _tree(tmp_path, {HOME_FILE: HOME, USER_FILE: f"# PRD\n\nSee [{label}](../../base/design/base-design.md#ref-kqt).\n"})
    assert _one(root) == ("user/prd/user-prd.md:3", f"`{label}` is not a REF id: `REF-` plus three capital letters")


def test_other_link_labels_are_left_alone(tmp_path):
    text = "See [the limit](../../base/design/base-design.md#ref-kqt), [ARD-EF](#ard-ef), [ref-check notes](notes.md) and [ref_count](notes.md).\n"
    assert _found(_tree(tmp_path, {HOME_FILE: HOME, USER_FILE: text})) == []


def test_raw_notes_scratch_files_and_resource_forks_are_not_read(tmp_path):
    bad = HOME + "\nREF-ABC and [REF-12](x.md)\n"
    root = _tree(tmp_path, {HOME_FILE: HOME, "base/raw/notes.md": bad, "base/.scratch/draft.md": bad, "base/design/._base-design.md": bad})
    assert _found(root) == []


def test_a_path_named_md_that_is_no_file_is_not_read(tmp_path):
    """The check reads the whole tree: one such path in another feature must not stop the lint of this one."""
    root = _tree(tmp_path, {HOME_FILE: HOME, USER_FILE: f"See {CITE}.\n"})
    (root / "user/gone.md").symlink_to(root / "user/nowhere.md")
    (root / "user/notes.md").mkdir()
    assert _found(root) == []


def test_a_local_translation_of_the_home_is_not_a_second_home(tmp_path):
    """A translation copy stays on this machine and repeats its source, anchors included (ARD-AU)."""
    root = _tree(tmp_path, {HOME_FILE: HOME, HOME_FILE.replace(".md", ".en.md"): HOME + "\nREF-ABC\n"})
    assert _found(root) == []


def test_a_project_that_stands_under_a_folder_named_raw_is_read(tmp_path):
    root = _tree(tmp_path / "raw", {USER_FILE: "REF-KQT\n"})
    assert len(check_refs(root)) == 1


def test_line_numbers_stay_right_after_code_and_comments(tmp_path):
    text = "# PRD\n\n```\ncode\n```\n\n<!-- a\ncomment -->\n\nSome `code\nover two lines` and REF-KQT.\n"
    root = _tree(tmp_path, {HOME_FILE: HOME, USER_FILE: text})
    assert [place for place, _ in _found(root)] == ["user/prd/user-prd.md:11"]


SKILL_FOLDERS = ["skills", "import-skills", "personal-skills"]
INTO_SKILL = "link into a skill: {}; a spec does not link into a skill's files, write the text out"


def _repo(tmp_path: Path, text: str, folders: list[str] = SKILL_FOLDERS + ["tools"]) -> Path:
    """A repository with `text` in one PRD and a file `demo/METHOD.md` in each of `folders` at its root."""
    for folder in folders:
        (tmp_path / folder / "demo").mkdir(parents=True)
        (tmp_path / folder / "demo/METHOD.md").write_text("# Method\n\n## Steps\n", encoding="utf-8")
    return _tree(tmp_path, {USER_FILE: text})


@pytest.mark.parametrize("folder", SKILL_FOLDERS)
def test_a_link_into_a_skill_folder_of_the_repository_is_reported(tmp_path, folder):
    target = f"../../../../{folder}/demo/METHOD.md#steps"
    root = _repo(tmp_path, f"# PRD\n\nThe steps are in [the method]({target}).\n")
    assert check_anchors(root / USER_FILE) == []
    assert _one(root) == ("user/prd/user-prd.md:3", INTO_SKILL.format(target))


@pytest.mark.parametrize("target", [
    "<../../../../skills/demo/METHOD.md>",
    '../../../../skills/demo/METHOD.md "the method"',
    "../../../../skills/demo/gone.md",  # where the file went is the question a spec must not depend on
    "../../../../skills/",
    "../../../../tools/../skills/demo/METHOD.md",
    "/skills/demo/METHOD.md",  # GitHub reads this from the root of the repository
])
def test_every_way_to_write_a_link_into_a_skill_is_read(tmp_path, target):
    root = _repo(tmp_path, f"# PRD\n\nA long\nlabel [the\nmethod]({target}) here.\n")
    assert _one(root) == ("user/prd/user-prd.md:4", INTO_SKILL.format(target.strip("<>").partition(" ")[0]))


def test_a_link_to_another_folder_of_the_repository_is_fine(tmp_path):
    text = "See [the runner](../../../../tools/demo/METHOD.md), [the tools](/tools/demo/METHOD.md) and [my notes](skills/notes.md).\n"
    root = _repo(tmp_path, text)
    (root / "user/prd/skills").mkdir()  # a folder of that name that is not at the root of the repository
    (root / "user/prd/skills/notes.md").write_text("# Notes\n", encoding="utf-8")
    assert _found(root) == []


@pytest.mark.parametrize("text", [
    "The method is `skills/demo/METHOD.md`, see skills/demo/METHOD.md.\n",
    "Never write `[the method](../../../../skills/demo/METHOD.md)`.\n",
    "```markdown\n[the method](../../../../skills/demo/METHOD.md)\n```\n",
    "<!-- was [the method](../../../../skills/demo/METHOD.md) -->\n",
    "\\[the method](../../../../skills/demo/METHOD.md)\n",
    "See [the skills](https://example.com/skills/demo/METHOD.md) and [a skill](https://github.com/o/r/blob/main/skills/demo/SKILL.md).\n",
    "See [another host](//skills/demo/METHOD.md).\n",
])
def test_a_path_in_backticks_an_example_and_a_url_are_no_link_into_a_skill(tmp_path, text):
    assert _found(_repo(tmp_path, text)) == []


def test_a_repository_without_skill_folders_has_no_such_finding(tmp_path):
    """Another repository: nothing named skills beside its docs/, and a skills folder beside the repository."""
    text = "See [one](../../../../skills/demo/METHOD.md), [two](../../../../../skills/demo/METHOD.md) and [three](a%00b.md).\n"
    root = _repo(tmp_path / "repo", text, folders=["tools"])
    (tmp_path / "skills/demo").mkdir(parents=True)
    (tmp_path / "skills/demo/METHOD.md").write_text("# Method\n", encoding="utf-8")
    assert _found(root) == []


def test_a_citation_into_a_skill_is_one_finding(tmp_path):
    """Whether the id has a home in the tree or not: the link has to go, so where it leads is not reported as well."""
    for name, files in {"with": {HOME_FILE: HOME}, "without": {}}.items():
        root = _tree(tmp_path / name, {**files, USER_FILE: f"# PRD\n\nSee [REF-KQT]({INTO}).\n"})
        (tmp_path / name / "skills/demo").mkdir(parents=True)
        (tmp_path / name / "skills/demo/RULES.md").write_text(HOME, encoding="utf-8")
        assert check_anchors(root / USER_FILE) == []
        assert _one(root) == ("user/prd/user-prd.md:3", INTO_SKILL.format(INTO))


def test_neg_fixture_two_homes():
    found = check_refs(FIX / "neg/ref-two-homes/docs/features")
    assert [(f.check, Path(f.path).name) for f in found] == [("refs", "demo-prd.md:9")]
    assert found[0].message == "REF-KQT has a second home; the first is demo/design/demo-design.md:9"


def test_neg_fixture_bare_id():
    found = check_refs(FIX / "neg/ref-bare-id/docs/features")
    assert [(f.check, Path(f.path).name) for f in found] == [("refs", "demo-prd.md:9")]
    assert found[0].message.startswith("bare REF-KQT")


def test_the_real_tree_has_no_finding():
    assert check_refs(Path(__file__).resolve().parents[3] / "docs/features") == []


@pytest.mark.parametrize("line", ["**REF-12** a limit", "| REF-12 | a limit |", "### REF-12 a limit"])
def test_ids_reports_a_ref_id_with_a_number_like_any_other_id(tmp_path, line):
    path = _tree(tmp_path, {USER_FILE: f"# PRD\n\n{line}\n"}) / USER_FILE
    messages = [f.message for f in check_ids(path)]
    assert len(messages) == 1 and messages[0].startswith("line 3: forbidden ID pattern") and "REF-12" in messages[0]


def test_spec_write_says_that_a_new_document_cites_too():
    """The step was for edits only, and in two real runs a new document copied the rule or linked to the whole file."""
    text = (Path(__file__).resolve().parents[3] / "skills/spec-write/SKILL.md").read_text(encoding="utf-8")
    step = text[text.index("\n4. ") : text.index("\n5. ")]
    assert "**A new document cites too:**" in step and "never written out again, however short it is" in step
    assert "`spec.py cite <from-file> <id>`" in step and "`spec.py cite <from-file> <file>:<line>`" in step
