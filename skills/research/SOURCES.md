# Sources

How to use each place research looks for facts. Read this before gathering
facts in any method.

## First: exploratory or targeted

Which source you try first depends on whether you already have material on the
subject. Check before deciding: take a quick look in the repo, and run one
past-session search. When the question is plainly about something public that
the project holds nothing on (a third-party API's limit, news about an
industry), skip the check: the lookup is exploratory.

| Kind | When | How |
|------|------|-----|
| **Exploratory** | You have no material of your own on the subject | Go to the public web first, to map the territory |
| **Targeted** | You already have material: documents or code in the repo, past sessions, earlier reports | Read that material first, then look up only the specific small questions that remain |

If the user says to search broadly, do that even when you have material.

## Nothing internal leaves this machine

This covers every query that goes outside: web search, `last30days`, and any
third-party plugin or service. Put no internal IDs, hostnames, customer data,
or code into it. Describe the problem in general terms instead.

"Outside" means the public web and third-party services. Your organisation's
own logs, metrics, tracker and chat are not outside: search them with the IDs
you were given.

When the user keeps this machine offline, no query goes outside: [Step 2](SKILL.md#step-2-read-one-method-file).

## Past sessions

Earlier sessions may already have decided or found what you are looking for.
Two commands search them:

```bash
ww memory search "<question>" --project <project folder name> --limit 10
ww memory query "<question>"
```

`<project folder name>` is the name of the repository's main checkout. The notes
of every worktree are kept under that name, so do not use the worktree's folder.
In a git repository this prints it:

```bash
basename "$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")"
```

When the command says that no notes are kept under the name, search again with
the fitting name from the list it prints. That answer does not mean "not known".

Both commands run on this machine, so the query may contain internal IDs when
that helps the search.

`search` looks through notes from past sessions. `query` searches the memory
graph and the vector memory together.

If the machine has no `ww` command, skip this source and say that you
skipped it. If a command reports an error, say so; an error does not mean there
are no notes.

## The repository

Documents and code in the repo, and its git history. For a feature that has a
spec, read its PRD and design before anything else.

## The public web

Pick the tool by the question you are asking, not by the kind of lookup:

- **A broad, exploratory search** (what is out there, recent developments, what
  people say about it): use the `last30days` skill. If it is not installed, use
  ordinary web search and say that you did.
- **A specific, stable fact** (an API's limits, a version, a documented
  behaviour): read the official documentation, or use ordinary web search. Do
  not use `last30days` for these, even when the lookup as a whole is
  exploratory.

## The academic-research-skills plugin

Use it only for a personal topic, and only when it is installed. Never use it
for a work topic.

A topic is personal when the user says so in the request, or when the
project's `AGENTS.local.md` or `CLAUDE.local.md`
(`${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Project Files) states in so many words
that the project is a personal one. A file title such as "Personal Working
Context" does not count.
Otherwise treat it as a work topic. Do not ask the user which it is.

## Unattended

The same rules apply with no human present. Where a rule above says "say that
you did" or "say so", put it in what you hand back.
