---
feature: spec-write
type: decision-history
state: draft
health: active
owner: cicidi
last_verified: 2026-12-26
---

# spec-write — 决策记录

本篇只记 `spec-write` 这个 skill 自己的决定。别处定下、它照着做的决定不重复写，最后一张表写明记在哪里。
需求见 [PRD](../prd/spec-write-prd.md)，设计见 [design](../design/spec-write-design.md)。

## Decision Log

| ID | Date | Decision |
|---|---|---|
| ARD-A | 2026-12-26 | `spec-write` 的 spec 单独成篇，放在 skill-factory 下；SDD 的 skill 契约只留链接 |

## Evidence Appendix

<a id="ard-a"></a>

### ARD-A

**原因。** 用户 2026-12-25 在会话 bec6e8cd 里要求「每一个skill单独一个spec」。这之前 spec-write、spec-review 和 spec-organize 共用 SDD 的一篇契约。用户随后同意了整张整理方案（[skill-factory 的 ARD-M](../../../decision-history/skill-factory-decision-history.md#ard-m)）。

**没有变的。** skill 的行为没有变，流程图原样搬来。它仍然是 SDD 交付的 skill。

**代价。** SDD 的规则要改到这个 skill 的行为时，两个 feature 的文档都要改。

## 别处定下的决定

| 哪一件事 | 记在哪里 |
|---|---|
| 入口 skill 有哪几个 | [SDD 的 ARD-AJ](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-aj) |
| 动笔前先找地图或工单，提交说明要带哪两行 | [SDD 的 ARD-CQ](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-cq) |
| 进度和交接记在哪里 | [SDD 的 ARD-CT](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-ct) |
| 单次修改的上限管什么、不管什么 | [SDD 的 ARD-CE](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-ce) |
| 改完以后网页怎么办 | [SDD 的 ARD-CF](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-cf) |
| 研究类题目怎么写 | [SDD 的 ARD-CM](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-cm) |
| 一条新决定只改旧决定的一两句时怎么写 | [SDD 的 ARD-CR](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-cr) |
| 只改进度标记的提交要不要审查 | [SDD 的 ARD-DE](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-de) |
| Change Log 的三段版本号 | [SDD 的 ARD-DN](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-dn) |
| 决定之间的依赖和依赖复核 | [SDD 的 ARD-DO](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-do) |

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-12-26 | 初版 |
| — | 2026-12-26 | 「别处定下的决定」加两行：SDD 的 ARD-DN、ARD-DO |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
