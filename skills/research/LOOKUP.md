# Look something up

Use this when the user wants a fact or an answer: "what is the rate limit of
X", "how does Y work", "find out about Z".

## First: exploratory or targeted

Read [SOURCES.md](SOURCES.md) now. Its first section tells you how to decide whether this
lookup is exploratory or targeted, and the rest tells you how to use each
source. Make that decision before you gather anything else.

Then follow the three fact-gathering rules in [SKILL.md](SKILL.md#rules-for-gathering-facts-all-methods).

## With a human present

1. Start from the decision made above: exploratory or targeted.
2. Gather. Prefer primary sources.
3. Answer in the reply. Every claim carries a citation, and what you could not
   verify or only assumed is marked. The rules for both are in step 3 of
   [Unattended](#unattended) below; they hold for the reply as they do for the
   file.
4. Write a file instead of a long reply when the user asks for one, or when the
   answer is long. Use the format and the path rules of [Unattended](#unattended)
   below.

## Unattended

No human in the loop. Used when wayfinder fires `/research` as a subagent for
a research brief, or any caller needs facts gathered unattended.

1. **Read the question.** Take it from the brief or the caller's prompt. Never
   ask the user — if the question is unclear, state your reading of it at the
   top of the output and proceed. The exception is a critical yes/no, or a
   question that strongly affects later decisions: do not pick an answer.
   Record it as a blocker (step 3) and finish everything that does not depend
   on it.
2. **Gather.** Read documentation, third-party APIs, and local sources (code,
   docs, git history, knowledge bases). Prefer primary sources.
3. **Write one markdown file.** Sections: Question, Answer (short), Findings,
   Unknowns, and — only when there is one — Blocked. Every claim carries a
   citation: a URL, `path:line`, or a commit hash. Anything you could not
   verify is marked `UNKNOWN` with what you tried. An assumption is labelled as
   an assumption and never stated as a finding. Each Blocked entry gives the
   question, why it decides the direction, and what you already tried.
   Write the file where the caller says (wayfinder names the `raw/research/`
   folder of the feature its map belongs to). If the caller names no place, write
   `docs/features/<feature>/raw/research/<name>.md` under the feature the
   question belongs to (for a sub-feature:
   `docs/features/<parent>/features/<sub>/raw/research/<name>.md`). Do not
   create a separate `research/` folder in the working directory. If you cannot
   tell which feature it belongs to, write `docs/state/research/<name>.md` and
   say so in your final message.
   Before writing, run `git check-ignore <path>` to confirm git ignores the
   path. If it does not, append the path to the file that
   `git rev-parse --git-path info/exclude` prints, run `git check-ignore`
   again to confirm, and say so in your final message. (Do not write to
   `.git/info/exclude` directly: in a git worktree `.git` is a file, not a
   folder.)
4. **Return the file path** as your final message, plus a one-line answer and
   any blocker, so the caller can put it to the human.
