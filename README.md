# the-super-lab

![the-super-lab](pic/the-super-lab.png)

A curated collection of AI agent skills (SKILL.md format), framework-agnostic, opencode-native.

## What's a skill?

A **skill** is a self-contained directory with a `SKILL.md` file. It packages "how to do X" in a way any SKILL.md-aware agent can execute. For Codex and Claude Code see [installed workflows](CLIENTS.md) for package layouts, dependencies, offline behavior and smoke results.

## Available Skills

> **walter-worker skills have moved to [walter-worker](https://github.com/cicidi/walter-worker)** — they now live alongside the project they serve.

### General Skills (`skills/`)

| Skill | Description |
|-------|-------------|
| [auto-tdd](skills/auto-tdd/) | Test-driven development with multi-agent TDD loop — red-green-refactor or full continuous loop |
| [bug](skills/bug/) | Record your corrections of the agent and turn repeated ones into rules. Finding a root cause is in `research`, filing an issue in `github-issue-reporter` |
| [devil-advocate](skills/devil-advocate/) | Have a conclusion, plan or document argued by three agents (con, pro, judge) before acting on it |
| [github-issue-reporter](skills/github-issue-reporter/) | Turn a dictated bug or idea into a GitHub issue: look for duplicates, talk it through with `wayfinder`, draft the requirements and the implementation, file it after your yes. Never opens a pull request |
| [research](skills/research/) | One entry for finding things out: interview, compare approaches, find a root cause, look something up, quiz. It picks the method itself |
| [skill-builder](skills/skill-builder/) | Skill lifecycle — create, edit, import, update, list skills |
| [spec-ingest](skills/spec-ingest/) | Sort chat or local files into prd / design / decision-history / impl-plan / test-plan items, then hand off to spec-write |
| [spec-organize](skills/spec-organize/) | Not an entry skill: holds the spec standard (`SPEC-STANDARD.md`), the checks, and the organize modes as reference |
| [spec-pipeline](skills/spec-pipeline/) | Not an entry skill: a signpost that says which skill does what |
| [spec-publish](skills/spec-publish/) | Deploy each project's spec HTML site to the walter-worker dashboard website on this machine (`localhost:8099/specs/`) |
| [spec-review](skills/spec-review/) | Adversarial design/spec review before implementation, or work completion review against acceptance criteria |
| [spec-ticket](skills/spec-ticket/) | Open one parent ticket per feature and one ticket per IMPL-* in local / GitHub / Jira |
| [spec-write](skills/spec-write/) | Start here for spec work: it says where the work stands and calls the other spec skills when they are needed. Drafts or edits committed spec markdown (PRD, design, impl-plan, test-plan, decision-history) under `docs/features/` |

### Imported Skills (`import-skills/`)

Written by other people and kept apart from our own for their copyright. Each folder has the author's `LICENSE`, and `SKILL.md` names the author and the source at the commit it was last compared with. `python3 tools/update_imported_skills.py check` lists the skills that changed there since; a GitHub workflow runs it every week, and `/skill-builder update` takes the changes over after you have read them. They install to the same place as the rest.

| Skill | Description | Source |
|-------|-------------|--------|
| [domain-modeling](import-skills/domain-modeling/) | Build or sharpen a project's domain model with glossary and ADRs | [mattpocock/skills](https://github.com/mattpocock/skills), MIT |
| [humanizer](import-skills/humanizer/) | Edit English prose that sounds AI-written, keeping what it says | [blader/humanizer](https://github.com/blader/humanizer), MIT |
| [humanizer-zh](import-skills/humanizer-zh/) | The same for Chinese prose; adds no facts of its own | [op7418/Humanizer-zh](https://github.com/op7418/Humanizer-zh), MIT |
| [implement](import-skills/implement/) | Implement work from a spec or tickets with TDD, typechecking, and code review | [mattpocock/skills](https://github.com/mattpocock/skills), MIT |
| [prototype](import-skills/prototype/) | Build throwaway prototypes to answer design questions | [mattpocock/skills](https://github.com/mattpocock/skills), MIT |
| [wayfinder](import-skills/wayfinder/) | Plan work too large for one agent session via decision briefs on the issue tracker | [mattpocock/skills](https://github.com/mattpocock/skills), MIT |

### Personal Skills (`personal-skills/`)

| Skill | Description |
|-------|-------------|
| [create-video-workflow](personal-skills/create-video-workflow/) | Convert research documents into audience-tailored content — presentations, videos, websites |
| [doc-protect](personal-skills/doc-protect/) | Protect sections of documents from AI edits |
| [import-media](personal-skills/import-media/) | Copy new photos and videos from a GoPro and from Google Takeout packages onto the photo disk, checked and recorded |
| [luma-event-scout](personal-skills/luma-event-scout/) | Scout AI/tech events on Luma in the Bay Area with advanced filtering |
| [pic-to-txt](personal-skills/pic-to-txt/) | Convert a folder of screenshot images into a clean text document via OCR |
| [tmux-status-bar](personal-skills/tmux-status-bar/) | Set up tmux status bar with session, git, and feature info |
| [transcribe-audio](personal-skills/transcribe-audio/) | Convert audio files to text transcripts using local Whisper on GPU |
| [video-production-pip-style](personal-skills/video-production-pip-style/) | Replicate the Andrei Jikh video production style with PiP citations |
| [youtube-research-pipeline](personal-skills/youtube-research-pipeline/) | Turn any topic into a complete YouTube video package with research and interactive HTML |
| [youtube-summarize](personal-skills/youtube-summarize/) | Download, transcribe, and summarize YouTube videos |

## Offline

On a machine whose data may not leave, write the line `offline: true` into the private file that the project has, `AGENTS.local.md` or `CLAUDE.local.md`, or into `~/.claude/CLAUDE.md` for every project. `research`, `devil-advocate`, `spec-review` and `skill-builder` then do not search the web, `github-issue-reporter` writes the issue to a local file instead of filing an issue, and each says what it skipped. In Claude Code a hook also refuses the web search and web page tools in the whole session. What the setting does not cover is in [CONVENTIONS.md](CONVENTIONS.md#offline).

## Workflow

Skills are created and edited in this source code repo, then deployed to IDE configs:

```
Source Repo (~/project/the-super-lab/) → git push → Deployed Copy → IDE Configs
```

**Never create or edit skills directly in the deployed copy** (`~/.config/opencode/skills/the-super-lab/`) or IDE config directories (`~/.claude/commands/`, `~/.opencode/instructions/`). Changes in deployed copies are lost on next install.

## Install

```bash
git clone https://github.com/cicidi/the-super-lab.git ~/project/the-super-lab
```

In Claude Code, the skills come as plugins from walter-worker's marketplace: `the-super-lab` (`skills/`) and one plugin for each repository we imported from (`import-skills/`: `mattpocock-skills`, `blader-humanizer`, `op7418-humanizer-zh`) are installed with walter-worker, and `the-super-lab-personal` (`personal-skills/`) only when you install it (`claude plugin install the-super-lab-personal@walter-worker`). Plugin skills carry the prefix of their package, for example `/the-super-lab:spec-write` and `/mattpocock-skills:wayfinder`; the bare name still works.

To deploy skills to your IDEs, use the walter-worker install script or `ww sync`. The install script must be from 2026-12-14 or later: an older one does not know `import-skills/` and removes the installed copies of those skills.

## Testing

```bash
python3 tools/check_skills.py            # all skills
python3 tools/check_skills.py skills/bug  # one skill
```

Checks every SKILL.md: frontmatter (name matches the directory, description set and starting with "Use when"), references to skills that do not exist or were retired, relative links, and repo paths.
CI runs it on every push and pull request (`.github/workflows/skills-check.yml`). To run it before each commit that touches a SKILL.md:

```bash
git config core.hooksPath tools/git-hooks
```

The same `core.hooksPath` setting also enables `tools/git-hooks/pre-push`. Before a push, it checks that the judgments under `skills/spec-organize/tests/judgments/` match the commit being pushed. The judged corpus includes the checkers, so even a one-line checker edit makes them stale, and SDD mechanical then fails in CI. When they are stale, the hook re-runs `tools/judge_claude.py` (needs the `claude` CLI, signed in), runs the full gate, commits the refreshed verdicts and stops the push; push again. When an item does not pass, it leaves the fresh verdicts uncommitted in the working tree for Claude's audit instead. Bypass once: `git push --no-verify`.

### In another repository

The scripts ship with the plugin and work on the repository you run them in. `<plugin>` is the plugin's folder, or a clone of this repository:

```bash
python3 <plugin>/tools/run_spec_checks.py      # check docs/features
python3 <plugin>/tools/build_sdd_site.py       # build docs/book/html
bash <plugin>/tools/enable_commit_hook.sh      # check spec commits; keeps the hooks you have
```

The last command prints the file it wrote; delete that file to switch the check off.

## Conventions

The rules for writing a skill are in [CONVENTIONS.md](CONVENTIONS.md).

## License

MIT — see LICENSE file. Each skill in `import-skills/` keeps the licence of its own author, in the `LICENSE` file beside it.
