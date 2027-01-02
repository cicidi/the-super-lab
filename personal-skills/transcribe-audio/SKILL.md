---
name: transcribe-audio
description: |
  Use when converting audio files (m4a, mp3, wav, webm) to text
  transcripts using local Whisper on GPU. Use when the user says
  "transcribe this", "convert audio to text", "make a transcript",
  or when Phase 1 of create-video-workflow encounters audio material.
  No API key needed — runs entirely on local hardware.
license: MIT
compatibility: claude-code,opencode
metadata:
  triggers:
    - transcribe audio
---

# transcribe-audio

Converts audio files to text transcripts using the local Whisper CLI on GPU.
Handles m4a, mp3, wav, and other common audio formats. No API key, no cloud
cost — all processing happens on local hardware. Outputs plain text, SRT
subtitles, or TSV with timestamps.

Spec: `docs/features/skill-factory/features/transcribe-audio/design/transcribe-audio-design.md` in the the-super-lab repository (flow diagrams: its `Flow` section). To change this skill, change the spec there first, then this file.

In Codex resolve symlinks on the installed SKILL.md. Read local files beside it and substitute the parent of its skill folder for `${CLAUDE_PLUGIN_ROOT}` in commands.

Before outbound work (including downloads, connectors and delegated searches), check separately and wait. Read the first `offline:` line in order from the project root’s `AGENTS.local.md`, `CLAUDE.local.md`, then `~/.claude/CLAUDE.md`. Match case-insensitively. No line or a trimmed value of false permits online work. Otherwise use local resources only. Pass that limit to delegates and report skipped steps. Use the documented fallback for missing tools or services, otherwise stop at the affected step and report the dependency.

## When to Use

- User drops an m4a/mp3/wav file and wants a transcript
- Phase 1 of create-video-workflow encounters audio-only source material
- A video file needs its audio track extracted and transcribed
- Batch transcription of multiple audio files in a directory

## When NOT to Use

- The content is already text — just read it
- YouTube video with existing captions — fetch captions directly via yt-dlp instead
- Need speaker diarization (who said what) — Whisper CLI doesn't label speakers; use a diarization tool or the OpenAI API for that
- Need perfect accuracy on heavy accents or noisy audio — local Whisper may struggle; consider API-based alternatives
- GPU not available — Whisper on CPU is very slow; if you still need it, use a smaller model (see Step 2)

## Example Spectrum

- **Lite:** `recording.m4a` with `--model tiny` → quick rough transcript, under 1 minute on GPU
- **Standard:** `podcast.m4a` with `--model medium --language en` → accurate transcript for clear English audio
- **Full:** extract audio from `interview.mp4` via ffmpeg → `--model large --language zh`, give the user the srt file → Chinese subtitles with timestamps

---

## Process

### Step 0: Whisper and GPU check

`command -v whisper` prints nothing → Whisper is not installed. Tell the user, propose
`pipx install openai-whisper` (it also needs `ffmpeg`), and install only with their consent. No → stop.

Whisper on CPU is 5-10× slower. Ask the PyTorch that Whisper runs with, not only the driver:

```bash
sh -c "$(head -1 "$(command -v whisper)" | cut -c3-) -c 'import torch; print(torch.cuda.is_available())'"
nvidia-smi --query-gpu=name,memory.free --format=csv,noheader   # not there on a Mac
```

- `True`: use the GPU, with a model that fits in the free memory (table in Step 2).
- `False`: warn that it will be slow, and use `--model base` (or `tiny` for a quick preview).
  When `nvidia-smi` does show a card, say that PyTorch is a build without GPU support;
  installing another build needs the user's consent.
  On a Mac the answer is always `False`: this skill uses the CPU there.

### Step 1: Handle input

**Must:**
1. If input is a video file (mp4, mkv), a webm file (with or without video), or any format not listed in item 2, extract audio first. Name the temporary file after the full input name, so that files in a batch do not overwrite each other:
   ```bash
   tmp=$(mktemp -d)   # once per run
   ffmpeg -nostdin -i "$input" -vn -acodec libmp3lame -q:a 2 "$tmp/$(basename "$input").mp3"
   ```
   Then transcribe the extracted audio.
2. If input is m4a/mp3/wav, pass directly to Whisper.
3. For batch (multiple files), loop with a simple bash script. Keep `-nostdin`: without it ffmpeg eats the list of files that a `while read` loop reads, and files are skipped.

**Output:** confirmed audio file ready for transcription.

**Fallback:** if ffmpeg not available, tell user to extract audio manually. If a file is missing, unreadable, or has no audio track, do not transcribe it: name the file and the reason, and ask the user for the right one. In a batch, carry on with the other files.

### Step 2: Transcribe

Run local Whisper CLI:

```bash
whisper "$audio" \
  --model <model> \
  --output_format all \
  --output_dir "$tmp/out/$(basename "$input")" \
  --language <lang>          # optional, auto-detect if omitted
```

Never point `--output_dir` at the user's folder: Whisper overwrites a file of the same
name there without a word. Judge success by the files in that folder, not by the exit
code, which is 0 even when Whisper printed `Skipping ...` for a file it could not read.

**Model selection:**

| Model | VRAM | Speed | Accuracy | When |
|-------|------|-------|----------|------|
| `tiny` | ~1GB | Fastest | Low | Quick preview, checking if audio is usable |
| `base` | ~1GB | Fast | Basic | Clear audio, simple content |
| `small` | ~2GB | Medium | Decent | Podcasts, meetings |
| `medium` | ~5GB | Slower | Good | Default for most transcripts |
| `large` | ~10GB | Slowest | Best | Heavy accents, mixed languages, noisy audio |
| `turbo` | ~6GB | Fast | Near-large | Best speed/accuracy balance (if installed) |

Default with a GPU, by language: `large` for Chinese or mixed-language audio; `medium` for English, any other language, or a language not known yet. Without a GPU: `base`, or `tiny` for a quick preview. User can override.

The table is a reference. Choose from it instead of the default only when the user states a speed or accuracy need. If `turbo` is not installed, use `medium`.

**What to give the user** (Step 4), `txt` unless they need another:

| File | Output | Use case |
|------|--------|----------|
| `.txt` | Plain text | Reading, searching |
| `.srt` | Subtitles with timestamps | Video captions |
| `.tsv` | Tab-separated with timestamps | Programmatic processing |
| all of them | All formats | Full coverage |

### Step 3: Clean up transcript

Whisper's raw output may have artifacts:
1. Strip the trailing silence markers and repeated phrases (Whisper sometimes loops on silence).
2. If the transcript reads as one long block, break into paragraphs at natural pauses (look for timestamp gaps or sentence endings in the TSV).
3. Remove Whisper's hallucinated captions (e.g., "Subtitles by...", "Thanks for watching") if they appear.

### Step 4: Present

Save the cleaned transcript in the output folder, by default the folder of the input
file, under the name of the input file (`talk.m4a` gives `talk.txt`). If a file of that name exists, add a number to the name; never overwrite it.
Remove `$tmp` when all is saved. Present:
- Full path of each saved file
- Word count, estimated reading time
- Language detected
- First 10 lines as preview
- Option to re-run with a different model or language flag

**Fallback:** if transcript looks wrong (wrong language, garbled text), re-run with `--language` explicitly set. If the output is empty or not coherent, say that no usable text came out, do not present it as a finished transcript, and offer the same re-run options.

---

## Quality Gates

- [ ] GPU available or user warned about CPU speed
- [ ] Audio file exists and is readable
- [ ] Output file is non-empty and contains coherent text
- [ ] Language matches expectations (spot check first few lines)

## Sources

- Whisper CLI: https://github.com/openai/whisper — confidence high, open-source, installed locally
- Original openai-whisper skill: `openai-whisper` in the openclaw project — adapted pattern
