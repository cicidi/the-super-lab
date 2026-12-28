---
name: spec-publish
description: |
  Use when the user wants a project's spec HTML site deployed, published or
  refreshed, or asks where the spec website on localhost is. The target is the
  walter-worker dashboard's website on localhost:8099, not GitHub Pages.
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

Spec sites are deployed to this machine, on the same website as the
walter-worker dashboard: `http://localhost:8099/specs/` lists every project and
`http://localhost:8099/specs/<project>/` shows one. "Deploy", "publish" or "release"
a spec site means this address; GitHub Pages is not used. Nothing is copied: the
website links to each project's own `docs/book/html`.
The website may be reachable from other machines. That is intended: the dashboard
password protects it, and the dashboard refuses to listen beyond this machine without one.

Spec: `${CLAUDE_PLUGIN_ROOT}/docs/features/skill-factory/features/spec-publish/design/spec-publish-design.md` (flow diagrams: its `Flow` section). To change this skill, change the spec first, then this file. `${CLAUDE_PLUGIN_ROOT}` is the root of the-super-lab, the plugin this skill comes from; in a copied install it means the the-super-lab checkout the skill was copied from.

## When to Use

- The user asks to deploy, publish, refresh or open the spec website
- A project's spec site was just built, or its branch was just merged
- A new project got its first `docs/book/html/index.html`

## When NOT to Use

- Writing or editing spec markdown: use `/spec-write`
- Making a site public on the internet: ask the user first, and do not add a
  GitHub Pages workflow on your own
- Turning a spec into an artifact: only when the user asks for one, and only to
  the place the user names

## Process

1. **Is the main checkout current?** The website shows each repo's main checkout,
   not its linked worktrees. After a merge, run `git pull --ff-only` there; if that
   checkout has uncommitted work or is not on the repo's default branch, stop and
   tell the user.
2. **Are the pages current?** If the repo has `docs/features/`, and markdown
   there is more than 5 seconds newer than `docs/book/html/index.html` or that page does not exist yet, ask
   whether to rebuild first (a smaller gap is only the order in which git wrote the files): from that checkout, `python3 "${CLAUDE_PLUGIN_ROOT}/tools/build_sdd_site.py"`
   (in a the-super-lab checkout, its own `tools/build_sdd_site.py`).
   A rebuild of a linked project shows at once; no restart is needed. If the user
   says no, go on with the old pages and say in step 5 that they are out of date.
   **In a linked worktree** `/specs/` is not involved. The walter-worker dashboard
   serves that worktree's own pages and says "pages out of date" when they are
   older than the markdown: ask, rebuild there with the same command, tell the
   user which page was rebuilt, and stop here. If the user says no, rebuild nothing,
   say that the pages stay out of date, and stop. If the pages are current, say so
   and stop.
3. **Refresh the list of projects.** Run the link script that is installed with the
   dashboard, with the dashboard's own Python:
   ```bash
   W=~/.ww; [ -e "$W/.walter-worker" ] || W=~/.coworker   # the old name, on a machine that has not moved
   "$W/bin/python" -m ww.dashboard.link_specs
   ```
   It links new projects, drops removed ones and rewrites the list page in
   `~/.ww/web/specs` (in `~/.coworker` on a machine that has not moved), the folder
   the dashboard serves. If the command fails,
   stop and tell the user what it printed; do not use the script of an old
   walter-worker clone, which writes to a folder nothing reads.
4. **Check.** The project shows as `linked` in the output, without
   `(pages out of date)`, `index.html` of `<project>` is in that folder, and
   `curl -s -o /dev/null -w "%{http_code}" http://localhost:8099/specs/<project>/`
   gives 200, or 401 when the dashboard has a password. A 401 proves only that the
   server is up: ask the user to open the page, or say it was not seen.
   - The project is not `linked`: stop and tell the user what the output says.
   - It is `linked` with `(pages out of date)`: go on only when the user said no to
     the rebuild in step 2; otherwise stop and tell the user.
   - Any other status code, or no answer: stop, tell the user the code, and do not
     say that the site is published. Do not start a server.
5. Tell the user the URL of the project's site.

## Quality Gates

- MUST: deploy spec sites to `localhost:8099/specs/`, never to GitHub Pages
- MUST: never move, copy or edit a project's spec files, markdown or HTML. The pull
  in step 1 and the rebuild in step 2 are the only changes to a project's folder
- MUST: never print or ask for the dashboard password
- MUST: do not start another server for spec sites

## Test Scenarios

- A project with only a worktree site (no site in its main checkout) is not listed
- A project whose markdown is newer than its pages is marked `(pages out of date)`
- Run twice: the second run gives the same links
