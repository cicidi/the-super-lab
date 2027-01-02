---
name: create-video-workflow
description: |
  Use when something is to be shown or presented to people - a video, slides, a
  talk, a website - and it is made from documents, research or other material:
  "make a video out of this", "create a presentation from these docs", "turn
  research into a talk", 把这些文档做成视频, 做个演示, 给客户介绍. Load it first,
  before you open a file or look for tools, also for a short one. A pipeline
  with a person in the loop: audience agents check the content, and CI/CD
  publishes it.
license: MIT
compatibility: claude-code,opencode
metadata:
  triggers:
    - create video
---

# create-video-workflow

Converts research documents into audience-tailored content through an 8-phase,
human-in-the-loop pipeline. Every output is validated by a simulated audience
agent before going live. Existing Python tools under `scripts/` (see Paths) handle
video/image generation; new phases add channel-aware planning, flexible
transcript generation, multi-format output, and CI/CD deploy.

Spec: `docs/features/skill-factory/features/create-video-workflow/design/create-video-workflow-design.md` in the the-super-lab repository (flow diagrams: its `Flow` section). To change this skill, change the spec there first, then this file.

**What leaves this machine.** Phase 1 fetches the links given as sources. Making pictures and clips sends the prompts, and any reference picture, to the cloud service hvg is set to, which costs money. Phase 7 uploads the finished work. Everything else stays here. When the material must not leave the machine, say so in Phase 0: make no cloud pictures or clips, and end Phase 7 with export-ready files.

In Codex resolve symlinks on the installed SKILL.md. Read local files beside it and substitute the parent of its skill folder for `${CLAUDE_PLUGIN_ROOT}` in commands. For nested calls read the named installed SKILL.md in this session with the same inputs and return with its result.

Before outbound work (including downloads, connectors and delegated searches), check separately and wait. Read the first `offline:` line in order from the project root’s `AGENTS.local.md`, `CLAUDE.local.md`, then `~/.claude/CLAUDE.md`. Match case-insensitively. No line or a trimmed value of false permits online work. Otherwise use local resources only. Pass that limit to delegates and report skipped steps. Stop before audience review if an independent agent cannot inspect the output. Use the documented fallback for missing tools or services, otherwise stop at the affected step and report the dependency.

## When to Use

- The user has research docs, notes, papers, or reference materials
- The user wants a presentation, video, website, or multi-format content from those materials
- The output channel matters: YouTube, social media, internal company docs, or GitHub demos each need a distinct style
- The user wants audience validation before publishing
- The user wants content deployed to a distribution channel

## When NOT to Use

- The user already has a finished script and just needs a 30-60s short-form video assembled — use the old 5-step flow in the git history of this file, or invoke the individual tools directly
- The user wants a one-shot text summary — summarization skills handle that
- The materials are a single PDF with no presentation intent — use a simpler extraction pipeline

## Example Spectrum

These show the range of what this skill handles — a lite single-format request, a standard video request, and a full multi-format request — so the AI can interpolate between them.

- **Lite (simple):** "Turn these meeting notes into a team slide deck" → Phase 0 channel=internal, audience=team. Phase 1-2 plan a few slides. Phase 3 transcript is professional. Phase 4 generates slides. Phase 6 audience agent only reads the slides. Phase 7 push to internal docs.
- **Standard (video):** "Make a YouTube video from this research paper" → Phase 0 channel=YouTube, audience=general public, goal=explain the finding. Full 8-phase pipeline with video toolchain, audience agent watches the video, Phase 7 uploads.
- **Full (multi-format):** "Build everything from this product spec — a launch video, a landing page, and internal docs" → Phase 0 maps three channels. Phase 2 plans video + website + docs as parallel units. Phase 4 parallel generation with different engines per type. Phase 5 assembles a package. Phase 6 validates each channel separately. Phase 7 deploys to all three.

## Skill Dependencies

- `spec-write`: used in Phase 4 when generating document assets (determines path + naming per SPEC-STANDARD.md, regenerates INDEX)
- `transcribe-audio`: used in Phase 1 when source material includes audio files (local GPU Whisper, m4a/mp3/wav)

## Paths

- `scripts/` means the `scripts/` folder of the hackathon-video-gen (hvg) repo, `~/project/hackathon-video-gen/`. It was named `tools/` before hvg commit b805482.
- `projects/<name>/` means `~/project/video-gen-initiative/projects/<name>/`. Project data moved there in video-gen-initiative commit d000be2.
- If either repo is not at that path, look for its checkout at `~/project/<repo>-worktrees/<repo>/`. If it is not there either, ask the user where it is.
- The hvg scripts look for `projects/` and `.env` one level above their own folder. Run them from a separate run folder, so that neither repo changes. Before creating it for the first time, tell the user what it contains and create it only if they agree; if they do not, stop as described in Error Handling.
  ```bash
  HVG=<hvg checkout>; INIT=<video-gen-initiative checkout>
  RUN=~/.cache/create-video-workflow/hvg-run
  mkdir -p "$RUN"
  cp -r "$HVG"/{scripts,lib,engines,schemas,templates} "$RUN"/   # copy: concat.sh resolves symlinks
  perl -pi -e 's/^import engines$/import engines; recipes = engines/' "$RUN"/scripts/*.py   # hvg 2ea5eac calls a name it never defines
  ln -sfn "$INIT/projects" "$RUN/projects"
  ln -sfn "$HVG/.env" "$RUN/.env"
  ```
  Then run `"$RUN"/scripts/<script>`. It needs the Python packages in hvg's `requirements.txt`. Repeat the `cp` and `perl` lines when the hvg scripts change. Keep the folder while video tasks are running: `tasks.json` is stored in it.

## Every run, small ones too

- A small request makes each phase short. It does not remove a phase, its output file or a checkpoint.
- Start with the Phase 0 questions and wait for the answers, unless the user already gave them. Write no slides, page or script before Checkpoint 1 is passed.
- Show one checkpoint, then end your turn. "continue" or "go on" passes only the checkpoint you showed last; go to the next one and stop again.

---

## Phase 0: Channel & Audience (Requirements Document)

Goal: produce a requirements document that answers: what are we saying, to whom, and where?

**MUST:**
1. Ask the user: where will this content be distributed? Options: YouTube, social media (抖音/TikTok/公众号), internal company docs, conference talk, GitHub demo, website, or multi-channel.
2. For each channel, determine: audience expertise level, expected detail depth, tone constraints, platform-specific format requirements.
3. Co-draft a **Goal statement** — one paragraph that captures the core message. This becomes the validation target in Phase 6.
4. Write the requirements document to `projects/<name>/requirements.md` with:
   - Channels and audience profiles
   - Goal statement
   - Success criteria (what does the audience walk away knowing or feeling?)
   - Scope: what's in, what's out

**Output:** `projects/<name>/requirements.md`

**Fallback:** if the user can't articulate the goal, walk through examples: "Is this a tutorial? A pitch? A technical deep-dive? An announcement?" Write the Goal for one primary channel first, and keep any other channels the user named in `requirements.md`. If the Goal is still not explicit and measurable, say what is unclear and redo step 3.

---

## Phase 1: Source Ingestion

Goal: gather and normalize all input materials.

**MUST:**
1. Identify all input sources: markdown notes, PDF files, URLs (papers, articles, YouTube links, GitHub repos, internal company docs, audio files).
2. For each source type, extract readable text:
   - markdown / text: read directly
   - PDF: extract text (use an available PDF tool)
   - YouTube: fetch captions/transcript if available (via yt-dlp or youtube-transcript-api); if no captions, download audio and transcribe (see audio below)
   - Web URLs: fetch and convert to text
   - GitHub: read README, relevant docs
   - Internal company docs: treat as markdown or PDF
   - **Audio (m4a, mp3, wav, webm)**: invoke `transcribe-audio` skill — local GPU Whisper, no API cost
   - **Video with audio track (mp4, webm, mkv)**: extract audio via ffmpeg, then invoke `transcribe-audio`
3. Consolidate into `projects/<name>/source_material.md` — a single normalized document with content summaries, links to originals, and flagged gaps.

**Output:** `projects/<name>/source_material.md`

**Fallback:** for sources that can't be ingested (paywalled, dead links, silent video), flag in a `gaps` section and ask the user whether to proceed without or find alternatives. For audio that Whisper can't handle (heavy noise, overlapping speakers), try a larger model then flag if still poor. When the user supplies an alternative source, ingest it like any other source.

---

### Checkpoint 1 — Source Review

**STOP. Human-in-the-loop. No generation until user says "continue".**

Present:
- Source inventory (what was ingested, what was skipped)
- Coverage assessment: does the material support the Phase 0 Goal? Any obvious gaps?
- Ask: "Is this enough material, or do we need to add anything?"

User can add more sources, remove irrelevant ones, or confirm and proceed. If a gap is still not acknowledged, list it and ask again.

---

## Phase 2: Content Plan (Design)

Goal: produce a flexible content outline — not a rigid template.

**MUST:**
1. Based on the Goal (Phase 0) and source material (Phase 1), draft a content plan:
   - Output types: video segments, slide deck, markdown document, website, animated clips, or any mix the channel demands
   - Scene/structure list: a numbered sequence of content units (not forced to 6 scenes — can be 2 slides, 1 video, 3 markdown sections, etc.)
   - For each unit: type, topic, key point, approximate length or word count
2. Write `projects/<name>/content_plan.md` with the structure.
3. Present to user: "This is the outline. Does this flow cover what we need?"

**Output:** `projects/<name>/content_plan.md`

**Fallback:** if the user rejects the plan, iterate. If stuck, fall back to a simple linear structure (intro → body → conclusion) and let Phase 3 refine it. If the plan does not cover the Goal, name the missing point, revise the plan, and present it again.

---

## Phase 3: Transcript → Spec

Goal: produce a channel-aware, spoken/conversational transcript and a structured spec that Phase 4 generators can consume.

The spec document is the equivalent of a software spec — Phase 4's code reads it as input.

**MUST:**
1. Write `projects/<name>/transcript.md`: the spoken/conversational text, in the channel's tone.
   - YouTube: engaging, personal, creator-style
   - 抖音/社交媒体: short, punchy, hook-driven
   - 公司内部: professional, clear, team-appropriate
   - 会议演讲: slides-oriented, oral delivery
   - GitHub demo: technical, demo-flow
   - The transcript is NOT academic prose — it is written to be heard and seen, not read silently.
2. Write `projects/<name>/spec.json`: the structured specification consumed by Phase 4 generators. One entry per content unit from Phase 2. Each entry contains:
   - `unit_id`, `type` (video / slide / markdown / website / image / animation)
   - `source_text`: the transcript segment for this unit
   - `on_screen_text`: text that appears on screen / slide
   - `visual_description`: what the audience sees (for image/video/animation generators)
   - `voiceover`: spoken text (for video)
   - `engine`: preferred generation engine — `seedance` / `gemini` / `chatgpt` / `ffmpeg` — based on the unit type and format
   - `format`: output dimensions or format constraints
3. For each unit, confirm: does it advance the Goal from Phase 0? If not, mark the unit and let the user decide at Checkpoint 2 whether to keep or cut it.

**Output:** `projects/<name>/transcript.md` + `projects/<name>/spec.json`

**Fallback:** if the transcript feels too stiff for the channel, ask the user to read a segment aloud — what trips them up? Rewrite that segment.

---

### Checkpoint 2 — Transcript Review

**STOP. Human review of transcript and spec.**

- Present transcript in the channel's tone. User can edit any segment.
- Review the spec: are all units covered? Any missing visual descriptions?
- Discuss: "Does this sound right for the channel? Anything to add or cut?" Point out the units marked in Phase 3 step 3.
- If the tone does not match or the spec misses a unit, fix it and present again.
- User says "continue" to proceed.

---

## Phase 4: Asset Generation (Implementation)

Goal: parallel generation of all assets specified in `spec.json`. Existing Python tools handle video/image; new generators handle slides, markdown, websites.

**MUST:**
1. For each unit in `spec.json`, dispatch to the appropriate generator:
   - `type: video` → use existing toolchain: `scripts/gen_narrative.py` + `scripts/gen_scenes.py` + `scripts/gen_images.py` + `scripts/gen_videos.py` + `scripts/poll_tasks.py`
     The scripts do not read `spec.json`. See **From `spec.json` to the video scripts** below.
   - `type: image` → `scripts/gen_images.py --project <name> --scene <N>` when the image belongs to a scene that already has its `metadata.json`; otherwise a direct API call to the chosen engine
   - `type: slide` → generate slide content (markdown with slide separators)
   - `type: markdown` → use `spec-write` to determine path and naming, then write the document
   - `type: website` → generate HTML/CSS/JS files
   - `type: animation` → generate animation prompt for chosen engine
2. All asset generation runs in parallel where the engine supports it. The existing video toolchain has its own internal parallelism (images can generate in parallel; videos go one after the other, each starting from the last frame of the one before, see step 6 below).
3. Write generated assets to `projects/<name>/output/<type>/`.
4. Track generation status in `projects/<name>/gen_status.json`.

**From `spec.json` to the video scripts:** the scripts keep their own data in `projects/<name>/metadata.json` and `projects/<name>/scene/scene_<N>/metadata.json`. Carry the approved spec over like this:
1. Choose the template. Each template in `templates/` has a fixed list of scenes (6 in both templates of 2026-12). When the number of video units differs, agree with the user which units share a scene or which scenes are skipped. To skip a scene, set `"skipped": true` in its scene file after `gen_scenes.py`.
2. Write one idea text from the Goal and every video unit, in order: `source_text`, `visual_description`, `on_screen_text`, `voiceover`. Run `gen_narrative.py --project <name> --template <template> --format <format> --idea "<text>"`, then `gen_scenes.py --project <name>`. The format is `vertical_9_16`, `horizontal_16_9` or `square_1_1`.
3. A model writes the scenes, so they can differ from what the user approved. Before generating any image, compare each scene file with its units: `audio.voiceover.text` with `voiceover`, `on_screen.text` with `on_screen_text`, and the picture with `visual_description`. Correct the scene file where it differs.
4. Look at what will really be sent, which costs nothing: `compose.py --project <name> --scene <N> --mode video`, for every scene that is not skipped.
   - The prompt holds 400 bytes (a Chinese character takes 3). What does not fit is left out without an error, and the narration is one of the first parts to go. If `voiceover` is not in the printed `prompt`, shorten the action, the lighting or the narration in the scene file, or the character's `prompt_phrase` and the location's `specific` in `projects/<name>/metadata.json`, and look again. If it still does not fit, ask the user: a shorter narration, or two scenes.
   - `duration` is 5 or 10 seconds, whatever the plan says. It follows the scene file's `time_range`, so write `0-10s` there for a scene that needs 10. Tell the user when the narration is longer than the clip.
   - `on_screen_text` is never sent. Tell the user, and if they want it, draw it on the clip with ffmpeg in Phase 5.
5. Run `gen_images.py --project <name>`. Then write each scene's `artifacts.image_url` into the same file as `"continuity_refs": {"start_frame_image_path": "<image_url>"}`; without it the video is made without the picture. The address works for 24 hours.
6. Make the videos one at a time, in scene order. Never run `gen_videos.py` without `--scene`: it submits all scenes at once, with no link between them.
   - The engine only takes a last frame from an HTTPS address, so it must be put where anybody with the link can open it. Ask the user once whether and where. If not, use `--prev-scene <N-1>`, which sends the picture of the scene before, and say that the clips will not join exactly.
   - For each scene: `gen_videos.py --project <name> --scene <N>` (from the second scene on with `--prev-frame <HTTPS address>` or `--prev-scene <N-1>`), then `poll_tasks.py --project <name>` in the background, then `extract_frame.py --project <name> --scene <N>` for the next one.
   - `poll_tasks.py` ends without an error when a video failed. Read the scene's `status` in the run folder's `tasks.json`: only `done` is a clip. Otherwise use the fallback below before the next scene; never submit the next scene in the same command as this check.

**Output:** all generated assets in `projects/<name>/output/`

**Fallback per generator:**
- Video: if Seedance fails, retry / skip the scene / mark for manual redo
- Image: retry with adjusted prompt or fall back to a placeholder
- Slide/Markdown/Website: if generation produces garbled output, regenerate with a simplified prompt
- Document (spec-write): if type/path can't be determined, place in `projects/<name>/output/` and ask user for preferred location

---

### Checkpoint 3 — Asset Review

**STOP. Human review of every generated asset.**

- Videos: watch each clip. User can say "redo scene N" with notes.
- Images: review each image. User can request adjustments.
- Slides: review content. User can edit in place.
- Markdown/Website: review for accuracy and style.
- If an asset is neither generated nor recorded as failed, record it in `gen_status.json` and present again.
- User says "continue" to proceed to composition.

---

## Phase 5: Composition (Build)

Goal: assemble all reviewed assets into the final output package.

**MUST:**
1. For each output type, apply the appropriate composition:
   - Video: first check that every scene that is not skipped has its `output/video/scene_<N>.mp4`; `scripts/concat.sh <name>` joins the clips it finds and does not say that one is missing. If one is missing, name it and ask: make it, or skip the scene. Then run it and copy `output/video/final.mp4` to `output/final/`
   - Slide deck: compile slides into a single presentation file
   - Markdown document: insert generated images/videos as links or placeholders
   - Website: assemble pages, link assets, ensure navigation
   - Mixed multi-format: produce a package directory with all formats and an index
2. Write the final output to `projects/<name>/output/final/`.
3. Generate a `projects/<name>/output/final/README.md` listing all outputs.

**Output:** final assembled content in `projects/<name>/output/final/`

**Fallback:** if composition fails on a specific type, produce what assembled and flag the rest for manual assembly. If the final output does not pass verification, say which item failed and follow Error Handling.

---

## Phase 6: Validation (Audience Agent)

Goal: simulate the target audience and verify the Goal from Phase 0 was achieved.

**MUST:**
1. Launch an **audience agent** — an independent AI instance configured with the audience profile from Phase 0's requirements document.
2. The audience agent must be able to:
   - Read text content (slides, markdown, transcripts)
   - Watch video content: extract one frame every 2 seconds with ffmpeg (`ffmpeg -i <video> -vf fps=1/2 <dir>/%04d.png`) and look at the frames; read the soundtrack as text through `transcribe-audio`
   - Listen to audio (if voiceover is generated separately): also through `transcribe-audio`
   - Say in the review that it saw still frames and read a transcript, so motion and tone of voice were not judged
3. The audience agent produces:
   - A **review/观后感**: what impression did the content leave? Was it engaging? Clear? Did anything confuse?
   - A **summary**: what was the main takeaway? Does it match the Phase 0 Goal statement?
4. Present the audience agent's review and summary to the user.
5. Compare the agent's summary against the Phase 0 Goal statement. If there's a gap — the agent took away something different from the intended message — identify which phase needs revision. Do not loop back here: the user decides at Checkpoint 4.

**Output:** `projects/<name>/output/final/audience_review.md`

**Fallback:** if the audience agent's review shows a misalignment and the user chooses "revise" at Checkpoint 4, go back to the phase that introduced the gap:
- Goal not clear → Phase 0 (refine goal statement)
- Missing examples or evidence → Phase 1 (add source material)
- Structure issue → Phase 2 (revise content plan)
- Tone or clarity issue → Phase 3 (rewrite transcript)
- Visual mismatch → Phase 4 (regenerate specific assets)

---

### Checkpoint 4 — Validation Review

**STOP. Human reviews audience agent feedback.**

- Present audience agent review + summary side-by-side with the Phase 0 Goal statement.
- User decides: "pass" (proceed to deploy), or "revise" (go back to the identified phase).
- If the user passes it but the summary does not match the Goal, state the gap and ask once more. Deploy only if they still want to; otherwise revise.
- User says "continue" to proceed to deploy.

---

## Phase 7: Deploy (CI/CD Pipeline)

Goal: publish the validated content to the distribution channels specified in Phase 0.

**MUST:**
1. For each channel, execute the release:
   - YouTube: upload video via YouTube Data API (or manual upload with instructions, if API unavailable)
   - 抖音/TikTok: upload via platform API (or export with platform-optimized format)
   - Internal company docs: push to the company documentation system (Confluence, Notion, etc.)
   - GitHub: commit and push to the target repository, create a release
   - Website: deploy to the target hosting platform
2. Generate `projects/<name>/output/final/release_notes.md` listing: what was published, where, when, and links to live content.
3. Verify each deployment: confirm the content is accessible at the target URL. If it is not, record it as "not confirmed live" in the release notes and hand it to the user; do not publish it a second time on your own. Record exported files as waiting for manual upload.

**Output:** published content at target channels + `projects/<name>/output/final/release_notes.md`

**Fallback:** for channels without API access, produce export-ready files and instructions for manual upload. For channels with API failures, retry once then flag for manual handling.

---

## Error Handling

On any phase failure:
- Stop at the current phase. Do not proceed to the next.
- Flag the error in `projects/<name>/errors.md`.
- Offer options: retry, skip this unit, revise requirements, or abort.

## Quality Gates

Before proceeding past each phase, confirm:
- Phase 0: Goal statement is explicit and measurable
- Phase 1: All sources ingested or gaps acknowledged
- Phase 2: Content plan covers the Goal
- Phase 3: Transcript matches the channel tone; spec covers every unit
- Phase 4: All assets generated or failures documented
- Phase 5: Composition complete and verified
- Phase 6: Audience agent summary aligns with Phase 0 Goal, or the user accepted the gap
- Phase 7: All target channels confirmed live, export-ready, or handed to the user; otherwise follow Error Handling

## Test Scenarios

### Scenario 1: Research paper → YouTube video
**Input:** "Turn this research paper PDF into a YouTube explainer video"
**Expected:** Phase 0 sets channel=YouTube, audience=general public, goal=explain the key finding accessibly. Phase 1 ingests the PDF. Phase 2 plans video segments with hook, body, takeaway. Phase 3 writes a conversational YouTube script. Phase 4 generates video via existing toolchain. Phase 5 concats to final MP4. Phase 6 audience agent confirms the explanation was clear. Phase 7 uploads to YouTube.

### Scenario 2: Internal docs → team presentation
**Input:** "Create a team presentation from these internal docs and meeting notes"
**Expected:** Phase 0 sets channel=internal company, audience=engineering team. Phase 1 ingests docs and notes. Phase 3 transcript is professional but not academic. Phase 4 generates slides + markdown handout. No video needed. Phase 7 deploys to internal docs system.

### Scenario 3: GitHub repo → demo website
**Input:** "Build a demo landing page from this GitHub repo"
**Expected:** Phase 0 sets channel=website, audience=developers evaluating the project. Phase 1 reads README and key files. Phase 4 generates HTML/CSS. Phase 7 deploys to hosting.

## Sources

- Phase 0-2 (Requirements + Design): confidence high — modeled on software development lifecycle, adapted for content creation
- Phase 3 (Transcript → Spec): confidence high — channel-aware tone profiles derived from platform conventions
- Phase 4 (Asset Generation): confidence high — existing toolchain in the hvg `scripts/` folder (see Paths) (gen_narrative.py, gen_scenes.py, gen_images.py, gen_videos.py, poll_tasks.py, concat.sh, extract_frame.py) for video/image; new generators for slides/markdown/website/animation
- Phase 5 (Composition): confidence high — ffmpeg for video; template-based assembly for other formats
- Phase 6 (Validation): confidence medium — audience agent concept depends on quality of simulated audience prompt
- Phase 7 (Deploy): confidence medium — platform API availability varies; manual-upload fallback included
