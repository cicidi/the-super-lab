---
name: spec-publish
description: |
  Use when the user wants a project's spec HTML site deployed, published or
  refreshed, or asks where the spec website on localhost is. The target is the
  coworker dashboard's website on localhost:8099, not GitHub Pages.
license: MIT
compatibility: claude-code,opencode
metadata:
  triggers:
    - publish spec
    - spec home
    - spec publish
    - deploy spec
    - deploy the spec site
    - 发布 spec
    - spec 主页
    - 部署 spec
---

# spec-publish

Spec sites are deployed to this machine, on the same website as the coworker
dashboard: `http://localhost:8099/specs/` lists every project and
`http://localhost:8099/specs/<project>/` shows one. "Deploy", "publish" or "release"
a spec site means this address; GitHub Pages is not used. Nothing is copied: the
website links to each project's own `docs/book/html`.

Spec: `${CLAUDE_PLUGIN_ROOT}/docs/features/skill-factory/features/spec-publish/design/spec-publish-design.md` (flow diagrams: its `Flow` section). To change this skill, change the spec first, then this file. `${CLAUDE_PLUGIN_ROOT}` is the root of the-super-lab, the plugin this skill comes from; in a copied install it means the the-super-lab checkout the skill was copied from.

## When to Use

- The user asks to deploy, publish, refresh or open the spec website
- A project's spec site was just built, or its branch was just merged
- A new project got its first `docs/book/html/index.html`

## When NOT to Use

- Writing or editing spec markdown: use `/spec-write`
- Making a site public on the internet: ask the user first, and do not add a
  GitHub Pages workflow on your own

## Process

1. **Is the main checkout current?** The website shows each repo's main checkout,
   not its linked worktrees. After a merge, run `git pull --ff-only` there; if that
   checkout has uncommitted work or another branch, stop and tell the user.
2. **Are the pages current?** In an SDD repo (it has `tools/build_sdd_site.py`), if
   markdown under `docs/features/` is newer than `docs/book/html/index.html`,
   ask whether to rebuild first: `python3 tools/build_sdd_site.py`.
   A rebuild of a linked project shows at once; no restart is needed.
   **In a linked worktree** `/specs/` is not involved. The coworker dashboard
   serves that worktree's own pages and says "pages out of date" when they are
   older than the markdown: ask, rebuild there with the same command, tell the
   user which page was rebuilt, and stop here.
3. **Refresh the list of projects.** Run the link script of the walter-worker
   clone the dashboard runs from:
   ```bash
   python3 ~/.coworker/deploy/walter-worker/web/link_specs.py
   ```
   It links new projects, drops removed ones and rewrites the list page. If that
   clone does not exist, use `web/link_specs.py` of the walter-worker checkout the
   dashboard is installed from.
4. **Check.** The project shows as `linked` in the output, without
   `(pages out of date)`, and
   `curl -s -o /dev/null -w "%{http_code}" http://localhost:8099/specs/<project>/`
   gives 200, or 401 when the dashboard has a password. A 401 proves only that the
   server is up: ask the user to open the page, or say it was not seen.
5. Tell the user the URL of the project's site.

## Quality Gates

- MUST: deploy spec sites to `localhost:8099/specs/`, never to GitHub Pages
- MUST: never move, copy or edit a project's spec files
- MUST: never print or ask for the dashboard password
- MUST: do not start another server for spec sites. `spec_publish.py` in this folder
  and its page on port 8098 are the earlier way, now turned off

## Test Scenarios

- A project with only a worktree site (no site in its main checkout) is not listed
- A project whose markdown is newer than its pages is marked `(pages out of date)`
- Run twice: the second run gives the same links
