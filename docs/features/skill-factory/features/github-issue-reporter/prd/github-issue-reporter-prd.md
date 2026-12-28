---
feature: github-issue-reporter
type: prd
state: draft
owner: cicidi
last_verified: 2026-12-28
---

# github-issue-reporter — PRD

本篇写用户对 `github-issue-reporter` 这个 skill 的需求。
skill 指放在 `skills/<名字>/` 下、agent 按需读取的一份说明（SKILL.md）；agent 指读这份说明并照着做事的 AI 编程助手。
怎么做到见 [design](../design/github-issue-reporter-design.md)，决策的来由见 [decision-history](../decision-history/github-issue-reporter-decision-history.md)。
下文的“用户 2026-12-28”指建这个 skill 的会话，session_01E5ChWcUQyhLkfBDYALcRvj。

## Overview

用户想开着一个会话，用 remote control（从手机或另一台电脑控制这台机器上的会话）不断口述问题和想法。
会话把每件事讨论清楚，写成 GitHub issue。另一个会话或定时任务再去领取这个 issue，动手实现。
原来的 `bug` skill 有一条 Report 分支能提 issue，但它不查重，也不讨论需求和实现。本 skill 接手这条分支，并补上这两件事。

## Goals and Success Metrics

目标一：领取 issue 的会话只看 issue 和仓库，就能动手，不用回来问。
目标二：同一件事不提两次。
目标三：口述的一句话就能开始，用户不用自己整理格式。
成功指标：UNKNOWN，用户没有给出可量化的指标。

## User Stories

- 作为用户，我在手机上说一件事，想让会话先告诉我是不是已经有人提过。
- 作为用户，我想在提 issue 之前被问清楚，而不是事后发现写错了。
- 作为领取 issue 的会话，我想从 issue 里读到需求、实现初稿和验收办法。

## Functional Requirements

**PRD-A 先讨论，再提 issue。** 用 `wayfinder`（把没定的问题一个个找出来并定下来的 skill）讨论问题。用户原话：“要使用这个 Wayfinder，然后呢把问题讨论一下，然后呢你去生成 GitHub issue”（用户 2026-12-28）。

**PRD-B issue 里有 PRD 和实现的初稿。** 用户原话：“甚至是把这个 PRD 和这个 impl 的初始版一些细节其实都应该讨论清楚，然后 create GitHub issue”（用户 2026-12-28）。PRD 指需求文档，impl 指实现方案。

**PRD-C 提之前查重。** 用户问现有的 skill 有没有查重功能（用户 2026-12-28）。核对结果是没有（commit d4b9781e 的 `skills/bug/SKILL.md`），所以由本 skill 补上。

**PRD-D 只提 issue，不写代码，不开 PR。** 用户原话：“要开 GitHub issue，然后并不是开 PR，然后呢只是先 report 这个 issue”，“然后我有另外一个 job 去 pick up 这个 GitHub issue”（用户 2026-12-28）。

**PRD-E 新建和修改都管。** 用户说“issue edit 和 issue create 也要”（用户 2026-12-28）。

**PRD-F 用户同意才提，并且知道谁能看到。** 提交前给用户看全文、目标仓库、仓库是否公开。先确认仓库这一条沿用 [bug 的 ARD-L](../../bug/decision-history/bug-decision-history.md#ard-l)；说明是否公开是 agent 提议的，用户同意了整个方案（用户 2026-12-28）。

**PRD-G 接手 `bug` 的 Report。** 提 issue 仍然只有一个入口，面向所有 GitHub 仓库，bug 和功能请求都收。这三条来自 bug 的 [PRD-E、PRD-F、PRD-L](../../bug/prd/bug-prd.md)，现在由本 skill 负责。

**PRD-H 离线时不外发。** 用户打开离线开关的机器上，issue 只写成本地文件，规则见 [skill-factory 的 ARD-T](../../../decision-history/skill-factory-decision-history.md#ard-t)。

## Out of Scope

找出 bug 的根因用 `research`；动手修用 `implement` 或 `walter-worker-fix`；把实现计划拆成工单用 `spec-ticket`；记录用户对 AI 的纠正用 `bug`。
领取 issue 的那个任务不在本 skill 里，用户说他另外有一个。

## Resources Needed

- Limits: 目标仓库可能是公开的，私有内容不能写进去（PRD-F）
- Preferences: 一次只问一个问题，并附上建议的答案；能从代码里查到的不问用户
- Time: not apply，用户没有给期限
- Resources: 目标仓库的写权限
- Tools: 已登录的 `gh`（GitHub 的命令行工具）；`wayfinder` skill

## Change Log

| Version | Date | Change |
|---|---|---|
| 0.1.0 | 2026-12-28 | first version |
