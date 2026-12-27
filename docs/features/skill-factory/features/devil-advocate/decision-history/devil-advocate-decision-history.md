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
| ARD-D | 2026-12-27 | 审一个文件时，用 walter-worker 的命令记下这个 session 反驳写文件的 session；`spec-review` 不记（agent 推荐） |
| ARD-C | 2026-12-27 | 每个 agent 自己把原话写进全文；对象只是用户说的话；手边没有证据能定的问题不再辩（agent 推荐） |
| ARD-B | 2026-12-26 | 恢复时改六处：对象扩大、输出位置、影响小的不辩、投票方式写清、只报告不改、无人在场不提问 |
| ARD-A | 2026-12-26 | 恢复成单独的 skill，有自己的 spec；辩论方式照 2026-06-11 的原版 |

## Evidence Appendix

<a id="ard-d"></a>

### ARD-D

**原因。** 用户 2026-12-26 要求数据库记下 session 之间的三种关系：父子、兄妹、对抗（tracker cicidi/agent-job-tracker #147）。前两种能从记录里算出来，对抗不能靠猜，要由发起辩论的 skill 写下。

**为什么由命令查作者。** skill 只知道被审的文件，不知道是哪个 session 写的。walter-worker 的数据库记着每次写文件的 session，所以让命令去查。

**为什么 `spec-review` 不记。** 它按标准检查文档，不是反驳另一个 session 的主张。这一条是 agent 定的，用户还没有确认。

**被否决的方案。** 把反方、正方、裁判之间记成对抗：它们是一个 session 里的子 agent，不是 session。

**Depends on:** ARD-A

<a id="ard-c"></a>

### ARD-C

理由：2026-12-27 用小模型盲测四次，其中三次有辩论。一次的全文只有开头，三方的话一句都没有；另一次的全文是主 agent 缩写的。裁判拿到的也是主 agent 的转述。
所以改成每个 agent 自己把原话追加到全文，下一个 agent 直接读全文，主 agent 只核对有没有写进去。
同一批测试里，用户在对话里说了一句结论，主 agent 却拿仓库里一份同题的文档当对象，多审了两条用户没说过的主张。
还有一个问题被暂缓后没有进下一轮，因为仓库里没有能定它的证据。再辩四轮要多开十二个 agent，也不会有新证据，所以直接记为没有定论，写明要什么才能定。
改完后又有一次，主 agent 加载了 skill，却觉得答案明显，自己下了结论，没有派三方。所以写明用户要求了就要辩。
报告用用户的语言写，路径写绝对路径，也是这次加的。
被否决的方案：由主 agent 逐字抄进全文（小模型会缩写，这正是测出来的问题）；没有证据的问题也辩满五轮。
出处：定时巡检第 39 轮（2026-12-27）的测试；agent 定的，用户还没有确认。

**Depends on:** ARD-A, ARD-B

<a id="ard-b"></a>

### ARD-B

这六处是 agent 定的，用户没有逐条确认，可以改。

- **对象扩大到计划和结论。** 原版只审 spec、设计和提案。spec-review 写明不判断研究结论对不对，别的 skill 也没有接，这是恢复它最有用的地方。
- **输出写到 `raw/review/`。** 原版写到 `docs/devil-advocate/`，是用户当时指定的（第 0117 条）。现在的文档标准把审查记录统一放在 feature 的 `raw/review/`，不提交；`spec-organize` 会把 `docs/devil-advocate/` 当成放错的目录。
- **影响小的意见不辩。** 依据是用户对合并后的 skill 说的「不要钻牛角尖」（`skills/spec-review/SKILL.md` 的 Sources）。
- **投票方式写清。** 原版有一处写每个问题派一个投票 agent，另一处写多数决，两处对不上。按第 0119 条定为三个 agent，每个都对所有未决的问题投票。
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
| 0.2.0 | 2026-12-27 | 新增 ARD-C：全文由各 agent 自己写、对象只是用户说的话、没有证据能定的问题不再辩 |
| 0.2.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.3.0 | 2026-12-27 | 新增 ARD-D：记下哪个 session 反驳哪个 session |
