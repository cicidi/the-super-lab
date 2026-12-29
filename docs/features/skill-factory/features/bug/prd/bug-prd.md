---
feature: bug
type: prd
state: draft
health: active
owner: cicidi
last_verified: 2026-12-12
---

# bug — 需求

本篇从过去的对话和提交记录里，整理用户对 `bug` 这个 skill 的需求。
实现见 [design](../design/bug-design.md)。
决策的来由见 [decision-history](../decision-history/bug-decision-history.md)。
opencode 会话存在本机 opencode.db，下文按会话 id 前缀引用。

## Overview

`bug` 现在只管一件事：记下用户对 AI 的纠正，防止再犯（Heal）。找根因从 2026-12-12 起交给 research（PRD-K），提 issue 从 2026-12-28 起交给 github-issue-reporter（PRD-N）。
Hunt 是原来的第三条分支，指找出并修好 bug 的根因（root cause，问题最初的源头）。
Report 是原来的另一条分支，指把问题写成 GitHub issue。Heal 指记下用户对 AI 的纠正，再从中总结预防规则。
它由四个旧 skill 合成：bug-hunt、bug-report、self-heal、self-analyze（commit 6086424，2026-08-02）。
Heal 的起因：用户问 self-heal 和 self-analyze"为什么之前我从来没见claude code 调用过他们"（ses_1417bab9，2026-06-23）。

## Goals and Success Metrics

目标一：debug 时先收集证据再推理，不靠猜（ses_1417bab9，2026-06-23）。
目标二：同一类错误不再重犯，纠正要被记下并变成规则（同一会话）。
目标三：任何 GitHub 仓库的问题，都能从同一个入口提 issue（同一会话）。
成功指标：UNKNOWN。对话里没有给出可量化的指标。

## User Stories

- 作为开发者，遇到报错时，我想让 agent 先收集证据、列出假设，再动手修。
- 作为开发者，生产出事又不知道原因时，我想让 agent 按时间线深挖。
- 作为开发者，我想把问题提到我选定的 GitHub 仓库，而不只是 walter-worker。
- 作为用户，我纠正过 AI 的事，希望它记住；同类纠正重复出现时，变成规则。

## Functional Requirements

**PRD-A 一个 skill，先问再分。** 原来开始时问用户走 Hunt、Report 还是 Heal。前两条都搬走以后只剩 Heal，不再问（PRD-K、PRD-N）。
证据：commit 6086424 把四个 skill 合成 `bug`；[skill-factory 的 ARD-A](../../../decision-history/skill-factory-decision-history.md#ard-a) 合并表的 `bug` 一行。
提出这次合并的那段对话没有找到，属于 UNKNOWN。

**PRD-B Hunt 按假设驱动，不猜。** 先列 3 到 5 个可能的根因，逐个用最小测试验证，确认了才修。
这一做法来自 2026-06-23 从 ai-coworker IDE 规则迁来的 bug-hunt（commit 3395648）。
迁移是用户要求的："其他的都迁移到skill factory"（ses_1417bab9，2026-06-23）。

**PRD-C 先收集，后推理。** 用户原话："收集所有信息，只要可能相关的，先不分析"。
第二步是"推理，并列证据， 不管是log ，代码，还是message"（ses_1417bab9，2026-06-23）。
落地为 walter-worker commit f8b7ffb；2026-11-24 已恢复，见 decision-history 的 [ARD-K](../decision-history/bug-decision-history.md#ard-k)。

**PRD-D 原因不明时深挖。** bug-sleuth 管"出事不知道原因"的深入追查，bug-hunt 管已知的代码 bug。
用户听完两者的区别后说"合并"（ses_1417bab9，2026-06-23；walter-worker commit af88df6）。
2026-11-24 已恢复深挖模式，见 decision-history 的 [ARD-K](../decision-history/bug-decision-history.md#ard-k)。

**PRD-E Report 只留一个提 issue 的入口。** 用户说"bug-create 和bug-report 重复了， merge成一个"。
出处：ses_1417bab9（2026-06-23）；walter-worker commit 4285718。

**PRD-F Report 面向所有 GitHub 仓库。** 用户原话："bug report 应该是通过对于所有github"（ses_1417bab9，2026-06-23）。
落地为 walter-worker commit 6511f37：先列项目目录（project catalog）里的仓库让用户选。
2026-11-24 起默认当前仓库，提交前请用户确认，见 decision-history 的 [ARD-L](../decision-history/bug-decision-history.md#ard-l)。

**PRD-G Heal 把纠正记成 trace。** trace 指一条纠正记录。
数据存在当前项目的 `.self-healing/traces/{date}.yaml`（ses_1417bab9，2026-06-23）。

**PRD-H 触发时检查 hook。** hook 指 IDE 在固定时机自动运行的脚本。
用户要求两个 skill"trigger 的时候都默认检查有没有hook"，没有就提示用户安装（ses_1417bab9，2026-06-23）。
用户补充：hook 是全局的，Claude Code 和 OpenCode 都要装；数据是项目级的（同一会话）。
2026-11-24 起 Heal 先检查并告诉用户；用户明确要求时才注册，见 design 的 [QUES-D](../design/bug-design.md) 和 [DSGN-G](../design/bug-design.md)。

**PRD-I 分析结果写进项目共用的规则文件。** 用户要求 self-analyze"分析当前project 下面的trace 然后总结"。
总结要"放到当前project level 的claude.md"（ses_1417bab9，2026-06-23）。
这个文件现在叫 `AGENTS.md`，没有迁移的项目里仍是 `CLAUDE.md`（skill-factory 的 PRD-Z）。

**PRD-J 放在 skill 仓库，不放 personal。** 用户说"这个self healing move 到skill-factory/ai-coworker-skill factory 里面"。
又问"self analyze 和heal 怎么还在personal folder 里面"，随后 commit bd9bb02 从 personal-skills 删除（2026-06-23）。
现在这个 skill 位于本仓库的 `skills/bug/`（commit 93d4a4a）。

**PRD-K 找根因交给 research。** Hunt 不再留在本 skill：找根因从 research 进，本 skill 只留 Report 和 Heal（ARD-O）。
PRD-B、PRD-C、PRD-D 的规则搬到 research 的 DSGN-Q。PRD-A 的三条分支已变成两条（2026-12-12 实现）。

**PRD-L 功能请求也用 Report 提。** 现在由 github-issue-reporter 负责（PRD-N）。 需要讨论的功能请求和 bug 走同一个入口，标题以 `feat:` 开头。`/feature` 只管理 feature 的工作上下文，不收功能请求。
这是 agent 定的，用户没有逐条确认（design 的 QUES-G）。

**PRD-M 纠正记录只留在本机。** 记录里有用户的原话，不能进提交。写之前先确认 `.self-healing/` 被 git 忽略，没有就先加上。
出处是 2026-12-26 对全部 skill 的检查（skill-factory 的 ARD-O）。

**PRD-N 提 issue 交给 github-issue-reporter。** Report 不再留在本 skill（[ARD-P](../decision-history/bug-decision-history.md#ard-p)）。PRD-E、PRD-F、PRD-L 的要求由 github-issue-reporter 的 [PRD-G](../../github-issue-reporter/prd/github-issue-reporter-prd.md) 接手。

## Out of Scope

管理 feature 的工作上下文、代码评审和一般性提问，都不用本 skill（SKILL.md 的 When NOT to Use 一节）。提 issue，包括功能请求，用 github-issue-reporter（PRD-N）。
对话里没找到用户划这条范围的原话，出处属于 UNKNOWN。

## Resources Needed

Heal 需要在 Claude Code 和 OpenCode 里各装一个全局 hook（PRD-H）。
人力上没有别的要求。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：从过去的对话和提交记录反推 bug 的 PRD |
| — | 2026-11-24 | PRD-C、D、F、H 的现状句改为已恢复（ARD-K、ARD-L、ARD-M） |
| — | 2026-12-12 | 加 PRD-K：找根因交给 research，本 skill 只留 Report 和 Heal（ARD-O） |
| — | 2026-12-12 | spec-review 后：Overview 注明找根因交给 research |
| — | 2026-12-12 | find-unknowns 的 IMPL-C 实现：Overview 改成两条分支 |
| — | 2026-12-13 | 合并表移到 skill-factory 的 ARD-A，这里的指向跟着改 |
| — | 2026-12-25 | PRD-H 和 Out of Scope 跟上 design 的 QUES-D、QUES-G：明确要求才注册 hook，功能请求由 Report 提。是 agent 的选择，不是用户定的 |
| — | 2026-12-26 | 加 PRD-L（功能请求也用 Report 提，原来只写在 Out of Scope）和 PRD-M（纠正记录只留在本机）（tracker #156） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.1.2 | 2026-12-27 | PRD-C、PRD-D、PRD-F、PRD-H 里的编号带上链接或锚点 |
| 0.2.0 | 2026-12-28 | 加 PRD-N：提 issue 交给 github-issue-reporter；PRD-A、PRD-L、Overview、Out of Scope 跟着改（ARD-P） |
| 0.3.0 | 2026-12-28 | PRD-I：规则写进项目共用的规则文件，新旧名字都认得（issue #138） |
