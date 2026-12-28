# the-super-lab Conventions

Project-wide rules for every skill in this repository.

## File Structure

```
skills/<skill-folder>/SKILL.md          # Skills written here (required)
import-skills/<skill-folder>/SKILL.md   # Skills by other authors (required), with their LICENSE
personal-skills/<skill-folder>/SKILL.md # Personal skills (required)
```

Three directories serve different purposes:

| Directory | Purpose | Naming |
|-----------|---------|--------|
| `skills/` | Skills written here | `{verb}-{object}` or `{domain}-{action}`, kebab-case |
| `import-skills/` | Skills by other authors, each with the author's `LICENSE` | The original name |
| `personal-skills/` | The owner's personal skills. They are public too, so no personal data in them | `{verb}-{object}` or `{domain}-{action}`, kebab-case |

Imported skills stay apart from our own, so that it is plain whose work they are.
The installer puts all three directories into the same place.

- **SKILL.md** must be uppercase (opencode requirement)
- Each skill lives in its own folder under the appropriate directory
- One skill per folder
- Single version per skill (no `deploy/` concept)

## Frontmatter

Use opencode's 5 recognized fields:

```yaml
---
name: skill-name        # lowercase, kebab-case
description: |          # third person, "Use when...", ≤1024 chars, no workflow summary
  Use when ...
license: MIT            # SPDX identifier
compatibility: opencode # harness name(s), comma-separated
metadata:               # arbitrary string-to-string map for extensions
  key: value
---
```

### Description rules (per obra CSO)

- Start with "Use when..." to focus on triggering conditions
- Say first which kind of request it is for, in general words; then quote what users really say, in English and Chinese
- When the skill must be read before anything is done, add "Load it first, before you open a file or run a command"
- Describe the problem, not the solution
- Do NOT summarize the skill's workflow in the description
- Third person only (not "I can help you...")
- ≤500 chars ideal, ≤1024 max

## Body Structure

| Section | Required? | Notes |
|---------|-----------|-------|
| `# <skill-name>` + overview | Required | 1-2 sentence core principle |
| `Spec:` line | Required; an imported skill gets it with its spec | Where the skill's spec is (see Spec) |
| `## When to Use` | Required | Bullets with symptoms |
| `## When NOT to Use` | Required | Anti-triggers |
| `## Skill Dependencies` | Optional | If the skill calls other skills |
| `## Process` | Required | Steps, decision points, fallbacks |
| `## Quality Gates` | Optional | MUST/NICE checklist |
| `## Anti-Patterns` | Optional | What to avoid |
| `## Test Scenarios` | Optional | Manual verification bullets |
| `## Sources` | Optional | Provenance per segment (confidence high/med/low) |

## Spec

Each skill written here has an SDD spec under `docs/features/` (skill-factory
ARD-J): a prd, a design and a decision-history. Most have their own: `docs/features/skill-factory/features/<skill>/`. Skills that
belong to a feature with one shared spec, such as the SDD skills, use that
spec; only a skill with no spec at all gets a new one.

- **Flow section.** The design of a skill has a `## Flow` section, directly
  after `## Design`: Mermaid flowcharts, in Chinese, that show every step and
  every branch of the skill (SDD ARD-EE). A branch the skill leaves open is drawn as
  「没有写」, never guessed. Flowchart code does not count towards the
  design's 1000-line cap (SDD ARD-DH), and the section may hold figures only
  (SDD ARD-DI). For the form, copy the `Flow` section of
  `docs/features/skill-factory/features/skill-builder/design/skill-builder-design.md`.
- **Spec line.** `SKILL.md` names its spec in one line of its own, after the
  overview and before the first `##` heading. A skill in `skills/` ships with
  `docs/`, so it writes the path from the plugin root (Source Repo vs Deployed
  Copies):
  ``Spec: `${CLAUDE_PLUGIN_ROOT}/<path of the design>` (flow diagrams: its `Flow` section). To change this skill, change the spec first, then this file.``
  A skill in `import-skills/` or `personal-skills/` ships without `docs/`, so
  it names the repository instead:
  ``Spec: `<path of the design>` in the the-super-lab repository (flow diagrams: its `Flow` section). To change this skill, change the spec there first, then this file.``
  `tools/check_skills.py` checks the line, the path and the `Flow` section.
- **Spec first.** Creating or changing a skill starts in the spec: the design,
  and its `Flow` section when a step, a condition or a branch changes. `SKILL.md`
  follows. A change of wording that changes no behavior needs no spec change.
- **Import.** Importing a skill writes no spec. An imported skill without one
  gets its spec before it is first changed here.
- **Source.** An imported skill's `source_url` names the source file at a full
  commit sha, never at a branch. `/skill-builder update` compares with it and moves
  it (skill-builder ARD-O).

## Source Repo vs Deployed Copies

The **source code repo** (`~/project/the-super-lab/`) is the canonical location.
All skill creation and editing MUST happen in the source repo. After commit and
push, skills are deployed to:

| Location | Form |
|----------|------|
| `~/.claude/plugins/cache/walter-worker/<plugin>/<version>/` | Claude Code's copy of each plugin |
| `~/.config/opencode/skills/<name>` | Symlink into the clone at `~/.coworker/src/the-super-lab` |
| `~/.cursor/skills/<name>` | Symlink into the same clone |

Deployment is walter-worker's: the Claude Code plugins below, and its
`setup/opencode-cursor.sh` for the other two tools. Both take this repository's
`master` from GitHub, not a local checkout.

In Claude Code the repository is also installed as five plugins from walter-worker's
marketplace. The plugin name is the package name, and Claude Code puts it before the
skill's name (skill-factory ARD-I):

| Folder | Plugin (prefix) | Plugin root | Installed |
|---|---|---|---|
| `skills/` | `the-super-lab` | the repository root | with walter-worker |
| `import-skills/` | one for each source repository: `mattpocock-skills`, `blader-humanizer`, `op7418-humanizer-zh` | `import-skills/` | with walter-worker |
| `personal-skills/` | `the-super-lab-personal` | `personal-skills/` | only on request |

Claude Code copies each plugin into its cache on its own, so:

- A skill names a file outside its own folder as `${CLAUDE_PLUGIN_ROOT}/<path from the plugin root>`,
  never as `../...`, and says once what the variable means when it is not filled in
  (a copied install). `tools/check_skills.py` checks that each such path exists.
- A path never crosses into another plugin. A skill that needs a file of another
  package names the skill and the file ("`SPEC-STANDARD.md` of the `spec-organize` skill").
- Plugin skills are called with the plugin name as a prefix (`/the-super-lab:spec-write`,
  `/mattpocock-skills:wayfinder`). Skills still name each other by the bare name, which
  Claude Code resolves and which also works in a copied install. Source files never carry the prefix.

Never create or edit skills directly in deployed copies — changes will be
lost on next install/sync.

## Prohibited

- ❌ No `## Changelog` section in SKILL.md (use git log)
- ❌ No `## Convention Notes` section (use this file)
- ❌ No `scripts/` directory reference unless the script exists
- ❌ No `schemas/` directory reference unless the schema exists
- ❌ No `deploy/` concept (single version per skill)
- ❌ No concrete-context leaks (real org names, internal URLs, colleague handles)
- ❌ No personal data, in skills or in specs: names, contact details, family, private projects, absolute home paths.
  Read such values at run time from a file outside the repository
- ❌ No decorative emoji (✅ ❌ 🚀 🔥) in body text
- ❌ No TBD/TODO placeholders
- ❌ No truncated sentences
- ❌ No OCR artifacts (`**>text<**` style markers)
- ❌ No creating or editing skills directly in deployed copies

## Skill Naming

- Format: `{verb}-{object}` or `{domain}-{action}`
- Lowercase, kebab-case
- Drop filler words (the, a, for, when, with, in, on, of)
- Examples: `skill-builder`, `spec-write`, `bug`, `auto-tdd`
- Max 4-5 words
- Imported skills keep their original name as-is, wherever they live

## Quality Gate Policy

Each skill's quality gates are self-contained in its own SKILL.md.

- **MUST gates** (in `## Quality Gates`): block commit until all pass
- **NICE gates** (in `## Quality Gates`): warn but don't block
