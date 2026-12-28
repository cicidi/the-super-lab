---
feature: spec-write
type: prd
state: draft
health: active
owner: cicidi
last_verified: 2026-12-27
---

# spec-write — 需求

本篇写 `spec-write` 这个 skill 要做到什么。skill 指一个带 `SKILL.md` 文件的文件夹，它告诉 AI agent 怎么做一类事。
本篇的内容来自 [SDD 的 skill 契约](../../../../spec-driven-development/design/spec-driven-development-design-skill-contracts.md)和 SDD 已有的决定；只有 PRD-G 和 PRD-H 是后来新加的需求。整理成单独一份 spec 是 2026-12-26 做的（[ARD-A](../decision-history/spec-write-decision-history.md#ard-a)）。
实现见 [design](../design/spec-write-design.md)，决策见 [decision-history](../decision-history/spec-write-decision-history.md)。
SDD 指 spec-driven-development 这个 feature，本仓库先写 spec 再写代码的那套做法；术语见 [SDD 的术语表](../../../../spec-driven-development/design/spec-driven-development-design.md#glossary)。

## Overview

做 spec 的事从这个 skill 开始：它先告诉用户现在在哪一步（PRD-H）。
一个 skill 负责所有要提交的 spec 文档：先找到这件工作记在 tracker 的哪里，读三份标准文件，再判断新建哪篇或改哪几篇，然后小步修改。
它是 SDD 交付的 skill，服务于 SDD 的 [PRD](../../../../spec-driven-development/prd/spec-driven-development-prd.md)。

## Goals and Success Metrics

目标：作为写 spec 的人，我想让 agent 按同一套标准写，这样每篇文档的位置、章节和编号都一样。
成功指标：由 SDD 的 [test-plan](../../../../spec-driven-development/test-plan/spec-driven-development-test-plan.md) 规定，本篇不另立。

## User Stories

- 作为写 spec 的人，我想让 agent 按同一套标准写，这样每篇文档的位置、章节和编号都一样。
- 作为审查的人，我想让每处修改都很小，这样我能一处一处看。
- 作为维护者，我想在提交之前知道网页过期了，这样提交的网页和 markdown 一致。

## Functional Requirements

**PRD-A 唯一的写入口。** 要提交的 spec 文档，内容由 spec-write 写。做 spec 的事从它开始（PRD-H）；spec-review 仍可单独叫（[SDD 的 ARD-AJ](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-aj)、[ARD-EI](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-ei)）。有两个例外：implement 和 auto-tdd 可以写任务状态和测试结果这两种标记（[SDD 的 ARD-CY](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-cy)）；spec-organize 可以直接修格式问题（[SDD 的 ARD-BV](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-bv)）。

**PRD-B 先找记录再动笔。** 动笔之前先找到这件工作在 tracker 上的地图或工单（[SDD 的 ARD-CQ](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-cq)、[SDD 的 ARD-CT](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-ct)）。

**PRD-C 每次修改都很小。** 改已有文件时，一次不超过 10 行，也不超过 200 个字符；新建文件不受限（SDD 的 PRD-C；[SDD 的 ARD-CE](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-ce)）。

**PRD-D 网页跟上 markdown。** 改完告诉用户哪些网页过期了，提交之前必须重建（[SDD 的 ARD-CF](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-cf)）。

**PRD-E 正文带四个例子。** `SKILL.md` 里有盖 shed、北京旅游、数学题、股票四个例子（SDD 的 PRD-Q）。

**PRD-F 研究类题目。** 研究类的题目用研究类的文档类型来写（[SDD 的 ARD-CM](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-cm)、[SDD 的 ARD-CO](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-co)）。

**PRD-G 新写的文字读起来自然。** 新写的正文要去掉空话、套话和重复，读起来不像 AI 写的，意思不能变。旧文字不为这一条重写（[ARD-B](../decision-history/spec-write-decision-history.md#ard-b)）。

**PRD-H 从这里开始。** 做 spec 的事，用户不用先知道别的 SDD skill：叫 spec-write，它先说明现在在哪一步、这次做什么、做完以后是什么，然后接着做。提交前用户同意审查，或者用户自己要求审查，就由它调用 spec-review（[SDD 的 ARD-EI](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-ei)）。

## Out of Scope

<a id="ref-uye"></a>

审查 spec 是 spec-review 的事。拆分已有的材料是 spec-ingest 的事。收集资料和质疑结论是 research 的事。

## Resources Needed

- 限制：UNKNOWN，SDD 的文档没有写。
- 偏好：UNKNOWN，SDD 的文档没有写。
- 时间：UNKNOWN，SDD 的文档没有写。
- 资源：三份标准文件，在 `skills/spec-organize/` 和 `skills/spec-html-standard/` 下。
- 工具：Python 3，用来运行 `tools/` 下的检查脚本；`gh`，用来读写 tracker。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-12-26 | 初版：从 SDD 的 skill 契约和决定整理出来 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-27 | 加 PRD-G：新写的文字读起来自然 |
| 0.2.1 | 2026-12-27 | Out of Scope 那一段加上锚点 [REF-UYE](#ref-uye)，design 的 Out of Scope 改成引用它（SDD 的 ARD-EF） |
| 0.3.0 | 2026-12-27 | 加 PRD-H：做 spec 的事从这里开始，提交前由它调用 spec-review（SDD 的 ARD-EI）；PRD-A 的「入口 skill 只有它和 spec-review」一句跟着改。新写的一条超过 200 字符，按例外做（ARD-ED；这次改动是用户要求的） |
