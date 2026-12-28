---
name: wayfinder
description: |
  Use when the user faces something big and does not know what to decide or do
  first: a rebuild, a migration, a new market, weeks of work, "where do we
  start", 从哪里开始, 不知道先定什么; and in an SDD repo for every spec task, a
  recap or "where are we". Load it first, before you answer, open a file or
  run a command: advice in the chat is lost, this charts the open decisions as
  briefs on the issue tracker and resolves them one at a time. It also asks
  before a commit whether to run spec-review.
license: MIT
compatibility: claude-code,opencode
metadata:
  triggers:
    - wayfinder
    - chart map
    - decision mapping
    - plan large work
    - resume spec work
    - spec progress
    - spec recap
    - where are we on the spec
  when_to_use: |
    When work is too big for one session and the path from here to the
    destination isn't visible. When decisions need shared, persistent tracking
    across multiple sessions. In an SDD repo, also when the user resumes a
    conversation, asks for progress or a recap, or is about to commit docs.
  when_not_to_use: |
    When the work fits in one session. When requirements are already fully
    specified with tickets ready to implement. When you just need a quick
    spec — use spec-ingest instead. In an SDD repo, clear small work gets one
    ticket from spec-ticket instead of a map (ARD-CT).
  audience:
    - developers
    - architects
    - tech leads
  source_author: mattpocock
  source_url: https://github.com/mattpocock/skills/blob/c00d7366b32ef2322bdf338c32962d7599c189d9/skills/engineering/wayfinder/SKILL.md
  imported: "2026-08-02"
  spec_bundle_version: "1.0.77"
  spec_built_at: "2026-12-28"
  spec_git_sha: "96cb7427"
---
<!-- SPEC-BUNDLE-START -->
> **SDD spec bundle** `1.0.77` · built 2026-12-28 · git `96cb7427`
<!-- SPEC-BUNDLE-END -->

A loose idea has arrived — too big for one agent session, and wrapped in fog: the way from here to the **destination** isn't visible yet. Wayfinding is about finding that way, not charging at the destination. This skill charts the way as a **shared map** on the repo's issue tracker, then works its **decision briefs** — questions whose resolution is a decision, not slices of a build to execute — one at a time until the route is clear.

Spec: `docs/features/skill-factory/features/wayfinder/design/wayfinder-design.md` in the the-super-lab repository (flow diagrams: its `Flow` section). To change this skill, change the spec there first, then this file.

The destination varies per effort, and naming it is the first act of charting — it shapes every brief. It might be a spec to hand off and iterate on, a decision to lock before planning starts, or a change made in place like a data-structure migration. The map is domain-agnostic — engineering work, course content, whatever fits the shape.

## Plan, don't do

Wayfinder is **planning** by default: each brief resolves a decision, and the map is done when the way is clear — nothing left to decide before someone goes and does the thing. The pull to just do the work is usually the signal you've reached the edge of the map and it's time to hand off. An effort can override this in its **Notes** — carrying execution into the map itself — but absent that, produce decisions, not deliverables.

## Refer by name

Every map and brief is an issue, so it has a **name** — its title. In everything the human reads — narration, the map's Decisions-so-far — refer to it by that name, never by a bare id, number, or slug. A wall of `#42, #43, #44` is illegible; names read at a glance. The id and URL don't vanish — a name wraps its link — but they ride *inside* the name, never stand in for it.

## The Map

The map is a single issue on this repo's issue tracker, labelled `wayfinder:map` — the canonical artifact. Its briefs are child issues of the map.

The map is an **index**, not a store. It lists the decisions made and points at the briefs that hold their detail; a decision lives in exactly one place — its brief — so the map never restates it, only gists it and links.

**SDD override.** In an SDD repo the committed docs (decision-history, PRD, design) are authoritative; a brief holds working notes only. Before the feature directory exists, the map may also hold the rough PRD and background.

**Where the map, its child briefs, blocking, and frontier queries physically live is tracker-specific.** The issue tracker configuration should have been provided via the project's init flow. If no tracker has been configured, default to the local-markdown tracker (issues as files under `~/.ww/tracker/<f>/`, outside the repo; on a machine that has not moved, `~/.ww` in this file is `~/.coworker`). In an SDD repo (one with `docs/features/spec-driven-development/`) the tracker is the one `ww tracker resolve` gives, or when that fails the one its `tracker:` line names, and every operation goes through spec-ticket; see [SDD progress record](#sdd-progress-record-ard-ch). Otherwise consult the tracker doc's "Wayfinding operations" section, if the repo has one, for how _this_ repo expresses them; in an SDD repo the operations are defined inline in that section. No such doc → for GitHub, use those same inline `gh` operations against the configured repo, except that you claim by assigning the issue to yourself, so the frontier also leaves out assigned briefs; for the local-markdown tracker, use the layout under `tracker: local` there; for any other tracker, stop, say its operations are not written, and ask the user.

### The map body

The whole map at low resolution, loaded once per session. Open briefs are **not** listed — they are open child issues, found by query.

```markdown
<!-- SDD repos only: header block -->
phase: <Create | Map | Converge | Downstream>
feature: <feature name, or working name before it is confirmed>
last_action: <date — what was last done>

## Rough PRD and background

<!-- SDD repos only, before docs/features/<f>/ exists: working name, rough PRD, research background. Removed once the feature directory exists. -->

## Destination

<what reaching the end of this map looks like — the spec, decision, or change this effort is finding its way to. One or two lines; every session orients to it before choosing a brief.>

## Notes

<domain; skills every session should consult; standing preferences for this effort>

## Decisions so far

<!-- the index — one line per closed brief: enough to judge relevance, then zoom the link for the detail the brief holds -->

- [<closed brief title>](link) — <one-line gist of the answer>

## Not yet specified

<!-- see "Fog of war": in-scope fog you can't brief yet; graduates as the frontier advances -->

## Out of scope

<!-- see "Out of scope": work ruled beyond the destination; closed, never graduates -->
```

### Briefs

Each brief is a **child issue** of the map; the tracker's issue id is its identity. Its body is the question, sized to one 100K token agent session:

```markdown
## Question

<the decision or investigation this brief resolves>
```

Each brief carries a `wayfinder:<type>` label — one of `research`, `prototype`, `grilling`, `task` (see [Brief Types](#brief-types)).

A session **claims** a brief by assigning it to the dev driving the map (SDD: spec-ticket `claim`, a `claimed` label plus a `claimed-by:` comment; see [SDD progress record](#sdd-progress-record-ard-ch)), **first**, before any work, so concurrent sessions skip it. That assignee _is_ the claim: an open, unassigned brief is unclaimed (SDD: the newest live `claimed-by:` comment is the claim).

Blocking uses the tracker's **native** dependency relationship — essential because it renders the frontier _visually_ in the tracker's own UI, so the human sees what's takeable without opening the map. Only a tracker that lacks native blocking falls back to a body convention (the local layout: a `Blocked by: NN, NN` line of brief numbers; see [SDD progress record](#sdd-progress-record-ard-ch)). A brief is **unblocked** when every brief blocking it is closed as resolved (an out-of-scope close does not count); the **frontier** is the open, unblocked, unclaimed children — the edge of the known.

The answer isn't part of the body — it's recorded on resolution (see [Work through the map](#work-through-the-map)). Assets created while resolving a brief are linked from the issue, not pasted in.

## Brief Types

Every brief is either **HITL** — human in the loop, worked *with* a human who speaks for themselves — or **AFK**, driven by the agent alone. A HITL brief only resolves through that live exchange; the agent never stands in for the human's side of it (a grilling agent that answers its own questions has broken this).

- **Research** (AFK): Reading documentation, third-party APIs, or local resources like knowledge bases to surface a fact a decision waits on. Resolved by a general-purpose **subagent** that is told to load the `research` skill and use its lookup method (`research` is a skill, not an agent type). The conclusion must be written into the brief's resolution comment; the file the subagent writes is supporting detail. It always blocks a grilling brief where the findings are discussed with the human. Use when knowledge outside the current working directory is required.
- **Prototype** (HITL): Raise the fidelity of the discussion by making a cheap, rough, concrete artifact to react to — an outline, a rough take, a stub, or UI/logic code via the /prototype skill. Links the prototype as an asset. Use when "how should it look" or "how should it behave" is the key question.
- **Grilling** (HITL): Conversation via the interview method of the `research` skill (depth: until you agree) and the /domain-modeling skill, one question at a time. The default case.
- **Task** (HITL or AFK): Manual work that must happen before a *decision* can be made — nothing to decide, prototype, or research, but the discussion is blocked until it's done. Signing up for a service so its API can be judged, provisioning access, moving data so its shape can be seen. This is the one type that *does* rather than decides — and it earns its place by unblocking a decision, not by delivering the destination. The agent drives it alone where it can (AFK); otherwise it hands the human a precise checklist (HITL). Resolved when the work is done; the answer records what was done and any resulting facts (credentials location, new URLs, row counts) later briefs depend on.

## Pluggable Skill Interfaces

Wayfinder depends on four capabilities. Each is an interface with a default
implementation; you can replace any of them with your own skill at install time.

When the default is a method of `research`, name the method in the call
("use the interview method", "use the lookup method"). `research` then uses it
directly and does not judge the purpose again.

| Interface | Purpose | Default | Your Replacement |
|---|---|---|---|
| **interview** | Grill user, one question at a time, write CONTEXT.md + ADRs | the interview method of `research` + `domain-modeling` | (ask on install) |
| **lookup** | Read docs/APIs/source, produce cited markdown file | the lookup method of `research` | (ask on install) |
| **prototype** | Build throwaway artifact to answer a design question | `prototype` | (ask on install) |
| **tracker** | Issue CRUD — create, list, label, assign, close | `gh` CLI (GitHub Issues); with no tracker configured, the local markdown layout; in an SDD repo, the tracker of [SDD progress record](#sdd-progress-record-ard-ch) | (ask on install) |

### Configuration

On first install, the user is asked one question per interface:

> For `<interface>` (`<purpose>`), default is `<default>`. Replace or keep?

Answers can be:
- **"keep" / "default"** — use the default implementation
- **"use <name>"** — use a named skill (must exist in the project; if it does not, say so and ask the same question again, never fall back to the default silently)
- **"skip"** — that brief type is unavailable

Record the choices in the project's `CLAUDE.local.md` as one line,
`wayfinder interfaces: interview=<skill>, lookup=<skill>, prototype=<skill>, tracker=<name>`
(`default` or `skip` where that was the answer). When the line exists, read it and do not ask again.

## SDD progress record (ARD-CH)

In the-super-lab's spec-driven development (SDD), wayfinder owns the progress
rules of the pipeline design (PIPE-A-D, PIPE-A-E, PIPE-A-F, PIPE-H, PIPE-E-A).
An SDD repo is one with `docs/features/spec-driven-development/`. Progress
and handoff live in the tracker (ARD-CT). Every rule wayfinder needs for them
is written out in this section.

**Feature, branch, session.** A feature has many branches and worktrees over
time; a branch has many sessions. Progress and handoff belong to the
**feature**, so they live in the tracker, never only in one session's context
or in one worktree's ignored files.

**The tracker.** Read it as spec-ticket step 3 says: run
`ww tracker resolve --project "$(git rev-parse --show-toplevel)"` and use its JSON
(`kind` `github` → the issues of `repo`; `local` → files under `path`; `host_label` → the host
label below; a non-empty `message` → tell the user). When `ww`, its `tracker` command or its
JSON is missing, or it exits non-zero, fall back to the `tracker:` line: the project's
`CLAUDE.local.md` first, then `~/.claude/CLAUDE.md`, else `local`. In SDD it is
`github:<owner>/<tracker repo>`, one private repo shared by every project: the one
spec-ticket's "Find the tracker" gives, never one named in a skill.
On the fallback the host label is `host:` plus the `name:` value of
`~/.ww/machine.yaml`; with no machine name, add no host label and do not
filter by host.
spec-ticket owns the tracker setting and the operations wayfinder shares with
implement: `claim`, `done`, `handoff`, `resume` and single tickets. wayfinder
runs its own map operations below with `gh --repo <tracker repo>`. The CLAUDE layer stores only the feature's main
issue, in the `Tracker issue:` line of its block: the map, or with no map the parent ticket (ARD-DC).

**When to create a map (ARD-CT).** Only when the work has open decisions:
questions that need an interview, research or a prototype before anyone knows
what to build. Clear, small work gets no map. spec-ticket opens one ticket for
it, and progress and handoff hang on that ticket. This replaces ARD-CH's
rule that every task gets a map. A feature has one main issue for its whole life
(ARD-DC): when it already has a parent ticket `[<f>] feature`, turn that issue into the
map (add the labels and the body) instead of opening another, and keep the map open until
the feature ends, because its tickets and handoffs hang on it.

**The map and briefs in the tracker:**

- **Map:** one issue with the labels `wayfinder:map` and `feature:<f>`. Its
  body starts with the SDD header block (`phase`, `feature`, `last_action`).
  Before the name is confirmed, `<f>` is the working name, and the working
  name, rough PRD and research background live in the map's **Rough PRD and
  background** section. When the name is confirmed, change the label.
- **Brief:** a sub-issue of the map with the labels `wayfinder:<type>` and
  `feature:<f>`. Blocking uses the tracker's native blocked-by.
- **Host label:** every map and brief wayfinder creates also gets the
  `host_label` label (`host:<machine name>`; create it first with
  `gh label create "<host>" --force`), so each machine has its own map.
- **Every query filters by `feature:<f>`**, because the tracker holds every
  project's issues, **and by host**: never pass `--label "<host>"` to
  `gh issue list`; add `labels` to `--json` and keep the issues whose labels
  include the host label or include no `host:` label at all (made before host
  labels existed).
- **Claim:** spec-ticket `claim` adds the `claimed` label and comments
  `claimed-by: <branch> @ <worktree> <time>`. All sessions share one account,
  so the assignee cannot tell them apart. A claim may be taken over once a
  newer `handed-off:` comment exists, or after 24 hours.
- **Frontier:** open briefs of the map (sub-issues with a `wayfinder:<type>` label, so not its
  tickets) with no live claim, whose every
  blocker is closed as completed (a blocker closed as not planned still
  blocks); take the lowest number first. Commands: [Frontier commands](#frontier-commands).
- **Resolve:** comment the answer, close the issue, and add the one-line
  gist under the map body's `## Decisions so far` heading, not at the end of the body.
  Read the body again right before you change it and change only that line. When
  the body and the comments disagree, the comments win.
- **Out of scope:** comment `out-of-scope: <why>` and close the issue as not
  planned. It does **not** count as resolved for blocking: every brief it
  blocks must be re-scoped (drop the blocker) or ruled out of scope too.
- **Work through the map:** invoke it with the map issue
  (`<owner>/<tracker repo>#12` or its URL).

### Frontier commands

Tickets hang under the map too (ARD-DC). Only a sub-issue with a `wayfinder:<type>` label is a
brief; never claim or resolve a ticket here.

1. List the open briefs, each with `claimed` when it is, and every blocker that is not closed as completed:

   ```bash
   gh api graphql -f o=<owner> -f r=<name> -F n=<map> -f query='query($o:String!,$r:String!,$n:Int!,$a:String){repository(owner:$o,name:$r){issue(number:$n){subIssues(first:100,after:$a){totalCount pageInfo{hasNextPage endCursor} nodes{number title state labels(first:20){nodes{name}} blockedBy(first:50){nodes{number state stateReason}}}}}}}' --jq '.data.repository.issue.subIssues|"sub-issues: \(.totalCount), read: \(.nodes|length)",(.pageInfo|select(.hasNextPage)|"next page: -f a=\(.endCursor)"),(.nodes[]|select(.state=="OPEN")|[.labels.nodes[].name] as $l|select(any($l[];startswith("wayfinder:")))|"#\(.number)\t\(.title)\t\(if any($l[];.=="claimed") then "claimed" else "free" end)\t\([.blockedBy.nodes[]|select(.stateReason!="COMPLETED")|"waits for #\(.number) \(.stateReason // .state)"]|join(", "))")'
   ```

   A `next page:` line → run it again with that `-f a=…` added, until there is none, before you say anything about the frontier.
2. Keep the ones that are `free` (or whose claim may be taken over, see spec-ticket `claim`) and
   wait for nothing.
3. A blocker that is `NOT_PLANNED` is out of scope, not resolved: the brief it blocks must be re-scoped
   (`gh issue edit <n> --remove-blocked-by <blocker>`) or ruled out of scope too. An older `gh` without
   that option: `gh api graphql -f i=<id of n> -f b=<id of blocker> -f query='mutation($i:ID!,$b:ID!){removeBlockedBy(input:{issueId:$i,blockingIssueId:$b}){clientMutationId}}'`,
   each id from `gh issue view <number> --json id`.
4. Take the lowest number. Resolve = comment the answer and `gh issue close <n>`; out of scope =
   comment `out-of-scope: <why>` and `gh issue close <n> --reason "not planned"`.

**Handoff (PIPE-A-G).** Before you stop, and after a PR merges, run spec-ticket `handoff` on the map
issue. A new branch or worktree joining a feature runs spec-ticket `resume`
first: it reads the map and the latest `## Handoff` comment, registers the
branch, and then you give the recap.

**Offline and tests (`tracker: local`).** The local-markdown layout of
upstream (mattpocock/skills `setup-matt-pocock-skills/issue-tracker-local.md`),
moved from the repo's `.scratch/` to the local tracker root (`path` from
`ww tracker resolve`, normally `~/.ww/tracker`), which stays on this
machine: `<path>/<f>/map.md` plus one file per brief, `<path>/<f>/issues/NN-<slug>.md`,
with a header of `Status:` (`open`, `claimed`, `resolved`, `out-of-scope`),
`Type:` and `Blocked by: NN, NN`. The folder also holds tickets (`_feature.md`, `IMPL-*.md`,
`TICKET-*.md`); they are no briefs. `map.md` can be there before the map is, because handoffs
are written into it: put the map body above the first `## Handoff` and keep every handoff. Claim: set `Status: claimed`. Resolve:
add a `## Answer` section and set `Status: resolved`. Out of scope: set
`Status: out-of-scope`, with the same blocking rule as above. Never commit it.

- **Recap on resume (PIPE-A-E).** When the user asks, or a conversation resumes,
  read the feature's main issue (the map, or with no map the parent ticket), its latest handoff comment and the committed docs, then
  report: what was done, where things stand, what remains, and the suggested
  next step. The recap is not committed.
- **Next skill (PIPE-A-F).** Name the suggested next step in the recap from this table:

  | Phase | Situation | Skill or tool | Needed |
  |---|---|---|---|
  | Create | more background | `research` | optional |
  | Map | find unknowns, help with the split | an interview helper, for example the interview method of `research` | optional |
  | Map, after the human confirms name and split | make the feature directory | walter-worker's `feature create` | must |
  | Converge | write or change a document | spec-write | must when something changes |
  | Converge | check paths and format | `run_spec_checks.py` or the Lint mode of spec-organize | must after a document was created, moved or merged |
  | Downstream | write test-plan and impl-plan | spec-write, then the same check | must |
  | Any | before a commit | spec-review | ask; the answer goes into the commit message (PIPE-A-D) |

- **Blocking questions stop Downstream (PIPE-E-A).** The authoritative list of
  blocking questions is the feature design's Open Questions tracker: `QUES-*`
  rows with a blocking yes/no column, one tracker per feature. For a feature with sub-features,
  read every sub-feature's tracker too, never the parent's or a sibling's. While any QUES
  row marked blocking = yes is open, do not
  start Downstream (impl-plan, test-plan, spec-ticket). A brief that works on such
  a question names its QUES id in its body. This is different from wayfinder's
  own blocked-by between briefs, which only orders briefs.
- **What `phase` means (pipeline design PIPE-B to PIPE-F).** Create: fix a
  working name and collect background. Map: find what is known and unknown and
  decide whether to split. Split rule (provisional, ARD-Y): offer a few ways to split;
  what one person can work out in 20 hours or less is one feature spec, and what you
  estimate above 20 hours is split. A part that can have its own PRD and be delivered
  on its own becomes a peer feature under `docs/features/`; any other part becomes a
  sub-feature under the parent's `features/`. The feature directory is made with
  walter-worker's `feature create` command when the human confirms the split and the
  name, the same confirmation that changes the map's label.
  Not confirmed → stay in Map: change the split or the name as the human says,
  ask again, and make no directory.
  Converge: the PRD, design and decision-history (a research feature: proposal,
  synthesis and judgment-log) are worked until stable. Downstream: test-plan and
  impl-plan are written (a research feature: when a prediction is written down,
  its monitoring-plan item and the Verification Schedule). Update `phase` in the
  header when the work moves on.
- **Design ready before Downstream (PIPE-E-C).** Before starting Downstream,
  check that the design (a research feature: the synthesis) lists the decisions
  it depends on and what is still undecided, and states the interfaces and
  boundaries the implementation needs. If something is missing, stay in Converge
  and have spec-write add it first.
- **PRD five items before Downstream (PIPE-E-B).** Before starting Downstream,
  check that the PRD (a research feature: the proposal) states limits,
  preferences, time, resources and tools; one that does not apply says
  `not apply`, never blank. If one is missing, ask the user and have
  spec-write add it first. Design and decision-history (a research feature:
  synthesis and judgment-log) must both exist (ARD-Z); have spec-write write the
  missing one first. After any such repair, check the blocking questions again.
- **Review gate before commit (PIPE-A-D).** Before committing or pushing a change
  to committed docs, ask whether to run **spec-review** first. Put the answer in
  the commit message as a `Spec-Review:` line: the review report path, or
  `Spec-Review: skipped by user` when the user says no. Never skip silently, and
  never write `skipped by user` unless the user said so. A commit that changes
  nothing but task status and test results needs neither the question nor the
  `Spec-Review:` line; it still needs the `Tracker:` line (ARD-DE). Every spec
  commit carries a `Tracker:`
  line naming the map issue or ticket, e.g. `Tracker: <owner>/<tracker repo>#12`
  (ARD-CT). With the local tracker write `Tracker: local:<path>`; the path names a file that
  exists in the repository folder (a git-ignored one is fine) or in the local tracker, `~/.ww/tracker/`
  (`~/.coworker/tracker/` before the renaming). In a repo with the SDD git hooks, a commit that changes spec docs is
  stopped when it lacks a line it needs (ARD-CQ, ARD-CT). Add the missing line and
  commit again; a missing `Spec-Review:` line means asking the user first. Bypass
  with `git commit --no-verify` only when the user says so.
- **Decisions leave the map.** A decision with direction goes into
  decision-history, the PRD or the design via **spec-write**; the map only links it.

## Fog of war

The map is _deliberately_ incomplete: don't chart what you can't yet see. Beyond the live briefs lies the **fog of war** — the dim view of decisions and investigations you can tell are coming but can't yet pin down, because they hang on questions still open. Resolving a brief clears the fog ahead of it, graduating whatever's now specifiable into fresh briefs — one at a time, until the way to the destination is clear and no briefs remain.

The map's **Not yet specified** section is where that dim view is written down: the suspected question, the area to revisit later. It's the undiscovered frontier _toward_ the destination — everything here is in scope, just not sharp enough to brief. Write as loosely or as fully as the view allows; it doubles as a signpost for collaborators reading where the effort is headed.

**Fog or brief?** The test is whether you can state the question precisely now — _not_ whether you can answer it now.

- **Brief when** the question is already sharp — even if it's blocked and you can't act on it yet.
- **Not yet specified when** you can't yet phrase it that sharply. Don't pre-slice the fog into brief-sized pieces: it's coarser than a brief, and one patch may graduate into several briefs, or none, once the frontier reaches it.

**Not yet specified** excludes what's already decided (Decisions so far), what's already a live brief, and what's out of scope (the next section).

## Out of scope

Fog only ever gathers _toward_ the destination. The destination fixes the scope, so work beyond it is **out of scope** — it isn't fog, and it doesn't belong in **Not yet specified**. It gets its own **Out of scope** section on the map: work you've consciously ruled out of _this_ effort. Scope, not sharpness, lands it here.

Out-of-scope work never graduates — the frontier stops at the destination — so it returns only if the destination is redrawn, and then as a fresh effort, not a resumption.

Ruling something out of scope is a scoping act, not a step on the route. When a brief that already exists turns out to sit past the destination — mis-scoped in while charting, or exposed by a resolution — **close it** (a closed brief is unambiguously off the frontier; SDD: closing it as out of scope does **not** unblock the briefs it blocks) and leave one line in the **Out of scope** section: the gist plus why it's out of scope, linking the closed brief (SDD: the out-of-scope operation, then re-scope or rule out every brief it blocks; see [SDD progress record](#sdd-progress-record-ard-ch)). It stays out of **Decisions so far**, which records the route actually walked — a scope boundary isn't a step on it.

## Spec site

Every committed document created or moved during a Wayfinder session follows
`SPEC-STANDARD.md` of the `spec-organize` skill (paths, kebab-case names, INDEX.md); load that skill to find its folder.
The one site is rebuilt with `python3 tools/build_sdd_site.py` in the-super-lab, elsewhere the
way `/spec-publish` says (that skill's plugin has the builder), before commit and
deployed after merge to `http://localhost:8099/specs/` with `/spec-publish`, not to
GitHub Pages (ARD-CF, ARD-DA).

## Spec Creation & Spec-Review Checkpoint

After all briefs are resolved (SDD: or closed as out of scope, with every brief it blocked re-scoped or ruled out too) and the map is done, before handing off to
`spec-ticket`:

```
Wayfinder map done
       |
       v
    spec-ingest
       |
       +-- Sorts all brief conclusions into prd / design / decision-history /
       |   impl-plan / test-plan items (a research topic: proposal / synthesis /
       |   judgment-log / monitoring-plan / verification, ARD-CM)
       +-- Hands them to spec-write, which writes docs/features/<f>/
       |
       v
    spec-review checkpoint
       |
       +-- Reviews: spec + all closed briefs + CONTEXT.md + ADRs
       +-- Checks: consistency, completeness, no contradictions
       +-- Verifies: SPEC-STANDARD paths, INDEX.md, naming
       |
       v
    Review passed?
       |
   YES +-- spec-ticket -> one parent ticket per feature + one ticket per IMPL-*
   NO  +-- fix documents, re-review
```

The spec-review checkpoint is a gate — it must pass before `spec-ticket` can run.
In an SDD repo, Downstream / `spec-ticket` also requires that no open QUES row is
marked blocking = yes (PIPE-E-A). A map with no briefs is not "done" by that
fact alone: in SDD a map is made only when there are decisions to make, and it
stays open until the feature ends (ARD-CT, ARD-DC).
This ensures all documents are consistent, complete, and deployable before any
implementation begins.

### Entity Relationships

```
N briefs (decisions) -> 1 spec (docs/features/<f>/) -> 1 parent + M tickets (build)

  Map:      1 issue, label wayfinder:map
  Brief:    N child issues, label wayfinder:<type>
            (research | grilling | prototype | task)
  Spec:     docs, not an issue (spec-ingest sorts, spec-write writes)
  Parent:   1 ticket per feature, links only (created by spec-ticket)
  Tickets:  1 per IMPL-*, children of the parent (created by spec-ticket)
```

The spec is not an issue: it is written with **spec-write** into
`docs/features/<f>/`. The parent ticket only links to it.

## Pipeline

```
wayfinder -> spec-ingest -> spec-write -> spec-review -> spec-ticket -> implement
 (decide)    (sort)         (write)       (verify)      (ticket)       (build)
```

## Invocation

Two modes. Either way, **never resolve more than one brief per session** — with the exception of research briefs.

### Chart the map

User invokes with a loose idea.

1. **Name the destination.** Run an interview with the `research` skill (name the interview method, depth: until you agree) together with `/domain-modeling` to pin down what this map is finding its way to — the spec, decision, or change. The destination fixes the scope, so it's settled first.
2. **Map the frontier.** Grill again, **breadth-first** this time: fan out across the whole space rather than deep on any one thread, surfacing the open decisions and the first steps takeable now. **If this surfaces no fog** — the way to the destination is already clear, the whole journey small enough for one session — you don't need a map. Stop and ask the user how they'd like to proceed. (SDD repo: no map either — spec-ticket opens one ticket for the work; see [SDD progress record](#sdd-progress-record-ard-ch).)
3. **Create the map** (label `wayfinder:map`): Destination and Notes filled in, Decisions-so-far empty, the fog sketched into **Not yet specified**.
4. **Create the briefs you can specify now** as child issues of the map — then wire blocking edges in a **second pass** (issues need ids before they can reference each other). Write cross-references in that pass too, with real ids: a placeholder `#<n>` links to an unrelated issue. Give every research brief the grilling brief it blocks. Wiring sorts them into the frontier and the blocked; everything you can't yet specify stays in the fog — the **Not yet specified** section.
5. **Fire the research subagents.** For each `research` brief you just created, spin up a general-purpose subagent, told to load the `research` skill and use its lookup method, to resolve it in parallel. It writes its findings under the `raw/research/` folder of the map's feature (before the feature directory exists: `docs/state/research/`), and the conclusion goes into the brief's resolution comment.
6. Stop — charting is one session's work; it hand-resolves nothing.

### Work through the map

User invokes with a map (URL or number; in an SDD repo, the map issue such as `<owner>/<tracker repo>#12`). A brief is **optional** — without one, you pick the next decision, not the user.

1. Load the **map** — the low-res view, not every brief body.
2. Choose the brief. If the user named one, use it. Otherwise take the first frontier brief in order. **Claim it**: assign it to yourself before any work (SDD: spec-ticket `claim`; see [SDD progress record](#sdd-progress-record-ard-ch)).
   No frontier brief, but some are still open → first re-scope, or rule out of scope, every brief whose blocker was closed as not planned, and look again. The rest are claimed or wait for an open blocker: stop and report which are claimed (by whom) and which are blocked (by what); never work on those. No brief is open, but the route is not clear → graduate whatever in **Not yet specified** can now be stated precisely into new briefs. Nothing can be stated precisely → run another breadth-first interview with the user, as in step 2 of Chart the map, and put what it surfaces on the map; if it surfaces nothing, stop and ask the user how they'd like to proceed.
3. Resolve it as the type its `wayfinder:<type>` label names (see [Brief Types](#brief-types)). Read the label, not only the body: the body never states the type (in the local layout, read the `Type:` line of the header). **Zoom as needed**: fetch the full body of any related or closed brief on demand; invoke the skills the `## Notes` block names. If in doubt, use the interview method of `research` and `/domain-modeling`.
4. Record the resolution:
   4a. **Delivery Review Gate.** IF the brief type is `task` AND the task produced
       deliverables (files, code, documents):
       - Determine deliverable type:
         - spec docs under `docs/features/` → invoke `spec-review`
         - other `.md` files → Claude's default review
         - code files → invoke `matt-code-review`, when it is installed
         - fallback (spec-review or matt-code-review unavailable) → Claude's default review
       - Review must pass before the brief can be closed.
       - If review fails → fix issues, re-review.
       
       Research, grilling, and prototype briefs skip this gate — their output
       is knowledge/decisions, not deliverables.
   
   Post the answer as a **resolution comment**, **close** the issue, and **add a context pointer** under the map's `## Decisions so far` heading, not at the end of the body. (SDD: use the resolve operation in [SDD progress record](#sdd-progress-record-ard-ch).)
5. Add newly-surfaced briefs (create-then-wire); graduate any fog the answer has made specifiable, clearing each graduated patch from **Not yet specified** so it lives only as its new brief. If the answer reveals a brief — this one or another — sits beyond the destination, **rule it out of scope** rather than resolving it on the route. If the decision invalidates other parts of the map, update or delete those briefs.

The user may run unblocked briefs in parallel, so expect other sessions to be editing the tracker concurrently.
