# Work Completion Review

The second branch of [spec-review](SKILL.md): check finished work against its acceptance criteria.

The result is a signed acceptance report, or a rejection with specific action items. Both files go into `docs/features/<f>/raw/review/`, are never committed, and do not go through the script that finishes a design review.

## Phase 1: Collect

When the user did not say which work or which documents to check, ask that first. Read the PRD, design, spec and implementation plan the user gives. Search the related GitHub issues by topic (not when the offline setting of `${CLAUDE_PLUGIN_ROOT}/CONVENTIONS.md`, Offline, is on). Read the git log since the base branch, and the existing tests. Then write `YYYY-MM-DD-spec-review-<topic>-acceptance.md` with three sections:

- **Acceptance Criteria**, derived from the source documents. Each has a source (document and line), a priority (MUST, SHOULD or NICE) and what "done" means.
- **Test Plan**: concrete scenarios, each with a type (E2E, unit, integration or manual), steps and the expected behavior. Say what to test, not how to implement it.
- **Regression Guard**: existing features that must not break, each with the test command that verifies it.

## Phase 2: Verify

Carry out the test plan. Really run the tests; reading the code is not enough.

1. Run the existing test suite and record how many tests pass and fail.
2. E2E scenarios: write Playwright scripts from the steps, start the dev server, run them, and take a screenshot of each failure.
3. API scenarios: call the endpoints with curl or httpie and check the responses.
4. Manual scenarios: walk the code paths and check the logic.
5. Compare the git diff with the acceptance criteria: every changed file should trace to a criterion.
6. Look for debug code, hardcoded secrets and stray `console.log`.

## Phase 3: Sign off

Write `YYYY-MM-DD-spec-review-<topic>-report.md`. "Looks good" is no acceptance.

- **REJECTED** when any MUST criterion is FAIL or MISSING: a table of the failed criteria (#, criterion, status, reason, fix target) and the action items for the implementer.
- **ACCEPTED** when all MUST criteria pass; a SHOULD or NICE criterion that fails does not reject the work (ARD-DK). A table of the signed criteria (#, criterion, PASS, evidence as file:line and test result), and a table of every SHOULD or NICE criterion that is FAIL or MISSING, with the reason. Append `[SIGNED]` to each passed criterion in the acceptance file.
