# Debug: find a root cause

Use this when something is broken and the user wants to know why: a failing
test, an error, a production problem.

Hypothesis-driven root cause investigation. No guessing, no workarounds.
Collect first, then reason with evidence. Two modes depending on scope.

## Choose the mode

- **Production problem: always deep investigation.** This holds even when there
  is one stack trace pointing at one place.
- **Bug in code under development: quick debug by default.**
- **Switch a development bug to deep investigation** when it involves several
  places in the code, or when two rounds of hypotheses have all been rejected.
- **Which is it?** A failing test, or a failure on your own machine or branch,
  is a development bug. A failure reported from a deployed environment or by
  real users is a production problem. When the request does not say and you
  cannot tell from the context: with a human present, ask that one question;
  unattended, treat it as a production problem, because that mode changes
  nothing.

| | Quick debug | Deep investigation |
|---|---|---|
| Changes things | Fixes the code locally | Changes nothing in production. Code is changed only locally: a development bug, or a production problem after the user agreed (see [Report only](#report-only)) |
| Result | The fix, committed only when a commit was asked for | A report (see [The report](#the-report)) |
| Steps | Phases 1 to 5 | Collect, reason, investigate, report |

Before collecting, read [SOURCES.md](SOURCES.md) and follow the three fact-gathering rules
in [SKILL.md](SKILL.md#rules-for-gathering-facts-all-methods).

## Quick debug

### Phase 1: Collect

Gather ALL potentially relevant info before analyzing:
- Error message + full stack trace
- Failing test or reproduction steps
- Code around the failure point (trace all callers and callees)
- Recent git log (what changed? when did this start failing?)
- Related logs, config values, env differences
- Any user reports or messages about the issue
- Does it pass on the main branch?
- Do NOT filter or judge relevance yet — grab everything

### Phase 2: Reason

List evidence and form hypotheses:
- List each piece of evidence found
- 3-5 possible root causes, ranked by likelihood
- Link each hypothesis to specific evidence
  - H1 (most likely): ... — evidence: ...
  - H2: ... — evidence: ...
  - H3: ... — evidence: ...

Before Phase 3, check the MUST gates about evidence and hypotheses (see
[Quality gates](#quality-gates)). When one is not met, go back and add what is missing. Test nothing and
fix nothing until then.

### Phase 3: Test Hypotheses

For each hypothesis (test in order, stop at first confirmed):
1. Define a minimal test that isolates this hypothesis
2. Run the test
3. Record expected vs actual → CONFIRMED or REJECTED

When every hypothesis of the first round is rejected, go back to Phase 2 with what
the tests showed and form a second round. When that round is rejected too, switch
to deep investigation.

### Phase 4: Fix

Skip this phase and the next when the user asked only for the cause, or when a
comparison such as "fix or rewrite" comes next, or, unattended, when that choice
goes back to the user (see [SKILL.md](SKILL.md#step-1-work-out-what-the-user-wants)): hand back the root cause and stop.

Once a hypothesis is CONFIRMED:
1. Identify the exact root cause (file:line)
2. Apply a **minimal** fix — address only the root cause
3. Add a regression test that would have caught this
4. Run the full test suite — verify no regressions

### Phase 5: Document

- Commit only when the user or the caller asked for a commit. Otherwise leave
  the fix uncommitted and say so. When you do commit, use the `fix:`
  conventional commit format: "fix: {desc} — root cause: {cause}"
- If the pattern is generalizable, suggest that the user run the Heal branch of `/bug`

## Deep investigation

For production problems (an outage, an on-call question, something spanning
several services), and for development bugs that "Choose the mode" sent here.

### Narrow the scope first

- Use the IDs you were given and a time window to cut down what you search.
- Work the time window out yourself, from the time a message was sent or the
  timestamp on a record. Ask for it only when you cannot work it out.
- Unattended, and you cannot work the window out: do not pick one. Search by the
  IDs alone and list the missing window under Unknowns. With no ID either, stop:
  write the report with "not determined" and the missing window as a blocker.
- Query the sources in parallel, not one after another.

Narrowing sets the scope: which IDs, which time window. Inside that scope,
step 1 below still applies: collect everything and do not filter by relevance
yet.

### Steps

1. **Collect** — exhaust all data sources before forming theories:
   - Logs (all services, around the incident window)
   - Git log / recent PRs / deployments
   - Metrics, dashboards, alerts
   - Messages: Slack, on-call pings, user reports
   - Config changes, env diffs, infra changes
   - Everything. Don't filter yet.
2. **Reason** — build evidence list and timeline:
   - List every finding from step 1
   - Highlight anomalies: "this log line doesn't belong", "this metric spiked"
   - Build timeline of events
   - Form hypotheses linked to evidence
3. **Investigate** — follow leads, verify root cause
4. **Report** — write the report described under [The report](#the-report) below.

This method has no separate step for triaging incidents or for finding
precedents. Searching past sessions as [SOURCES.md](SOURCES.md#past-sessions) describes is still allowed.
It does accept "hypotheses to verify" as input: when the caller hands you some,
put them in the hypothesis table first.

### How to record what you find

- Every row of the hypothesis table is marked **confirmed**, **rejected**, or
  **not verified**.
- Evidence is marked as **found** (you saw it in a log, a record, a document) or
  **inferred** (you concluded it from other evidence).
- A conclusion from reading code says whether the code **must** behave this
  way, or only **may**.
- "Could not determine" is a valid result. When that is the outcome, list every
  source you checked.

### Report only

Deep investigation produces a report and nothing else. The two exceptions are
local fixes: a production problem after the user agreed, and a development bug.

- It does not change anything in production: no config, no data, no deploy, no
  restart. The fix goes into the report as a recommendation.
- **For a production problem, change no code before the user has seen the root
  cause and agreed, not even locally.** After that, "fix it" or "go by your
  judgement" is agreement, unless it plainly answers something else, such as
  whether to file an issue. It is not agreement when it came with the first
  request, or when the root cause could not be determined. Once agreed:
  - Make the change you recommended in the local code, test it, and say what you
    changed. If you recommended a rewrite, state its scope and ask first.
  - Leave it uncommitted unless the user asks for a commit.
  - Touch nothing in production: no data, no config, no deploy, no script run
    against it.
- It does not file an issue by itself. When the user asks for one, use the
  Report branch of `/bug`, and leave production IDs, logs and customer data out
  of the issue unless the user says to include them.
- A bug in code under development that was switched to deep investigation may
  be fixed locally, after step 3 has verified the root cause and before step 4.
  It still gets a report.

### When to stop and ask

This applies to deep investigation only.

- After roughly 15 to 20 minutes, or roughly ten dollars of spend, with **no
  information at all**: stop and ask the user. Attach everything you checked.
  If the user says to go on or gives a new lead, continue and count the limit from
  the start again. If the user says to stop, write the report with "Could not
  determine".
- With progress but no conclusion at that same point: report once, then
  continue.
- You cannot see the spend. Estimate from the time you started and the number
  of rounds of queries: about ten rounds counts as the limit.
- If the user said to keep running, there is no limit.
- With no human present you can neither ask nor report and continue: stop at
  the limit and hand back (see [Unattended](#unattended)).

## The report

One incident, one file. The report has eight sections, in this order:

1. **Summary** — the problem, when it started and ended (or "ongoing"), who and
   what was affected, the conclusion in one sentence, and how confident you are
   in it.
2. **Timeline** — a table of time and event, marking where the root cause sits.
   Under it, a sequence diagram in a Mermaid fenced block: a solid arrow is
   something found, a dashed arrow is something inferred, and each arrow's
   number matches a row in the evidence appendix.
3. **Hypotheses** — one row per hypothesis, numbered `HYP-A`, `HYP-B`, …: the
   hypothesis, the evidence it rests on, and its status (confirmed, rejected,
   not verified).
4. **Root Cause** — the precise description, with `file:line` where it is code.
5. **Fix** — what to do. In deep investigation this is a recommendation. When
   unattended and "fix or rewrite" goes back to the user, give only the smallest
   change that removes the root cause, and say that the choice is open.
6. **Prevention** — how to stop it happening again.
7. **Unknowns** — what could not be determined, and which sources were checked.
8. **Evidence Appendix** — evidence numbered `EV-A`, `EV-B`, …, each marked
   found or inferred, each with its source (a log line, a query, a URL,
   `path:line`, a commit).

Before saving, check that the report has evidence and a timeline. Add what is
missing; for what cannot be found, write `UNKNOWN` and what you tried.

### Where the report is saved

- If the caller names a place, save it there.
- Otherwise save it in the `report/` folder of the feature the problem belongs
  to, as `docs/features/<f>/report/<f>-report-<YYYY-MM-DD>-<short-name>.md`
  (for a sub-feature: `docs/features/<parent>/features/<sub>/report/`, with the
  sub-feature's name as `<f>`). It starts with frontmatter: `feature: <f>`,
  `type: report`, `state: draft`.
- If you cannot tell which feature it belongs to, save it in
  `docs/state/research/` and say so.
- The report holds production IDs and logs, so it must stay local. Before
  writing, run `git check-ignore <path>` to confirm git ignores the path. If it
  does not, append the path to the file that
  `git rev-parse --git-path info/exclude` prints, run `git check-ignore` again
  to confirm, and say so. (Do not write to `.git/info/exclude` directly: in a
  git worktree `.git` is a file, not a folder.)
- Commit it only when the user asks for that one file: `git add -f <path>`.
- In a repo with `tools/build_sdd_site.py`, `--report <path>` makes a page beside
  the report that draws the diagram. It is local too.
- Tell the user the path when you finish.

## Unattended

With no human present, never ask. When the request also holds a choice, hand it
back as a blocker next to the result, in both modes (see [SKILL.md](SKILL.md#step-1-work-out-what-the-user-wants)). When that
choice is fix or rewrite, change no code.

- **Quick debug:** otherwise you may fix the code locally. Do not commit unless the caller
  asked for a commit. Hand back what you found and what you changed.
- **Deep investigation:** write the report file in both cases. When you find
  the root cause, hand back the path of the report and the conclusion in one
  sentence. When you reach the stop limit without finding it, the Summary says
  "not determined"; hand back the path, what you checked, and the blockers.
  Change nothing in production, and for a production problem change no local
  code either: nobody is there to agree.

## Rules

The rules about fixes and regression tests apply when a fix is made. When that
is: see the row "Changes things" of the table under
[Choose the mode](#choose-the-mode). Without a fix they do not apply; the rest
do.

- Never guess — every fix backed by evidence
- Never fix symptoms instead of root cause
- Never add workarounds for code you don't understand
- Always add a regression test
- If pattern is generalizable → suggest that the user run the Heal branch of `/bug`
- Use strongest model for complex investigations

## Quality gates

### MUST

The two gates about the fix (regression test added, fix is minimal) apply only
when a fix is made.

- evidence collected and listed before hypotheses
- every hypothesis linked to specific evidence
- hypotheses formed before any fix attempted
- regression test added
- fix is minimal (only root cause, no refactoring)
- Deep investigation: investigation report includes evidence and timeline

### NICE

- git log checked for when the failure started
