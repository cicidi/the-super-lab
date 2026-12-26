---
feature: discovery-research
type: impl-plan
state: draft
health: active
owner: cicidi
last_verified: 2026-12-25
---

# Discovery & Research Skills — 实现计划

本计划是 skill 上线以后补写的。
IMPL-A 到 IMPL-D 各记一个已经存在的 skill：它依赖谁，挡住谁，用什么检查证明它在。IMPL-E 和 IMPL-F 是 2026-12-25 核对时发现、当天补做的事。
skill 之间按什么顺序交接，见 design 的分篇 [skill 链](../design/discovery-research-design-skill-chain.md)；需求见 [PRD](../prd/discovery-research-prd.md)。

skill 指一个带 `SKILL.md` 文件的文件夹，它告诉 AI agent（读说明并照着做事的 AI 编程助手）怎么做一类事。
tracker 指记录待办事项的地方；本仓库用 GitHub 的 issue，也就是一条带编号、可以评论和关闭的记录。
已完成的任务，状态一行写的日期和提交，是这个 skill 最近一次改变它在链上的做法的那次提交；更早的提交写在任务的正文里。
状态是已完成的任务，spec-ticket 这个 skill 不为它开工单（`skills/spec-ticket/SKILL.md` 的第 4 步）。

## Global Constraints

- 本 feature 没有自己的代码。每个单元是一个 skill 目录。一个 skill 内部怎么工作，规格在 `docs/features/skill-factory/features/` 下它自己的子 feature 里。
- 改一个 skill，先改那里的 design 和它的 Flow 一节，再改 `SKILL.md`（[skill-factory 的 ARD-J](../../skill-factory/decision-history/skill-factory-decision-history.md#ard-j)）。这样的改动不写进本计划。
- 改完 skill 运行 `python3 tools/check_skills.py`，报告 0 处问题才提交（`README.md` 的 Testing 一节）。
- 仓库是公开的，skill 和规格里都不写个人数据（`CONVENTIONS.md` 的 Prohibited 一节）。

## Acceptance Criteria

- 每个已完成任务的 Verify 仍然成立。IMPL-A 到 IMPL-D 的 Verify 在 2026-12-25、提交 `660a6b1` 上都运行过，结果写在各任务里。
- IMPL-E 和 IMPL-F 各自做完，或者由用户决定不做。
- 本 feature 的[未决问题清单](../design/discovery-research-design.md#open-questions)里没有 Blocking 写 yes 的问题。2026-12-25 时没有。

## Execution order

IMPL-A 到 IMPL-D 已经完成。IMPL-E、IMPL-F 也已完成，本计划没有剩下的任务。

## IMPL-A — research：查清楚一件事的唯一入口

**状态：** 已完成 2026-12-14（提交 `d7093e0`）
**依赖：** 无
**挡住：** IMPL-D

research 是一份 `SKILL.md` 加六份方法文件，它自己判断用户要什么，再选一种方法（design 的 DSGN-C、DSGN-E）。
六份方法文件和入口是 2026-12-12 写成的（提交 `5111f0c`、`cd25591`）；同一天删掉了 grilling 和 grill-with-docs 两个 skill，它们的内容并进访谈方法（提交 `a202117`）。
2026-12-14 起，找根因的报告存到 feature 的 `report/` 目录（提交 `d7093e0`）。
它的规格在子 feature [find-unknowns](../../skill-factory/features/find-unknowns/design/find-unknowns-design.md) 里。

**Verify:** `python3 tools/check_skills.py skills/research` 报告 0 处问题；`skills/research/` 下有 `INTERVIEW.md`、`COMPARE.md`、`DEBUG.md`、`LOOKUP.md`、`QUIZ.md`、`SOURCES.md` 六份方法文件；`skills/` 下没有 `grilling` 和 `grill-with-docs` 两个目录。2026-12-25 三项都成立。

## IMPL-B — domain-modeling：把定下来的术语写进术语表

**状态：** 已完成 2026-12-14（提交 `4311c42`）
**依赖：** 无
**挡住：** IMPL-D

访谈时在旁边运行，把定下来的术语当场写进 `CONTEXT.md`（design 的 DSGN-D 第 2 步）。
它在 2026-08-02 从 mattpocock/skills 导入（提交 `f6255af`），2026-12-14 搬到 `import-skills/`，带上原作者的许可文件（提交 `4311c42`）。
它的规格在子 feature [domain-modeling](../../skill-factory/features/domain-modeling/design/domain-modeling-design.md) 里。

**Verify:** `python3 tools/check_skills.py import-skills/domain-modeling` 报告 0 处问题；这项检查包括它链接的 `CONTEXT-FORMAT.md` 和 `ADR-FORMAT.md` 两份格式文件存在，以及目录里有 `LICENSE`。2026-12-25 成立。

## IMPL-C — prototype：用完就丢的原型

**状态：** 已完成 2026-12-14（提交 `4311c42`）
**依赖：** 无
**挡住：** IMPL-D

写一段用完就丢的代码，回答一个设计问题（design 的 DSGN-D 第 5 步）。
它在 2026-08-02 导入（提交 `78242fa`）；它链接的两份说明 `LOGIC.md` 和 `UI.md` 在 2026-11-24 补导（提交 `85604c5`）；2026-12-14 搬到 `import-skills/`（提交 `4311c42`）。
它的规格在子 feature [prototype](../../skill-factory/features/prototype/design/prototype-design.md) 里。

**Verify:** `python3 tools/check_skills.py import-skills/prototype` 报告 0 处问题；这项检查包括 `LOGIC.md` 和 `UI.md` 存在。2026-12-25 成立。

## IMPL-D — wayfinder：画地图，把 brief 分给别的 skill

**状态：** 已完成 2026-12-25（提交 `18ba336`）
**依赖：** IMPL-A、IMPL-B、IMPL-C
**挡住：** 无

wayfinder 把大任务画成 tracker 上的一张地图，把一个个要定的问题（brief）分给 research、domain-modeling 和 prototype 去解决，最后把结论交给 spec-ingest（design 的 DSGN-D、DSGN-G）。
它在 2026-08-02 导入并改写（提交 `7c11a7b`）。之后和这条链有关的改动有五次。
2026-12-07，地图和 brief 搬到私有 tracker（提交 `4d23576`）。
2026-12-12，访谈和查资料两个接口改用 research（提交 `7d6b846`）。
2026-12-14，搬到 `import-skills/`（提交 `4311c42`）。
2026-12-16，tracker 先问 `coworker tracker resolve`，issue 带 host 标签，本地 tracker 搬到仓库外（提交 `49686d9`）。
2026-12-25，它成为单独的包 `mattpocock-skills` 里的 skill，提到别的包的文件时不再用路径（提交 `18ba336`）。
它的规格在子 feature [wayfinder](../../skill-factory/features/wayfinder/design/wayfinder-design.md) 里。

**Verify:** `python3 tools/check_skills.py import-skills/wayfinder` 报告 0 处问题；`python3 -m pytest -q skills/spec-organize/tests/test_tst_aa_wayfinder.py skills/spec-organize/tests/test_tst_af_tracker.py` 全部通过。2026-12-25 成立：0 处问题，10 个测试通过。

## IMPL-E — 补齐 PRD 和 skill 之间的差距

**状态：** 已完成 2026-12-25（分支 docs/94-remaining-branches）
**依赖：** 无
**挡住：** IMPL-F

核对时发现 PRD 和 skill 有三处对不上，各记成一个未决问题：QUES-A（PRD-F1 写的事 wayfinder 不做），QUES-B（PRD 写的目录过时了，也没有提 prototype），QUES-C（PRD-N1 现在指什么不清楚）。
三个问题 2026-12-25 由 agent 定下，PRD 已改成和回答一致。
PRD 里还有一处不符合标准：`PRD-F1` 到 `PRD-F4` 和 `PRD-N1` 这五个编号带数字，而标准要求编号只用字母（`skills/spec-organize/SPEC-STANDARD.md` 的 IDs 一节）。它们原样保留，因为编号不能改名（quality-automation 的 QUES-D）；新编号只用字母。

**Verify:** QUES-A、QUES-B、QUES-C 在未决问题清单里都有回答；PRD 里它们点到的行和回答一致。2026-12-25 成立。

## IMPL-F — 把 test plan 补到标准要求

**状态：** 已完成 2026-12-25（分支 docs/94-small-leftovers）
**依赖：** IMPL-E
**挡住：** 无

[test plan](../test-plan/discovery-research-test-plan.md) 2026-12-25 核对时有四处不够，都已补上；TST-E、TST-F 是手工用例，还没跑过。
第一，它没有 `## Traceability` 一节，三个用例也没有写各自覆盖哪条需求。
第二，用例没有 `结果` 一列。
第三，按 design 的「需求对照」，PRD-B、PRD-F1、PRD-F2、PRD-F4、PRD-N1 五条需求没有用例。
第四，有两处写的是旧的情况：TST-B 还提到 grill，它已经并入 research；通过标准一节说的安装位置，现在由 skill-factory 的 test plan 检查。
这个任务补上 Traceability 表和结果一列，让每个用例写明覆盖的需求和跑它的自动测试（或者手工步骤），给没有用例的需求各补一个用例或写明理由，并改掉那两处旧的说法。

**Verify:** test plan 有 `## Traceability` 一节，列出 PRD 的全部需求编号；每个用例写明覆盖的需求和怎么跑，并有 `结果`；`python3 tools/run_spec_checks.py docs/features/discovery-research` 报告 0 处问题。

## Change Log

| Date | Change |
|------|--------|
| 2026-12-12 | 初版草稿（没有提交）：按提交 `6fd1f3c` 记下六个已上线的 skill 和三项没做的任务 |
| 2026-12-25 | 按提交 `660a6b1` 核对后改写：grilling 和 grill-with-docs 两项去掉，因为这两个 skill 已并入 research；已完成的任务写上日期、提交和当天运行 Verify 的结果；去掉「research 重新设计合并后再核对」一项，这次核对已经做了 |
| 2026-12-25 | IMPL-E 已完成：QUES-A、QUES-B、QUES-C 由 agent 定下，PRD 已改；带数字的旧编号保留 |
| 2026-12-25 | IMPL-F 已完成：test plan 补上需求、跑法、结果和 Traceability |
