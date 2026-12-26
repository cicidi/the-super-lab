---
feature: downstream-delivery
type: impl-plan
state: draft
health: active
owner: cicidi
last_verified: 2026-12-25
---

# Downstream Delivery Skills — 实现计划

本计划是 skill 上线以后补写的。
IMPL-A 到 IMPL-E 各记一个已经存在的 skill：它依赖谁，挡住谁，用什么检查证明它在。IMPL-F、IMPL-G、IMPL-H 是 2026-12-25 核对时发现、当天补做的事。
skill 之间按什么顺序交接，见 design 的分篇 [skill 链](../design/downstream-delivery-design-skill-chain.md)；需求见 [PRD](../prd/downstream-delivery-prd.md)。

skill 指一个带 `SKILL.md` 文件的文件夹，它告诉 AI agent（读说明并照着做事的 AI 编程助手）怎么做一类事。
tracker 指记录待办事项的地方；本仓库用 GitHub 的 issue，也就是一条带编号、可以评论和关闭的记录。工单（ticket）是代表一项实现任务的 issue。
PR 是 pull request 的缩写，指一次请求合并的改动。
已完成的任务，状态一行写的日期和提交，是这个 skill 最近一次改变它在链上的做法的那次提交；更早的提交写在任务的正文里。
状态是已完成的任务，spec-ticket 这个 skill 不为它开工单（`skills/spec-ticket/SKILL.md` 的 Process 第 4 步）。
spec-write 和 spec-review 也在链上，但它们是 SDD 的交付物，任务记在 SDD 的实现计划里，本计划不重复。

## Global Constraints

- 本 feature 没有自己的代码。每个单元是一个 skill 目录。一个 skill 内部怎么工作，规格在 `docs/features/skill-factory/features/` 下它自己的子 feature 里。
- 改一个 skill，先改那里的 design 和它的 Flow 一节，再改 `SKILL.md`（[skill-factory 的 ARD-J](../../skill-factory/decision-history/skill-factory-decision-history.md#ard-j)）。这样的改动不写进本计划。
- 改完 skill 运行 `python3 tools/check_skills.py`，报告 0 处问题才提交（`README.md` 的 Testing 一节）。
- 仓库是公开的，skill 和规格里都不写个人数据（`CONVENTIONS.md` 的 Prohibited 一节）。

## Acceptance Criteria

- 每个已完成任务的 Verify 仍然成立。IMPL-A 到 IMPL-E 的 Verify 在 2026-12-25、提交 `660a6b1` 上都运行过，结果写在各任务里。
- IMPL-F、IMPL-G、IMPL-H 各自做完，或者由用户决定不做。
- 本 feature 的[未决问题清单](../design/downstream-delivery-design.md#open-questions)里没有 Blocking 写 yes 的问题。2026-12-25 时没有。

## Execution order

IMPL-A 到 IMPL-E 已经完成。IMPL-F、IMPL-G、IMPL-H 也已完成，本计划没有剩下的任务。

## IMPL-A — spec-ingest：把已有的材料分拣成规格条目

**状态：** 已完成 2026-12-07（提交 `4d23576`）
**依赖：** 无
**挡住：** 无

spec-ingest 读当前对话或本地文件，拆成带出处的条目，分到文档类型和目标 feature，请用户确认一次，再把分拣表交给 spec-write（design 的 DSGN-D 第 1、2 步）。
它在 2026-11-24 加入，取代 to-spec（提交 `8963182`）。2026-12-07 改了 feature 确认之前分拣表放的位置，因为 wayfinder 的地图搬到了 tracker（提交 `4d23576`）。
它的规格在子 feature [spec-ingest](../../skill-factory/features/spec-ingest/design/spec-ingest-design.md) 里。

**Verify:** `python3 tools/check_skills.py skills/spec-ingest` 报告 0 处问题；`skills/spec-ingest/tests/` 下有两份输入夹具和各自的期望分拣（`fixture-notes.md` 对 `expected-routing.md`，`fixture-2-pic-to-txt-notes.md` 对 `expected-routing-2.md`）。2026-12-25 两项都成立。按夹具实际跑一遍 skill 并打分，这次核对没有做。

## IMPL-B — spec-ticket：把 impl-plan 变成工单，并管 tracker 上的认领和交接

**状态：** 已完成 2026-12-16（提交 `49686d9`）
**依赖：** 无
**挡住：** IMPL-D

spec-ticket 为每个还没完成的 `IMPL-*` 任务开一张工单，连上依赖；它还提供 `ticket`、`claim`、`done`、`handoff`、`resume` 五个操作，供 wayfinder 和 implement 调用（design 的 DSGN-D 第 5、6、11、12 步）。
它在 2026-11-24 加入，取代 to-tickets（提交 `8963182`）。之后和这条链有关的改动有三次。
2026-12-07，tracker 换成私有仓库，加上认领和交接的操作（提交 `4d23576`）。
2026-12-14，一个 feature 只有一个总 issue，有地图时工单挂在地图下（提交 `024e8b6`）。
2026-12-16，tracker 先问 `coworker tracker resolve`，issue 带 host 标签，本地工单搬到仓库外（提交 `49686d9`）。
它的规格在子 feature [spec-ticket](../../skill-factory/features/spec-ticket/design/spec-ticket-design.md) 里。

**Verify:** `python3 tools/check_skills.py skills/spec-ticket` 报告 0 处问题；`python3 -m pytest -q skills/spec-organize/tests/test_tst_af_tracker.py` 全部通过；`skills/spec-ticket/tests/fixtures/` 下有六个夹具目录，`tools/check_spec_ticket_fixture.py` 存在。2026-12-25 三项都成立：0 处问题，4 个测试通过。按夹具实际跑一遍 skill 再用这个脚本比对，这次核对没有做。

## IMPL-C — auto-tdd：用测试驱动的方式写代码

**状态：** 已完成 2026-12-13（提交 `3da0c77`）
**依赖：** 无
**挡住：** IMPL-D

auto-tdd 先写一个会失败的测试，再写刚好让它通过的代码；开头问用户用基本模式还是自动模式（design 的 DSGN-D 第 7 步）。
它在 2026-08-02 由两个 skill 合成（提交 `6086424`）。2026-11-24 起，会花钱的第二层测试在第一次跑之前先问用户（提交 `dbe099f`）。2026-12-13 起，它把自己跑过的测试用例的结果写进 test-plan（提交 `3da0c77`）。
它的规格在子 feature [auto-tdd](../../skill-factory/features/auto-tdd/design/auto-tdd-design.md) 里。

**Verify:** `python3 tools/check_skills.py skills/auto-tdd` 报告 0 处问题。2026-12-25 成立。

## IMPL-D — implement：照工单干活

**状态：** 已完成 2026-12-25（提交 `18ba336`）
**依赖：** IMPL-B、IMPL-C
**挡住：** 无

implement 挑一张工单，认领，把写代码一步转给 auto-tdd，最后跑全部测试、做代码审查、提交、把工单标成完成（design 的 DSGN-D 第 6 到 12 步）。
它在 2026-08-02 从 mattpocock/skills 导入（提交 `12c7dce`）。之后和这条链有关的改动有六次。
2026-11-24，写代码一步改为转给 auto-tdd，审查先用 matt-code-review（提交 `21005c7`）。
2026-12-05，加上 Ticket status 一节（提交 `f1ceaf5`）。
2026-12-07，改 tracker 的操作改为通过 spec-ticket 来做（提交 `4d23576`）。
2026-12-13，加上「规格随代码交付」和进度标记两节（提交 `3da0c77`）；次日加上只改标记的提交不用审查那一句（提交 `05d6c3a`）。
2026-12-14，搬到 `import-skills/`（提交 `4311c42`）。
2026-12-25，它成为单独的包 `mattpocock-skills` 里的 skill，提到别的包的文件时不再用路径（提交 `18ba336`）。
它的规格在子 feature [implement](../../skill-factory/features/implement/design/implement-design.md) 里。

**Verify:** `python3 tools/check_skills.py import-skills/implement` 报告 0 处问题；`python3 -m pytest -q skills/spec-organize/tests/test_tst_af_tracker.py` 全部通过，它检查 implement 的 `SKILL.md` 里写着认领和交接的规则。2026-12-25 两项都成立。

## IMPL-E — spec-publish：合并以后更新本机的规格站点

**状态：** 已完成 2026-12-13（提交 `e36934e`）
**依赖：** 无
**挡住：** 无

PR 合并以后，spec-publish 把规格的 HTML 站点更新到本机网站 `http://localhost:8099/specs/`（design 的 DSGN-H）。
它在 2026-12-06 建成（提交 `545f6f8`），当时用另一个端口上单独的主页；2026-12-13 改成现在的做法（提交 `e36934e`）。
它的规格在子 feature [spec-publish](../../skill-factory/features/spec-publish/design/spec-publish-design.md) 里。

**Verify:** `python3 tools/check_skills.py skills/spec-publish` 报告 0 处问题。2026-12-25 成立。站点在本机能不能打开，这次核对没有查。

## IMPL-F — 补齐 PRD 和 skill 之间的差距

**状态：** 已完成 2026-12-25（PR #42）
**依赖：** 无
**挡住：** IMPL-G

核对时发现 PRD、入口 design 和 skill 有三处对不上，各记成一个未决问题：QUES-A（最后一步是 implement 还是 auto-tdd），QUES-B（PRD-F3 说的 verification skill 在 implement 里找不到），QUES-C（PRD 只点了三个 skill 的名字，链上有七个）。
入口 design 自己还有两处记成了未决问题：QUES-H（标题和目录的名字不一致）和 QUES-I（DSGN-A 里「Downstream 阶段」的说法）。
五个问题 2026-12-25 由 agent 定下，PRD 和入口 design 已改成和回答一致。QUES-A 要改 wayfinder，先改它自己的规格。
PRD 里还有一处不符合标准：`PRD-F1` 到 `PRD-F3` 和 `PRD-N1` 这四个编号带数字，而标准要求编号只用字母（`skills/spec-organize/SPEC-STANDARD.md` 的 IDs 一节）。它们原样保留，因为编号不能改名（quality-automation 的 QUES-D）；新编号只用字母。

**Verify:** QUES-A、QUES-B、QUES-C、QUES-H、QUES-I 在未决问题清单里都有回答；PRD 和入口 design 里它们点到的句子和回答一致；wayfinder 的 Pipeline 一行以 implement 结尾。

## IMPL-G — 把 test plan 补到标准要求

**状态：** 已完成 2026-12-25（分支 docs/94-small-leftovers）
**依赖：** IMPL-F
**挡住：** 无

[test plan](../test-plan/downstream-delivery-test-plan.md) 2026-12-25 核对时有三处不够，都已补上；TST-C、TST-D、TST-E 是手工用例，还没跑过。
第一，它没有 `## Traceability` 一节，三个用例也没有写各自覆盖哪条需求。
第二，用例没有 `结果` 一列。
第三，TST-A 说在样例上运行检查，没有写样例在哪里。
这个任务补上 Traceability 表和结果一列，让每个用例写明覆盖的需求和跑它的自动测试（或者手工步骤），并给 PRD-B、PRD-N1 这两条没有用例的需求各补一个用例或写明理由。

**Verify:** test plan 有 `## Traceability` 一节，列出 PRD 的全部需求编号；每个用例写明覆盖的需求和怎么跑，并有 `结果`；`python3 tools/run_spec_checks.py docs/features/downstream-delivery` 报告 0 处问题。

## IMPL-H — 定下 `skills/spec-pipeline/INTEGRATIONS.md` 的去留

**状态：** 已完成 2026-12-25（分支 docs/94-remaining-branches）
**依赖：** 无
**挡住：** 无

入口 design 的 DSGN-B 指向这份文件找步骤之间的检查。它里面没有检查，也没有提这条链上的 spec-ingest、spec-ticket、implement、auto-tdd，用的还是旧编号（QUES-D）。
2026-12-25 由 agent 定下：文件留着不管，DSGN-B 改为指向 skill 链分篇的 DSGN-E。

**Verify:** QUES-D 在未决问题清单里有回答；入口 design 的 DSGN-B 不再指向这份文件。2026-12-25 成立。

## Change Log

| Date | Change |
|------|--------|
| 2026-12-12 | 初版草稿（没有提交）：按提交 `6fd1f3c` 记下已上线的 skill 和没做的任务 |
| 2026-12-25 | 按提交 `660a6b1` 核对后改写：已完成的任务写上日期、提交和当天运行 Verify 的结果；加 spec-publish 一项；implement 一项补上工单状态、进度标记和换包这几次改动；IMPL-F 加上 QUES-H 和 QUES-I |
| 2026-12-25 | IMPL-F 只剩 wayfinder 一行没改；IMPL-G 去掉已改好的 TST-B；IMPL-H 已完成。依据的回答是 agent 定的 |
| 2026-12-25 | IMPL-F 已完成：wayfinder 的 Pipeline 一行以 implement 结尾 |
| 2026-12-25 | IMPL-G 已完成：test plan 补上需求、跑法、结果和 Traceability |
