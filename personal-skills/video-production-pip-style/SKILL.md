---
name: video-production-pip-style
description: |
  Use when a video shall look like those of Andrei Jikh, or when the user asks for a
  talking head with Picture-in-Picture citations. The style: about half talking head
  in a real room, about 30% Picture-in-Picture citations (articles, charts)
  and about 20% full-screen video clips. Speaker shrinks to a small circular
  PiP (usually left-middle) when citing an article or a chart. Includes
  equipment, DaVinci Resolve workflow, and frame-by-frame production
  checklist.
license: MIT
compatibility: claude-code
metadata:
  triggers:
    - make a video like andrei jikh
    - pip video production
    - picture in picture youtube style
    - video production skills
    - youtube video production
    - 视频制作风格
    - andrei jikh style
  when_to_use: |
    When producing a research-driven YouTube video that requires heavy
    use of external citations (images, clips, articles, data) while
    keeping the presenter on screen. Best for opinion/analysis content
    where the presenter reacts to and comments on source material.
    The core format: talking head, a citation or a clip, talking head again.
  when_not_to_use: |
    For pure talking-head vlogs (no citations needed). For screen recording
    / tutorial content (different format). For videos with minimal editing
    (this style requires significant post-production).
---

# video-production-pip-style

Produce YouTube videos in the Andrei Jikh style — a clean, citation-heavy
format that changes between three pictures:

- **Full talking head** (`[FULL]`): the speaker in the room, about half of the time
- **PiP** (`[PIP]`): the speaker **shrinks to a small circle** (Picture-in-Picture), usually
  at the left-middle, beside a news headline, an article, a chart or a website
- **Full-screen clip** (`[CLIP]`): a TV or YouTube clip fills the screen, without the speaker

> **Style DNA:** the speaker carries the video. A citation or a clip comes in for
> 20-30 seconds, and the speaker returns to say what it means.

Spec: `docs/features/skill-factory/features/video-production-pip-style/design/video-production-pip-style-design.md` in the the-super-lab repository (flow diagrams: its `Flow` section). To change this skill, change the spec there first, then this file.

## Analysis Source

The numbers come from one video. They were counted by eye on 2026-12-27 from its YouTube
storyboard (186 frames, one every 10 seconds, 320x180):
- **Video:** "China Is About To Pop The AI Bubble"
- **Creator:** Andrei Jikh
- **Duration:** 30:47

| Picture | Frames | Share | One stretch lasts (median, longest) |
|---|---|---|---|
| Full talking head | 93 | 50% | 30 s, 110 s |
| PiP circle | 54 | 29% | 30 s, 110 s |
| Full-screen clip, no speaker | 35 | 19% | 20 s, 40 s |
| Split screen, speaker beside a post | 3 | 2% | 30 s |
| Other | 1 | 1% | |

In 9 of the talking-head frames a dark text card at the bottom explains a term.
This corrects the earlier "74% PiP, 6% talking head", which a program had guessed from colors.

## Equipment Required

### Minimal Setup (Starting)
| Item | Purpose |
|------|---------|
| Webcam (1080p minimum) | Face capture |
| Plain background (wall or backdrop) | Clean talking head shots |
| Good softbox/key light x2 | Even facial lighting |
| Lapel mic | Clean audio |
| Computer (for editing) | DaVinci Resolve or Premiere |

### Recommended Setup
| Item | Purpose |
|------|---------|
| DSLR/Mirrorless camera | Higher quality face capture |
| Green screen + 3-point lighting | Flexible background replacement |
| Teleprompter app/device | Script reading while looking at lens |
| High-quality condenser mic | Professional audio |
| 2+ monitors | One for script, one for production |

## Background Setup

**The source video shows a room, not a plain backdrop.** It has two looks: a bright room with
a blurred shelf, a plant and a gold lamp, and a dark room with one warm lamp, plants and a
wooden desk. The background is out of focus, so the speaker stands out. Whether it is a real
room or put in later cannot be seen in the storyboard.

The light gray surface in that video is the **card behind articles and charts**, not the wall.

### Option 0: A Real Room (Closest to the Source Video)
- Sit 3-6 feet in front of a tidy shelf or wall; use a wide aperture so that it blurs
- Put one warm lamp and a plant in the background, and a softbox on your face
- For a second look, use the same room with the main light off and the lamp on

### Option A: Plain Backdrop (Simplest)
- Use a matte light gray or white backdrop
- Light it evenly with 2 softboxes (one on each side, 45° angle)
- Keep the speaker 3-6 feet from the backdrop to avoid shadows
- Result: clean, professional, no keying needed

### Option B: Green Screen (Recommended for Flexibility)
- Use a green screen with 3-point lighting
- Key out in post-production
- Replace with your chosen background:
  - **Blurred office/bookshelf photo** (most like Andrei Jikh)
  - **Light gray gradient**
  - **Custom branded background** with logo/colors
  - **Subtle animated background** (moving gradients, particle effects)
- Keying settings in DaVinci Resolve: 3D Keyer → Qualifier on green →
  Clean Black/White → Spill suppression

### What Any Background Needs

Your custom background should:
- Be clean and uncluttered
- Have enough contrast with your skin/hair tone
- NOT be busy/distracting (the content IS the visual interest)
- Use colors that match your brand

## PiP Setup: How It Works

### PiP Position
The PiP is a **circle placed in the empty part of the citation**, most often at the
**left-middle** of the screen (35 of 50 measured citation frames). Otherwise it sits
right, top, or center, wherever the chart or article leaves room.

PiP metrics (an earlier measurement of the same storyboard, 2026-11-24. It found 50 citation
frames, the later count in Analysis Source found 54; that later count did not measure position or size;
this corrects the earlier "97% bottom-right, rounded rectangle" claim):
- PiP diameter: ~22% of screen width (~39% of screen height)
- Left-middle placement: circle center ~16-18% from the left edge, vertically centered
- PiP shape: Circle
- PiP border: Thin white or no border (the content behind provides separation)
- Behind the PiP: a light gray card with the headline or chart beside the circle, or a full-screen website

### When to Use PiP vs Full Talking Head

| Scene Type | Format | When |
|------------|--------|------|
| Hook | Full talking head, then a clip or a headline within 10-20 seconds | First minute |
| Transition / Setup | Full talking head | New section starts |
| Citing a source | PiP + article on a gray card | Headline, article, website |
| Somebody else speaks | Full-screen clip, no speaker | TV interview, YouTube clip |
| Reacting to content | Full talking head | Right after the clip or citation |
| Explaining a term | Full talking head + text card at the bottom | A word the viewer may not know |
| Emotional moment | Full talking head | Serious conclusion, opinion |
| Data deep-dive | PiP + fullscreen chart | Showing stats and graphs |
| Conclusion | Full talking head | Wrap-up, CTA |

## Production Workflow

### Phase 1: Script with Citation Markers

Write your script with a marker at every change of picture: `[FULL]`, `[PIP]` or `[CLIP]`:

```
[FULL] The AI industry is spending $300B this year.
      But here's what nobody is talking about...
[PIP] According to this Bloomberg report, Chinese companies
      are building data centers at 3x the speed.
      <show Bloomberg article screenshot>
[FULL] This changes everything for American tech.
[PIP] Look at this chart from McKinsey...
      <show chart>
[CLIP] <TV interview, 0:12-0:31: the analyst doubts the revenue>
[FULL] So who is right? Let me explain...
```

**Shares to aim for:** about 50% `[FULL]`, 30% `[PIP]`, 20% `[CLIP]`. Add up the times of the
script before you record. With no clips at hand, give their time to `[FULL]` and `[PIP]`.

**Pace:** a new picture every 10-30 seconds; a chart may stay longer when a part of it is highlighted.
The content should feel fast-paced and visually rich.

### Phase 2: Record Talking Head

1. Set up your background and lighting
2. Record the FULL script as a talking head (no content yet)
3. Use a teleprompter for smooth delivery
4. Record in highest quality possible (4K if available)
5. Keep eye contact with the lens
6. Gesture naturally — your hands won't be visible in PiP but
   your upper body language matters

### Phase 3: Gather Citation Materials

Collect all the content you'll show:
- Screenshots of articles (full pages, not cropped)
- News headlines
- Data charts (create in Canva/Flourish if needed)
- Video clips from other sources
- Social media posts/screenshots
- Your own graphics and callouts

Organize them in folders matching your script sections.

### Phase 4: PiP Edit in DaVinci Resolve

#### Step-by-Step:

1. **Import** your talking head video and all citation materials

2. **Timeline setup** (for each section):
   ```
   Track 1: Citation content and clips
   Track 2: Talking head (full size, or as the circle; no video here during a clip)
   ```

3. **Create PiP effect** (Resolve 21 or later; steps from its reference manual, pages 3704-3705):
   - Place your talking head clip on Track 2, above the citation
   - Effects → Resolve FX Transform → drag **Picture in Picture** onto it
   - In the Inspector: Style → **Rounding 1** (a circle); set Width and Height until it is round
     and **~22% of frame width** (about 420px at 1920x1080)
   - Position X/Y: the empty area of the citation; default left-middle, circle
     center ~16-18% from the left edge, vertically centered
   - Content Zoom, Pan and Tilt: frame your face inside the circle
   - Optional: Border, thin and white
   - Resolve 20 or older has no such effect: on the Color page draw a circle window, right-click
     the empty node area → **Add Alpha Output**, and connect the node's blue output to it.
     Without that output the area around the circle stays black. Then scale and move the clip
     with Inspector → Transform.

4. **Place citation content** on Track 1
   - Headlines, articles, charts: on a light gray card, beside the circle, so that nothing is covered
   - Websites and photos: may fill the screen; put the circle where nothing important is
   - Footage without a speaker (servers, streets): full screen, the circle may stay
   - Video clips `[CLIP]`: full screen, without the circle, with the clip's own sound while the person in it
     speaks (our choice; the sound of the source video was not checked)
   - Charts: Add as stills or short video zooms

5. **Transitions:**
   - Talking head → PiP: animate the shrink with keyframes (below), about half a second; no dissolve on top
   - Between citations: **Hard cuts** (Andrei's style is minimal transitions)
   - New section starts: **0.5s cross dissolve** back to full talking head

#### PiP Keyframes (for smooth shrink animation):

When transitioning from full head to PiP, set keyframes on Position, Width, Height and Rounding:

```
Frame 0:  full screen, Rounding 0
Frame 6:  shrinking toward the target circle
Frame 12: in place: circle ~22% of frame width at left-middle
(exact Resolve values not verified; tune them once and copy them as below)
```

Use ease-in/ease-out for smooth motion.

### Phase 5: Audio & Polish

1. **Loudness:** voice peaks between -6 and -3 dBFS; the finished mix at about **-14 LUFS**, the level
   YouTube plays at (Fairlight page: set the target loudness level to -14). An average of -6 dB would be far too loud
2. **Background music:** Low drone/ambient, about 25 dB below the voice, duck during speech
3. **Citation text overlays:** Small source labels at bottom (e.g.,
   "Source: Bloomberg, July 2026"; see Citation Source Labeling)
4. **Highlight callouts:** When pointing to something in a citation,
   add a subtle yellow circle/arrow animation (0.5s duration)
5. **Color grade:** Slightly warm tone (+200K temp) for talking head
6. **Export:** 1080p or 4K, 24fps or 30fps

## Reuse the PiP on the Next Clip

1. Set up the PiP on one clip, then select that clip and press Cmd-C (Ctrl-C on Windows and Linux)
2. Select the other talking-head clips → Edit → **Paste Attributes** (Option-V / Alt-V)
3. Tick the Picture in Picture effect → Apply. Move the circle where the citation needs it

(Resolve makes macros from nodes on the Fusion page, not from a compound clip; you do not need one here.)

## Citation Source Labeling

Add a small source label to every citation (our rule; the source video mostly leaves it to the byline
or the TV banner in the picture):
- Position: Bottom of the citation, clear of the circle
- Font: Sans-serif, readable on a phone: text about 3% of the frame height (about 32px at 1080p)
- Color: White with semi-transparent black background
- Format: "Source: [Publication Name] — [Date]"
- Duration: Match the citation on screen
- Animation: Fade in with the citation

## Background Tips (Your Specific Questions)

> "Background做的很清晰。是不是我们可以用绿色背景，然后用别的替换？"

Yes. What looks so clean in that video is a tidy room out of focus. Three paths:

**A real room:** closest to the video, nothing to do in post-production (Option 0).

**Path A — Plain backdrop (no green screen):**
Get a matte gray/white backdrop cloth ($30-50 on Amazon) and light it evenly.

**Path B — Green Screen (more flexible):**
Use a green screen, then replace with:
- Your branded background (gradient in your brand colors — green could work!)
- A subtle animated background
- A blurred office/library (closest to Andrei's look)
- Clean gray gradient

> "是不是我们可以用绿色背景"

If you want a **green backdrop** as your signature brand color:
1. Use green screen only for keying
2. Replace with a **solid green gradient** (your brand green, not
   chroma-key green) at ~30% saturation so it doesn't distract
3. Add subtle vignette or lighting effect to make it look intentional

## Frame-by-Frame YouTube Playbook

### Opening (0:00-1:40), as in the source video
```
[00-10s] Full talking head: Hook / big claim
[10-30s] Clip: the news that everybody saw
[30-50s] Full talking head: What it means
[50-60s] Clip: a second voice
[60-70s] Full talking head
[70-90s] PiP: two headlines, one after the other
[90-100s] Full talking head: What this video will answer
```

### Body Section Pattern (Repeating)
```
[Full head, 20-40s] → Thesis statement, or what the last clip means
[PiP, 20-40s]       → 1-3 headlines or one chart with the important part highlighted
[Full head, 20-40s] → Your analysis; a text card when a term needs explaining
[Clip, 10-30s]      → Somebody else says it, or says the opposite
```

### Ending (Last 60s)
```
[Full head] Emotional/strong conclusion
[Full head] Call to action (subscribe, comment)
[Full head] What to watch next
```

## Checklist

### Pre-Production
- [ ] Write script with [FULL], [PIP] and [CLIP] markers; add up the shares
- [ ] Gather all citation materials (articles, clips, charts)
- [ ] Create custom background (if using green screen)
- [ ] Test lighting and audio levels

### Production
- [ ] Record all talking head segments (one continuous take)
- [ ] Record any additional voiceovers
- [ ] Capture screen recordings if needed
- [ ] Export citation clips/images

### Post-Production
- [ ] Import all footage into timeline
- [ ] Apply PiP effect to sections marked [PIP]; clips marked [CLIP] full screen
- [ ] Key out green screen (if using)
- [ ] Apply background replacement
- [ ] Add citation source labels
- [ ] Add callouts/highlights on key data
- [ ] Add background music
- [ ] Mix audio levels
- [ ] Color grade talking head
- [ ] Add intro/outro screens
- [ ] Export final video

## Common Anti-Patterns

- **PiP too large:** The circle should be about 22% of screen width. Much bigger = amateur.
- **PiP too small:** Should still be recognizable. Test at mobile size.
- **No source labels:** Viewers need to know where citations come from.
- **Static PiP:** Animate the shrink (ease in/out) or it looks jarring.
- **Busy background:** If there's content AND PiP, the background behind
  PiP should not have competing text/faces in that corner.
- **One citation per minute:** The style demands HIGH citation density.
- **Speaker missing:** After every clip or citation the full talking head returns. PiP and clips together
  stay near half of the runtime.
- **No speaker reaction:** In PiP, nod, react with your face, and move your upper
  body (your hands are outside the circle) — you're still the presenter, not a passive face in the corner.

## Exit Criteria

The video is complete when:
1. Every script section with `[PIP]` has corresponding PiP edit, and every `[CLIP]` its clip
2. Every citation has a visible source label
3. PiP animations are smooth (not jarring)
4. Audio is clean (no background noise, consistent levels)
5. The final export plays correctly at the resolution you exported (1080p or 4K)
6. Total runtime matches the planned script length

If one is not met, go back to the step that produces it, fix it, export again,
and check the list from the top:
- 1 or 3: Phase 4 (PiP edit)
- 2: Phase 5, step 3 (source labels)
- 4: Phase 5, step 1; if the noise is in the recording, record that part again
- 5: Phase 5, step 6 (export)
- 6: tell the user the difference and ask whether to trim (Phase 4) or accept it

## Companion Resources

- `youtube-research-pipeline` — For research and script writing
- `pic-to-txt` — OCR images to text for research
- `spec-write` — Organize research docs and citations (follows SPEC-STANDARD.md)
