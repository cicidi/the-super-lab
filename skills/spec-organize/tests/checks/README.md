# TST-B check modules

Invoked by `tools/run_spec_checks.py` and pytest `test_checks.py`.

| Module | Finding `check` id |
|---|---|
| `frontmatter.py` | `frontmatter` |
| `paths.py` | `paths` |
| `sections.py` | `sections`, `ownership` |
| `ids.py` | `ids` (an id defined twice is a finding, one defined nowhere a reminder) |
| `size.py` | `size` |
| `change_log.py` | `change_log` |
| `decision_log.py` | `decision_log` |
| `index_book.py` | `index_book` |
| `collision.py` | `collision` |
| `no_commit.py` | `no_commit` |
| `parent_complete.py` | `parent_complete` |
| `paired_html.py` | `paired_html_stale` |
| `audience_authority.py` | `audience_authority` |
| `open_questions.py` | `open_questions` |
| `anchors.py` | `anchors` |
| `code_citation_base.py` | `code_citation_base` |
| `impl_tasks.py` | `impl_tasks` |
| `marks.py` | `marks` |
| `translation_banner.py` | `translation_banner` |
| `section_refs.py` | `section_refs` |
| `counts.py` | `counts` |
| `resolved_refs.py` | `resolved_refs`, `answer_mark` (reminder only) |
| `diagram_steps.py` | `diagram_steps` |
| `struck_links.py` | `struck_ard_link`, `strikethrough` |
| `wording.py` | `wording` |
| `decision_deps.py` | `decision_deps` |
| `refs.py` | `refs` |
| `book.py` | `book` |
| `build_version.py` | `build_version` |
| `figures.py` | `figures` |
| `figure_tree.py` | `figure_tree`, `figure_geometry` (reminder only) |
| `publish_nav.py` | `publish_nav` |
| `registry_provenance.py` | `registry_provenance` |
| `research.py` | `research` |
| `test_trace.py` | `test_trace` (a requirement in no design is a finding, one in no test-plan a reminder) |
| `doc_types.py` | none: the document types and id prefixes the others use |
| `runners.py` | shared per-file list |

Registry mapping: `../must_registry.yaml` · coverage: `tools/must_registry_coverage.py`.
