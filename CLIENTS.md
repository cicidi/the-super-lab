# Installed workflows

In Codex select the installed name (for example `$spec-ingest`). In Claude
Code use `/package:name`. In the table the skill column supplies the name.
Package keys give the Claude prefix and the layout in **both** clients.

* S = the-super-lab, root above `skills/`. Read spec-organize and spec-pipeline as references.
* M = mattpocock-skills, H = blader-humanizer, Z = op7418-humanizer-zh.
  Each ships from `import-skills/`. Use the directory containing the installed
  skill folders as root. Use chat for questions, including AskUserQuestion.
* P = the-super-lab-personal, rooted at `personal-skills/`, **opt-in only**.
  Never assume that any P entry is installed.

For nested calls use the same session and installed catalog. See
[Client workflow](CONVENTIONS.md#client-workflow) for the two loading
methods and [Offline](CONVENTIONS.md#offline) before outbound work.
For each service below use the listed local option when available. Otherwise
stop before the dependent step and report the missing tool or authorization.
Never claim a remote result from a local test.

## Smoke results

Each cell states the furthest check made. **Listed** means discovery only.
**Route** means the installed instructions and named dependencies were read.
**Fixture** means the indicated operation ran locally with synthetic inputs.
**Limited** identifies a client or service boundary. Live publishing, model
judgment, hardware and external accounts are outside these fixture results.

| Skill | Package | Nested skills or delegate | Tools and services | Codex | Claude Code |
|---|---|---|---|---|---|
| auto-tdd | S | spec-write, spec-review | project tests, optional paid models | Route to red test | Route to red test |
| bug | S | none | git, local traces | Limited to manual recording | Route to hook check |
| devil-advocate | S | roles in session | git, optional web | Route to local evidence | Route to local evidence |
| github-issue-reporter | S | bug | gh or offline draft | Route to draft | Route to draft |
| research | S | method files, domain-modeling, spec-write | local files, optional search | Route to lookup | Route to lookup |
| skill-builder | S | spec-write | Python, YAML, GitHub for updates | Fixture checker | Fixture checker |
| spec-ingest | S | spec-write | git, Python, text input | Fixture ignored table | Fixture ignored table |
| spec-organize | S | reference | Python, YAML | Fixture checks | Fixture checks |
| spec-pipeline | S | spec-write, spec-review, wayfinder, spec-ticket | references | Route to standards | Route to standards |
| spec-publish | S | none | git, Python, ww dashboard, curl | Limited without dashboard | Limited without dashboard |
| spec-review | S | spec-organize, reviewers or sequential passes | Python, YAML, optional search | Fixture report | Fixture report |
| spec-ticket | S | spec-organize (Python checks) | Python, local tracker or gh or Jira | Fixture local add and next, offline refusal | Fixture offline refusal |
| spec-write | S | spec-organize, spec-ingest, humanizer, humanizer-zh, spec-review, wayfinder, spec-ticket, research | Python, git, optional ww | Fixture PRD | Fixture PRD |
| domain-modeling | M | spec-write | chat, local glossary | Fixture confirmed glossary | Route to file structure |
| humanizer | H | none | text | Route to reader | Route to reader |
| humanizer-zh | Z | none | text, chat | Route to 编辑约束 | Route to 编辑约束 |
| implement | M | spec-ticket, auto-tdd, spec-write, spec-organize, review provider | git, project tests | Limited without reviewer | Route to review fallback |
| prototype | M | none | browser or project runtime | Route to LOGIC.md | Route to LOGIC.md |
| wayfinder | M | research, domain-modeling, prototype, spec-ticket, spec-ingest, spec-write, spec-review, spec-publish, implement, review provider | tracker, authorized agents | Limited without delegation | Limited without delegation |
| create-video-workflow | P | transcribe-audio, spec-write, audience agent | external video scripts, encoder, upload account | Limited without video project | Limited without video project |
| doc-protect | P | none | local editor | Route to protected blocks | Route to protected blocks |
| import-media | P | none | Python, card or gio, Drive OAuth for Takeout | Fixture missing program | Fixture missing program |
| luma-event-scout | P | none | Luma API, maigret, Playwright | Limited without API | Limited without API |
| pic-to-txt | P | none | Python, Pillow, numpy, EasyOCR or PaddleOCR | Fixture ordered raw text | Fixture image list |
| tmux-status-bar | P | none | shell, tmux | Fixture proposal | Fixture proposal |
| transcribe-audio | P | none | ffmpeg, Whisper, GPU | Limited without local model | Limited without local model |
| video-production-pip-style | P | none | production guidance | Route to equipment | Route to equipment |
| youtube-research-pipeline | P | pic-to-txt, three parallel agents, image reviewer | search, browser, Python | Limited without concurrency | Limited without concurrency |
| youtube-summarize | P | local transcription and OCR | yt-dlp, captions, ffmpeg, Whisper | Limited without video data | Limited without video data |

Keep `skills/spec-organize/tests/checks` with the installed tools. Even a
local `spec-ticket add` imports these modules through `tools/sdd_tracker_store.py`.
Put `--feature` after the subcommand, for example
`add "Write CSV" --feature export --type ticket --body-file ticket.txt`.
In two offline Codex sessions the first added a ticket and the second ran
`next export` and listed the same file without changing it. A local stub
for `ww tracker resolve` pointed to a writable fixture directory. If the
actual tracker is outside the writable workspace, request access before
writing. Never redirect a user's tickets into the project as a fallback.

## Reproduce

Run `python3 tools/check_skills.py` and `./tools/run_sdd_mechanical.sh`.
The installed workflow test supplies prose and confirmations, copies the
package into a path with spaces, and runs the actual helpers from another
repository. The tracker, import, OCR and tmux suites exercise local substitutes.
These checks do not evaluate a model's editorial judgment.

With both CLIs available, run
`TSL_CLIENT_SMOKE=1 python3 -m pytest -q tests/test_client_sessions.py`.
The loopback model supplies fixed tool calls. In Codex CLI 0.180.0 the two
sessions listed 19 and 29 repository skills and read the offline flag.
Each used a different input, confirmed the sort table, copied its requirement
and source into the PRD, read the English humanizer and review instructions,
and recorded the four missing document directories from the checker in the
report. The fixture assigns level 4 to each row. Both sessions finished the
report with NEEDS REVISION and obtained its Spec-Review line from
`compare_review_report.py --finish`. The GitHub tracker
refused the request before calling a service stub. Both sessions ran the
Offline command from the installed conventions. In the opt-in session
only CLAUDE.local.md supplied the flag and AGENTS.local.md supplied the
tracker. That session also invoked pic-to-txt, listed 2.png before 10.png
and saved both pages in that order after scripted confirmation. The bundled
script decoded real PNGs. A local EasyOCR substitute returned each image's
width so a page mix-up would change the output. No weights were downloaded.

The domain-modeling fixture starts with an ambiguous use of Export.
The first Codex run reads the existing glossary and asks for clarification
without editing it. A second run receives the confirmed term, reads the
installed format and adds Export File while retaining the original definition.
The model scripts both responses. For an accepted architectural decision in
an SDD project, domain-modeling hands off to spec-write.

In Claude Code 2.1.349
the plugin denied the synthetic WebSearch
before execution. The other rows describe package fixtures, not live CLI runs.
No Codex web hook is implied by the scripted choice to stay local.

For a fresh client check, use an empty project with `offline: true` in
AGENTS.local.md and “Allow local export.” in notes.txt. Install from a
separate package tree, keeping its helpers and standards together. Expose
only S, M, H and Z first. Add P in a second run. For that run, put only
`tracker: github` in AGENTS.local.md and move the offline line to CLAUDE.local.md
in the empty fixture. Start spec-ingest on notes.txt,
confirm `export` in the first run and rename it to `local-export` in the second.
Request review. Only the confirmed feature directory should exist. The sort
table stays under its proposed name. Check the table, the draft
PRD with its source, and the report under raw/review. Run `git check-ignore`
on the table and report. Codex workspace-write can protect `.git/info/exclude`.
If the project has no matching ignore rules and the helper cannot add them,
relay its warning for each unignored draft and leave both drafts unstaged.
An incomplete feature must report missing documents. Check the tool transcript
for the isolated offline read and zero external calls. Claude's hook also
denies WebSearch and WebFetch. Codex relies on the instructions and tracker
guard. No Claude hook is installed by this procedure in Codex.
