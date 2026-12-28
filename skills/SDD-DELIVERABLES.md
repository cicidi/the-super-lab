# Spec-Driven Development — skill deliverables

Initiative spec: `docs/features/spec-driven-development/`. Deliverable skills are spec-write, spec-review and wayfinder (ARD-CH). The other rows are supporting files, not the deliverable. Start with spec-write (ARD-EI): it says where the work stands and calls the other skills when they are needed.

| Skill | Role |
|---|---|
| [spec-pipeline](spec-pipeline/SKILL.md) | Signpost only: which skill to use for what, and other SDD methods; the phases are in its design |
| [spec-ingest](spec-ingest/SKILL.md) | Sorts existing chat or files into prd / design / decision-history / impl-plan / test-plan items and hands them to spec-write |
| [spec-organize](spec-organize/SKILL.md) | Standard, placement, lint, consolidate and sync |
| [spec-write](spec-write/SKILL.md) | The start of any spec work (ARD-EI); committed prose edits; runs spec-review before commit when the user agrees |
| [spec-review](spec-review/SKILL.md) | Mechanical + semantic review |
| [wayfinder](../import-skills/wayfinder/SKILL.md) | Progress record = map issue in the private tracker, only when there are decisions (ARD-CT); recap on resume; review gate before commit; Downstream blocked by open blocking QUES |
| [spec-ticket](spec-ticket/SKILL.md) | One parent ticket per feature and one per `IMPL-*`; claim, done, handoff and resume in the tracker (ARD-CT) |
| [implement](../import-skills/implement/SKILL.md) | Builds from the tickets and keeps their status in step |
| [spec-publish](spec-publish/SKILL.md) | Deploy each project's spec HTML site to `localhost:8099/specs/` on this machine |
| [spec-html-standard](spec-html-standard/SPEC-HTML-STANDARD.md) | Human reader HTML rules (**DSGN-N** summary); Mermaid: [MERMAID-PATTERNS.md](spec-html-standard/MERMAID-PATTERNS.md) |

**Harness:** `./tools/run_sdd_mechanical.sh` · **Tools:** `tools/README-SDD.md` · **Spec bundle:** parent PRD `version` → `python3 tools/build_spec_skills.py` · **Eval matrix:** `spec-organize/tests/eval/TST-J-MATRIX.md`.
