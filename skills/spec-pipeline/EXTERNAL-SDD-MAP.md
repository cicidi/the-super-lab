# External SDD — GitHub Spec Kit mapping

Reference: [github/spec-kit](https://github.com/github/spec-kit) (constitution → specify → plan → tasks → implement). Use it for ideas only: map its steps to the phases here, and never add its file names or a document type of its own under `docs/features/`.

| Spec Kit step | Our phase | Committed documents |
|---|---|---|
| `/speckit.constitution` | **Create**, once per initiative | The parent's principles go into **design** and **decision-history**, not into a new type |
| `/speckit.specify` | **Map**, then **Converge** | **PRD** (what and why) |
| `/speckit.clarify` | The interview in **Map** | None: the answers go into the wayfinder map issue (PIPE-D, ARD-CT) |
| `/speckit.plan` | **Converge** | **design** (how) |
| `/speckit.tasks` | **Downstream** | **impl-plan** and **test-plan**, not a separate `tasks.md` |
| `/speckit.implement` | After the spec work: the **implement** skill | Code |
| `/speckit.checklist`, `/speckit.analyze` | Before a commit: `run_spec_checks.py`, then **spec-review** | None |
| `/speckit.converge` | **Converge**, repeated until Downstream may start (PIPE-E) | PRD, design and decision-history |
