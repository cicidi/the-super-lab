---
name: spec-pipeline
description: |
  Not an entry skill (ARD-AJ). Standards live in SPEC-STANDARD.md and
  SPEC-PRESENTATION.md. Use spec-write to create or edit a spec. Use
  spec-review to review one. This file only says where the notes on the phases
  Create, Map, Converge and Downstream are now.
license: MIT
compatibility: claude-code,opencode,codex
metadata:
  spec_bundle_version: "1.0.102"
  spec_built_at: "2026-12-28"
  spec_git_sha: "cd50187a"
---
<!-- SPEC-BUNDLE-START -->
> **SDD spec bundle** `1.0.102` · built 2026-12-28 · git `cd50187a`
<!-- SPEC-BUNDLE-END -->

# spec-pipeline

**Not an entry skill (ARD-AJ).** Start any spec work with **spec-write**. This file only says where each part of the pipeline is.

Spec: `${CLAUDE_PLUGIN_ROOT}/docs/features/spec-driven-development/features/pipeline/design/pipeline-design.md` (flow diagrams: its `Flow` section). To change this skill, change the spec first, then this file. `${CLAUDE_PLUGIN_ROOT}` is the package root supplied by Claude Code. In Codex, resolve this installed SKILL.md through symlinks and use the parent of its `skills` directory in every command. For a loose copy use the matching source checkout. Read `${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Client workflow and Offline, before starting.

| You need | Go to |
|---|---|
| Write or change a spec | the **spec-write** skill |
| Review a spec, or accept finished work | the **spec-review** skill |
| The phases Create, Map, Converge and Downstream, when to split a feature, what must hold before Downstream, which skill comes next | the **wayfinder** skill, its SDD part |
| Where the work stands (recap), claims and handoff | the **spec-ticket** skill |
| The HTML pages | `${CLAUDE_PLUGIN_ROOT}/skills/spec-html-standard/SPEC-HTML-STANDARD.md` |
| The scripts and the mechanical gate | `${CLAUDE_PLUGIN_ROOT}/tools/README-SDD.md` |
| Which phase a step of GitHub Spec Kit belongs to | [EXTERNAL-SDD-MAP.md](EXTERNAL-SDD-MAP.md) |
