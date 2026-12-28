---
name: spec-pipeline
description: |
  Not an entry skill (ARD-AJ). Standards live in SPEC-STANDARD.md and
  SPEC-PRESENTATION.md. Use spec-write to create or edit a spec. Use
  spec-review to review one. This file keeps the phase notes as reference.
license: MIT
compatibility: claude-code,opencode
metadata:
  spec_bundle_version: "1.0.74"
  spec_built_at: "2026-12-28"
  spec_git_sha: "8b3c161e"
---
<!-- SPEC-BUNDLE-START -->
> **SDD spec bundle** `1.0.74` · built 2026-12-28 · git `8b3c161e`
<!-- SPEC-BUNDLE-END -->

# spec-pipeline

`${CLAUDE_PLUGIN_ROOT}` is the root of the-super-lab, the plugin this skill comes from; Claude Code fills it in. Where it is left as written (the skill was copied instead of installed as a plugin), it means the the-super-lab checkout the skill was copied from.

`tools/run_spec_checks.py` and `tools/build_sdd_site.py` ship with the plugin and work on the repository of the current folder: run them from the repository you work on, as `python3 "${CLAUDE_PLUGIN_ROOT}/tools/<name>"` (ARD-DU). In a the-super-lab checkout, run its own `tools/`.

**Not an entry skill (ARD-AJ).** Create, map, converge, and downstream steps live in the standards and in **spec-write**. Review is **spec-review**. The notes below are reference, not an entry point.

Design: `${CLAUDE_PLUGIN_ROOT}/docs/features/spec-driven-development/features/pipeline/design/pipeline-design.md` (**PIPE-***). Ops index: **`INDEX.md`**; routing: **`INTEGRATIONS.md`**; commands: **`PIPE-OPERATIONS.md`**; external SDD map: **`EXTERNAL-SDD-MAP.md`**; flows: **`SEQUENCE.md`**; checklists: **`PHASE-CHECKLISTS.md`** (this directory). Registry coverage: `python3 tools/must_registry_coverage.py`.

Spec: `${CLAUDE_PLUGIN_ROOT}/docs/features/spec-driven-development/features/pipeline/design/pipeline-design.md` (flow diagrams: its `Flow` section). To change this skill, change the spec first, then this file.

## When to Use

- Looking up the phase notes (Create, Map, Converge, Downstream) while working in **spec-write** or **spec-review**
- Lost context: need recap of phase, state, and next steps
- Building the human-readable HTML reader (Step 6)

## When NOT to Use

- Pure code implementation with no spec impact
- Lint-only pass — invoke **spec-organize** Mode B directly
- Adversarial design review only — invoke **spec-review** directly

## Example Domains

Illustrations, not gold. `blocking: true` stops Downstream. `blocking: false` does not.

- **盖 shed**: Map interviews permit versus cost. Converge the PRD and design before any plan. Downstream writes impl-plan and test-plan together only when no open item is `blocking: true`.
- **北京旅游**: Create keeps the trip in a wayfinder map issue in the tracker, labelled `feature:<working name>` until the slug exists (ARD-CT). An undecided hotel is an open item with `blocking: false` unless the user says the trip cannot be planned without it.
- **数学题**: Map asks which theorem. A definition still `UNKNOWN` and marked `blocking: true` stays in Converge.
- **股票**: Map separates facts to look up from decisions the human makes. Downstream does not start while a `blocking: true` item is open.

## Process

### Step 0: Phase & state

1. Find the feature's map issue (labels `wayfinder:map`, `feature:<f>`) or parent ticket in the tracker (**PIPE-H**, ARD-CT); `<f>` is the working name before the slug exists.
2. Run spec-ticket `resume`: read the latest `## Handoff` comment before anything else.
3. Infer phase: Create | Map | Converge | Downstream.

### Step 1: Create (when needed)

- Pick a working name, or confirm the existing `<f>`. Create no directory yet: **feature create** (walter-worker) runs in Map, after the human confirms the name and split (PIPE-C, PIPE-D step 5).
- Capture rough PRD and search/context in the wayfinder map; the CLAUDE layer stores only the map issue (ARD-CG, ARD-CT).

### Step 2: Map (when splitting or unknowns)

- **Interview** the user; optional pluggable map skill (e.g. wayfinder) — **not required**.
- AI judges splits/decisions/scratch; **confirm** before creating paths.
- Split rule (provisional, PIPE-D step 6): offer a few ways to split. What one person can work out in 20 hours or less is one feature spec; what you estimate above 20 hours is split. A part that can have its own PRD and be delivered on its own becomes a peer feature under `docs/features/`; any other part becomes a sub-feature under the parent's `features/`.
- Summarize in recap; do not silently create `docs/features/` trees.

### Step 3: Converge

- Loop **PRD ↔ design ↔ decision-history** until all three conditions hold (**PIPE-E**):
  - No open question is marked blocking (PIPE-E-A). Every open question stands in the feature's Open Questions table with `yes` or `no` in the `Blocking` column. For a parent feature, read the table of every sub-feature below it too; for a sub-feature, read only its own and those below it.
  - The PRD's `Resources Needed` states its five items: `${CLAUDE_PLUGIN_ROOT}/skills/spec-organize/SPEC-STANDARD.md`, Required sections. Design and decision-history both exist (PIPE-E-B).
  - The design lists the decisions it depends on and what is still undecided, and states the interfaces and boundaries the implementation needs. Task detail waits for Downstream (PIPE-E-C).
- Call **spec-write** for edits; **spec-organize** after create/move/rename.

### Step 4: Downstream

- When converged: **test-plan** and **impl-plan** in **parallel** from design.

### Step 5: Before commit

Ask: run **spec-review** on changed spec? Record if user declines.

### Recap (on request)

List what the recap payload names, the recommended next skill included: see [INTEGRATIONS.md](INTEGRATIONS.md#recap-payload-pipe-a-e). Use the format of [RECAP-TEMPLATE.md](RECAP-TEMPLATE.md). Run `python3 "${CLAUDE_PLUGIN_ROOT}/tools/run_spec_checks.py" docs/features/<f>/` or **spec-organize** Lint before review: required after a document was created, moved or merged (PIPE-G), optional otherwise; registry vs checker coverage: `python3 tools/must_registry_coverage.py`. Tool index: `tools/README-SDD.md`.

### Step 6: Human-readable HTML reader (optional)

When the user wants a **readable spec bundle** or after major spec updates:

1. Load **`${CLAUDE_PLUGIN_ROOT}/skills/spec-html-standard/SPEC-HTML-STANDARD.md`** (**DSGN-N** fidelity — no executive-summary trimming).
2. Gather canonical paths: parent five types; each `features/<sub>/` (at least `design/`).
3. Assemble rich HTML (tabs, cards, tables, flows) — **not** md fetch/preview.
4. Write `docs/book/html/<parent>/<parent>-reader.html`. Other spec HTML uses the same path as its markdown under `docs/book/html/`. Canonical footers per tab.
5. Match initiative summary HTML styling when present.
6. For SDD parent, may run `python3 tools/build_sdd_reader.py` then `python3 tools/validate_sdd_reader.py` after `.md` updates. Validate fails → fix what it reports and build again; if you cannot, stop and report, and do not commit that reader.

Do not treat the HTML as source of truth. If assembly exposes a spec error, **ask the human** → update **spec** first → regenerate reader → then skills.

## Quality Gates

### MUST

- [ ] Spec changes start from **spec-write** (PIPE-A-A, ARD-AJ); this skill is reference, not the entry
- [ ] **spec-organize** owns standard; **spec-write** owns prose edits
- [ ] No silent rewrite of upstream artifacts (**PIPE-I**)
- [ ] Submit prompt for **spec-review** before committed spec push/commit
- [ ] HTML reader (when built): follows **SPEC-HTML-STANDARD** — high fidelity L1, tabs, canonical footers

### NICE

- [ ] Phase recorded in the wayfinder map issue; spec-ticket `handoff` written before stopping
- [ ] Map interview notes captured before structural splits

## Anti-Patterns

- Creating feature directories without human confirmation after Map
- Skipping review prompt before every committed spec batch
- Shipping a “reader” that only embeds or fetches `.md` without human-oriented layout
