---
name: spec-publish
description: |
  Use when the user wants a project's spec HTML site deployed, published or
  refreshed, or asks where the spec website on localhost is. The target is the
  walter-worker dashboard's website on localhost:8099, not GitHub Pages.
license: MIT
compatibility: claude-code,opencode,codex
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

Spec sites are deployed to this machine, on the website of the walter-worker dashboard: `http://localhost:8099/specs/` lists every project and `http://localhost:8099/specs/<project>/` shows one. "Deploy", "publish" and "release" a spec site always mean this address. The website links to each project's own `docs/book/html`; nothing is copied. It may be reachable from other machines. That is intended: the dashboard password protects it, and without a password the dashboard refuses to listen beyond this machine.

Spec: `${CLAUDE_PLUGIN_ROOT}/docs/features/skill-factory/features/spec-publish/design/spec-publish-design.md` (flow diagrams: its `Flow` section). To change this skill, change the spec first, then this file. `${CLAUDE_PLUGIN_ROOT}` is the package root supplied by Claude Code. In Codex, resolve this installed SKILL.md through symlinks and use the parent of its `skills` directory in every command. For a loose copy use the matching source checkout. Read `${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Client workflow and Offline, before starting.

## When to Use

- The user asks to deploy, publish, refresh or open the spec website
- A project's spec site was just built, or its branch was just merged
- A new project got its first `docs/book/html/index.html`

## When NOT to Use

- Writing or editing spec markdown: use `/spec-write`
- Making a site public on the internet: ask the user first, and do not add a GitHub Pages workflow on your own
- Turning a spec into an artifact: only when the user asks for one, and only to the place the user names

## Rules

- Never deploy a spec site to GitHub Pages, and never start another server for one.
- Never move, copy or edit a project's spec files, markdown or HTML. The pull in step 1 and the rebuild in step 2 are the only changes to a project's folder.
- Never print or ask for the dashboard password.

## Process

1. **Update the main checkout.** The website shows each repository's main checkout, not its linked worktrees. After a merge, run `git pull --ff-only` there. When that checkout has uncommitted work or is not on the default branch, stop and tell the user.
2. **Are the pages current?** Skip this step when the repository has no `docs/features/`. From the checkout, run `python3 "${CLAUDE_PLUGIN_ROOT}/tools/build_sdd_site.py" --check` (in a the-super-lab checkout, its own `tools/build_sdd_site.py`). When it fails without naming a page, stop and tell the user what it printed. When it names pages, ask the user whether to rebuild. On yes, run the same command without `--check`; the website shows the new pages at once. On no, go on with the old pages and say in step 5 that they are out of date.
   **In a linked worktree** this is the only step, because the dashboard shows that worktree's own pages outside `/specs/`. Check, ask and rebuild there in the same way, tell the user which pages were rebuilt, are still out of date, or were current already, and stop.
3. **Refresh the list of projects** with the dashboard's own Python:
   ```bash
   W=~/.ww; [ -e "$W/.walter-worker" ] || W=~/.coworker   # the old name, on a machine that has not moved
   "$W/bin/python" -m ww.dashboard.link_specs
   ```
   When the command fails, stop and tell the user what it printed. Do not use the script of an old walter-worker clone: it writes to a folder nothing reads.
4. **Check the result.**
   - The output shows the project as `linked`, and `web/specs/<project>/index.html` exists in the same folder `$W`. Otherwise stop and tell the user what the output says.
   - `(pages out of date)` behind the project compares file times only. Go on when step 2 found every page current or the user said no to the rebuild; otherwise stop and tell the user.
   - `curl -s -o /dev/null -w "%{http_code}" http://localhost:8099/specs/<project>/` gives 200, or 401 when the dashboard has a password. A 401 proves only that the server is up: ask the user to open the page, or say that it was not seen. On any other code, or no answer, stop, tell the user the code, and do not say that the site is published.
5. **Tell the user the URL** of the project's site.
