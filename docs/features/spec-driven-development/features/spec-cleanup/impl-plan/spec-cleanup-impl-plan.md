---
feature: spec-cleanup
type: impl-plan
state: draft
health: active
owner: cicidi
last_verified: 2026-12-14
---

# Spec Cleanup — 实现计划

本篇讲怎样把清理功能做出来，并在 walter-worker 仓库上跑第一次。
需求见 [PRD](../prd/spec-cleanup-prd.md)，设计见 [design](../design/spec-cleanup-design.md)，验收见 [test-plan](../test-plan/spec-cleanup-test-plan.md)。
进度记在 tracker 的地图 issue：cicidi/agent-job-tracker#32。

## Global Constraints

- 没有人确认，任何任务都不删文件。这包括实现和测试的过程：测试只在临时建的仓库里删东西。
- 扫描和执行是两个脚本文件。扫描脚本里不能有删除、移动或改写文件的调用（design 的 DSGN-A、DSGN-K）。
- 执行脚本只由人在终端上运行（design 的 [DSGN-J](../design/spec-cleanup-design.md)）。agent 实现和测试它时，只在临时建的仓库里、用伪造的终端提供输入。agent 不在真实仓库上运行它。
- 被 git 忽略的文件只移到回收目录；什么时候才真正删除，见 design 的 [DSGN-N](../design/spec-cleanup-design.md)。
- 改 `docs/` 下已有的 markdown 时，每次修改的大小有上限，见 SDD 的 [PRD-C](../../../prd/spec-driven-development-prd.md)。
- 改 walter-worker 仓库之前，先读它的 `CLAUDE.md` 和 `CLAUDE.local.md`。
- 重跑安装脚本之前先问用户。它会删掉上次装过、这次不再产生的路径。

## IMPL-A — 扫描命令

**状态：** 已完成 2026-12-14（分支 feat/spec-cleanup）

**目标：** 写扫描脚本 `skills/spec-organize/spec_cleanup_scan.py`，只读。
它接收仓库路径，按 design 的 [DSGN-B](../design/spec-cleanup-design.md) 找文件，按 [DSGN-C](../design/spec-cleanup-design.md) 算多旧，按 [DSGN-D](../design/spec-cleanup-design.md) 查引用（包括同名文件、目录和网页目录的规则；网页目录是装着导出的网页和它的样式、图片的目录），按 [DSGN-E](../design/spec-cleanup-design.md) 和 [DSGN-H](../design/spec-cleanup-design.md) 分类，按 [DSGN-I](../design/spec-cleanup-design.md) 写出清单。
查 tracker 用 `gh`；读哪个仓库、读到哪里为止、查不到时怎么办，也按 [DSGN-D](../design/spec-cleanup-design.md)。
查引用的那部分写成执行脚本也能调用的函数，IMPL-B 要用它重新查。
动手前确认一件事：安装脚本会把 skill 目录顶层的 `.py` 文件一起复制过去。

**依赖：** 无。**挡住：** IMPL-B、IMPL-C、IMPL-E、IMPL-F。

**Verify:** test-plan 的 TST-A 到 TST-I、TST-Q、TST-Z 到 TST-AD、TST-AF、TST-AG、TST-AL 通过。

## IMPL-B — 执行命令

**状态：** 已完成 2026-12-14（分支 feat/spec-cleanup）

**目标：** 写执行脚本 `skills/spec-organize/spec_cleanup_apply.py`，和扫描脚本是两个文件。它读一份清单，按 design 的 [DSGN-J](../design/spec-cleanup-design.md) 做：终端上的当场确认、删之前的逐项复查、怎么移走文件、写日志。
回收目录和到期清空按 [DSGN-N](../design/spec-cleanup-design.md) 做。
部分清理也由它做，按 [DSGN-F](../design/spec-cleanup-design.md) 裁剪。
清单过期、清单开头写着“没有查 tracker”、或者没有确认过的项时，什么都不删。

**依赖：** IMPL-A。**挡住：** IMPL-E。

**Verify:** test-plan 的 TST-J 到 TST-N、TST-U 到 TST-Y、TST-AH 到 TST-AK 通过；TST-O 里裁剪的那一半通过。

## IMPL-C — agent 的步骤

**状态：** 已完成 2026-12-14（分支 feat/spec-cleanup）

**目标：** 写 `skills/spec-organize/CLEANUP.md`，讲 agent 在扫描和执行之间做的两件事：判断部分被引用的文件留哪几节，把行号范围写进清单（DSGN-F）；找出还没进 spec 的结论，并填“内容已读”栏（DSGN-G）。
这份文件要写明：agent 不运行执行脚本，把清单交给人，由人在终端上运行。
在 `skills/spec-organize/SKILL.md` 里加一行指向它。`SKILL.md` 已经有 508 行，只加这一行，不把步骤写进去。
spec-organize 属于 spec bundle（一起发布、带同一个版本号的一组 SDD skill），改完要用 `tools/build_spec_skills.py` 重建版本号。

**依赖：** IMPL-A。**挡住：** IMPL-E。

**Verify:** test-plan 的 TST-O、TST-P、TST-AE 通过；`python3 tools/check_skills.py skills/spec-organize` 通过。

## IMPL-D — 改标准的文字

**状态：** 已完成 2026-12-14（分支 feat/spec-cleanup）

**目标：** 按 design 的 [DSGN-L](../design/spec-cleanup-design.md) 改两份文件：`skills/spec-organize/CONTENT-PRIORITY.md` 的 Trimming procedure，和 `skills/spec-organize/SPEC-HEALTH.md` 的 Duplication 一节。
`skills/spec-organize/tests/must_registry.yaml` 按行引用标准里的句子；如果引的句子挪了位置，要刷新它。

**依赖：** 无。**挡住：** 无。

**Verify:** test-plan 的 TST-R 通过；`python3 -m pytest -q skills/spec-organize/tests tests` 里和标准文字有关的测试通过。

## IMPL-E — 在 walter-worker 上跑第一次

**Status:** in progress: 清单已生成（2026-12-26），等用户确认并运行执行脚本

**目标：** 对 walter-worker 的 master 检出运行扫描，agent 按 `CLEANUP.md` 读候选，把清单交给用户确认，然后由用户自己在终端上运行执行脚本。
只读预览（2026-12-14，没有写清单）：walter-worker 有 60 行候选，59 行在 `raw/html-ppt` 下，都是“可能被引用”；the-super-lab 没有候选。
正式清单 2026-12-26 生成，也是 60 行，agent 读过全部内容。清单的有效期（design 的 [DSGN-I](../design/spec-cleanup-design.md)）到 2027-01-02 为止；过期要重新扫描。
2026-12-12 的试算给出 132 个候选，几乎都在 `docs/features/self-evolving-agent/raw/demo-html` 和 `raw/html-ppt`。按本设计算出的数只会更少，因为还要查提交信息和 tracker。
walter-worker 有 18 个提交到 git 的 `research/` 文件。它们如果成了候选，删除之后的提交由用户决定。
the-super-lab 自己也扫一遍，包括每个工作目录；试算里它没有超过三个月的文件。

**依赖：** IMPL-A、IMPL-B、IMPL-C。**挡住：** 无。

**Verify:** test-plan 的 TST-S 通过。

## IMPL-F — 定时扫描

**状态：** 已完成 2026-12-26（cron 已挂上，TST-T 通过）

**目标：** 把扫描命令挂到定时任务上；挂在哪里、什么时候跑，见 design 的 [DSGN-K](../design/spec-cleanup-design.md)。合并、装好之后再挂上并跑 TST-T。
定时任务里只能出现扫描命令。

**依赖：** IMPL-A。**挡住：** 无。

**Verify:** test-plan 的 TST-T 通过。

## Execution order

1. IMPL-A、IMPL-D（互不依赖，可以同时做）
2. IMPL-B、IMPL-C（都等 IMPL-A，可以同时做）
3. IMPL-E（等 IMPL-A、IMPL-B、IMPL-C）
4. IMPL-F（等 IMPL-A）

## Acceptance Criteria

- test-plan 的用例全部通过，行为场景达到 test-plan 写的门槛。
- `python3 tools/run_spec_checks.py` 报的问题不多于改动前，而且没有一个在 spec-cleanup 下。
- `python3 tools/check_skills.py` 报 0 个问题。
- 在 walter-worker 上跑完第一次之后，试算出的每个候选都有去向：删掉、保留并写明原因，或者内容已搬进 spec。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-12-14 | IMPL-A 到 IMPL-D 已完成；加状态行；IMPL-E 写上只读预览的结果 |
| — | 2026-12-12 | 初版：IMPL-A 到 IMPL-F（ARD-A 到 ARD-I） |
| — | 2026-12-13 | 独立审查后：扫描和执行分成两个文件；IMPL-B 加终端确认、复查和裁剪；IMPL-E 由用户运行执行脚本；QUES-G 阻塞 IMPL-B |
| — | 2026-12-13 | QUES-G 已定：IMPL-B 加回收目录和到期清空（ARD-J），不再阻塞 |
| — | 2026-12-26 | IMPL-A 的 Verify 加上 TST-AL；执行顺序去掉已经定了的 QUES-E；解释网页目录 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-27 | Global Constraints、IMPL-A、IMPL-B、IMPL-D、IMPL-E、IMPL-F 里抄的规则去掉，改成引用 design 的 DSGN-B 到 DSGN-F、DSGN-H 到 DSGN-L、DSGN-N 和 SDD 的 PRD-C（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
