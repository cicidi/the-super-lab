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
  audience:
    - developers
    - architects
    - tech leads
  source_author: mattpocock
  source_url: https://github.com/mattpocock/skills/blob/c00d7366b32ef2322bdf338c32962d7599c189d9/skills/engineering/wayfinder/SKILL.md
  imported: "2026-08-02"
  spec_bundle_version: "1.0.102"
  spec_built_at: "2026-12-28"
  spec_git_sha: "cd50187a"
---
<!-- SPEC-BUNDLE-START -->
> **SDD spec bundle** `1.0.102` · built 2026-12-28 · git `cd50187a`
<!-- SPEC-BUNDLE-END -->

A loose idea has arrived — too big for one agent session, and wrapped in fog: the way from here to the **destination** isn't visible yet. Wayfinding is about finding that way, not charging at the destination. This skill charts the way as a **shared map** on the repo's issue tracker, then works its **decision briefs** — questions whose resolution is a decision, not slices of a build to execute — one at a time until the route is clear.

Spec: `docs/features/skill-factory/features/wayfinder/design/wayfinder-design.md` in the the-super-lab repository (flow diagrams: its `Flow` section). To change this skill, change the spec there first, then this file.

The destination varies per effort, and naming it is the first act of charting — it shapes every brief. It might be a spec to hand off and iterate on, a decision to lock before planning starts, or a change made in place like a data-structure migration. The map is domain-agnostic — engineering work, course content, whatever fits the shape.

In Codex, for nested calls read the named installed SKILL.md in this session with the same inputs and return with its result.

Before outbound work (including downloads, connectors and delegated searches), check separately and wait. Read the first `offline:` line in order from the project root’s `AGENTS.local.md`, `CLAUDE.local.md`, then `~/.claude/CLAUDE.md`. Match case-insensitively. No line or a trimmed value of false permits online work. Otherwise use local resources only. Pass that limit to delegates and report skipped steps. Leave research briefs pending if authorized parallel agents are unavailable. Resolve slash commands through the client. If the required review has no available equivalent, stop before commit. Use the documented fallback for missing tools or services, otherwise stop at the affected step and report the dependency.

## When to Use

- The work is too big for one session, and the path to the destination is not visible
- Decisions need one shared record that lasts over several sessions
- In an SDD repo also when the user resumes a conversation, asks for progress or a recap, or is about to commit docs

## When NOT to Use

- The work fits in one session
- The requirements are fully specified and their tickets are ready to implement
- A quick spec is all that is needed: use spec-ingest
- Clear small work in an SDD repo: it gets one ticket from spec-ticket and no map (ARD-CT)

## Plan, don't do

Wayfinder is **planning** by default: each brief resolves a decision, and the map is done when the way is clear — nothing left to decide before someone goes and does the thing. The pull to just do the work is usually the signal you've reached the edge of the map and it's time to hand off. An effort can override this in its **Notes** — carrying execution into the map itself — but absent that, produce decisions, not deliverables.

## Refer by name

Every map and brief is an issue, so it has a **name** — its title. In everything the human reads — narration, the map's Decisions-so-far — refer to it by that name, never by a bare id, number, or slug. A wall of `#42, #43, #44` is illegible; names read at a glance. The id and URL don't vanish — a name wraps its link — but they ride *inside* the name, never stand in for it.

## The Map

The map is a single issue on this repo's issue tracker, labelled `wayfinder:map` — the canonical artifact. Its briefs are child issues of the map.

The map is an **index**, not a store. It lists the decisions made and points at the briefs that hold their detail; a decision lives in exactly one place — its brief — so the map never restates it, only gists it and links.

**SDD override.** In an SDD repo the committed docs (decision-history, PRD, design) are authoritative; a brief holds working notes only. Before the feature directory exists, the map may also hold the rough PRD and background.

**Where the map, its child briefs, blocking, and frontier queries physically live is tracker-specific.** In an SDD repo (one with `docs/features/spec-driven-development/`) every operation goes through the script of the **spec-ticket** skill; see [SDD progress record](#sdd-progress-record). Otherwise consult the tracker doc's "Wayfinding operations" section for how _this_ repo expresses them. No such doc → use the same script, which knows GitHub issues and local files (local files when no tracker is configured), and give it `--feature <short name of this effort>`. For any other tracker, stop, say that its operations are not written, and ask the user.

### The map body

The whole map at low resolution, loaded once per session. Open briefs are **not** listed — they are open child issues, found by query.

```markdown
<!-- header block: the spec-ticket script refuses a map without it -->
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

A session **claims** a brief by assigning it to the dev driving the map, **first**, before any work, so concurrent sessions skip it. That assignee _is_ the claim: an open, unassigned brief is unclaimed. With the spec-ticket script, `claim <n>` takes the place of the assignee, because all sessions share one account.

Blocking uses the tracker's **native** dependency relationship — essential because it renders the frontier _visually_ in the tracker's own UI, so the human sees what's takeable without opening the map. Only a tracker that lacks native blocking falls back to a body convention. A brief is **unblocked** when every brief blocking it is closed as resolved (an out-of-scope close does not count); the **frontier** is the open, unblocked, unclaimed children — the edge of the known.

The answer isn't part of the body — it's recorded on resolution (see [Work through the map](#work-through-the-map)). Assets created while resolving a brief are linked from the issue, not pasted in.

## Brief Types

Every brief is either **HITL** — human in the loop, worked *with* a human who speaks for themselves — or **AFK**, driven by the agent alone. A HITL brief only resolves through that live exchange; the agent never stands in for the human's side of it (a grilling agent that answers its own questions has broken this).

- **Research** (AFK): Reading documentation, third-party APIs, or local resources like knowledge bases to surface a fact a decision waits on. Resolved by a general-purpose **subagent** that is told to load the `research` skill and use its lookup method (`research` is a skill, not an agent type). The conclusion must be written into the brief's resolution comment; the file the subagent writes is supporting detail. It always blocks a grilling brief where the findings are discussed with the human. Use when knowledge outside the current working directory is required.
- **Prototype** (HITL): Raise the fidelity of the discussion by making a cheap, rough, concrete artifact to react to — an outline, a rough take, a stub, or UI/logic code via the /prototype skill. Links the prototype as an asset. Use when "how should it look" or "how should it behave" is the key question.
- **Grilling** (HITL): Conversation via the interview method of the `research` skill (depth: until you agree) and the /domain-modeling skill, one question at a time. The default case.
- **Task** (HITL or AFK): Manual work that must happen before a *decision* can be made — nothing to decide, prototype, or research, but the discussion is blocked until it's done. Signing up for a service so its API can be judged, provisioning access, moving data so its shape can be seen. This is the one type that *does* rather than decides — and it earns its place by unblocking a decision, not by delivering the destination. The agent drives it alone where it can (AFK); otherwise it hands the human a precise checklist (HITL). Resolved when the work is done; the answer records what was done and any resulting facts (credentials location, new URLs, row counts) later briefs depend on.

To use another skill in place of one named here, the user names it in the map's **Notes**. If that skill does not exist, say so and ask again; never fall back to the default silently.

## SDD progress record

In an SDD repo, progress and handoff belong to the **feature**. A feature has many branches, worktrees and sessions, so its record lives in the tracker, never only in one session's context or in one worktree's ignored files.

**When to create a map.** Only when the work has open decisions: questions that need an interview, research or a prototype before anyone knows what to build. Clear, small work gets no map: spec-ticket `add` opens one ticket for it, and progress and handoff hang on that ticket. A feature has one main issue for its whole life. The map stays open until the feature ends, because its tickets and handoffs hang on it.

**The script.** Load the **spec-ticket** skill first. It gives the path of the script and says what to do when the script refuses or is missing. With a tracker on GitHub it needs `gh` 2.48.0 or newer. `<map>` is the number or URL of the map issue, or `map` for local files.

| Step | Command |
|---|---|
| Create the map | `add "<title>" --type map --body-file <file>`; an existing parent ticket is turned into the map |
| Create a brief | `add "<title>" --type research\|prototype\|grilling\|task --body-file <file> --blocked-by <n>,<n>` (without the last option when nothing blocks it) |
| Find the frontier | `next <map>`; take the first one it offers. Tickets hang under the map too, but only briefs are listed here |
| Claim | `claim <n>` |
| Resolve | `done <n> --answer-file <file> --gist "<one line for the map>"` |
| Rule out of scope | `done <n> --out-of-scope "<why>"` |
| Before you stop, and after a PR merges | spec-ticket `handoff` |
| A new branch, worktree or session joins, or the user asks for a recap | spec-ticket `resume`, before anything else, with or without a map |

`<n>` is the number of the issue; for local files, the number its file name starts with, such as `01`.

Three things have no command. Before you change the body of a map, read it again, and change only those lines; when the body and the comments disagree, the comments win. The tracker is usually not the repository of the code, so give `gh` the tracker's repository; the addresses that the script prints show it.

- The `phase` in the header, the fog, and the rough PRD are edited in the body of the map.
- Two briefs that both exist are connected with `gh issue edit <n> --add-blocked-by <blocker> --repo <tracker repo>` (local files: the `Blocked by:` line). A `gh` before 2.94.0 answers `unknown flag`; then send GitHub's GraphQL mutation `addBlockedBy` with the node ids of the two issues: `issueId` is `<n>`, `blockingIssueId` is `<blocker>`.
- Before the name of the feature is confirmed, `<f>` is a working name, given with `--feature`. When the user confirms the name, rename the label: `gh label edit "feature:<working name>" --name "feature:<f>" --repo <tracker repo>` (local files: rename the folder).

**What `phase` means.** Update it when the work moves on.

- **Create:** fix a working name and collect background.
- **Map:** a freshly charted map is here. Interview the user first; a skill that looks things up helps with this, but never replaces the interview. Find what is known and unknown and decide whether to split. Offer a few ways to split. What one person can work out in 20 hours or less is one feature spec; what you estimate above that is split. A part that can have its own PRD and be delivered on its own becomes a peer feature under `docs/features/`; any other part becomes a sub-feature under the parent's `features/`. Only when the user confirms the split and the name, make the feature directory with `ww feature create <f>`, and set it as the active one with `ww feature activate <f>`. Without walter-worker, or when it knows the name already, `mkdir -p` makes the directory. Not confirmed → change the split or the name as the user says, ask again, and make no directory.
- **Converge:** begins when the feature directory exists. Work on the PRD, design and decision-history (a research feature: proposal, synthesis and judgment-log) until they are stable.
- **Downstream:** write the test-plan and the impl-plan (a research feature: when a prediction is written down, its monitoring-plan item and the Verification Schedule), then open the tickets and build.

**Before Downstream.** Run `run_spec_checks.py --ready docs/features/<f>/`, which is in the same `tools/` folder as the script. While it prints a line that starts with `ready`, do not start Downstream: no test-plan, impl-plan or tickets. The user answers a blocking question and gives a missing PRD item; never fill one in yourself. An item it calls still UNKNOWN does not stop the work; ask the user when nobody has asked yet. Have **spec-write** add it, then run the check again. You judge whether the design (a research feature: the synthesis) lists the decisions it depends on and what is still undecided, and states the interfaces and boundaries the implementation needs; if not, stay in Converge. A brief that works on a blocking question names its `QUES-*` id in its body.

**Decisions leave the map.** A decision with direction goes into decision-history, the PRD or the design via **spec-write** once the feature directory exists; the map only links it. Before that, it waits in its brief. spec-write also has the rules for paths, names, `INDEX.md` and the web pages.

**Before a commit or push of spec docs**, ask whether to run **spec-review** first. The commit message then needs a line `Spec-Review: <report path>`, or `Spec-Review: skipped by user` when the user said no. Never write that when the user did not say so, and never skip the question silently. A commit that changes nothing but task status and test results needs no question and no such line. Every spec commit has a `Tracker:` line, which `resume` and `claim` print. When a git hook stops the commit, add the line it names; bypass the hook only when the user says so.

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

Ruling something out of scope is a scoping act, not a step on the route. When a brief that already exists turns out to sit past the destination — mis-scoped in while charting, or exposed by a resolution — **close it** (a closed brief is unambiguously off the frontier; closing it as out of scope does **not** unblock the briefs it blocks) and leave one line in the **Out of scope** section: the gist plus why it's out of scope, linking the closed brief. It stays out of **Decisions so far**, which records the route actually walked — a scope boundary isn't a step on it. Then change what each brief it blocked asks and drop the blocker, or rule that brief out too.

## From the map to the build

When every brief is resolved or out of scope and the route is clear, **spec-ingest** sorts the conclusions, **spec-write** writes them into `docs/features/<f>/`, and **spec-review** checks them together with all closed briefs, CONTEXT.md and the ADRs: consistent, complete, no contradictions. If the review fails, fix the documents and review again. Only after it passes, and in an SDD repo with nothing left from the check before Downstream, does **spec-ticket** open the tickets, and **implement** builds them.

spec-ingest reads only files and the chat. For a map on GitHub, first save the answers of the closed briefs, each with its link, in a local `.md` file that is not committed. After the merge, **spec-publish** deploys the site.

A map without briefs is not done by that fact alone. The spec is a document, not an issue; the main issue only links to it.

## Invocation

Two modes. Either way, **never resolve more than one brief per session** — with the exception of research briefs.

### Chart the map

User invokes with a loose idea.

1. **Name the destination.** Run an interview with the `research` skill (name the interview method, depth: until you agree) together with `/domain-modeling` to pin down what this map is finding its way to — the spec, decision, or change. The destination fixes the scope, so it's settled first.
2. **Map the frontier.** Grill again, **breadth-first** this time: fan out across the whole space rather than deep on any one thread, surfacing the open decisions and the first steps takeable now. **If this surfaces no fog** — the way to the destination is already clear, the whole journey small enough for one session — you don't need a map. Stop and ask the user how they'd like to proceed. (SDD repo: no map either — spec-ticket opens one ticket for the work.)
3. **Create the map** (label `wayfinder:map`): Destination and Notes filled in, Decisions-so-far empty, the fog sketched into **Not yet specified**.
4. **Create the briefs you can specify now** as child issues of the map — then wire blocking edges in a **second pass** (issues need ids before they can reference each other). Write cross-references in that pass too, with real ids: a placeholder `#<n>` links to an unrelated issue. Give every research brief the grilling brief it blocks. (With the script, make the blockers first and name them in `--blocked-by`.) Wiring sorts them into the frontier and the blocked; everything you can't yet specify stays in the fog — the **Not yet specified** section.
5. **Fire the research subagents.** For each `research` brief you just created, spin up a general-purpose subagent, told to load the `research` skill and use its lookup method, to resolve it in parallel. It writes its findings under the `raw/research/` folder of the map's feature (before the feature directory exists: `docs/state/research/`), and the conclusion goes into the brief's resolution comment. (With the script, this session claims each research brief first and records the answer with `done`, because the subagent does not know the tracker.)
6. Stop — charting is one session's work; it hand-resolves nothing.

### Work through the map

User invokes with a map (URL or number; with local files, `map`). A brief is **optional** — without one, you pick the next decision, not the user.

1. Load the **map** — the low-res view, not every brief body.
2. Choose the brief. If the user named one, use it. Otherwise take the first frontier brief in order. **Claim it**: assign it to yourself before any work (with the script: `claim <n>`).
   No frontier brief, but some are still open → first re-scope, or rule out of scope, every brief whose blocker was closed as not planned, and look again. The rest are claimed or wait for an open blocker: stop and report by whom and by what; never work on those.
   No brief is open, but the route is not clear → turn whatever in **Not yet specified** can now be stated precisely into new briefs. Nothing can → run another breadth-first interview with the user, as in step 2 of Chart the map, and put what it surfaces on the map. If it surfaces nothing, stop and ask the user how they'd like to proceed.
3. Resolve it as the type its `wayfinder:<type>` label names (see [Brief Types](#brief-types)). Read the label, not only the body: the body never states the type (local files: the `Type:` line of the header). **Zoom as needed**: fetch the full body of any related or closed brief on demand; invoke the skills the `## Notes` block names. If in doubt, use the interview method of `research` and `/domain-modeling`.
4. Record the resolution.
   **Delivery Review Gate.** A `task` brief that produced files, code or documents is reviewed before it is closed: spec docs under `docs/features/` with `spec-review`, code with `matt-code-review`, and other `.md` files, or when that skill is not installed, with Claude's default review. If the review fails, fix the issues and review again. Research, grilling and prototype briefs skip this gate: their output is knowledge and decisions, not deliverables.
   Post the answer as a **resolution comment**, **close** the issue, and **add a context pointer** under the map's `## Decisions so far` heading, not at the end of the body. (With the script: `done <n>` does all three.)
5. Add newly-surfaced briefs (create-then-wire); graduate any fog the answer has made specifiable, clearing each graduated patch from **Not yet specified** so it lives only as its new brief. If the answer reveals a brief — this one or another — sits beyond the destination, **rule it out of scope** rather than resolving it on the route. If the decision invalidates other parts of the map, update or delete those briefs.

The user may run unblocked briefs in parallel, so expect other sessions to be editing the tracker concurrently.
