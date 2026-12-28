# spec-pipeline — phase checklists (operational)

Normative rules: `pipeline-design.md` (**PIPE-***). Routing: **`INTEGRATIONS.md`**. Sequences: **`SEQUENCE.md`**.

## Create

- [ ] Confirm `<feature-slug>` and nested vs peer placement (parent HLD §3.1)
- [ ] Rough PRD in the wayfinder map issue (PIPE-C, ARD-CT); a first `prd/` draft only after the directory exists (PIPE-D step 5)
- [ ] No committed tree until the human confirms name and split (PIPE-D step 5)

## Map

- [ ] Interview complete; splits/decisions recorded in the map issue (PIPE-D, ARD-CT)
- [ ] Optional map skill invoked **after** interview (never instead)
- [ ] Human confirms before walter-worker's **feature create** makes the directory (PIPE-D step 5, PIPE-G)

## Converge

- [ ] PRD ↔ design ↔ decision-history loop until PIPE-E satisfied
- [ ] **spec-write** for prose; **spec-organize** after moves/INDEX
- [ ] `python3 "${CLAUDE_PLUGIN_ROOT}/tools/run_spec_checks.py" docs/features/<f>/` before review prompt (or full `./tools/run_sdd_mechanical.sh` on SDD initiative), or **spec-organize** Lint: required after a document was created, moved or merged (PIPE-G), optional otherwise

## Downstream

- [ ] **impl-plan** and **test-plan** from design (parallel)
- [ ] Parent five-doc complete if reviewing initiative root

## Reader (optional)

- [ ] Load **SPEC-HTML-STANDARD** / **DSGN-N**
- [ ] `python3 tools/build_sdd_reader.py` then `python3 tools/validate_sdd_reader.py`

## Before commit (committed spec)

- [ ] Offer **spec-review**; note if user declines
- [ ] No edits to frozen document-standard / DSGN-N unless user approves
