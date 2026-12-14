---
name: spec-publish
description: |
  Use when the user wants their spec HTML sites from every project reachable
  from one local home page, wants a project's spec published or refreshed on
  that page, or asks where the spec home page on localhost is.
license: MIT
compatibility: claude-code,opencode
metadata:
  triggers:
    - publish spec
    - spec home
    - spec publish
    - 发布 spec
    - spec 主页
---

# spec-publish

One home page, `~/project/index.html`, served on `http://127.0.0.1:8098/`, with one
card per project. Each card links to that project's own spec site
(`<repo>/docs/book/html/index.html`). Spec files stay where they are: the home page
only links to them.

## When to Use

- The user asks to publish, refresh or open the spec home page
- A project's spec site was just built and should show up on the home page
- A new project got its first `docs/book/html/index.html`

## When NOT to Use

- Writing or editing spec markdown: use `/spec-write`
- Publishing to GitHub Pages: that comes from `master` of each repo, not from here

## Process

1. **Is the project's site current?** In an SDD repo (it has `tools/build_sdd_site.py`),
   if markdown under `docs/features/` is newer than `docs/book/html/index.html`,
   ask whether to rebuild first: `python3 tools/build_sdd_site.py`.
   **In a linked worktree** the home page is not involved. The coworker dashboard
   serves that worktree's own pages and says "pages out of date" when they are
   older than the markdown: ask, rebuild there with the same command, tell the
   user which page was rebuilt, and stop here.
2. **Publish.** Run the script that sits next to this file:
   ```bash
   python3 <this-skill-dir>/spec_publish.py
   ```
   It scans `~/project/<repo>` and `~/project/<group>/<repo>`, keeps main checkouts
   only (a linked git worktree is skipped), rewrites `~/project/index.html`, and
   starts the static server on `127.0.0.1:8098` if it is not running.
   Options: `--port N`, `--root DIR`, `--no-serve` (write the page only),
   `--install-service` (once per machine: a systemd user service `spec-home` serves
   the page and starts at boot; check with `systemctl --user status spec-home`).
3. **Check.** `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8098/` gives 200,
   and the project shows in the list the script printed.
4. Tell the user the URL and which projects are listed.

## Quality Gates

- MUST: never move, copy or edit a project's spec files
- MUST: never overwrite a `~/project/index.html` that spec-publish did not write
  (the script checks for its marker and stops)
- MUST: bind to `127.0.0.1` only: the server serves all of `~/project`
- MUST: port 8099 belongs to the coworker dashboard; do not use it

## Test Scenarios

- A project with only a worktree site (no site in its main checkout) is not listed
- Port 8098 taken by another program: the script stops with a message, does not reuse it
- Run twice: the second run rewrites the page and reuses the running server
