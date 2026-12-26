---
feature: devil-advocate
type: decision-history
state: draft
health: active
owner: cicidi
last_verified: 2026-12-26
---

# devil-advocate — 决策记录

本篇只记 `devil-advocate` 这个 skill 自己的决定。2026-06-11 的旧决策记在 [skill-factory 的 decision-history](../../../decision-history/skill-factory-decision-history.md) 第 0116 到 0120 条。
需求见 [PRD](../prd/devil-advocate-prd.md)，设计见 [design](../design/devil-advocate-design.md)。

## Decision Log

| ID | Date | Decision |
|---|---|---|
| ARD-B | 2026-12-26 | 恢复时改六处：对象扩大、输出位置、影响小的不辩、投票方式写清、只报告不改、无人在场不提问 |
| ARD-A | 2026-12-26 | 恢复成单独的 skill，有自己的 spec；辩论方式照 2026-06-11 的原版 |

## Evidence Appendix

<a id="ard-b"></a>

### ARD-B

这六处是 agent 定的，用户没有逐条确认，可以改。

- **对象扩大到计划和结论。** 原版只审 spec、设计和提案。spec-review 写明不判断研究结论对不对，别的 skill 也没有接，这是恢复它最有用的地方。
- **输出写到 `raw/review/`。** 原版写到 `docs/devil-advocate/`，是用户当时指定的（第 0117 条）。现在的文档标准把审查记录统一放在 feature 的 `raw/review/`，不提交；`spec-organize` 会把 `docs/devil-advocate/` 当成放错的目录。
- **影响小的意见不辩。** 依据是用户对合并后的 skill 说的「不要钻牛角尖」（`skills/spec-review/SKILL.md` 的 Sources）。
- **投票方式写清。** 原版一处写每个问题派一个投票 agent，一处写多数决，对不上。按第 0119 条定为三个 agent，每个都对所有未决的问题投票。
- **只报告不改。** 原版没有写。照 spec-review 的做法。
- **无人在场时不提问。** 原版没有写。对象不清楚就交回，不替用户挑；和 research 的规则一致。

被否决的方案：原样恢复，一个字不改（输出目录会被 spec 检查当成错误，投票规则自相矛盾）；最多三轮（用户当初定的是五轮，没有理由改）。

<a id="ard-a"></a>

### ARD-A

**原因。** 用户 2026-12-26 的原话是「把devil-advoocate 弄回來. 但是一個skill 還有他的spec」。
这之前 agent 查到：2026-08-02 它和 contrarian-review、work-review 合并成 doc-review（现在的 spec-review，[skill-factory 的 ARD-A](../../../decision-history/skill-factory-decision-history.md#ard-a)）。合并后没有专门的正方，也没有投票；裁决由主 agent 做。

**和 spec-review 怎么分。** 用户说 devil's advocate、唱反调或杠精时用本 skill；要按 spec 标准审查，或验收做完的工作，用 spec-review。spec-review 的触发词里去掉了这几个词，免得两个 skill 抢同一句话。它自己的 Full Adversarial Review 不变。

**被否决的方案。** 把辩论做成 research 的一个步骤：这是 agent 的建议，用户选了单独的 skill。

**出处。** 会话 24324874（2026-12-26）；tracker cicidi/agent-job-tracker #130。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-12-26 | 初版 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
