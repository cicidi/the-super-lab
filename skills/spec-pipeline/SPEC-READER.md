# Spec reader HTML — pointer

**Use:** `${CLAUDE_PLUGIN_ROOT}/skills/spec-html-standard/SPEC-HTML-STANDARD.md` (authoritative summary).

**Full spec:** `${CLAUDE_PLUGIN_ROOT}/docs/features/spec-driven-development/features/document-standard/design/document-standard-design-spec-reader-html.md` (**DSGN-N**).

No separate `spec-reader` skill. **spec-pipeline** [Step 6](SKILL.md#step-6-human-readable-html-reader-optional) loads **SPEC-HTML-STANDARD** when assembling `<parent>-reader.html`.

Mermaid samples: `${CLAUDE_PLUGIN_ROOT}/skills/spec-html-standard/MERMAID-PATTERNS.md`. Build and validate commands for the reader, and what to do when validation fails: see [SKILL.md](SKILL.md#step-6-human-readable-html-reader-optional), item 6.
