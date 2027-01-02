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
compatibility: claude-code,opencode,codex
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

`${CLAUDE_PLUGIN_ROOT}` is the package root supplied by Claude Code. In Codex, resolve this installed SKILL.md through symlinks and use the parent of its `skills` directory in every command. For a loose copy use the matching source checkout. Read `${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Client workflow and Offline, before starting.

The tracker holds the tickets, the progress and the handoff of a feature, so that every branch, worktree and session sees them. A script does the fixed steps there. You decide what to do and write the texts. The tracker never writes back into spec docs.
If this file and the design disagree, the design wins.

Spec: `${CLAUDE_PLUGIN_ROOT}/docs/features/skill-factory/features/spec-ticket/design/spec-ticket-design.md` (flow diagrams: its `Flow` section). To change this skill, change the spec first, then this file.

## The script

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/tools/sdd_tracker.py" <command>
```

Run it in the checkout the work is in. Below, only the command is named. The other tools of the plugin, such as `spec.py` and `run_spec_checks.py`, are in the same folder; skills of other plugins find them through this line.

| Situation | Command |
|---|---|
| An impl-plan is ready, or it gained new tasks | [`open`](#open) |
| Clear, small work with no open decision and no impl-plan | [`add`](#add) |
| Which ticket comes next | `next` lists what may be taken, and why the rest waits |
| Before the first edit on a ticket or brief | [`claim`](#claim) |
| The work of a ticket is finished, or it will not be done | [`done`](#done) |
| The session stops, work pauses, a PR was merged, a branch is dropped | [`handoff`](#handoff) |
| A new branch, worktree or session takes over, or the user asks where things stand | [`resume`](#resume) |

Work with open decisions goes to **wayfinder** first; it also says how to make maps and briefs with this script.

For every command:

- The feature is the active one in `AGENTS.local.md` or `CLAUDE.local.md` (`${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Project Files); `--feature <name>` takes another.
- Tell the user every warning it prints, word for word, for example that the tracker is public or is only on this machine.
- **When it refuses**, it says why and what to do. Do that. Never go around it with `gh` or by editing the tracker's files.
- `<n>` is the number of an issue. For local files it is how the file name starts: `TICKET-01`, or `01` for a brief.
- Ask the user when no feature is active, when there are two main issues, or when the main issue is closed. A feature has one main issue, its map or its parent ticket, for its whole life: never open another.
- When a run stopped half way, run the same command again. Nothing is written twice, with one exception: after `handoff --file <file>` printed where the handoff stands, a second run sends the text again. That does no harm; tell the user.
- **The tracker is Jira:** the script stops. Follow [JIRA.md](JIRA.md) by hand.
- **The script is missing or cannot start:** tell the user. Write nothing on the tracker by hand, because other sessions recognise the comments by their exact form. If you had to hand over, put the text of the handoff into your answer.

### open

`open <feature>` makes one ticket for each unfinished `IMPL-*` task, below the main issue of the feature.

- On GitHub it only lists them. Show the user this list and ask once. Run it again with `--yes` only after the user said yes; the script cannot know whether anybody was asked. On no, open nothing. When there is nothing new, do not ask.
- The local tracker writes the files at once, without a question.
- A change to the content or to the slicing goes into the impl-plan first, because that is the source; then run it again.
- When a blocking question stops it, the user answers that question, not you.
- Give the user the whole report in the chat, with its notes, and never write it into a spec doc. A task that left the plan, or a missing edge between two old tickets, is only reported: never close or edit an existing ticket on your own. It does not notice that the text of a task changed after its ticket was opened.

### add

`add "<what>" --type ticket --body-file <file>`, with `--blocked-by <n>,<n>` when it waits for others. You write what to do and a line `Verify: <how to check that it is done>`. On a private or local tracker, do not ask the user first. When the tracker is public, ask before you run it, because everybody can read the text; `next` prints that warning and writes nothing.

### claim

`claim <n>`, before the first edit. When it refuses, because the issue is closed, blocked or held by another session, report that and do not work on it. Take another one from `next` only when the user did not ask for this one. Reopening a closed issue is the user's call.

On GitHub and local trackers, Codex supplies CODEX_THREAD_ID and Claude Code supplies CLAUDE_CODE_SESSION_ID. If both are present, the tracker uses both to distinguish nested sessions. When neither is present, set SDD_SESSION_ID to a unique random value once per session and keep it across commands. Never reuse another session’s value. Only client names and a digest identify the owner on tickets. Without an identity, stop before claiming. Only the owning session can finish or hand off a live claim. A handoff recorded by an older script only releases a legacy claim if its branch and worktree match exactly one earlier legacy claim. Otherwise wait for the claim to expire (24 hours). Use `next` to refresh ownership from the tracker.

If you resume a Codex session from a different Claude Code session or from a plain terminal after running it inside Claude Code, its claim alias changes. Hand off live claims from the original environment before switching. If that environment is unavailable, wait for the claim to expire.

### done

`done <n>`, only when the tests pass, the review is finished and the work is committed. The script sees the commit, not the tests.

- Check the commit it prints; of several commits, the last one is enough. If it is the wrong one, run `done <n> --commit <sha>`; this also corrects a commit it already wrote.
- Work without a commit: `done <n> --no-commit "<what was done>"`.
- Work that will not be done, which the user decides: `done <n> --out-of-scope "<why>"`. For each issue it then names, change what that one asks and drop the blocker, or rule it out too.

### handoff

1. `handoff --start` prints the form with the known facts filled in. Save it to a file outside the repository.
2. Fill in the rest. Somebody who reads only this must be able to go on with the work: what was done (results, not steps), what is left, decisions with their reasons, pitfalls, how to run and test, and what comes next.
   - `phase:` is `Downstream` while you build from tickets; **wayfinder** explains the others.
   - Write `无` or `none` where there is nothing; never leave a line blank. Leave the `session:` line at the end as it is.
   - Commands are complete and can be copied; paths are absolute; a list that stands elsewhere is named with its file.
   - In the line `已认领没做完`, write each issue as `#<n>` (local tracker: its file name). These are released for the next session. An issue named only inside a note in brackets is not.
   - Never write a key, token or password.
3. `handoff --file <file>` checks and sends it. If sending fails, the text is still in the file, and the script prints how to send it again.

People and dependencies do not go into the handoff. Write them once into the feature record, as soon as you learn them: `ww feature edit <f> --add-person "<name>|<role>"` and `--add-dependency "<name>|<what for>"`.

### resume

`resume` prints the facts and writes nothing. When this session will work on the feature, add `--goal "<goal of this session>"`, which registers the branch; for a plain question about progress, leave it out.

- From its facts and the committed docs, tell the user what was done, where things stand, what remains, and the suggested next step. Do not commit this recap.
- Do not take a live claim of another session.
- A handoff titled `（自动生成）` was written by a script after its session closed. Check it against git before you rely on it, and read the latest hand-written one too.
- When the body of an issue and its comments disagree, the comments win.
