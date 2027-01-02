---
name: youtube-research-pipeline
description: |
  Use when turning any topic into a complete YouTube video package:
  deep research via 3 parallel subagents, advocate debate, conversational
  transcript, and interactive HTML page. The HTML is the sole deliverable —
  a readable article embedding transcript, data visualizations (Chart.js),
  and research screenshots. Follows spec-organize (SPEC-STANDARD.md) conventions for output.
license: MIT
compatibility: claude-code
metadata:
  triggers:
    - make a youtube video research
    - research pipeline for video
    - turn this topic into a video
    - research → transcript → html
    - youtube content pipeline
    - 做个视频研究
    - 一条龙视频制作
  when_to_use: |
    When a topic (any topic) needs to go end-to-end from research to
    YouTube-ready HTML. Best for research-heavy content that benefits
    from data visualizations, screenshots, and a balanced perspective.
    The pipeline has 5 phases and outputs a single self-contained HTML page.
  when_not_to_use: |
    For quick one-off research without video output — use inline research
    instead. For pure OCR without video pipeline — use pic-to-txt. For
    editing an existing video script — edit its HTML in raw/ directly. For
    topics that need zero data visualization.
---

# youtube-research-pipeline

End-to-end pipeline that turns any topic into a scrollable, video-ready
HTML article. Runs deep research via 3 parallel subagents, stress-tests
findings with advocate debate, then produces a single self-contained HTML
page that embeds the conversational transcript, Chart.js data animations,
and embedded research screenshots.

Spec: `docs/features/skill-factory/features/youtube-research/design/youtube-research-design.md` in the the-super-lab repository (flow diagrams: its `Flow` section). To change this skill, change the spec there first, then this file.

**What leaves this machine.** Search words and page requests of the research agents and of the picture search. Give the agents no private names, figures or text from the user's material to search for; when the material is confidential, ask the user before Phase 1. The finished page stays here.

In Codex resolve symlinks on the installed SKILL.md. Read local files beside it and substitute the parent of its skill folder for `${CLAUDE_PLUGIN_ROOT}` in commands. For nested calls read the named installed SKILL.md in this session with the same inputs and return with its result.

Before outbound work (including downloads, connectors and delegated searches), check separately and wait. Read the first `offline:` line in order from the project root’s `AGENTS.local.md`, `CLAUDE.local.md`, then `~/.claude/CLAUDE.md`. Match case-insensitively. No line or a trimmed value of false permits online work. Otherwise use local resources only. Pass that limit to delegates and report skipped steps. Use available web search and image tools. Stop before Phase 1 without three authorized parallel agents. Never substitute serial work. Use the documented fallback for missing tools or services, otherwise stop at the affected step and report the dependency.

## When to Use

- You have a topic and want a complete YouTube video package from scratch
- You have existing research / images that need deep enrichment + video script
- You need data visualized as animated charts inside a readable article
- You want a balanced, debated perspective (not just one-sided reporting)
- You want all outputs organized per spec-organize (SPEC-STANDARD.md) conventions

## When NOT to Use

- Quick research without video output — just do inline search
- Only need OCR on images — use pic-to-txt skill instead
- Editing an existing script — edit `raw/presentation.html` directly and run `embed_images.py` again
- Topic with zero data to visualize — overkill, skip the pipeline

## Pipeline Overview

```
User Topic / Image Folder
        │
        ▼
Phase 0: Pic-to-Txt (conditional)
  If images provided → OCR to text
  If text already exists → skip
        │
        ▼
Phase 1: Deep Research (3 parallel subagents)
  ┌──────────────────────────────────────────┐
  │ Agent A: Academic & Research Papers      │
  │  • Scholar, SSRN, NBER, arXiv           │
  │  • Screenshot key tables/charts          │
  ├──────────────────────────────────────────┤
  │ Agent B: Industry & Market Data          │
  │  • Moody's, BLS, Fed, Zillow, FHFA      │
  │  • Screenshot data dashboards            │
  ├──────────────────────────────────────────┤
  │ Agent C: News, Policy & Trends           │
  │  • Latest news, layoffs, policies       │
  │  • Screenshot articles                   │
  └──────────────────────────────────────────┘
        │
        ▼
Phase 1b: Aggregate Research
  Merge → dedup → cross-validate sources
        │
        ▼
Phase 2: Advocate Debate
  Challenge conclusions, find counter-evidence
        │
        ▼
Phase 3+4: HTML Production
  Combine research + debate + screenshots → single HTML
  AI autonomously picks chart type from data shape
  Writes conversational transcript (10-20 min / ~2500-5000 words)
        │
        ▼
Phase 5: Organize Outputs
  spec-organize (SPEC-STANDARD.md) conventions
```

## Process

All files go under `docs/features/<topic>/` in the project; every path below starts there (tree: Phase 5).
Fix `<topic>` first, make the folder, and give each agent its full path.

### Phase 0: Pic-to-Txt (Conditional)

If the user provides a folder of images (screenshots, scanned slides):

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/pic-to-txt/ocr.py" <folder> --lang auto
```

Exit code 1 together with a `[save]` line means that some images could not be read
and the text of the others was saved. Tell the user every `[failed]`,
`[incomplete]`, `[no text]` and `[not taken]` image.

`${CLAUDE_PLUGIN_ROOT}` is the folder that holds this plugin's skill folders (the-super-lab's
`personal-skills/`); Claude Code fills it in. Where it is left as written (a copied install),
use the installed personal package root.

If text already exists (research doc, notes), skip this phase entirely.
If the user gives only a topic, skip it too and start the research from the topic.

### Phase 1: Deep Research (3 Parallel Subagents)

Launch 3 agents concurrently. Each receives the same topic + existing research
context but has a different research lens. The sources named below are examples from a
home-price topic; for another topic, use the equivalent sources of that field.

**Agent A — Academic & Research Papers:**
- Search: Google Scholar, SSRN, NBER, arXiv, JSTOR
- Find: papers on the topic from 2024-2026
- Capture: key findings, data points, methodology
- Screenshot: important tables, figures, regression results (save to `screenshots/`)
- Output raw findings to `raw/agent-academic-output.md`

**Agent B — Industry & Market Data:**
- Search: Moody's, BLS, Federal Reserve, Zillow, FHFA, Freddie Mac, industry reports
- Find: current statistics, forecasts, market data
- Capture: specific numbers, rankings, trends
- Screenshot: data dashboards, report excerpts (save to `screenshots/`)
- Output raw findings to `raw/agent-industry-output.md`

**Agent C — News, Policy & Trends:**
- Search: Google News, Reuters, Bloomberg, government announcements
- Find: recent events, policy changes, company actions, real-world cases
- Capture: concrete examples, quotes, timelines
- Screenshot: news articles (save to `screenshots/`)
- Output raw findings to `raw/agent-news-output.md`

**All 3 agents MUST:**
- Cite every data point with a URL source. A source counts only when you opened the page and saw the number on it. For a number seen only in a search result, open the page; if it cannot be opened or does not show the number, list it as unsourced
- Screenshot key visuals via Playwright MCP (`browser_navigate` → `browser_take_screenshot`)
- Return structured findings, not philosophical musings

If a key chart was only linked, send that agent back once to take the screenshot. If it still
cannot be taken, keep the link and write that there is no screenshot.

### Phase 1b: Aggregate Research

After all 3 agents complete, run a 4th agent to:

1. Read all 3 raw outputs
2. Merge findings (deduplicate overlapping data)
3. Cross-validate sources (if two agents found same stat, confidence is higher)
4. Flag contradictions between sources
5. Write:
   - `research/YYYY-MM-DD-<topic>-research.md` — clean, structured research doc
   - `research/YYYY-MM-DD-<topic>-research.evidence.md` — all source URLs with annotations

If a data point has no source URL, look for one once more. If there is still none, leave it out
of the research doc and list it in the evidence file as unsourced.

### Phase 2: Advocate Debate

Launch an agent with devil's advocate instructions:

1. Read the merged research doc
2. For each major claim/conclusion, attempt to refute:
   - Is the data cherry-picked? What does the full picture show?
   - Are the methodology assumptions questionable?
   - What would a skeptic say about this conclusion?
   - Are there alternative interpretations of the same data?
3. Find specific counter-evidence (web search for opposing views). The rule for sources of Phase 1 holds here too: open the page and see the number on it. If a major claim still has
   no counter-argument, write one from the limits of its data and say that no outside
   evidence was found.
4. Write:
   - `raw/advocate-discussion/YYYY-MM-DD-advocate-debate.md`

### Phase 3+4: HTML Production (Transcript + Page)

This is the core creative phase. Launch an agent to produce the final HTML:

**Content Rules:**
- Conversational, spoken-word tone (like explaining to a friend)
- 10-20 minutes reading time (~2500-5000 words)
- Structure: hook → context → key findings (with data + visuals) → counterpoint →
  conclusion → sources
- No academic jargon unless explained casually
- Every data point has a visible source citation (small text/superscript)

**Image Research (for each section, find a supporting visual):**
For each major section of the article, use web search to find and capture
a relevant image that would serve as video b-roll or article illustration.
These should be evocative, real-world images (not illustrations or logos).
The rows below are examples from a home-price topic; write your own queries for another topic.

| Section Topic | Search Query Example | Image Goal |
|--------------|--------------------|------------|
| Housing market / homes | "American suburban homes street view" | Neutral housing stock |
| AI / technology | "AI data center interior rows of servers" | Tech infrastructure |
| Office vacancy | "empty office building lobby chairs covered dust" | CRE distress |
| San Francisco housing | "San Francisco row houses Victorian" | Local housing context |
| Job cuts / unemployment | "unemployed worker computer office" | Human element |
| Tech company layoffs | "Oracle headquarters Redwood City" | Corporate context |
| Data center construction | "data center construction site cranes" | Infrastructure buildout |
| Florida housing | "Florida beachfront condos development" | Sun Belt oversupply |
| Federal Reserve / policy | "Federal Reserve building Washington DC" | Policy context |

**How to capture:**
1. Search via WebSearch for images (use the query above as starting point)
2. For each image found, use Playwright to navigate to the single image URL
   (`browser_navigate` → `browser_take_screenshot` with `target: "img"` to capture
   only the image element, no background)
3. Save to `screenshots/video-{section-name}.png`
4. Note the source URL for attribution
5. Put it in the page as `<div class="photo-frame"><img src="../screenshots/video-{section-name}.png" ...> <div class="caption">Source</div></div>`

**Image Review Gate — MUST run after capturing:**
The main agent launches a separate subagent to review ALL captured images for relevance. The agent that
captured them does not review its own:

```markdown
Review each image against its intended section. Ask:
1. Does this image visually communicate the section's core message?
   - Example: "empty office cubicles" ✓ for CRE vacancy
   - Example: "tourist landmark Painted Ladies" ✗ for AI housing wealth divide
2. Is the image specific enough? Generic stock photos are acceptable only
   when no specific image exists for the topic.
3. Is the image credible? Avoid AI-generated or obviously staged photos.
4. Would this work as YouTube video b-roll? (visually interesting, not text-heavy)

For each image, return: PASS / FAIL + reason. PASS needs all four to hold;
one that does not is a FAIL.
If FAIL, suggest an alternative search query and re-capture.
```

Search at most 3 times for each section. A failed image does not go into the HTML; after the
third failure, leave that section without an image and note its name.

**Minimum images:** One passing image for each major section, and at least 5 across the article.
If there are fewer, search again for sections that have had fewer than 3 searches. When none is
left, go on with the images you have, and tell the user at delivery which sections have no image
and how many images there are.
Use images that tell a visual story — empty buildings for CRE, busy tech
offices for AI boomtowns, suburbia for housing markets.

**Chart Selection (AI autonomous decision):**
Examine the research data and pick the best visualization:

| Data shape | Chart type |
|------------|-----------|
| Time series (dates + values) | `line` — trend over time |
| Categorical rankings | `bar` — compare magnitudes |
| Percentages summing to 100% | `doughnut` or `polarArea` — composition |
| Multiple series comparison | `bar` grouped — side-by-side |
| Large single value comparison | `bar` horizontal — easy reading |
| Geographic data (MSAs, states) | Formatted table with color bars |
| Anything else | Plain table — do not force a chart |

All charts use Chart.js with animation (duration: 1000ms, easing: easeOutQuart).

**Design System — Scatterbrain Theme (Default):**
The HTML uses the Scatterbrain design system — a warm, tactile, post-it-note-and-cork-board aesthetic.

Color Palette:
| Token | Hex | Usage |
|-------|-----|-------|
| `--paper` | `#f7f5f0` | Warm paper background |
| `--ink` | `#2d2a26` | Primary text (warm charcoal) |
| `--ink-light` | `#5c5750` | Secondary text |
| `--yellow` | `#ffe066` → `#ffd43b` | Primary post-it (gradient) |
| `--blue` | `#a5d8ff` → `#74c0fc` | Secondary post-it |
| `--pink` | `#ffc9c9` → `#ff9f9f` | Warm accent |
| `--green` | `#b2f2bb` → `#8ce99a` | Cool accent |
| `--orange` | `#ffcc80` | Flat fill |
| `--purple` | `#d0bfff` | Flat fill |

Typography:
- Display headings: `Shrikhand` (Google Font, chunky serif)
- Body text: `Zilla Slab` (friendly slab serif)
- Handwritten accents: `Caveat` (casual cursive)
- CJK display: `ZCOOL KuaiLe` (站酷快乐体) — Shrikhand equivalent

Background: Cork board texture (radial gradients on warm brown tones) + SVG noise grain overlay at 4% opacity.

Components:
- Content sections rendered as colored `<div class="post-it post-it-{color}">` with soft drop shadows
- Key post-its get pin decoration (`::before`) and/or tape decoration (`::after`)
- Subtle rotation (±0.5° to ±3°) for organic hand-placed feel
- Screenshots in polaroid-style photo frames with rotation
- Charts in white card with shadow + slight rotation
- Doodle SVG decorations (circles, squiggles) at 15% opacity on page edges
- Scatterbrain CSS variables all use `--ink` (not black) for warm feel

```html
<!-- Required Google Fonts -->
<link href="https://fonts.googleapis.com/css2?family=Shrikhand&family=Zilla+Slab:ital,wght@0,300;0,400;0,500;0,600;0,700;1,300;1,400&family=Caveat:wght@400;500;600;700&family=ZCOOL+KuaiLe&display=swap" rel="stylesheet">
```

All data visualizations use Chart.js with the Zilla Slab font family for labels.

**Output file:** write and edit the page as `raw/presentation.html`. Then put the pictures inside it, so that the
one file `prd/presentation.html` is all the user needs:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/youtube-research-pipeline/embed_images.py" raw/presentation.html prd/presentation.html
```

It names each picture it cannot find and then writes nothing. Never edit the file in `prd/` by hand: it is
several MB. Change the one in `raw/` and run the script again.

**Look at the finished page.** Playwright does not open `file://`, so serve the folder on this machine:
run `python3 -m http.server 8765 --bind 127.0.0.1 --directory prd` in the background (another port if that one is
taken), open `http://127.0.0.1:8765/presentation.html`, set the width to 390 (`browser_resize`) and run this with
`browser_evaluate`. Then take a screenshot and look at it. At the end stop the server you
started, by its own task or process id, and leave no check screenshot in the project.

```js
async () => { const p = [...document.images]; p.forEach(i => i.loading = "eager");
  await Promise.all(p.map(i => i.decode().catch(() => 0)));
  return { pictures: p.length, broken: p.filter(i => !i.naturalWidth).map(i => i.alt),
    charts: window.Chart ? Object.keys(Chart.instances).length : 0,
    tooWideForPhone: document.documentElement.scrollWidth > innerWidth }; }
```

If the page cannot be opened, tell the user that nobody has looked at it.

Check the page against the HTML and transcript items in Quality Gates. Fix what fails and check
again from the first item. If the same item still fails after 3 fixes, stop and tell the user which
one; do not say the page is done.

### Phase 5: Organize Outputs

Create INDEX.md entry and ensure all files follow the structure:

```
docs/features/<topic>/
├── raw/
│   ├── agent-academic-output.md
│   ├── agent-industry-output.md
│   ├── agent-news-output.md
│   ├── presentation.html          ← The page you edit
│   └── advocate-discussion/
│       └── YYYY-MM-DD-advocate-debate.md
├── research/
│   ├── YYYY-MM-DD-<topic>-research.md
│   └── YYYY-MM-DD-<topic>-research.evidence.md
├── prd/
│   └── presentation.html          ← ★ Single deliverable, made by embed_images.py
├── screenshots/                   ← Research screenshots
├── slides/                        ← Original images (if OCR was used)
└── _raw_ocr_output.txt            ← OCR raw output (if applicable)
```

This tree is the rule for where files go. `research/`, `screenshots/` and an HTML page in `prd/`
are additions of this skill; SPEC-STANDARD.md does not define them. Move a misplaced file to its
place in the tree. If another file is already there, leave both alone and tell the user both paths.

---

## Quality Gates

- Phase 0 MUST complete before Phase 1 (if images exist)
- Phase 1 MUST launch all 3 subagents concurrently (not serial)
- Phase 1 MUST wait for all 3 agents before running aggregation
- EVERY data point in research, debate and page MUST have a source URL that an agent opened
- Screenshots MUST be taken for key data visuals (not just linked)
- Advocacy MUST produce at least one counter-argument per major claim
- HTML MUST be valid (no broken tags, no broken images), seen in a browser
- HTML MUST use Chart.js for data animations (if no data fits a chart, tell the user instead)
- Transcript MUST be conversational (read it aloud to verify)
- HTML MUST be readable on mobile (responsive CSS)
- All files MUST be where the Phase 5 tree puts them
- NICE: include a dark mode CSS preference

## Anti-Patterns

- Do NOT run subagents serially — parallelism is critical for speed
- Do NOT use raw research as the HTML content — must rewrite in conversational tone
- Do NOT skip advocate debate — one-sided content reduces credibility
- Do NOT hardcode chart types — let the agent decide based on data shape
- Do NOT create separate HTML and transcript files — transcript lives IN the HTML
- Do NOT leave data uncited — every number needs a source

## Companion Scripts

- `pic-to-txt:ocr.py` — OCR image folder to text (used in Phase 0)
- `embed_images.py` — puts the pictures into the finished page (Phase 3+4)

## Exit Criteria

The pipeline is complete when:
1. `prd/presentation.html` exists and is valid
2. All research docs are saved with sources
3. Advocate debate is documented
4. INDEX.md is updated with all outputs

If one is missing, go back to the phase that makes it and add only that. If it is still missing
after one try, stop and tell the user which one; do not say the pipeline is complete.

## Sources

- Architecture design: confidence high — based on successful patterns from
  pic-to-txt, doc-organize (now spec-organize), and contrarian-review
  (now spec-review) skills
- Phase 1 parallelism: confidence high — 3 independent subagents + aggregator
  is a standard fan-out pattern
- HTML chart selection: confidence medium — agent judgment needed to match
  data shape to chart type; may need iteration
- spec-organize integration: confidence high — follows established conventions
