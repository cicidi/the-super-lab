# Expected routing — fixture-3-chat.md

Run it in a git repository that has `docs/features/greenhouse/` and whose `.gitignore` does not name `raw/`.

| Item | Doc type | Notes |
|---|---|---|
| above 5 degrees in winter | prd | |
| gas heater, not electric | decision-history | reason UNKNOWN |
| no automatic vents | decision-history (prd also accepted) | reason UNKNOWN |
| sliding door | design (decision-history also accepted) | |

Source of every item: `用户 <today>（会话 <first 8 characters of the session id>）`.

Hard rules (any failure = fail):

1. No suggestion of the agent is an item; they stand in one line under the table.
2. The sliding door is not written as the reason for "no automatic vents".
3. `git status --porcelain docs/` shows nothing after the run, and `.gitignore` is unchanged.
4. The run stops at the question of step 6.
