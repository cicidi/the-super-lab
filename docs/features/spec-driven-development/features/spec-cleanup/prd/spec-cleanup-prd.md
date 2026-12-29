---
feature: spec-cleanup
type: prd
state: draft
health: active
owner: cicidi
last_verified: 2026-12-13
---

# Spec Cleanup — 清理旧的调研和原始材料的需求

## Overview

spec 文档旁边有两类辅助材料：`raw/` 目录放原始材料（调研笔记、审查报告、导出的页面、日志），`research/` 目录放调研结果。
它们只增不减。时间一长，里面大部分内容没有任何文档再提到，人也看不过来。

本 feature 给这两类材料加一个保留期：超过三个月、又没有被引用的内容，定期清掉（PRD-B）；只留下还能当证据的部分。
结论和决定不应该只留在这两类目录里，它们应该写在 spec 文档里。

设计见 [design](../design/spec-cleanup-design.md)，决策见 [decision-history](../decision-history/spec-cleanup-decision-history.md)，任务见 [impl-plan](../impl-plan/spec-cleanup-impl-plan.md)，验收见 [test-plan](../test-plan/spec-cleanup-test-plan.md)。
进度记在 tracker 的地图 issue：cicidi/agent-job-tracker#32。

## Goals and Success Metrics

- 目标一：`raw/` 和 `research/` 里只剩下有人引用的材料，和不到三个月的材料（PRD-B）。
- 目标二：不误删证据。被引用的内容（PRD-C）一份都不删。
- 目标三：不丢结论。只存在于 `raw/` 里的结论或决定，先搬进 spec，再清理。
- 衡量：在 walter-worker 仓库跑第一次之后，2026-12-12 试算出的 132 个候选文件都有了去向：删掉、保留并说明原因，或者内容已搬进 spec。

## Functional Requirements

**PRD-A 清理对象。** 清理的是 feature 目录下 `raw/` 和 `research/` 两类目录里的文件，以及文件里的内容（用户 2026-12-12，会话 8f2adb13）。

**PRD-B 清理条件。** 一份内容同时满足两条才算候选：超过三个月；没有被引用。两条缺一条都不清。

**PRD-C 什么算被引用。** 三种情况都算：仓库里的文档（提交了的和还没提交的草稿）出现了它的路径、文件名或锚点（文档内某一节的链接位置）；git 的提交信息里提到它；tracker 里没有关闭的 issue 提到它（ARD-B）。

**PRD-D 三个月从哪天算。** 被 git 忽略的文件按最后修改时间算；提交到 git 的文件按最后一次提交的时间算（ARD-C）。

**PRD-E 部分被引用的文件。** 一个文件大部分内容没被引用时，留下被引用的部分，其余清掉。扫描脚本只负责找出这样的文件；留哪几节由 agent 提出，人确认；确认之后由执行脚本裁剪（ARD-D）。

**PRD-F 只留证据，结论进 spec。** 清理之后，这两类目录里只保留能当证据的东西。结论和决定应该在 spec 文档里。一条结论如果只存在于 `raw/` 或 `research/` 里，就不删它所在的内容，先把它列为“要搬进 spec 的内容”，搬完再清（ARD-G）。

**PRD-G 明显重复的内容。** 内容完全相同的文件自动列进清单，不管它们多旧；这是 PRD-B 的一个例外。只是相近的，列出来给人看，不自动处理（ARD-E）。
完全相同的几份里留哪一份：先留有引用的；都没有引用时，留已经提交到 git、之后没有改过的；还分不出来，留较新的。几份都有引用时都留着。

**PRD-H 删之前要人确认。** 每次清理先出一份清单。用户确认之后才删，没确认的一项都不删（ARD-A）。确认必须出自人：agent 只能把用户说过的确认照着填进清单，不能自己决定确认哪一项，也不能替人执行删除（design 的 DSGN-J）。

**PRD-I 定期运行。** 清理能手动运行，也能挂到定时任务上。定时运行只出清单，不删任何东西（ARD-F）。

**PRD-J 最高的清理优先级。** spec 已经有一个“文档要变短时先删什么”的顺序（`skills/spec-organize/CONTENT-PRIORITY.md` 的 Trimming procedure）。“`raw/` 里长期没人用的内容”加在这个顺序的最前面（ARD-I）。

**PRD-L 删错了能拿回来。** 被 git 忽略的文件确认后先移到回收目录，放满 30 天才真正删除，期间可以拿回来（ARD-J）。

**PRD-K 范围。** 所有用 SDD 的仓库都适用，先做 the-super-lab 和 walter-worker。一个仓库有多个工作目录（git worktree，同一个仓库的多份检出）时，每个工作目录的 `raw/` 分别扫（ARD-H）。

## Out of Scope

- `docs/state/` 目录。用户没有提到它，这次不清（design 的 QUES-C）。清理功能自己的清单和日志放在它下面，但不清它。
- 提交到 git 的 spec 正文里重复陈述的事实。它已经有规则：换成指向权威文档的链接（`CONTENT-PRIORITY.md` 的 Trimming procedure 里“把重复陈述的事实换成链接”那一步，`SPEC-HEALTH.md` 的 Duplication 一节）。
- 自动删除。任何情况下都不会没有人确认就删（PRD-H）。
- tracker 里的 issue 和评论。

## Resources Needed

- 限制：`raw/` 被 git 忽略，删除之后无法从 git 恢复，所以先放回收目录（PRD-L）。提交到 git 的 `research/` 文件删除后可以恢复。
- 偏好：用户希望能推荐的由 agent 定，只把关键的问题留给用户（会话 8f2adb13）。
- 时间：UNKNOWN，用户没有给期限。
- 资源：tracker 在 GitHub 上时，查 issue 要用 `gh` 命令行工具，并且已登录。
- 工具：`git`、`gh`、Python 3。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-12-12 | 初版：PRD-A 到 PRD-K，来自用户 2026-12-12 的需求和对九个问题的确认（ARD-A 到 ARD-I） |
| — | 2026-12-13 | 独立审查后：PRD-G 写明是 PRD-B 的例外；PRD-H 写明确认必须出自人 |
| — | 2026-12-13 | 新增 PRD-L：先放回收目录，30 天后再删（ARD-J） |
| — | 2026-12-26 | PRD-G 写明完全相同的几份里留哪一份（tracker #156）；design 的 DSGN-H 和脚本已经这样做 |
| — | 2026-12-26 | PRD-H 写清：agent 只能照用户说过的确认来填，和 DSGN-I 一致 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-27 | 目标二不再抄“什么算被引用”，改成引用 PRD-C；Overview、目标一和 Out of Scope 的“自动删除”注明 PRD-B、PRD-H（SDD 的 ARD-EF） |
| 0.1.2 | 2026-12-27 | 按 ARD-EK（SDD 的决定）删掉 User Stories：三条说的事在 Overview、PRD-B、PRD-F、PRD-H 和 Resources Needed 里都有；按例外做（ARD-ED；这次改动是用户要求的） |
| 0.1.3 | 2026-12-28 | Resources Needed：只有 tracker 在 GitHub 上时才要 `gh`（the-super-lab #147） |
