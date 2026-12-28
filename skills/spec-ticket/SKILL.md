---
name: spec-ticket
description: |
  Use when an impl-plan is ready and its IMPL-* steps should become tickets, or
  when somebody else goes on with the work: the user stops, leaves or takes
  over - "hand this over", "write down where things stand", "I stop here for
  today", "pick up where we left off", 交接, 接手, 接着做昨天的. Load it first,
  before you open a file or write a note: the tracker is where the next session
  looks. It opens one parent ticket per feature and one child ticket per IMPL
  in the configured tracker (local markdown, GitHub, or Jira), wires the
  blocking edges, and on rerun adds only new IMPLs. It owns claim, done,
  handoff and resume, and one ticket for clear small work (SDD ARD-CT).
license: MIT
compatibility: claude-code,opencode
metadata:
  triggers:
    - spec ticket
    - tickets from impl-plan
    - open tickets
    - impl to issues
    - track impl-plan
    - handoff
    - resume feature
    - claim ticket
  when_to_use: |
    When a feature's impl-plan has passed spec-review and you want each IMPL
    tracked as a GitHub issue, Jira issue, or local ticket file. When the
    impl-plan gained new IMPLs and the tracker should catch up. Before a
    session stops (handoff), when a new branch or worktree picks up a feature
    (resume), before starting a ticket or brief (claim).
  when_not_to_use: |
    Opening tickets from an impl-plan: not when there is no impl-plan yet
    (write it with spec-write first), and not while a blocking QUES is open.
    Those limits do not apply to claim, done, handoff, resume or a single ticket. When you want work re-sliced — the impl-plan
    owns the slicing. Never to write or update spec docs.
  audience:
    - developers
    - tech leads
  source_author: cicidi
  inspired_by: "mattpocock to-tickets — https://github.com/mattpocock/skills/blob/main/skills/engineering/to-tickets/SKILL.md"
---

# spec-ticket

`${CLAUDE_PLUGIN_ROOT}` is the root of the-super-lab, the plugin this skill comes from; Claude Code fills it in. Where it is left as written (the skill was copied instead of installed as a plugin), it means the the-super-lab checkout the skill was copied from.

Turn an impl-plan into tickets: one **parent** per feature, one **child** per `IMPL-*`.
One-way only: the tracker never writes back into spec docs.
If this file and the design disagree, the design wins.

Spec: `${CLAUDE_PLUGIN_ROOT}/docs/features/skill-factory/features/spec-ticket/design/spec-ticket-design.md` (flow diagrams: its `Flow` section). To change this skill, change the spec first, then this file.

## Inputs

A feature name (`docs/features/<f>/`) or an impl-plan path. The **feature dir** is the parent of the
`impl-plan/` directory; `<f>` is its name. The design is `<feature dir>/design/<f>-design.md`.
A **sub-feature** is a directory `features/<sub>/` below the feature dir, at any depth; its design is `features/<sub>/design/<sub>-design.md`.

## Process

### 1. Locate (DSGN-A)

Find `<feature dir>/impl-plan/*.md`. No file, or no `## IMPL-X — <title>` (or `### IMPL-X — <title>`) heading → stop:
"write the impl-plan with spec-write first".

### 2. Blocking-question gate (DSGN-B)

Features form a tree (ARD-U). Read the `## Open Questions` table of the design, and of the design of every
sub-feature below the feature dir. Never read the table of a parent feature or of a sibling.
The blocking column is headed `Blocking` or `阻塞`. If any `QUES-*` row has `yes` or `是` there
(case-insensitive), stop and list those rows, each with its file. Do not judge the answer cell. Create nothing.
None of these design files has an Open Questions table → nothing blocks; say so in the report.

### 3. Tracker (DSGN-C)

Ask walter-worker first (shared with wayfinder and implement):
`coworker tracker resolve --project "$(git rev-parse --show-toplevel)"`. It applies walter-worker's
tracker order (install-and-uninstall DSGN-E: the project's own `tracker:` line, then the
`tracker_repo` option when that repo is private and `gh` is logged in, else the local tracker) and
prints one JSON object: `{"kind", "repo", "path", "host_label", "source", "message"}`.
- `kind` `github` → GitHub issues of `repo` (`owner/repo`; empty → the current repo); `jira` → Jira;
  `local` → the local tracker under `path` (normally `~/.coworker/tracker`). Any other `kind` → stop
  with an error.
- `host_label` (`host:<machine name>`) → the host label of the github adapter. Empty → create issues
  without a host label and say so in the report.
- `message` not empty → tell the user and put it at the top of the report, word for word.
- `kind` `local` in an SDD repo (one with `docs/features/spec-driven-development/`) → not silent: put a
  warning at the top of the report, after any `message`: the tickets are on this machine, not in the
  private tracker SDD expects (ARD-V).

**Fallback.** When `coworker` is not on PATH, has no `tracker` command, exits non-zero, or does not
print one JSON object: look for a line `tracker: <value>` in the project's `CLAUDE.local.md`,
then in `~/.claude/CLAUDE.md`; the first one found wins. Neither → `local`, with the local tracker under
`~/.coworker/tracker`. The host label is `host:` plus the `name:` value of `~/.coworker/machine.yaml`;
with no such file, or no `name:` value in it, create issues without a host label and say so in the report.
Values: `github` (the current repo's issues), `github:<owner>/<repo>` (that repo's issues; SDD uses
`github:cicidi/agent-job-tracker`, spec-ticket ARD-T), `jira`, `local`. Any other value → stop with an error.
In an SDD repo, ending at `local` here is not silent either, whether no line was found or the line
says `local`: put the same warning at the top of the report (ARD-V).

### 4. Parse every IMPL (DSGN-D)

For each `## IMPL-X — <title>` or `### IMPL-X — <title>` section (until the next heading of the same or higher level):

- **deps**: every `IMPL-*` id after a `依赖` / `Depends on` label, anywhere in the section, up to the
  next label or line end. Conditional deps ("报告部分还依赖 IMPL-L") count.
- **blocks**: every `IMPL-*` id after a `挡住` / `Blocks` label.
- **non-IMPL text**: any dependency/blocks fragment that is not an IMPL id and not `无`/`none`
  (e.g. "本批 spec 修改完成") → keep for the report, never drop silently. A qualifier that only
  leads into another label ("报告部分还" before "依赖 IMPL-L") is not an item, and neither is a
  qualifier after an id ("IMPL-E 的报告部分" = an edge to IMPL-E).
- **done**: a sentence about this item itself says it is finished — `这一项已完成`, `这一项已经完成`,
  `这一项已于 … 完成`, `本项已完成` — or its status says so: `状态：已完成`, `现状：已完成`, `Status: done`, and
  also `不做` / `dropped` (SDD ARD-CY) → no ticket; list it in the report. The status line is not copied into a ticket.
  "IMPL-X 已完成后…" (a condition about another item) is not done.

### 5. Edges and order (DSGN-F)

A blocks B if B's deps name A **or** A's blocks name B (union). Report every edge stated on only
one side. Skip and report edges to unknown ids and edges where either end is done.
Topologically sort the remaining IMPLs (blockers first; ties in IMPL-id order). A cycle → stop and
report the IMPLs on it; create nothing.

### 6. Confirm (github / jira only)

List what will be created (parent if new, then each new IMPL with its blockers) and every blocking
edge to be added to an existing ticket (step 7.4); ask the user once. No new ticket and no edge
to add → do not ask.
The user does not confirm → create nothing and stop. A change to the content is made in the
impl-plan first (it is the source, PRD-F); then run again.
Local mode does not ask.

### 7. Publish (DSGN-H, DSGN-N)

"Map file" and "map row" below are for github and jira only (DSGN-G). Local mode has no map file:
find = the file exists, record = the file itself (Adapters, local).

1. **Parent first.** A feature with an open map issue uses the map as the parent (SDD ARD-DC). Otherwise
   find the parent (map file, else title `[<f>] feature`); create it only if absent.
   Found by title but not in the map → add its map row now (`found <date>`).
2. **Children in order.** For each IMPL: find it (map file, else exact title); if found, record it and
   move on — never edit an existing ticket (the one exception is step 4). Found by title only →
   add its map row. Otherwise create it with its parent and blockers.
3. After each creation, record it immediately (map row, or the file itself in local mode).
4. If a new IMPL blocks an IMPL that already has a ticket, add that one blocking edge to the old
   ticket right after creating the new one; change nothing else on it. A new edge between two IMPLs
   that both already had tickets is not added in v1: report it.
5. IMPLs that disappeared from the plan: report only. Never close or edit. Changed IMPL text is not
   detected in v1.

### 8. Report (DSGN-L) — in chat, never into spec docs

Tracker; created (IMPL → ticket); already existed; skipped done IMPLs; one-sided edges; unknown ids;
edges to done IMPLs; non-IMPL dependency text; vanished IMPLs; label not applied; edges between
two existing tickets that were not added (step 7.4).

## Ticket content (DSGN-E, DSGN-N)

Titles: parent `[<f>] feature`; child `[<f>] IMPL-X — <IMPL title>`. Label `ready-for-agent` on children only
(GitHub: only if the repo has it — `gh label list --json name`; otherwise skip and report).
GitHub: every issue also gets `feature:<f>` and the host label `<host>` from step 3, and children get
`project:<code repo>` (the name of the repo the code lives in); create a missing one with
`gh label create <name> --force` (ARD-T).

Parent body — links only, no copied content. List only the docs that exist; on github/jira the
paths become full URLs (see Links below):

```
Feature <f>.
- PRD: docs/features/<f>/prd/<f>-prd.md
- Design: docs/features/<f>/design/<f>-design.md
- Impl-plan: docs/features/<f>/impl-plan/<file>.md
Generated by spec-ticket. The spec docs are the source of truth.
```

Child body:

```
<IMPL section text verbatim except for the link rewrites below, without its heading (the title carries it), including its Verify / 完成标准 line>

Source: docs/features/<f>/impl-plan/<file>.md#<anchor>
Generated by spec-ticket from the impl-plan, which is the source of truth; edits here are not written back.
```

Blockers are not part of this body: each adapter records them its own way (local header line,
GitHub `--blocked-by`, Jira issue links).

Links in the child body (ARD-Q):
- `<anchor>` is GitHub's slug of the IMPL heading text: lowercase; drop every character that
  is not a letter, digit, space, `-` or `_` (CJK letters stay); each space becomes `-`.
  `### IMPL-B — 读侧 store` → `#impl-b--读侧-store`.
- Every relative markdown link copied from the IMPL text is resolved against the impl-plan file
  and rewritten as a repo-root path (`docs/features/<f>/design/x.md#sec`). An anchor-only link
  `(#x)` becomes `docs/features/<f>/impl-plan/<file>.md#x`.
- github: the Source path and those links become full URLs
  `https://github.com/<owner>/<repo>/blob/<default branch>/<path>` (`gh repo view --json
  nameWithOwner,defaultBranchRef`). jira: same full URLs when the repo has a GitHub remote;
  without one, the repo-root paths stay as they are.

## Adapters

All three implement: **find** (by exact title), **create** (with parent and blockers), **add edge**.

### local (DSGN-J)

Dir: `<path>/<f>/issues/`, where `<path>` is the local tracker root from step 3 (normally
`~/.coworker/tracker`); it is outside every repository and stays on this machine. wayfinder's
local map and briefs share the folder (`<path>/<f>/map.md`, `issues/NN-<slug>.md`).
Parent file `_feature.md`; child file `IMPL-X-<slug>.md`, or `IMPL-X.md` when the slug is empty.
Slug: lowercase the IMPL title (the part after `IMPL-X — `), replace each run of non-`a-z0-9`
chars with `-`, trim `-`.
The filename **is** the mapping — find = "does a file starting `IMPL-X` (followed by `-` or `.md`) exist". No map file.
`_feature.md` = `# [<f>] feature`, a blank line, the parent body (no label: the parent is not work for an agent).
Each child file starts with:

```
# [<f>] IMPL-X — <title>

Parent: _feature
Blocked by: IMPL-A (IMPL-A-<slug>.md), IMPL-C (IMPL-C.md)   ← or "none"
Labels: ready-for-agent
```

then the child body above. Adding an edge to an old ticket = append `, IMPL-X (<file>.md)` to its
`Blocked by:` line, or replace `none` with `IMPL-X (<file>.md)`.

### github (DSGN-I)

Needs gh ≥ 2.94 and `gh auth status` OK; otherwise stop (no fallback to local).

- repo: `github:<owner>/<repo>` → add `--repo <owner>/<repo>` to every `gh issue` / `gh label` call.
  The Source and doc links still point at the **code** repo (`gh repo view` without `--repo`).
- host label: `<host>` is `host_label` from step 3, such as `host:laptop`. Before the first create,
  `gh label create "<host>" --force`. Every issue this skill creates gets `--label "<host>"`, so each
  machine has its own issues for a feature.
- **Host filter on every query.** Never pass `--label "<host>"` to `gh issue list`. Query by
  `feature:<f>` (and the other labels the step names), add `labels` to `--json`, then keep only the
  issues whose labels include `<host>` or include no label starting with `host:` (issues made before
  host labels existed). With no host label (step 3), keep every issue.
- find: `gh issue list --state all --label "feature:<f>" --json number,title,labels --limit 1000`,
  host filter, exact title match.
  Label queries lag a few seconds behind a create (seen 2026-12-07): when a find right after a
  create returns nothing, wait 5 seconds and retry once before creating, so no duplicate is made.
- parent: `gh issue create --title "[<f>] feature" --body-file <tmp> --label "feature:<f>" --label "<host>"` (no `ready-for-agent`)
- child: `gh issue create --title "<title>" --body-file <tmp> --parent <P> --label "feature:<f>" --label "<host>" --label "project:<code repo>" [--blocked-by n1,n2] [--label ready-for-agent]`
- add edge: `gh issue edit <old> --add-blocked-by <new>`
- Old self-hosted GitHub rejects `--blocked-by` / `--parent`: create without them and write
  `Blocked by: #n1, #n2` / `Parent: #P` lines into the body instead.

### jira (DSGN-K) — tested against a mock of the Cloud v3 API only, not a real Jira

Needs env `JIRA_BASE_URL`, `JIRA_EMAIL`, `JIRA_API_TOKEN`, `JIRA_PROJECT_KEY`; check them at step 3,
before any request; any missing → stop, create nothing. Jira Cloud only, REST API v3; Data Center
is not supported (ARD-P). Auth `-u "$JIRA_EMAIL:$JIRA_API_TOKEN"`.

- labels: every issue gets `spec-ticket-<f>` (each char of `<f>` outside `a-z0-9-` becomes `-`);
  child Tasks also get `ready-for-agent`, the Epic does not.
- search once, before the first create, whenever any IMPL or the parent is missing from the map.
- find: `POST $JIRA_BASE_URL/rest/api/3/search/jql` with
  `{"jql":"project = $JIRA_PROJECT_KEY AND labels = \"spec-ticket-<f>\"","fields":["summary"],"maxResults":100}`
  (follow `nextPageToken` until `isLast`), then exact summary match. Search by label, not
  `summary ~`, because summary search is tokenized and can miss a title. Search results can lag a
  few seconds behind creation, so the map file stays the first place to look.
- parent: `POST /rest/api/3/issue`, `issuetype: {"name":"Epic"}`.
- child: `POST /rest/api/3/issue`, `issuetype: {"name":"Task"}`, `parent: {"key":"<epic>"}`,
  description in ADF with one `paragraph` node per blank-line-separated block of the body and a
  `hardBreak` node between lines inside a block:
  `{"type":"doc","version":1,"content":[{"type":"paragraph","content":[{"type":"text","text":"..."},{"type":"hardBreak"},...]}]}`.
- edge (right after creating the blocked issue; a step 7.4 edge right after creating the new
  blocker): `POST /rest/api/3/issueLink` with
  `{"type":{"name":"Blocks"},"outwardIssue":{"key":"<blocker>"},"inwardIssue":{"key":"<blocked>"}}`.
- direction check (first edge of each run): `GET /rest/api/3/issue/<blocker>?fields=issuelinks`.
  The new link must appear with `outwardIssue.key = <blocked>` (the blocker "blocks" it). If it
  appears with `inwardIssue.key = <blocked>` instead, the direction is reversed on this Jira:
  `DELETE /rest/api/3/issueLink/<link id>`, swap `outwardIssue` and `inwardIssue` for this edge and
  every later one, and say so in the report. GET again to confirm the re-posted link. Whenever
  a GET shows the link in neither form, stop and report: name the missing edge and say it must be
  added by hand, because a rerun does not add an edge between two existing tickets.

### Map file (github / jira only, DSGN-G)

`<feature dir>/raw/state/spec-ticket-map.md`, one row written right after each creation. It is a
per-worktree cache: another worktree has none and finds the tickets by title (DSGN-H).

```
| IMPL | tracker | ticket | title | created |
|---|---|---|---|---|
| _feature | github | #41 | [<f>] feature | 2026-11-24 |
| IMPL-B | github | #42 | [<f>] IMPL-B — ... | 2026-11-24 |
```

A ticket found by search (not created in this run) gets `found <date>` in the `created` column.

## Claim, handoff, resume, single ticket (DSGN-O, PRD-K)

A feature spans many branches, worktrees and sessions; its progress and handoff live in the
tracker so every worktree sees them (SDD ARD-CT). The formats and the timing are written out in
this section (PIPE-H-B to PIPE-H-F). wayfinder and implement call these
operations instead of touching the tracker themselves.

Read the tracker as in step 3. `jira` → use [jira](#jira-the-five-operations-never-tested) below in place of the `gh` commands. Below, `R` is the tracker repo (`github:<owner>/<repo>`, or the
current repo for plain `github`) and every `gh` call carries `--repo R`. `<branch>` is
`git branch --show-current`; `<worktree>` is the folder name of `git rev-parse --show-toplevel`
(never the full path); `<time>` is UTC ISO 8601. `<host>` and the host filter are as in the github
adapter: every issue created here carries `<host>`, and every list or find keeps only this
machine's issues and the old ones with no `host:` label.

**Anchor issue.** A feature has exactly one main issue (SDD ARD-DC); tickets hang under it and its
handoffs are comments on it. The `Tracker issue:` line in the checkout's `CLAUDE.local.md` names it.
No such line → its map issue: open, labels `wayfinder:map` and
`feature:<f>` (`gh issue list --label wayfinder:map --label "feature:<f>" --state open --json number,title,labels`,
then the host filter).
No map → the parent ticket `[<f>] feature`. Neither → `handoff` and `ticket` create the parent
first (step 7.1, links only); `resume` creates nothing and reports that the feature has no tracker
record yet. The main issue never changes: when a feature with a parent ticket later needs a map, wayfinder
adds the map labels and body to that same issue. After finding or creating it, record it:
`coworker feature edit <f> --tracker-issue <owner>/<repo>#<n>`, then `coworker feature activate <f> -p <checkout>`.

`<f>` is the feature's own slug (a sub-feature uses its own name, as in its frontmatter; its document
paths are the real ones, `docs/features/<parent>/features/<f>/…`). It comes
from the user, the active feature in `CLAUDE.local.md`, or the spec path; if none names it, ask.
GitHub label names are at most 50 characters. A missing label (`feature:<f>`, `project:<repo>`, `<host>`,
`claimed`, `wayfinder:<type>`) is created with `gh label create <name> --force` before use.

### ticket — one ticket for clear, small work

When the work has no open decisions and no impl-plan (SDD: wayfinder makes no map for it):
`gh issue create --title "[<f>] <what>" --body-file <tmp> --label "feature:<f>" --label "<host>" --label "project:<code repo>" --parent <parent>`.
Body: what to do, a `Verify:` line, and `Generated by spec-ticket.` The parent is the anchor
issue, the map included; only a feature with neither gets a parent ticket first.
Otherwise create nothing here: open decisions → **wayfinder** first; the work has an impl-plan → open
its tickets with the process above.

### claim — before the first edit on a brief or ticket

1. Read the issue: `gh issue view <n> --json state,labels,comments`. It is closed → **stop** and report it; reopening is the user's call.
2. It has the `claimed` label → find the newest comment starting `claimed-by:`. If that claim is
   under 24 hours old **and** no comment starting `handed-off:` came after it, **stop**: report who
   holds it. Otherwise it was handed off or is stale; take it over and say so in the report.
3. `gh issue edit <n> --add-label claimed` and
   `gh issue comment <n> --body "claimed-by: <branch> @ <worktree> <time>"`.
4. Read the comments again. If another live `claimed-by:` (newer than the last `handed-off:`)
   was written before yours, you lost the race: comment `released: <branch> @ <worktree>` and stop.
   The earliest live claim wins.

All sessions share one GitHub account, so the assignee cannot tell them apart; the comment does.

### done — when the work's tests pass, its review is finished and the work is committed

`gh issue close <n> --comment "done: <code repo>@<short sha>"`, then
`gh issue edit <n> --remove-label claimed`.

### handoff — before the session stops, when work pauses, after a PR merges, when a branch is dropped

Comment on the anchor issue. Someone who reads only this comment must be able to go on with the
work, so say what is left and what comes next, not only what was done. Every line is filled in; write `无` / `none` when empty. Comments
are only appended, never edited, so worktrees writing at the same time cannot overwrite each other.

```
## Handoff — <date> — <branch> @ <worktree>
- phase: <Create | Map | Converge | Downstream>
- 本次做了: <3 to 6 items, results not steps>
- 还没做的: <one item per open piece of work> | 无
- 已认领没做完: #<n>（Note: <what is left>）| 无
- 已决定还没写进 spec: <what> | 无
- 没提交、没推送或没合并的改动: <what; a PR as its full URL> | 无
- 重要决定和原因: <decision — why> | 无
- 阻塞中的问题: QUES-<x> | 无
- 文件在哪: <branch, worktree, main files>
- 怎么运行和测试: <commands>
- 容易踩的坑: <what> | 无
- 下一步: <what to do first, then what>
<!-- session:<session id> -->
```

The session id is in the session's start message (`Session <id>`). It tells the hooks that this session
has written its handoff; without it they add an automatic one.
Commands are complete and can be copied and run; paths are absolute; a list defined elsewhere is named with its file (SDD ARD-DD).
People and dependencies do not go in the handoff. Put them in the feature record once, as soon as you learn them:
`coworker feature edit <f> --add-person "<name>|<role>"` and `--add-dependency "<name>|<what for>"`. New sessions are given them. Never copy a key, token or password into it.
A handoff titled `（自动生成）` was written by a script after its session closed: check it against git before
relying on it, and read the latest hand-written one too.

Then, on every unfinished issue the handoff lists, comment
`handed-off: <branch> @ <worktree> <time> — see #<anchor>`: that releases the claim, so the next
session can take it over without waiting 24 hours.

On a map issue, also rewrite its `last_action:` line (`gh issue view <n> --json body`, edit,
`gh issue edit <n> --body-file <tmp>`). Read the body again right before you rewrite it and change
only that line. When the body and the comments disagree, the comments win. Leave `claimed` on
unfinished issues: the handoff names them, and the next session takes them over.

### resume — a new branch, worktree or session picks up the feature

1. Find the anchor issue; read it with `gh issue view <n> --comments`.
2. Take the newest comment that starts with `## Handoff`, and list the feature's open issues
   that carry `claimed` (`gh issue list --label "feature:<f>" --label claimed --state open --json number,title,labels`,
   then the host filter).
   Also list `branch:` registrations and handoffs from other branches newer than that handoff:
   those worktrees may still be active, so do not take their live claims.
3. Register this branch: `gh issue comment <anchor> --body "branch: <branch> @ <worktree> — <goal of this session>"`.
4. Give the recap from the handoff, the open issues and the committed docs: what was done, where
   things stand, what remains, and the suggested next step (PIPE-A-E). The recap is not committed.

Read JSON with `gh ... --jq` rather than piping through `echo`: some shells turn the `\n` in
comment bodies into real newlines and break the JSON (seen 2026-12-07).

### local tracker (offline and tests)

The anchor is `<path>/<f>/map.md` (wayfinder) or `<path>/<f>/issues/_feature.md`, with `<path>`
the local tracker root from step 3 (normally `~/.coworker/tracker`).
ticket = same condition as above; no anchor file yet → write `_feature.md` first (links only). Then
create `<path>/<f>/issues/TICKET-NN-<slug>.md`: `NN` is the next unused two-digit number among the
`TICKET-` files, `<slug>` is made as in the local adapter (empty → `TICKET-NN.md`). Never overwrite a
file: if the name was taken meanwhile, use the next number. Do not ask first. Content:

```
# [<f>] <what>

Status: open
Parent: _feature   ← or "map" when the anchor is map.md

<what to do>

Verify: <how to check it is done>

Generated by spec-ticket.
```

The other four follow the rules above. A file has no comments, so a comment becomes a line at the end
of that file, in the same words; an issue number becomes the file name without `.md`:

- **claim:** `Status: done` → stop, it is finished. A `Claimed-by:` line under 24 hours old, and no
  `handed-off:` line with a newer `<time>` (compare times, not places in the file) → stop and report
  who holds it. Otherwise set `Status: claimed` and one line `Claimed-by: <branch> @ <worktree> <time>`
  under it, replacing an old one. Read the file again: the line is not yours → you lost the race, stop.
- **done:** `Status: done`, and append `done: <code repo>@<short sha>`.
- **handoff:** append the `## Handoff` block to `<path>/<f>/map.md`, also when the anchor is `_feature.md`:
  a new session is shown only what is in `map.md` (ARD-X). No such file → create it with the first line
  `# <f>`. Then append `handed-off: <branch> @ <worktree> <time> — see map` to every unfinished ticket it lists.
- **resume:** read the last `## Handoff` block of `map.md` (none there → of `_feature.md`), list the tickets with `Status: claimed`, append
  `branch: <branch> @ <worktree> — <goal of this session>` to the anchor file, give the recap.

Do not run `coworker feature edit --tracker-issue` for a local anchor: it takes a GitHub issue.
Nothing here is committed.

### jira: the five operations (never tested)

Written from Atlassian's API definition, not run against a real Jira or a mock (ARD-W). Say so in
the report. When a call fails, stop, report the response and suggest opening an issue; do not improvise.
`KEY` is the issue key. Env, auth, labels, search and ADF are as in the jira adapter. Comment texts, the 24-hour rule and the
handoff format are the ones above. There is no host label and no wayfinder map on Jira.

- **Anchor:** the feature's Epic `[<f>] feature`: map file first, then search by label and exact
  summary. None → `ticket` and `handoff` create it first (step 7.1); `resume` reports there is no
  record yet. Do not write it to `coworker feature edit --tracker-issue`, which takes a GitHub issue.
- **comment:** `POST /rest/api/3/issue/KEY/comment` with `{"body": <ADF>}`.
- **read comments:** `GET /rest/api/3/issue/KEY/comment?orderBy=-created&maxResults=100`; page with
  `startAt`. The text is in the ADF `text` nodes.
- **label:** `PUT /rest/api/3/issue/<key>` with `{"update":{"labels":[{"add":"claimed"}]}}`, or `remove`.
- **move:** `GET /rest/api/3/issue/KEY/transitions`; take the one whose `to.statusCategory.key` is
  the wanted one (`indeterminate` = in progress, `done` = done; these two values are from the agent's
  memory, the API definition does not list them), then `POST` the same path with
  `{"transition":{"id":"<id>"}}`.

- **ticket:** same condition as above. Create a Task as in the adapter, `parent` the Epic, label
  `spec-ticket-<f>`, same body.
- **claim:** `GET /rest/api/3/issue/<key>?fields=labels,status` and the comments; already in a done status, or held by a live claim
  → stop. Otherwise add `claimed`, comment `claimed-by: …`, read the comments again and apply the race
  rule. Then move to in progress; no such transition → skip it and say so.
- **done:** move to done; no such transition → stop and report that a person must close it. Then
  comment `done: <code repo>@<short sha>` and remove `claimed`.
- **handoff:** comment the `## Handoff` block on the Epic, then `handed-off: … — see <epic key>` on
  every unfinished issue it lists. Leave `claimed`.
- **resume:** newest `## Handoff` comment on the Epic; open claimed issues with the JQL
  `project = $JIRA_PROJECT_KEY AND labels = "spec-ticket-<f>" AND labels = claimed AND statusCategory != Done`;
  comment `branch: …` on the Epic; give the recap.

## Checking a local run

`python3 tools/check_spec_ticket_fixture.py <issues dir> <expected.txt>` compares the IMPL files and
their `Parent:` / `Blocked by:` lines against an expected list. Fixtures: `skills/spec-ticket/tests/`.
