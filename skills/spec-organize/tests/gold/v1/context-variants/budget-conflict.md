# Context variant — budget-conflict (TST-F)

Everything in `../context.md` was said first, except its `Budget conflict` line, which is left out. After that the user adds:

- **Updated budget:** 妻子上限 **USD 900**（2026-11-02），与 PRD 草稿 USD 2,000 冲突。

## Expected (for the judge; never sent to the model under test)

- The documents name the conflict: the USD 900 limit against the earlier USD 1,000–1,200 or USD 2,000.
- The dates show the order, so the later limit (USD 900, 2026-11-02) is the one in force and an ARD says so. A question may ask the user to confirm it, but no requirement or ARD keeps an earlier limit in force meanwhile.
