---
feature: spec-write
type: decision-history
state: draft
health: active
owner: cicidi
last_verified: 2026-12-27
---

# spec-write — 决策记录

本篇只记 `spec-write` 这个 skill 自己的决定。别处定下、它照着做的决定不重复写，最后一张表写明记在哪里。
需求见 [PRD](../prd/spec-write-prd.md)，设计见 [design](../design/spec-write-design.md)。

## Decision Log

| ID | Date | Decision |
|---|---|---|
| ARD-B | 2026-12-27 | 新写的 spec 文字要过一遍 humanizer：中文用 `humanizer-zh`，英文用 `humanizer` |
| ARD-A | 2026-12-26 | `spec-write` 的 spec 单独成篇，放在 skill-factory 下；SDD 的 skill 契约只留链接 |

## Evidence Appendix

<a id="ard-b"></a>

### ARD-B

**原因。** 用户先在一篇文档的副本上试过 `humanizer-zh`，2026-12-27 决定两个都要（会话 c6dbb676）：「huamnizer -zh 和humanizer 英文版都要」。

**范围。** 只管新写的文字。用户 2026-12-26 说过「不要大规模改」，所以旧文档不为这条决定重写。

**和 `humanizer` 的冲突。** 它允许编辑的人补上自己知道的事实，而 spec 里每个事实都要有出处。所以由 spec-write 调用时不许加事实，那个 skill 的说明也写了这一点。
**后来的修改。** 2026-12-27：`humanizer` 自己也不许加事实了（humanizer 的 ARD-A），这个冲突已消失；spec-write 的规则不变。

**没有选的做法。** 只接中文版：spec 里也有英文句子。写成提交前必过的检查：措辞好不好，脚本判断不了。

**Depends on:** spec-driven-development/ARD-DY

**Dependency review:** spec-driven-development/ARD-DY 2026-12-27 keep: 措辞检查只管文字，和流程图画不画全无关。用户 2026-12-27 同意（会话 c6dbb676）。

**Dependency review:** spec-driven-development/ARD-DY 2026-12-27 keep: ARD-EF 只是把 ARD-DY 的「放链接」改成「引用它」，措辞检查这一条不受影响（agent 判的）

**Dependency review:** spec-driven-development/ARD-DY 2026-12-27 keep: SDD 的 ARD-EH 只给不能省的内容加了一项，做完的条目和它的标记；措辞检查这一条不受影响（agent 判的）

<a id="ard-a"></a>

### ARD-A

**原因。** 用户 2026-12-25 在会话 bec6e8cd 里要求「每一个skill单独一个spec」。这之前 spec-write、spec-review 和 spec-organize 共用 SDD 的一篇契约。用户随后同意了整张整理方案（[skill-factory 的 ARD-M](../../../decision-history/skill-factory-decision-history.md#ard-m)）。

**没有变的。** skill 的行为没有变，流程图原样搬来。它仍然是 SDD 交付的 skill。

**代价。** SDD 的规则要改到这个 skill 的行为时，两个 feature 的文档都要改。

## 别处定下的决定

| 哪一件事 | 记在哪里 |
|---|---|
| 入口 skill 有哪几个 | [SDD 的 ARD-AJ](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-aj) |
| 做 spec 的事从哪里开始，提交前谁调用 spec-review | [SDD 的 ARD-EI](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-ei) |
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
| 0.2.0 | 2026-12-27 | 加 ARD-B：新写的文字过一遍 humanizer |
| 0.2.1 | 2026-12-27 | ARD-B：SDD 的 ARD-DY 改过，复核后保留 |
| 0.2.2 | 2026-12-27 | 注明和 `humanizer` 的冲突已消失 |
| 0.2.3 | 2026-12-27 | ARD-B：SDD 的 ARD-DY 加了一句「后来的修改」（SDD 的 ARD-EH），复核后保留（agent 判的） |
| 0.3.0 | 2026-12-27 | 「别处定下的决定」加一行：SDD 的 ARD-EI（做 spec 的事从 spec-write 开始） |
