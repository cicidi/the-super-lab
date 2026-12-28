# Quiz

Checks that the user understands a change or topic before moving on.
Restored from find-my-unknown's post-implementation quiz.

Generate an HTML report covering:
- **Context:** Why this change, what problem it solves
- **Intuition:** Why this approach over alternatives
- **What changed:** File-by-file walkthrough with rationale (for a topic with
  no code change, walk through its key points instead)
- **Quiz:** 3-5 questions testing understanding (not memorization)

The subject is the code change just made, or the topic just discussed if there
is no code change. For a code change, the user should pass the quiz before
merging.

## Where the report goes

Save it as `docs/state/quiz/<YYYY-MM-DD>-<short-name>.html` in the project. Before
writing, run `git check-ignore <path>`. When it prints nothing, append the path to
the file that `git rev-parse --git-path info/exclude` prints, check again and say
so; when you may not, say that git does not ignore it yet. (Do not write to
`.git/info/exclude` directly: in a git worktree `.git` is a file, not a folder.)
Put the answers in the report behind a fold (`<details>`), closed.

## Ask and mark

1. Give the path of the report and write the questions in the reply too, numbered,
   without the answers. Then wait.
2. Mark each answer: right, partly right or wrong, with the reason and where it
   shows in the code (`path:line`).
3. Ask again about what was wrong or partly right, with a new question on the same
   point. Stop when everything is right or the user wants to stop.
4. For a code change, end by saying whether the user has passed.

## Unattended

A quiz needs a person to answer it. With no human present, do not generate one:
hand back "needs a human present" and name the change or topic the quiz would
cover.
