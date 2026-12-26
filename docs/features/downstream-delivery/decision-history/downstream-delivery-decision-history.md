---
feature: downstream-delivery
type: decision-history
state: draft
health: active
owner: cicidi
last_verified: 2026-12-25
---

# Downstream Delivery Skills — 决策记录

本篇只记 downstream-delivery 这个 feature 自己定的事。到 2026-12-25 只有一条。
这一组 skill 照着做的其他决定，都是在别的 feature 里定的，规则和理由也记在那里。本篇不为它们各立一条，只在最后一张表里写明每一件事记在哪里。
单个 skill 内部的决定记在那个 skill 自己的 decision-history 里。
需求见 [PRD](../prd/downstream-delivery-prd.md)，设计见 [design](../design/downstream-delivery-design.md) 和它的分篇 [skill 链](../design/downstream-delivery-design-skill-chain.md)。

skill 指一个带 `SKILL.md` 文件的文件夹，它告诉 AI agent（读说明并照着做事的 AI 编程助手）怎么做一类事。
SDD 是 spec-driven development 的缩写，指本仓库先写规格（spec）、再写代码的那套做法。
tracker 指记录待办事项的地方；工单（ticket）是 tracker 上代表一项实现任务的记录。
包（plugin）是 Claude Code 安装 skill 的单位。PR 是 pull request 的缩写，指一次请求合并的改动。
ARD 是 decision-history 里一条决定的编号。别的 feature 的编号，都带上那个 feature 的名字。
2026-12-25 按提交 `660a6b1` 核对了本篇每一处出处。出处里没有的事写 UNKNOWN，不补。

## Decision Log

| ID | Date | Decision |
|---|---|---|
| ARD-A | 2026-11-06 | 本 feature 以三份草稿文档（PRD、design、test plan）提交，缺的章节记为欠账 |

## Evidence Appendix

<a id="ard-a"></a>

### ARD-A

理由写在提交说明里：`docs/INDEX.md` 已经链到这三份文档；它们缺的章节「left for the owning workstream to fill」，意思是留给负责这块工作的人去补。
被否决的方案：UNKNOWN，提交说明没有提别的做法。
证据：提交 `65c2634`（2026-11-06）。三份文档的 Change Log 写的日期是 2026-11-04。
缺的必备章节在 2026-11-24 补上了（提交 `f3393b3`），补的是指向别处的句子和 UNKNOWN，没有新的事实。
是谁决定把这几个 skill 归成一个 feature、为什么这样归，是 UNKNOWN：没有找到写明这件事的提交或决定。要问用户。

## 别处定下、这条链跟着做的决定

下表的每一件事都不是本 feature 定的，所以不在上面的 Decision Log 里。
左边一列只说这是哪一件事；定的是什么、为什么这样定、否决了什么，都在右边链接指向的条目里。
这些决定怎么改变链上的交接，写在 design 的分篇 [skill 链](../design/downstream-delivery-design-skill-chain.md)里。

| 哪一件事 | 记在哪里 |
|---|---|
| 这一组的 skill 在 Claude Code 里各属于哪个包，名字带什么前缀 | [skill-factory 的 ARD-I](../../skill-factory/decision-history/skill-factory-decision-history.md#ard-i) |
| 导入的 skill 和在本仓库写的 skill 各放在哪个目录 | [skill-factory 的 ARD-G](../../skill-factory/decision-history/skill-factory-decision-history.md#ard-g) |
| 规格的 HTML 站点在 PR 合并以后发布到哪里 | [SDD 的 ARD-DA](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-da)；spec-publish 这个 skill 是怎么来的，见 [spec-publish 的 ARD-A](../../skill-factory/features/spec-publish/decision-history/spec-publish-decision-history.md#ard-a) |
| 改了行为时哪几份规格文档要一起改 | [SDD 的 ARD-CZ](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-cz) |
| 任务状态和测试结果由谁写回规格，这样的提交要不要审查 | [SDD 的 ARD-CY](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-cy) 和 [ARD-DE](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-de) |
| 工单的状态和交接记在哪里 | [SDD 的 ARD-CT](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-ct) |
| 一个 feature 在 tracker 上有几个总 issue，交接要写哪几项 | [SDD 的 ARD-DC](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-dc) |
| 认领、完成、交接、接手这几个操作归哪个 skill | [spec-ticket 的 ARD-T](../../skill-factory/features/spec-ticket/decision-history/spec-ticket-decision-history.md#ard-t) |
| implement 什么时候改工单的状态 | [implement 的 ARD-H](../../skill-factory/features/implement/decision-history/implement-decision-history.md#ard-h) |
| tracker 是哪一个由谁来答，issue 带什么机器标签，本地 tracker 的工单放在哪里 | walter-worker 的 install-and-uninstall 的 ARD-G。它不在本仓库；SDD 的 ARD-CT 末尾的「后来的修改」写了它改的地方 |
| implement 和 auto-tdd 怎么分工 | [implement 的 ARD-B](../../skill-factory/features/implement/decision-history/implement-decision-history.md#ard-b) 和 [ARD-F](../../skill-factory/features/implement/decision-history/implement-decision-history.md#ard-f) |
| implement 做完以后用哪个 skill 审查 | [implement 的 ARD-G](../../skill-factory/features/implement/decision-history/implement-decision-history.md#ard-g) |
| to-spec 和 to-tickets 移除以后，本 feature 的三份文档怎么处理 | [spec-ingest 的 ARD-N](../../skill-factory/features/spec-ingest/decision-history/spec-ingest-decision-history.md#ard-n) |
| to-spec 和 to-tickets 由哪两个 skill 取代 | [spec-ingest 的 ARD-E](../../skill-factory/features/spec-ingest/decision-history/spec-ingest-decision-history.md#ard-e)；[spec-ticket 的 ARD-H](../../skill-factory/features/spec-ticket/decision-history/spec-ticket-decision-history.md#ard-h) |
| spec-ingest 和 spec-write 各写什么 | [spec-ingest 的 ARD-B](../../skill-factory/features/spec-ingest/decision-history/spec-ingest-decision-history.md#ard-b) 和 [ARD-I](../../skill-factory/features/spec-ingest/decision-history/spec-ingest-decision-history.md#ard-i) |

## Change Log

| Date | Change |
|------|--------|
| 2026-12-12 | 初版草稿（没有提交）：按提交 `6fd1f3c` 的 git 历史和 skill-factory、SDD 的 decision-history 写出 |
| 2026-12-25 | 按提交 `660a6b1` 核对后改写：Decision Log 只留本 feature 自己定的一条（ARD-A）；别处定的决定不再各立一条，改成一张只写「哪一件事、记在哪里」的表；关于文档标题的推断移到 skill 链分篇的 QUES-H |
