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

## Unattended

A quiz needs a person to answer it. With no human present, do not generate one:
hand back "needs a human present" and name the change or topic the quiz would
cover.
