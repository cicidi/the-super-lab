"""Shared setup for the spec-organize tests."""

import os
import subprocess

# Several tests `git init` and commit in a temp folder. git obeys GIT_DIR
# before it looks at the folder it is in, and it sets GIT_DIR for a hook that
# runs in a linked worktree. A test run started from such a hook would
# therefore commit to the real repository and re-initialise it (core.bare set
# to true). Drop every variable that ties git to a repository, before any test
# module is imported.
for _var in subprocess.run(["git", "rev-parse", "--local-env-vars"], capture_output=True, text=True).stdout.split():
    os.environ.pop(_var, None)
