# spec-pipeline — recap template (copy to chat or state notes)

```markdown
## SDD recap — <feature-slug>

**Phase:** Create | Map | Converge | Downstream  
**Progress:** map issue or parent ticket in the tracker, plus its latest `## Handoff` comment (ARD-CT)

### Last actions
- 

### Open items
- 

### Mechanical check (required after a document was created, moved or merged, PIPE-G; optional otherwise)
`python3 "${CLAUDE_PLUGIN_ROOT}/tools/run_spec_checks.py" docs/features/<f>/` → paste finding count  
Or: `python3 "${CLAUDE_PLUGIN_ROOT}/tools/run_spec_checks.py" --summary docs/features/<f>/` → number only  
Full harness (this repo): `skills/spec-organize/tests/run_mechanical.sh`

### Next skill (see INTEGRATIONS.md)
| Step | Skill |
|------|-------|
| … | … |
```

Keep recap **out of git** unless user asks to append to `raw/state/`.
