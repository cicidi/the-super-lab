---
feature: spec-checks
type: impl-plan
state: draft
health: active
owner: cicidi
last_verified: 2026-12-25
---

# Spec Checks — 实现计划

这份计划是在代码做完以后补写的。
任务 IMPL-A 到 IMPL-J 记的是按 commit `660a6b1` 已经存在的十块工作：每块依赖什么、挡住什么、用哪条命令证明它还成立。
任务 IMPL-K 到 IMPL-P 是写 [design](../design/spec-checks-design.md) 时发现的缺口，都还没开始，每个都在等 cicidi 回答它引用的那个未决问题。
需求见 [PRD](../prd/spec-checks-prd.md)。

这些工作当初是在 spec-driven-development 这个 feature（下面叫 SDD，本仓库先写 spec 再开发的那套做法）的任务下做的。
[SDD 的 impl-plan](../../../impl-plan/spec-driven-development-impl-plan.md) 里有对应任务的，下面会写「SDD 的 IMPL-某某」，那段工作的经过留在那里。前面带「SDD 的」的编号属于那份计划，不属于本篇。

每个已完成任务的状态里，写的是按 commit `660a6b1` 最后一次改动这块工具的那个 commit 和它的日期，合并提交不算；这是 2026-12-25 对这块工作的工具文件用 `git log` 查的。
Verify 一行最后写着「2026-12-25 运行」的，是当天实际跑过；写着「未跑」的，是这条 Verify 还没有跑过。

本篇用到的几个词：机械闸门是把所有不调用模型的检查按固定顺序跑一遍的脚本；CI 指 push 之后在 GitHub 服务器上自动运行的 workflow；git 钩子是 git 在提交或 push 时自己运行的脚本；判分指请语言模型判断脚本查不了的规则。

## Global Constraints

- 机械闸门的任何一步、CI 的任何一个任务，都不调用模型（PRD-J）。
- 一个工具只写 [design](../design/spec-checks-design-scope-and-risks.md#implementation-decisions) 的「谁写什么」那张表里列的东西（PRD-M）。
- CI 运行的就是开发者运行的那个脚本，不另加自己的检查（[决策记录](../decision-history/spec-checks-decision-history.md)的 ARD-A）。
- 一个检查执行的规则要改时，先改 SDD 的文档，再在同一批改动里改检查模块、MUST 清单和样例。这是 SDD 的 impl-plan 的全局约束，本篇照用。
- 缺口任务要等它引用的未决问题有了回答才开始；2026-12-25 时都已有回答。问题在 [design 的 Open Questions](../design/spec-checks-design.md#open-questions) 里。

## Acceptance Criteria

已经做完的部分：IMPL-A 到 IMPL-J 每一个的 Verify 一行在 `master` 上都成立。

整个 feature：除了上面这一条，QUES-A 到 QUES-O 每一个都有了回答，或者 cicidi 明确说接受现状；按这些回答要做的缺口任务都做完；`python3 tools/run_spec_checks.py docs/features/spec-driven-development/features/spec-checks` 报 0 个问题。
未决问题都不挡住已经做完的 IMPL-A 到 IMPL-J；IMPL-K 到 IMPL-P 各自要等它引用的那个问题有了回答才开始。

## Execution Order

IMPL-A 最先，因为别的每一块都要加载检查模块。
IMPL-B、IMPL-C 和 IMPL-D 只依赖它，可以同时做；IMPL-I 和 IMPL-J 什么都不依赖，什么时候做都行。
IMPL-E 需要 IMPL-C 的 MUST 清单。
IMPL-F 是闸门，排在它要运行的四块之后；IMPL-G 是钩子，排在闸门、判分脚本和 skill 检查脚本之后。
IMPL-H 需要 IMPL-A、IMPL-C 和 IMPL-E。

缺口任务排在最后，每个排在它要改的那一块之后：IMPL-M 在 IMPL-A 之后，IMPL-P 在 IMPL-E 之后，IMPL-K、IMPL-L、IMPL-N 和 IMPL-O 在 IMPL-F 之后。它们互相不依赖。

## IMPL-A — spec 检查器和检查模块

**状态：** 已完成 2026-12-25（commit `bba875c`）
**依赖：** 无
**挡住：** IMPL-B、IMPL-C、IMPL-D、IMPL-E、IMPL-H、IMPL-M

命令 `tools/run_spec_checks.py`，和 `skills/spec-organize/tests/checks/` 下的检查模块（design spec 检查分篇的 DSGN-C 和 DSGN-D）。
按 commit `660a6b1` 是 32 个；现在的个数见 [DSGN-D](../design/spec-checks-design-rules.md#dsgn-d--哪些检查对哪个目标运行)。
检查模块是在 SDD 的 IMPL-D、IMPL-M、IMPL-Z 和 IMPL-AI 下做的；最后两次改动是任务状态和测试结果的写法（SDD 的 IMPL-AQ）和不计流程图行数（SDD 的 IMPL-AU），这两个任务在 SDD 那边还是进行中。

**Verify:** `python3 tools/run_spec_checks.py docs/features/spec-driven-development` 打印 `# findings: 0`，退出码 0；`python3 -m pytest -q skills/spec-organize/tests/test_checks.py` 全部通过。2026-12-25 运行，两条都成立。

## IMPL-B — 样例、目录核对和审查案例

**状态：** 已完成 2026-12-05（commit `6915523`）
**依赖：** IMPL-A
**挡住：** IMPL-F

反例和正例、两个运行器、三个目录核对工具，以及 spec-review 案例的检查（design spec 检查分篇的 DSGN-F 和 DSGN-H）。
反例是一个检查必须报出来的坏样本，正例是任何检查都不能报的好样本。
这一块是在 SDD 的 IMPL-K 下做的。审查案例里语义的那一半和它的执行器是 SDD 的 IMPL-Y 做的；本任务只算机械的那一半。

**Verify:** `python3 tools/run_neg_fixtures.py`、`python3 tools/run_pos_fixtures.py`、`python3 tools/check_neg_fixture_catalog.py`、`python3 tools/check_pos_fixture_catalog.py`、`python3 tools/check_review_case_catalog.py` 和 `python3 skills/spec-review/tests/run_case_checks.py` 都以 0 退出。2026-12-26 运行，依次打印 37 个反例、16 个正例文件、34 个反例目录、5 个正例目录、17 个审查案例和 `all 17 cases ok`。

## IMPL-C — MUST 清单的工具

**状态：** 已完成 2026-12-14（commit `4a982a7`）
**依赖：** IMPL-A
**挡住：** IMPL-E、IMPL-F、IMPL-H

清单文件 `skills/spec-organize/tests/must_registry.yaml`，和扫描、打标签、核对它的五个工具（design spec 检查分篇的 DSGN-E）。
这一块是在 SDD 的 IMPL-D、IMPL-Z 和 IMPL-P 下做的。

**Verify:** `python3 tools/must_registry_coverage.py`、`python3 tools/tst_a_anchor_check.py` 和 `python3 tools/tst_a_registry_stats.py` 都以 0 退出。2026-12-25 运行，第一条打印 `items=66 python=20 llm=46`，第二条打印 `ok: 66 registry anchors`。

## IMPL-D — 真实目录的基线

**状态：** 已完成 2026-11-04（commit `9acdd59`）
**依赖：** IMPL-A
**挡住：** IMPL-F

`tools/tst_g_real_tree.py` 和基线文件 `skills/spec-organize/tests/tst_g_baselines.txt`（design spec 检查分篇的 DSGN-G，决策记录的 ARD-B）。
基线记着一个真实的 spec 目录预期报出几个问题。

**Verify:** `python3 tools/tst_g_real_tree.py` 打印 `ok: 1 TST-G baseline(s)`，退出码 0。2026-12-25 运行成立。

## IMPL-E — 评测工具

**状态：** 已完成 2026-12-16（commit `a20cb99`）
**依赖：** IMPL-A、IMPL-C
**挡住：** IMPL-F、IMPL-G、IMPL-H、IMPL-O、IMPL-P、IMPL-Q

生成 gold 的脚本、外部参照（同一台机器上另一个仓库里一份 spec 的快照）的检查、判分脚本和它的两个结论文件、两个打分工具、可读性运行、报告，以及五个准备检查（design 评测分篇的 DSGN-J 到 DSGN-Q）。gold 是打分用的参照案例。
这一块是在 SDD 的 IMPL-J、IMPL-L、IMPL-Q、IMPL-X、IMPL-AA 和 IMPL-AT 下做的。
SDD 的 IMPL-E 又加了两个工具：`run_judged_cases.py` 和 `compare_review_report.py`（DSGN-Y），由 test-plan 的 TST-AM 测。可读性运行怎么去掉不算的词，由 TST-AN 测。

**Verify:** `python3 tools/score_eval.py` 打印 `score1 = 66/66  gate=PASS`，退出码 0；`python3 tools/eval_preflight.py`、`python3 tools/check_eval_config.py`、`python3 tools/check_gold_run_scaffold.py`、`python3 tools/check_eval_reports.py` 和 `python3 tools/test_gold_annotations.py` 都以 0 退出。2026-12-25 运行，都成立。调用模型的三个工具当天没有带模型运行过，只验证了找不到 `claude` 命令行时它们报一句话就停。

## IMPL-F — 机械闸门和它的 CI workflow

**状态：** 已完成 2026-12-14（commit `4311c42`）
**依赖：** IMPL-B、IMPL-C、IMPL-D、IMPL-E
**挡住：** IMPL-G、IMPL-K、IMPL-L、IMPL-N、IMPL-O

脚本 `skills/spec-organize/tests/run_mechanical.sh`、包装 `tools/run_sdd_mechanical.sh`，和 workflow `sdd-mechanical.yml`（design 闸门分篇的 DSGN-R 和 DSGN-V，决策记录的 ARD-A 和 ARD-C）。

**Verify:** `./tools/run_sdd_mechanical.sh` 以 0 退出；`.github/workflows/sdd-mechanical.yml` 里除了准备环境，只有运行这个脚本的一步。2026-12-25 运行，成立。

## IMPL-G — git 钩子

**状态：** 已完成 2026-12-16（commit `a20cb99`）
**依赖：** IMPL-E、IMPL-F、IMPL-J
**挡住：** 无

`tools/git-hooks/` 下的 `pre-commit`、`commit-msg` 和 `pre-push` 三个钩子，以及 `tools/check_commit_gates.py`（design 闸门分篇的 DSGN-S 和 DSGN-T，决策记录的 ARD-D 和 ARD-E）。
提交说明的两行、判分用的模型这些规则是 SDD 定的，见决策记录最后一节的表。
提交时的钩子是在 SDD 的 IMPL-AG 和 IMPL-AL 下做的；`pre-push` 钩子来自 commit `d7211bf`，SDD 的 impl-plan 里没有对应的任务。

**Verify:** `python3 -m pytest -q skills/spec-organize/tests/test_commit_gates.py` 全部通过，其中有两个测试重放「从 linked worktree（用 `git worktree` 另建的工作目录）里 push」的场景。2026-12-25 运行通过。`pre-push` 钩子发现结论过期以后的那条路只能手工试，当天没有试（test-plan 工具分篇的 TST-O）。

## IMPL-H — 全量检查命令

**状态：** 已完成 2026-11-24（commit `eea4896`）
**依赖：** IMPL-A、IMPL-C、IMPL-E
**挡住：** 无

`tools/verify_gates.py`（design 闸门分篇的 DSGN-U）。SDD 的 impl-plan 里没有单独给它的任务。

**Verify:** `python3 tools/verify_gates.py` 打印 `ALL GATES PASS`，退出码 0。2026-12-25 运行，成立。

## IMPL-I — L1 内容检查

**状态：** 已完成 2026-11-24（commit `4426061`）
**依赖：** 无
**挡住：** IMPL-N

`tools/check_l1_delta.py`（design spec 检查分篇的 [DSGN-I](../design/spec-checks-design-rules.md#dsgn-i--l1-内容检查)）。它比较 spec 目录的两个版本，报告消失了的带编号条目和变少了的 MUST 行；默认比哪两个版本、怎么指定，写在那一条里。
这一块是在 SDD 的 IMPL-T 下做的。

**Verify:** `python3 -m pytest -q skills/spec-organize/tests/test_tst_x_l1_delta.py` 全部通过；`python3 tools/check_l1_delta.py` 在相对 `HEAD~1` 没有删掉条目的检出里打印 `# findings: 0`。2026-12-25 运行，两条都成立。

## IMPL-J — skill 检查脚本和它的 workflow

**状态：** 已完成 2026-12-25（commit `bba875c`）
**依赖：** 无
**挡住：** IMPL-G

`tools/check_skills.py` 和 workflow `skills-check.yml`（design 闸门分篇的 DSGN-W 和 DSGN-V）。它进 CI 和 `pre-commit` 钩子是 skill-factory 的子 feature skill-builder 定的，见决策记录最后一节的表。
它查什么，由 skill-factory 和它的子 feature skill-builder 规定，那边的计划记着每次加检查项的任务；本任务只记这个脚本作为一道闸门存在。

**Verify:** `python3 tools/check_skills.py` 打印 `findings: 0`，退出码 0；`python3 -m pytest -q tests/test_check_skills.py` 全部通过。2026-12-25 运行，第一条打印 `# skills: 27  findings: 0`，第二条 16 个测试通过。

## IMPL-K — 让闸门检查每个 feature

**状态：** 已完成 2026-12-25（PR #42）
**依赖：** IMPL-F
**挡住：** 无

做这个任务之前，机械闸门和基线只检查 SDD 一个目录。
这个任务让机械闸门对每个顶层 feature 目录各运行一次检查器，这样也会看文档类型齐不齐；基线不变（QUES-B）。
2026-12-25 用 `run_spec_checks.py --summary` 对五个顶层 feature 目录逐个运行，每个都是 0 个问题，所以这个任务不用先补任何文档。

**Verify:** 在任意一个 feature 目录里放一篇缺必备章节的文档，`./tools/run_sdd_mechanical.sh` 以非 0 退出并点出这篇文档；拿掉以后恢复通过。

## IMPL-L — CI 跑全部测试文件

**状态：** 已完成 2026-12-25（PR #42）
**依赖：** IMPL-F
**挡住：** 无

做这个任务之前，CI 只跑 `skills/spec-organize/tests/` 下 30 个测试文件里的 3 个，仓库根目录 `tests/` 下的 5 个一个不跑。
这个任务让 CI 把它们都跑上，或者把有意不跑的写成一张名单并说明原因。
两个 workflow 的路径条件当时都不含 `tests/`，只改这个目录的提交不会启动 CI；所以还要把 `tests/**` 加进路径条件。

**Verify:** 在 `tests/` 下一个现在不进 CI 的测试文件里加一个必然失败的测试，只提交这一个文件，CI 被启动并且检查变红；拿掉以后变绿。

## IMPL-M — 报出以数字结尾的编号

**状态：** 不做 2026-12-25（QUES-D 的回答：旧编号保留，检查不改）
**依赖：** IMPL-A
**挡住：** 无

`ids` 检查现在不报 `PRD-F1` 这样的编号，而标准不允许编号里有数字。
这个任务让它报。
检查一改，现有的这类编号都会被报出来，所以要先把它们换掉：本 feature PRD 入口的五个；discovery-research 和 downstream-delivery 两个 feature 的 PRD 里的九个，以及这两个 feature 的 design 分篇和 impl-plan 里引用它们的地方；还有本 feature test-plan 工具分篇的 Traceability 表。
别的 feature 的编号属于那个 feature，要在那边各自改。QUES-D 已定：编号不改名，所以本任务不做。

**Verify:** 给 `ids` 检查加一个含 `PRD-F1` 的反例，`python3 tools/run_neg_fixtures.py` 通过，反例个数比现在多 1；上面说的编号都换掉以后，`python3 tools/run_spec_checks.py docs/features` 打印 `# findings: 0`。

## IMPL-N — 在一道闸门里运行 L1 内容检查

**状态：** 不做 2026-12-25（QUES-E 的回答：继续手工运行）
**依赖：** IMPL-F、IMPL-I
**挡住：** 无

现在没有闸门运行 `tools/check_l1_delta.py`。
这个任务原本要把它放进机械闸门或者某个钩子。
放在哪一道闸门，决定了要给它哪两个版本；默认比哪两个、怎么指定，见 design spec 检查分篇的 [DSGN-I](../design/spec-checks-design-rules.md#dsgn-i--l1-内容检查)。

**Verify:** 做一个删掉了带编号条目、又没有在 decision-history 里写明原因的 spec 改动，选定的那道闸门拦下它并点出少了的编号。

## IMPL-O — CI 检查结论本身，不只是新不新鲜

**状态：** 已完成 2026-12-25（PR #42）
**依赖：** IMPL-E、IMPL-F
**挡住：** 无

做这个任务之前，机械闸门只比结论文件的指纹。一份新鲜但记着「不通过」的结论文件，CI 仍然是绿的。
这个任务把 `tools/score_eval.py` 或者等价的检查加进机械闸门。

**Verify:** 在临时副本里把结论文件中一条规则改成不通过、指纹不动，`./tools/run_sdd_mechanical.sh` 以非 0 退出。

## IMPL-P — 让评测工具和配置、路径对上

**状态：** 已完成 2026-12-25（PR #42）
**依赖：** IMPL-E
**挡住：** 无

有三处对不上：`eval.yaml` 的大多数键没有工具读；生成的 spec 和报告写到的位置、运行的名字，和 SDD 的 test-plan 写的不一样；SDD 的 test-plan 里有几部分评测没有工具。
按 QUES-F、QUES-G、QUES-I 的回答，工具不变：改 `eval.yaml` 里关于 `SDD_EVAL_REPO` 的注释，再改 SDD 的 test-plan 和手册。这些文件归 SDD，走那边的流程。

**Verify:** `eval.yaml` 不再说 `SDD_EVAL_REPO` 能覆盖 `target.repo`；SDD 的 test-plan 写的输出位置，和工具实际写的位置一致，没有工具的几部分写明由人做。

## IMPL-Q — BAD-A 由脚本判

**Status:** done 2026-12-27 (bc661a43)

**Depends on:** IMPL-E

**Blocks:** none

按 ARD-G 改 `annotations.yaml`、判分脚本和打分脚本。

**Verify:** TST-AT 通过。

## Change Log

| Version | Date | Description |
|---|---|---|
| 0.1 | 2026-12-25 | 新建，IMPL-A 到 IMPL-P |
| 0.2 | 2026-12-25 | 按 design 里 agent 定的回答：IMPL-K、IMPL-L、IMPL-O、IMPL-P 不再等回答，IMPL-M、IMPL-N 不做 |
| 0.3 | 2026-12-25 | IMPL-K、IMPL-L、IMPL-O、IMPL-P 已完成（PR #42） |
| 0.4 | 2026-12-26 | 随 feature 移到 SDD 下并改名；IMPL-K 等处说的「顶层 feature」以当时的目录为准（SDD 的 ARD-DL） |
| 0.4.1 | 2026-12-26 | IMPL-K、IMPL-L、IMPL-O 做完以后，把「现在」改成「做这个任务之前」 |
| 0.4.2 | 2026-12-26 | IMPL-E 写明后来加的两个评测工具 |
| 0.4.3 | 2026-12-26 | 解释审查案例、外部参照和 linked worktree；写明 TST-AN 测可读性运行 |
| 0.4.4 | 2026-12-26 | IMPL-B：语义案例的执行器已写好（SDD 的 IMPL-Y） |
| 0.4.5 | 2026-12-26 | IMPL-A：检查另一个仓库时读那个仓库的树（design 的 DSGN-C） |
| 0.4.6 | 2026-12-27 | IMPL-I、IMPL-N：默认比哪两个版本、怎么指定，不再写出，改为引用 design 的 DSGN-I（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.5.0 | 2026-12-27 | 新增 IMPL-Q（ARD-G） |
| 0.6.0 | 2026-12-27 | 订正 IMPL-J、IMPL-A：说法和出处、现在的实现对齐 |
