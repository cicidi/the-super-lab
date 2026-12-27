---
feature: devil-advocate
type: prd
state: draft
health: active
owner: cicidi
last_verified: 2026-12-26
---

# devil-advocate — 需求

本篇写 `devil-advocate` 这个 skill 要做到什么。skill 指一个带 `SKILL.md` 文件的文件夹，它告诉 AI agent 怎么做一类事。
实现见 [design](../design/devil-advocate-design.md)，决策见 [decision-history](../decision-history/devil-advocate-decision-history.md)。

## Overview

一个只看不改的 skill：让反方、正方、裁判三个 agent 就一份文档、一个计划或一个调查结论辩论，看它站不站得住。
它 2026-06-11 建成，2026-08-02 并进后来的 spec-review，2026-12-26 用户要求恢复成单独的 skill（[ARD-A](../decision-history/devil-advocate-decision-history.md#ard-a)）。

## Goals and Success Metrics

目标：在照着一个结论动手之前，先有人认真反对它，也有人认真替它辩护。
成功指标：报告里每一条被接受的反对意见都有证据；每一条反对意见都有回答和裁决，或者写明没有定论。

## User Stories

- 作为用户，我想让一个调查结论先被反方攻击一遍，这样我不会照着一个错的结论动手。
- 作为用户，我想看到正方的回答，这样我知道哪些反对意见其实不成立。
- 作为用户，我想只看一份短报告，要细节时再去看辩论全文。

## Functional Requirements

**PRD-A 三个角色。** 每一轮有反方、正方、裁判，各由一个新的 agent 担任，由主 agent 统筹（旧决策 0116）。

**PRD-B 对象不只是 spec。** 可以是文档、计划、方案推荐、查资料的结论或根因判断（agent 定，[ARD-B](../decision-history/devil-advocate-decision-history.md#ard-b)）。

**PRD-C 每条意见带证据。** 反方的每一条意见都写明主张、证据和影响大小；没有证据的意见由裁判驳回。

**PRD-D 正方逐条回答。** 每一条要么接受，要么拿证据反驳，不能略过。

**PRD-E 有上限。** 最多五轮。手边没有证据能定的问题不再辩，直接记为没有定论（ARD-C）。五轮后还没定的，由三个 agent 投票，按多数算（旧决策 0119）。

**PRD-F 两份输出。** 一份辩论全文，存三方的原话；一份给人读的报告，用用户的语言写（旧决策 0118：用户问过「有没有discussion.md」；原话和语言是 agent 定的，[ARD-C](../decision-history/devil-advocate-decision-history.md#ard-c)）。

**PRD-G 只报告，不改。** 不改被审的对象，也不改代码；接受哪些意见由用户决定（agent 定，ARD-B）。

**PRD-H 不钻牛角尖。** 影响小的意见只列出来，不辩论（agent 定，ARD-B；依据是用户在合并后的 skill 上提的「不要钻牛角尖」）。

**PRD-I 内部信息不外传。** 上网找证据时，查询里不带内部的 ID、主机名、客户数据和代码。

**PRD-J 记下谁反驳谁。** 被审的文件是另一个 session（Claude Code 的一次会话）写的，就在 walter-worker 的数据库里记一笔：这个 session 反驳那个 session。记不成也照样辩论（tracker cicidi/agent-job-tracker #147，[ARD-D](../decision-history/devil-advocate-decision-history.md#ard-d)）。

## Out of Scope

- 按 spec 标准审查文档、验收做完的工作：用 spec-review。
- 代码审查：用 matt-code-review。
- 查出一个结论：用 research。本 skill 只挑战已经有的结论。

## Resources Needed

- 限制：最多五轮；每一轮要开三个 agent，投票再开三个，所以一次最多十八个。
- 偏好：只在用户点名时用，平常不自动跑。
- 时间：not apply，用户没有给期限。
- 资源：被审的对象，和它引用的证据。
- 工具：能派出子 agent 的环境；能上网时用网页搜索。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-12-26 | 初版：由 2026-08-02 删除前的 `SKILL.md`（`60864247` 的前一个提交）和旧决策 0116 到 0120 整理，加上恢复时改的几处 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-27 | PRD-E、PRD-F：没有证据能定的不再辩；全文存原话，报告用用户的语言（ARD-C） |
| 0.2.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.3.0 | 2026-12-27 | 新增 PRD-J：记下哪个 session 反驳哪个 session（ARD-D） |
