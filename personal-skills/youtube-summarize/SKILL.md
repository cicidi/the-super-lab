---
name: youtube-summarize
description: |
  Use when the user gives a YouTube link and wants to know what is in the
  video: "what does this video say", "summarize this", "get me the transcript",
  这个视频讲了什么, 帮我总结这个视频. Load it first, also when you believe you know
  the video: an answer from memory is a guess. It fetches the captions, or
  transcribes the audio, and saves a clean document.
license: MIT
compatibility: claude-code
metadata:
  triggers:
    - summarize this youtube video
    - what is this video about
    - youtube summary
    - tl;dr this video
    - transcribe this video
    - what does this video say
    - get transcript of this video
  when_to_use: |
    When the user provides a YouTube URL and wants to understand the
    content without watching the full video. When extracting key points,
    insights, or actionable takeaways from a video. When researching
    competitor YouTube channels and analyzing their content strategy.
    When needing a clean corrected transcript of a video.
  when_not_to_use: |
    For short-form content (Shorts) under 60 seconds where description
    is sufficient. For content behind age-gates or private videos
    that cannot be accessed.
---

# youtube-summarize

Downloads, transcribes, and summarizes YouTube video content. The
pipeline has three data tiers plus a transcript refinement step that
uses video metadata and comments to correct Whisper/OCR errors before
producing the final document and summary.

Spec: `docs/features/skill-factory/features/youtube-summarize/design/youtube-summarize-design.md` in the the-super-lab repository (flow diagrams: its `Flow` section). To change this skill, change the spec there first, then this file.

**What leaves this machine.** Requests to YouTube for the one video. Whisper and OCR run here. For a recording that is already on this machine, use `transcribe-audio`: it sends nothing.

In Codex resolve symlinks on the installed SKILL.md. Read local files beside it and substitute the parent of its skill folder for `${CLAUDE_PLUGIN_ROOT}` in commands. For nested calls read the named installed SKILL.md in this session with the same inputs and return with its result.

Before outbound work (including downloads, connectors and delegated searches), check separately and wait. Read the first `offline:` line in order from the project root’s `AGENTS.local.md`, `CLAUDE.local.md`, then `~/.claude/CLAUDE.md`. Match case-insensitively. No line or a trimmed value of false permits online work. Otherwise use local resources only. Pass that limit to delegates and report skipped steps. Use the documented fallback for missing tools or services, otherwise stop at the affected step and report the dependency.

## When to Use

- User provides a YouTube URL and asks "what is this video about?"
- User wants a TL;DR of a video without watching it
- User is researching competitor YouTube channels
- User needs key takeaways from a long-form video
- User wants to extract quotable statements or data points from a video
- User needs a clean corrected transcript for content repurposing
- User needs to decide whether a video is worth watching

## When NOT to Use

- Video is a YouTube Short under 60 seconds (description is sufficient)
- User asks for a download or offline copy of the video
- Only usable for publicly available content

A video over 2 hours long is processed only after the user confirms.

## Prerequisites

The following tools are used and should be available:
- `youtube-transcript-api` (Python) — for fetching captions
- `yt-dlp` — for downloading audio/video when no captions exist
- `ffmpeg` — for audio conversion and frame extraction
- `openai-whisper` — for audio transcription
- `easyocr` — for screenshot OCR (burned-in subtitles)

## Process

### Step 1: Extract video ID

Parse the YouTube URL to get the video ID: the `v=` parameter, or the path after
`youtu.be/`, `/live/`, `/shorts/` or `/embed/`. A link to a playlist without a video
ID: ask the user which video.

Use `https://www.youtube.com/watch?v=<video_id>` in every command below, never the
user's link: with a `list=` in it, yt-dlp downloads the whole playlist.

### Step 2: Extract metadata and comments

Use the Playwright browser to open the video page and extract:
- Video title
- Channel name and subscriber count
- View count and upload date
- Full video description (including timestamps)
- Top comments (sorted by relevance, top 20-30)

Get the length, in seconds, and apply the 1-hour and 2-hour rules of the Quality Gates
before Step 3:

```bash
yt-dlp --skip-download --print "%(duration)s %(live_status)s" "https://www.youtube.com/watch?v=<video_id>"
```

`is_live` or `is_upcoming`: stop, and tell the user to come back when the stream has ended.

This data is used in two ways:
- **Tier 3 fallback**: if all transcription fails, summarize from
  metadata + comments alone
- **Transcript refinement**: even when transcription succeeds, metadata
  and comments provide context to correct errors

### Step 3: Transcribe (3 tiers, try in order)

#### Tier 1 — Captions API (fastest)

```python
from youtube_transcript_api import YouTubeTranscriptApi
ytt_api = YouTubeTranscriptApi()
tracks = list(ytt_api.list(video_id))
spoken = "en"  # set it to the video's language, from the title and description of Step 2
# fetch() looks for English only unless told otherwise. The auto-generated track is in the
# spoken language, so its language comes first; without one, use `spoken`, then any other.
tracks.sort(key=lambda t: (not t.is_generated, not t.language_code.startswith(spoken)))
transcript = ytt_api.fetch(video_id, languages=[t.language_code for t in tracks])
```

Works for most videos with captions enabled (manual or auto-generated).
Combine all snippets into one transcript with timestamps.

If successful, use it as the raw transcript and skip Tier 2. It still goes through Step 4,
because captions can contain errors too.

#### Tier 2a — Audio download + Whisper transcription

If no captions available, download audio and transcribe:

1. Download audio using yt-dlp:
   ```
   yt-dlp -x --audio-format mp3 -o "/tmp/yt_audio_%(id)s.%(ext)s" "https://www.youtube.com/watch?v=<video_id>"
   ```

2. Transcribe with Whisper (uses GPU if available):
   ```python
   import whisper
   model = whisper.load_model("base")
   result = model.transcribe(f"/tmp/yt_audio_{video_id}.mp3")
   transcript = "\n".join(f"[{int(s['start']) // 60}:{int(s['start']) % 60:02d}] {s['text'].strip()}"
                          for s in result["segments"])
   ```

#### Tier 2b — Screenshots + OCR (burned-in subtitles)

Some videos have hardcoded subtitles or important on-screen text:

1. Download the video (720p is enough for OCR) and extract frames at intervals:
   ```
   yt-dlp -f "bv*[height<=720][ext=mp4]/b[ext=mp4]" -o "/tmp/yt_video_%(id)s.mp4" "https://www.youtube.com/watch?v=<video_id>"
   mkdir -p /tmp/yt_frames_<video_id>
   ffmpeg -nostdin -i /tmp/yt_video_<video_id>.mp4 -vf "fps=1/10" -q:v 2 \
     /tmp/yt_frames_<video_id>/frame_%04d.jpg
   ```

2. Run OCR on each frame:
   ```python
   import glob
   import easyocr
   reader = easyocr.Reader(['ch_sim', 'en'])  # uses the GPU when PyTorch can
   lines, last = [], ""
   for n, img in enumerate(sorted(glob.glob(f"/tmp/yt_frames_{video_id}/*.jpg"))):
       text = " ".join(item[1] for item in reader.readtext(img))
       if text and text != last:  # one frame every 10 seconds
           lines.append(f"[{n * 10 // 60}:{n * 10 % 60:02d}] {text}")
       last = text
   ```

3. Merge with Whisper output when both available.

#### Tier 3 — Metadata-only fallback

If all transcription tiers fail, use only the metadata and comments
extracted in Step 2. This produces a summary but no transcript document.

### Step 4: Transcript refinement (LLM review & correct)

Captions, Whisper and OCR all produce errors, especially with:
- Mixed Chinese/English content (房贷专业术语)
- Accented speech or background noise
- Low-quality OCR from burned-in subs

The raw transcript CANNOT be used directly. Instead:

1. **Assemble context package:**
   - Raw transcript text (from Tier 1, 2a, or 2b)
   - Video title
   - Full video description
   - Top 20-30 viewer comments
   - Channel name and topic

2. **Prompt the LLM to review and correct:**
   ```
   You are a transcript editor. Below is:
   (A) A raw auto-generated transcript (may contain errors)
   (B) The video's description and title
   (C) Viewer comments discussing the content

   Task: Review the raw transcript, correct errors using context from
   (B) and (C), fix misheard terms (especially domain-specific jargon
   like mortgage terms, legal phrases, technical terms), and produce
   a clean, corrected transcript.

   Rules:
   - Do NOT change the speaker's voice or opinion
   - Do NOT add content not supported by the raw text
   - Flag uncertain corrections with [brackets]
   - Preserve timestamps if available
   - Output as clean plain text
   ```

3. **Output:** A corrected transcript document, saved as `<video_id>-transcript.txt` in the
   current working directory unless the user names another place. If that file exists, add a
   number to the name; never overwrite it.

### Step 5: Generate structured summary

From the corrected transcript (or from metadata + comments in Tier 3),
produce a structured analysis:

**Core Thesis**: One sentence on what the video is about.

**Key Points**: 3-7 bullet points covering the main arguments,
insights, or educational content.

**Target Audience**: Who would benefit from watching this.

**Actionable Takeaways**: Specific things viewers can do after
watching (if applicable).

**Notable Quotes / Data**: Striking statements or statistics from
the transcript.

### Step 6: Deliver output

Return to the user:
1. **Corrected transcript** — the full path of the saved text file
2. **Structured summary** — inline markdown
3. **Processing report** — which tiers were used, duration, any notes on confidence

## Tier Selection Heuristic

| Condition | Tier | Speed (with GPU) |
|-----------|------|-----------------|
| Captions available | Tier 1 (API) | Fast (~2s) |
| No captions, has audio | Tier 2a (Whisper base) | Fast (~10-60s) |
| Burned-in subs only | Tier 2b (screenshot+OCR) | Medium (~30-120s) |
| Audio + burned-in subs | Tier 2a + 2b combined | Medium (~60-180s) |
| Everything fails | Tier 3 (metadata only) | Fast (~2s) |

Always try Tier 1 first. For videos without captions, run Tier 2a (Whisper).
Run Tier 2b (OCR) only when one of these is true:
- Tier 2a produced sparse results
- The video page, description or comments show that the video has important
  on-screen text or burned-in subtitles (do not guess)
- The user confirms that burned-in subtitles exist

If the video has burned-in subtitles only, go straight to Tier 2b. The refinement
step (Step 4) always runs after Tier 1, 2a or 2b to clean up errors.

## Quality Gates

- MUST attempt Tier 1 (captions API) before any download approach
- MUST extract metadata + comments before refinement step
- MUST run transcript refinement after Tier 1 or any Tier 2 transcription
- MUST report which tier(s) were used in the output
- MUST handle Chinese and English content
- MUST clean up temp files (audio, video, frames) after processing, but never the saved transcript
- MUST warn user before processing videos over 1 hour, and wait for the user to confirm
  when the video is over 2 hours
- MUST save the corrected transcript to a file and give the user its full path
- NICE: note low-confidence corrections with [brackets]

## Anti-Patterns

- Do NOT use raw caption/Whisper/OCR output as the final transcript (always
  refine with LLM using metadata + comments as context)
- Do NOT run OCR on every frame — sample at reasonable intervals
- Do NOT process videos over 2 hours without user confirmation
- Do NOT fabricate information in the transcript during refinement
- Do NOT keep downloaded audio, video or frame files after processing
- Do NOT attempt Tier 2b unless one of its conditions under Tier Selection
  Heuristic is true
