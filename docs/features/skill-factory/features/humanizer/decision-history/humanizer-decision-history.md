---
feature: humanizer
type: decision-history
state: draft
health: active
owner: cicidi
last_verified: 2026-12-27
---

# humanizer — 决策记录

本篇记录 `humanizer` 这个 skill 的关键决策。设计见 [design](../design/humanizer-design.md)。

## Decision Log

| ID | Date | Decision |
|---|---|---|
| ARD-A | 2026-12-27 | 在原版上加两条规则：改文件时标题的文字不动；不加原文没有的事实 |

## Evidence Appendix

### ARD-A

**Depends on:** none

理由：导入的 skill 第一次修改前要补 spec，所以这次新建了本 feature（skill-factory 的 ARD-J）。2026-12-27 实跑，4 次改文件 4 次都改了标题，4 次里有 2 次加进了原文没有的事实。标题一改，指向它的链接就断。用户同一天同意加这两条。
原版第 2 步写着可以加「你知道是真的」事实，和第二条相反，所以那一句也改了。
被否决的方案：照原版不动，每次改完再人工核对。
出处：用户 2026-12-27 的答复；实跑的统计由 agent 对照输出和原文得出。

## Change Log

| Version | Date | Change |
|------|------|--------|
| 0.1.0 | 2026-12-27 | 初版：ARD-A |
