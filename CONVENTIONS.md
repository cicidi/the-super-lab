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

- Start with "Use when..." to focus on triggering conditions. A skill that is only read starts with
  "Not an entry skill" and is listed in `REFERENCE_ONLY` of `tools/check_skills.py`, which checks both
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
| `## Process` | Required; an imported skill keeps its author's headings | Steps, decision points, fallbacks |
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
  (SDD ARD-DI). The form: the section opens with one sentence that says which
  `SKILL.md` the charts were drawn from, and a legend. Then comes one `###`
  subsection for each entry or mode of the skill, each with one Mermaid
  `flowchart TD` block. A rounded node is a start or an end, a box is a step, a
  diamond is a decision, a slanted box is a question to the user, and a
  double-bordered box is another skill, a script or a command-line tool. Step
  numbers are those of `SKILL.md`.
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
- **Sections.** An imported skill gets `## When to Use` and `## When NOT to Use`
  like every other. The rest of its body keeps the order and the headings of its
  author, so it need not have `## Process`: `/skill-builder update` compares the text
  with the source, and new headings would make each update a conflict
  (skill-builder ARD-P). `tools/check_skills.py` checks the two sections.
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
| `~/.config/opencode/skills/<name>` | Symlink into the clone at `~/.ww/src/the-super-lab` |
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
  (a copied install). `tools/check_skills.py` checks that each such path exists
  and does not lead into another plugin.
- A path never crosses into another plugin. A skill that needs a file of another
  package names the skill and the file ("`SPEC-STANDARD.md` of the `spec-organize` skill").
- Plugin skills are called with the plugin name as a prefix (`/the-super-lab:spec-write`,
  `/mattpocock-skills:wayfinder`). Skills still name each other by the bare name, which
  Claude Code resolves and which also works in a copied install. Source files never carry the prefix.
- This file is at the root of the `the-super-lab` plugin and in no other, so it is
  deployed with the skills in `skills/` only. How a skill names it: Citing.

Never create or edit skills directly in deployed copies — changes will be
lost on next install/sync.

## Client workflow

Use the installed skill path shown by the client. In Codex resolve symlinks first.
For a path ending in `skills/<name>/SKILL.md`, the directory containing `skills`
is the package root. Substitute its quoted absolute path for `${CLAUDE_PLUGIN_ROOT}`
in each command, keeping the target project as the working directory. A detached
file without the package needs the matching source checkout. Never guess from
the project directory. Claude Code supplies its plugin root.

To **load** a skill, Claude Code uses the Skill tool. In Codex match the bare
name to the installed entry (including its package prefix if shown), read its
SKILL.md and follow it in this session. Recompute its root. Keep the caller's
inputs, decisions, offline setting and return step. Resume there with the result.
A slash name in instructions is a reference, never a shell command. Ask in chat
when a question tool is unavailable. Use only authorized equivalents. If a required
skill, service or permission is missing, use its documented fallback or stop
at that step and name what is missing. See CLIENTS.md for the inventory.

## Citing

A rule is written once, at its home. Every other place cites it. This section is
the home of that rule for skills (skill-factory ARD-R).

- **Inside one skill's folder:** write the rule in one file. The other files of
  the folder cite it by a relative markdown link to that file or to its heading,
  for example `[the report format](REPORT.md#format)`. `tools/check_skills.py`
  checks that the file and the heading exist.
- **A rule in another skill's folder of the same plugin** is cited by that
  file's path from the plugin root, never by `../` (Source Repo vs Deployed
  Copies).
- **A rule for every skill** is written once, in this file. A skill in `skills/`
  cites it as `${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md` and the name of the section,
  for example "`${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Citing", and does not
  write the rule out again. `skill-builder` works in a checkout, so it reads the
  checkout's copy and names it `CONVENTIONS.md`.
- **A skill in `import-skills/` or `personal-skills/`** cannot name this file:
  its plugin does not carry it, and a path never crosses into another plugin
  (Source Repo vs Deployed Copies). It writes out what it needs from here.
- **Never cite the spec in place of a rule the skill needs.** The spec (`docs/`)
  and the skills will not stay in one place, and when the cited file is gone the
  whole rule is gone. What a skill needs from the spec it writes out itself; that
  is not a repeat. The `Spec:` line, and a spec id in brackets after a rule that
  is written out in full, are not citations in this sense. A file that a script
  copies from the spec (`skills/spec-organize/SPEC-STANDARD.md`) is the skill's own
  text: complete by itself, and never edited in the skill (SDD ARD-EL).
- **One short sentence may stay** beside a citation and say what the rule is
  about. It may carry one value of the home, written exactly as the home writes
  it. A second value, an exception or a list stands only at the home.
- Before writing a citation, ask whether the two files will stay together. If
  they will not, write the text out.

## Project Files

Two files of a project tell an agent about it, each with a new and an old name
(skill-factory DSGN-BV):

| File | New name | Old name |
|---|---|---|
| Private context of a checkout, not in git: the active feature, the lines `Tracker issue:`, `tracker:` and `offline:` | `AGENTS.local.md` | `CLAUDE.local.md` |
| Shared rules, in git | `AGENTS.md` | `CLAUDE.md` |

A skill names both files and cites this section for the rules:

- **Read** each thing by itself (the active feature, `tracker:`, `offline:`, a statement about the
  project): from the new file, and from the old one when the new one does not say it. A new file may
  have been made for a single line, and nothing that the old one says may be lost for that.
  `Tracker issue:` goes with its feature: the old file's counts only when it names the same feature.
- **Write private context** into the file that exists; into the new one when both or neither do. Never
  create an old one.
- An old file that holds only the line `@AGENTS.local.md` or `@AGENTS.md` points to the new one
  and does not count.
- **Shared rules:** read both files when both are there. Never move or remove what stands in either to
  bring them together: one may be private, and other tools read only `AGENTS.md`. Write into the project's `CLAUDE.md` or
  `.claude/CLAUDE.md` when it has text of its own and does not import `AGENTS.md` (the line
  `@AGENTS.md`, or a link to it); else into `AGENTS.md`. The reason: Claude Code by default loads no
  `AGENTS.md` when a `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md` is in the project's folder
  or in one above it (https://code.claude.com/docs/en/memory.md); `~/.claude/CLAUDE.md` does not count.
- **After writing into `AGENTS.md`**, look for those three files. When one is there and no `CLAUDE.md`
  of the project imports `AGENTS.md`, tell the user that Claude Code by default does not load the new
  text, which file stops it, and the two cures: a `CLAUDE.md` beside it that holds the line `@AGENTS.md`, or the
  setting "Project instructions" (`/config`) on `claude-md-and-agents-md`.

The user's file for all projects, `~/.claude/CLAUDE.md`, keeps its name.

## Offline

Before any outbound operation, including a connector, remote git, a model or
a delegated lookup, check separately and wait for the result. In Codex this
also covers web search, MCP and shell commands. There is no Codex hook here.
On some machines data may not leave. The user then writes the line `offline: true`
into the private file that the project has, `AGENTS.local.md` or `CLAUDE.local.md` (Project
Files), or into `~/.claude/CLAUDE.md` for every project (skill-factory ARD-T). Before a
skill searches the web, reads a web page or sends text to an outside service, it looks for
that line. Those files are usually in your context
already: when you see the line there, it counts, whatever the request says. Otherwise run
this in a call of its own and wait for the answer. A web search or a `gh` command sent
together with it has left the machine before you know:

```bash
root=$(git rev-parse --show-toplevel 2>/dev/null || pwd)
grep -hi '^offline:' "$root/AGENTS.local.md" "$root/CLAUDE.local.md" ~/.claude/CLAUDE.md 2>/dev/null | head -1
```

Nothing printed, or `offline: false`: go on as usual. Any other value is on, a misspelt
one too. When it is on:

- Send nothing outside: no web search, no web page, no `last30days`, no other
  third-party plugin or service, no `gh`. The files, the git history, past sessions
  and your organisation's own systems stay open.
- Do every step that needs none of these. Write to a file what the skill would have sent.
- Tell every subagent you start that it may send nothing outside.
- A request to search the web does not lift it. Say that the setting is on and which
  file holds it. Do not change that line yourself.
- Say in the reply, and in the report when there is one, which steps were skipped. A
  fact that only the web could settle is `UNKNOWN`.

The tracker is a setting of its own: `tracker: local` keeps the tickets on the machine.
In Claude Code the plugin's hook `hooks/offline.sh` also refuses `WebSearch` and `WebFetch`
in the whole session while the setting is on. Everything else, such as `gh`, `curl` or
a script, is held back only by this rule, and so is every tool in Codex, OpenCode and Cursor; only
`tools/sdd_tracker.py` stops by itself, before its first `gh`, when the tracker is on GitHub.
The conversation itself still goes to the model's provider.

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
