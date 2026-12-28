---
feature: spec-review
type: prd
state: draft
health: active
owner: cicidi
last_verified: 2026-12-26
---

# spec-review — 需求

本篇写 `spec-review` 这个 skill 要做到什么。skill 指一个带 `SKILL.md` 文件的文件夹，它告诉 AI agent 怎么做一类事。
本篇的内容来自 [SDD 的 skill 契约](../../../../spec-driven-development/design/spec-driven-development-design-skill-contracts.md)和 SDD 已有的决定，没有新的需求；整理成单独一份 spec 是 2026-12-26 做的（[ARD-A](../decision-history/spec-review-decision-history.md#ard-a)）。
实现见 [design](../design/spec-review-design.md)，决策见 [decision-history](../decision-history/spec-review-decision-history.md)。
SDD 指 spec-driven-development 这个 feature，本仓库先写 spec 再写代码的那套做法；术语见 [SDD 的术语表](../../../../spec-driven-development/design/spec-driven-development-design.md#glossary)。

## Overview

一个只看不改的 skill，分两条路：设计审查在动手之前挑出 spec 的问题，完成审查对照验收标准检查做完的工作。
它是 SDD 交付的 skill，服务于 SDD 的 [PRD](../../../../spec-driven-development/prd/spec-driven-development-prd.md)。

## Goals and Success Metrics

目标：作为写 spec 的人，我想在提交之前知道哪里有严重的问题，并拿到修改建议。
成功指标：由 SDD 的 [test-plan](../../../../spec-driven-development/test-plan/spec-driven-development-test-plan.md) 规定，本篇不另立。

## User Stories

- 作为写 spec 的人，我想在提交之前知道哪里有严重的问题，并拿到修改建议。
- 作为用户，我想一次只回答一个问题，并且不用讨论小问题。
- 作为用户，我想在验收时看到每条标准的证据，这样我知道是真的做完了。

## Functional Requirements

**PRD-A 只报告，不改文档。** spec-review 指出问题并给修改建议，不直接改文档（[SDD 的 ARD-P](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-p)）。

**PRD-B 问题分严重度。** 每个问题有严重度；严重度 1 和 2 的小问题不讨论。

**PRD-C 审查留下报告。** 每次审查在 `raw/review/` 下写一份报告，文档通过时也写，供提交说明的 `Spec-Review:` 一行引用（[SDD 的 ARD-CQ](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-cq)）。

**PRD-D 验收规则。** 所有 MUST 标准都过才算通过；没过的 SHOULD 和 NICE 标准列在报告里，不挡验收（[SDD 的 ARD-DK](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-dk)）。

**PRD-E 正文带四个例子。** `SKILL.md` 里有盖 shed、北京旅游、数学题、股票四个例子（SDD 的 PRD-Q）。

**PRD-F 读得懂也要审。** 本科生读不懂的地方，作为问题报出来（SDD 的 PRD-M）。

## Out of Scope

改文档是 spec-write 的事。代码审查用 matt-code-review。唱反调、挑战一个结论用 devil-advocate（skill-factory 的 ARD-N）。研究类文档只查格式、一致和依据，不判断结论对不对。

## Resources Needed

- 限制：UNKNOWN，SDD 的文档没有写。
- 偏好：UNKNOWN，SDD 的文档没有写。
- 时间：UNKNOWN，SDD 的文档没有写。
- 资源：三份标准文件，在 `skills/spec-organize/` 和 `skills/spec-html-standard/` 下。
- 工具：Python 3，用来运行 `tools/` 下的检查脚本；`gh`，验收做完的工作时用来查相关的 GitHub issue。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-12-26 | 初版：从 SDD 的 skill 契约和决定整理出来 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-27 | 订正 Out of Scope：说法和出处、现在的实现对齐 |
