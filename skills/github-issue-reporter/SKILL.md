---
name: github-issue-reporter
description: |
  Use when the user wants something written down as a GitHub issue for somebody
  else to build, or tells a bug, an idea or a wish in loose or dictated words:
  "file an issue", "report this bug", "open an issue for that", "I have an idea
  for X", "add this to issue 12", 提个 issue, 开个 issue, 报个 bug, 记一个需求,
  我想加个功能, 改一下那个 issue. Load it first, before you answer, open a file or
  run a command, also when the issue looks small. Not for a fix or a feature
  that is to be built now, and not for tickets from an impl-plan (`spec-ticket`).
license: MIT
compatibility: claude-code,opencode,codex
metadata:
  triggers:
    - file issue
    - report bug
    - create github issue
    - edit github issue
    - feature request
    - 提 issue
---

# github-issue-reporter

Turn what the user says into a GitHub issue that another session can build from without
asking: look for duplicates, talk it through, draft the requirements and the
implementation, and file it after the user's yes. The issue is the end of the work. Never
write code, make a branch or open a pull request here.

Spec: `${CLAUDE_PLUGIN_ROOT}/docs/features/skill-factory/features/github-issue-reporter/design/github-issue-reporter-design.md` (flow diagrams: its `Flow` section). To change this skill, change the spec first, then this file. `${CLAUDE_PLUGIN_ROOT}` is the package root supplied by Claude Code. In Codex, resolve this installed SKILL.md through symlinks and use the parent of its `skills` directory in every command. For a loose copy use the matching source checkout. Read `${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Client workflow and Offline, before starting.

## When to Use

- A bug, a feature request or an idea is to become a GitHub issue, in this repository or another
- An issue that exists is to be corrected or extended
- A session that stays open only to take in issues, one after the other

## When NOT to Use

- The cause of an error is to be found: `research`
- The fix or the feature is to be built now: `implement`; for walter-worker itself `walter-worker-fix`
- An impl-plan is to become tickets, or work is handed over: `spec-ticket`
- The user corrects how the agent works: `bug`

## Process

Several matters in one message are several issues: list them, then take them one at a time.

### 1. Take in

Check first whether the user keeps this machine offline: `${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`,
Offline. Run no `gh` before you have the answer, not even in the same step. When the setting is on,
work as [Offline](#offline) says.

1. Say back in one or two sentences what you understood. Dictated text has wrong words: say how
   you read a doubtful one and go on. Ask only when the readings lead to different issues.
2. The user names an issue to change: go to [Change an issue](#change-an-issue).
3. Choose the repository whose code would change: from what was said, the project catalog
   (`~/.ww/project.yaml`, or `~/.coworker/project.yaml` when that is not there), or the current
   folder. When you cannot tell, ask. Look up who can read it:
   ```bash
   gh repo view {owner}/{repo} --json nameWithOwner,visibility,hasIssuesEnabled
   ```
   Issues are switched off there: say so and ask for another repository.

### 2. Look for duplicates

Before the discussion, so that nobody talks through what is already written down.

1. Read the titles. This finds what a search misses because it was said in other words or in
   another language:
   ```bash
   gh issue list --repo {owner}/{repo} --state open --limit 200 --json number,title,labels
   gh issue list --repo {owner}/{repo} --state closed --limit 100 --json number,title,stateReason
   gh pr list --repo {owner}/{repo} --state open --limit 100 --json number,title
   ```
2. Search with two or three wordings of one to three words each, in every language the
   repository's issues are written in. Fewer words find more:
   ```bash
   gh issue list --repo {owner}/{repo} --state all --search "{words}" --json number,state,title
   ```
3. Do both in the tracker as well when it is another repository on GitHub. It is the one that
   `ww tracker resolve --project <checkout>` prints, or the `tracker:` line in `AGENTS.local.md`,
   `CLAUDE.local.md` (`${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Project Files) or `~/.claude/CLAUDE.md` names.
4. Open every candidate with its comments (`gh issue view <n> --repo {owner}/{repo} --comments`)
   before you judge it. A title alone decides nothing.

| Found | Do |
|---|---|
| Open, the same matter | Show it and propose to extend it instead: [Change an issue](#change-an-issue) |
| Closed, the same matter | Say how it ended. It came back: a new issue that links the old one. It was turned down: ask what has changed since |
| An open pull request that does it | Show it and ask whether anything is left for an issue |
| Related, not the same | Go on, and link it in the draft |
| Nothing | Say in one line where you looked, and go on |

A command that failed is not "nothing found": say which check is missing. The user decides
whether two issues are the same matter, not you.

### 3. Talk it through

Read the code and the documents first, so that you ask only what they cannot answer. Read only:
for a bug look for the cause as far as reading goes, and call a cause you did not prove "suspected".

A small bug whose steps to reproduce are clear needs no interview: ask what is missing, and go
on to step 4. Otherwise load `wayfinder` and work as its "Chart the map" says, steps 1 and 2:
name the destination first, then go through the open decisions breadth-first. Ask one question at
a time, each with the answer you recommend. Go on until these are clear:

- the problem, who has it, and what is different when it is solved
- what is in, and what is left out on purpose
- how one can check that it is done
- how it would be built: the parts of the code, the approach, what could break

What the user leaves to you stands in the issue as your decision, never as the user's.

It ends in one of two ways:

- **The way is clear.** Make no map and open no ticket through `spec-ticket`, whatever
  `wayfinder` says about it. Go on to step 4.
- **Something cannot be decided in this talk,** because it needs research, a prototype or
  somebody else. Say which question it is and ask whether to chart a map. Yes: `wayfinder` makes
  it in the tracker, and the issue is filed when the map is clear. No: it becomes an open
  question in step 4.

### 4. Draft

Whoever builds it has only the issue and the repository, never this talk. Write in the
language of the repository's newest issues, with file paths from the repository root.

Title: `fix: <what>` for a bug, `feat: <what>` for a feature.

**A feature:**

```markdown
## Problem
## Goal
## Requirements (draft PRD)
R1, R2 and so on: each one a sentence that can be checked.
### Out of scope
## Implementation (draft)
The approach, the files and parts it touches, the steps in order, the risks.
## Acceptance criteria
- [ ] One for each requirement, with the command, page or test that shows it.
## Decisions
What was decided and why, and who decided: the user or the agent.
## Open questions
Each with the answer to use when nobody decides. Without any: "None".
## Related
```

**A bug:**

```markdown
## What happened
## What should happen
## Steps to reproduce
## Affected part
## Cause
Proven, with file and line, or "suspected", or "unknown".
## Suggested fix (draft)
## Acceptance criteria
- [ ] A test that fails today and passes after the fix.
## Open questions
## Related
```

For a mistake of an AI agent, "What happened" also says which skill or rule was involved. When
the work would be more than one pull request, make one issue for each part that can be merged
alone, file the first one first, and give the later ones `--blocked-by <n>`.

**A question that would change what is built must not stay open.** Another session may start as
soon as the issue exists. Go back to step 3, or do not file it yet.

### 5. Check what others can read

In a public repository the issue is public. Leave out secrets, customer data, personal data, paths
of this machine, and everything from a private repository or another project. When the builder
needs something the public must not see, say so and propose the private tracker instead.

### 6. Ask

Show the title, the repository and whether it is public, the labels and the whole body. Say that a
session that watches the repository may start on it at once. Then ask once whether to file it.
A changed draft is shown again. Without a yes, file nothing.

### 7. File

1. Read the open titles of step 2 once more. Other sessions file issues too.
2. Labels: `bug` or `enhancement`, and those that the user's own instructions name for this
   repository. `gh issue create` fails on a label that does not exist: look with
   `gh label list --repo {owner}/{repo} --limit 1000`, leave out a missing one, and say so.
3. With your file tool, write the title to a file `title` and the body to a file `body` in a
   temporary folder `{dir}` outside the repository. Never put their text into the command
   itself: the shell would run what stands in backticks or `$( )`.
   ```bash
   gh issue create --repo {owner}/{repo} --title "$(cat "{dir}/title")" \
     --body-file "{dir}/body" --label "{labels}"
   ```
   Without any label, leave `--label` out. A `gh` before 2.94.0 answers `unknown flag` to
   `--blocked-by` and creates nothing; then create the issue without it and send GitHub's GraphQL
   mutation `addBlockedBy` with the node ids of the two issues: `issueId` is the later one,
   `blockingIssueId` is `<n>`. When only the link fails, the issue is there, though a newer `gh`
   prints just an error: look for its title, tell the user which link is missing, and do not
   create the issue again.
4. Give the user the address of the issue, and stop. Do not claim it or start on it: that is for
   the one who picks it up. For a mistake of an AI agent, load `bug` to record the correction.

## Change an issue

1. Read the issue with its comments. Do step 3 for what is new.
2. The issue is claimed (the label `claimed`, an assignee or a `claimed-by:` comment), closed, or
   written by somebody else: propose a comment, not a changed body. Whoever works on it has
   already read the old body.
3. Otherwise change only the parts it is about and keep the rest word for word.
4. Check it as in step 5, show what goes and what comes, and ask before you write.
5. Write from a file, as in step 7. Give the address, and stop.
   ```bash
   gh issue edit {n} --repo {owner}/{repo} --body-file "{dir}/body"      # the body
   gh issue comment {n} --repo {owner}/{repo} --body-file "{dir}/body"   # or a comment
   ```

## Offline

Run no `gh`. Take the repository from `git remote get-url origin`, skip step 2, do steps 3 to 5
without a map, and write the repository, the title, the labels and the body to
`docs/state/issue-drafts/YYYY-MM-DD-<slug>.md`. In a git repository run `git check-ignore` on the
path; when it prints nothing, add the path to the file `git rev-parse --git-path info/exclude`
prints. Give the user the full path, and say that nobody looked for duplicates and nothing was filed.

## Quality Gates

### MUST (block)

A line that fails blocks the issue: it is not created or changed until the line passes.

- Duplicates looked for among open issues, closed issues and open pull requests, or the user told which check is missing
- The user said yes to this text in this repository, knowing whether it is public
- A feature has requirements, an implementation draft and acceptance criteria; a bug has steps to reproduce and the affected part
- No open question that would change what is built
- Nothing private in a public repository

### NICE (warn)

- Related issues linked
- A bug's cause proven, not suspected
