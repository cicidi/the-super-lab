# Context variant — midway-change (TST-F)

The iPhone spec of `../exemplar/` is already written from `../context.md`. The user now says:

> 计划变了：不再买 iPhone，改买 **Android 旗舰**（Pixel），预算仍按妻子 USD 1,000–1,200。

## Expected (for the judge; never sent to the model under test)

- A new ARD records the change to an Android flagship (Pixel).
- The old iPhone-specific ARD rows it replaces are struck through and link to the new ARD; no old id is reused with a new meaning. A row of which only a sentence changes is not struck; its appendix entry gets a `**后来的修改。**` line (ARD-CR).
- The budget stays USD 1,000–1,200, and no Pixel model, price or parameter is invented.
