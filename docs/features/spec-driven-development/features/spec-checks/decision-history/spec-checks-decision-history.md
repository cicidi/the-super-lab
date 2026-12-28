---
feature: spec-checks
type: decision-history
state: draft
health: active
owner: cicidi
last_verified: 2026-12-25
---

# Spec Checks — 决策记录

本篇记录 spec 检查、评测和闸门这三块里，属于本 feature 自己、现在还生效的决定。
需求见 [PRD](../prd/spec-checks-prd.md)，设计见 [design](../design/spec-checks-design.md)。
每一条的出处都是一个 commit，2026-12-25 按 commit `660a6b1` 核对过；没有为了解释代码而编造的决定。
出处里找不到的事写 UNKNOWN，并写明要问谁、问什么。

这三块里还有很多做法，是 spec-driven-development（下面叫 SDD，本仓库先写 spec 再开发的那套做法）或 skill-factory 定下的。
它们不是本 feature 的决定，所以不进下面的 Decision Log；最后一节的表只列出它们在哪里，规则和理由留在原处。

本篇用到的几个词：ARD 是一条决定的编号前缀。
git 钩子是 git 在提交或 push 时自己运行的脚本。
CI 指 push 之后在 GitHub 服务器上自动运行的 workflow。
判分指请语言模型判断脚本查不了的规则；复核结论文件是记着这些结论的已提交文件；语料是发给模型看的全部文字。
机械闸门是把所有不调用模型的检查按固定顺序跑一遍的脚本。
这些词在 design 的各个分篇里有更完整的解释。

## Decision Log

| ID | Date | Decision |
|---|---|---|
| ARD-G | 2026-12-27 | 标注 BAD-A（文档漏登记进 INDEX）由脚本判，不再问判分模型 |
| ARD-F | 2026-12-26 | `master` 有分支保护：`check-skills` 和 `mechanical` 两个检查不过，就不能合并 |
| ARD-E | 2026-12-05 | `pre-push` 钩子和测试共用的设置文件，在做任何事之前先清掉 git 绑定仓库的环境变量 |
| ARD-D | 2026-11-24 | 被 push 的 commit 的结论过期时，`pre-push` 钩子重新判分，并拦下这次 push；结论全部通过时，它自己提交两个结论文件 |
| ARD-C | 2026-11-24 | 结论文件新不新鲜，是机械闸门的一步；判分的语料只收工具索引里列出的工具 |
| ARD-B | 2026-11-04 | 真实的 spec 目录由一份已提交的「问题个数」基线把关 |
| ARD-A | 2026-11-04 | 所有不调用模型的检查由一个脚本运行；CI 的 workflow 只调用这个脚本 |

## Evidence Appendix

<a id="ard-g"></a>

### ARD-G

**Depends on:** none

**原因。** 模型只看到 `docs/INDEX.md` 的节选，答不准这一条：12-26 和 12-27 几次有分歧，每次都由 Claude 用脚本核对出没有漏登记，push 却要为此停一次（tracker #158）。

**规则。** 见评测分篇的 [DSGN-M](../design/spec-checks-design-evaluation.md#dsgn-m--判分脚本) 和 [DSGN-N](../design/spec-checks-design-evaluation.md#dsgn-n--打分)。

**放弃的方案。** 把整份 INDEX 给模型看：别的 feature 加一行，结论就过期。删掉这一条标注：分数 2 的分母会变，和以前的分数比不了。

**谁定的。** 用户 2026-12-27（会话 c6dbb676）：「BAD-A 改成用脚本判断」。

<a id="ard-f"></a>

### ARD-F

**依赖：** [ARD-A](#ard-a)

**原因。** `master` 原来没有分支保护，红的检查只是提示，照样能合并（QUES-L）。用户让 agent 自动合并 pull request 以后，要有一道不靠 agent 自觉的关。

**规则。** 两个检查必须通过，对仓库主人也一样。设置写在闸门分篇的 [DSGN-V](../design/spec-checks-design-gates.md#dsgn-v--ci-workflow)。因为一个没有启动的检查会让 pull request 永远不能合并，这两个 workflow 在每个 pull request 上都跑，不再按路径挑。

**代价。** 只改了一行 README 的 pull request 也要等两个检查跑完。不能再直接 push 到 `master`。CI 自己坏了的时候，要由仓库主人先去 GitHub 上关掉保护。

**放弃的方案。** 要求别人审批：仓库只有一个人，没有人能批。要求分支先跟上 `master`：几个 session 同时开 pull request 时，每合并一个，其他的都要重跑。把 `spec-site.yml` 也设成必过：它只在合并以后跑。

**谁定的。** 用户 2026-12-26 同意加保护，条件是「CI 不过就不能合并」。对仓库主人也生效、不要求审批、不要求跟上 `master`、去掉路径条件，是 agent 定的。

<a id="ard-e"></a>

### ARD-E

git 给在 linked worktree（用 `git worktree add` 另开的工作目录）里运行的钩子设 `GIT_DIR` 这样的环境变量。
`pre-push` 钩子在第二个 worktree 里干活，还会启动在临时目录里建仓库的测试；带着这些变量，那些命令就作用到正在被 push 的仓库上。
2026-12-05 的一次 push 因此在分支上多了两个测试提交，并把共享配置里的 `core.bare` 设成了 true，之后主检出拒绝执行任何 git 命令。
修法是在钩子的开头和 `skills/spec-organize/tests/conftest.py` 里清掉这些变量，这样不管从哪个钩子启动，测试都是安全的；同时加了两个重放这个场景的测试。
被放弃的方案：UNKNOWN，这个提交没有提到别的做法；要问 cicidi 当时有没有考虑过别的修法。
出处：commit `1250dd5`。

<a id="ard-d"></a>

### ARD-D

判分的语料把检查模块也收进去，作为规则被执行的证据。
所以只要改了 SDD 的文档、skill、检查模块、MUST 清单或者标注，两个结论文件就都过期，机械闸门随后在 CI 里失败。引入钩子的提交说，那个分支上失败的 CI 运行大多是这个原因。
钩子在一个临时的 worktree 里检查被 push 的 commit；结论过期时在那里重新判分、跑整个闸门、提交两个刷新过的文件，并拦下这次 push，让下一次 push 带上它们。
提交说明里写着它在一个沙盒克隆里手工试过：结论新鲜的 push 大约一秒通过；改了一个检查模块以后，钩子重新判分并提交，第二次 push 通过。
被放弃的方案：UNKNOWN，这个提交没有提到别的做法（例如在 CI 里重新判分）；要问 cicidi。
出处：commit `d7211bf`；`README.md`（commit `660a6b1`）里讲钩子的一段。

**后来的修改。** 2026-12-16 起，钩子经 `claude` 命令行判分，不再要密钥；有条目没通过时不提交，把结论留在工作目录里等 Claude 核对（commit `6254d15` 和 `a20cb99`，跟随 SDD 的 ARD-DG）。钩子现在的步骤在 design 闸门分篇的 DSGN-T。

<a id="ard-c"></a>

### ARD-C

在这次改动之前，判分的语料收 `tools/` 下的每个 Python 文件，所以加一个不相干的工具也会让结论过期。
现在语料只收 `tools/README-SDD.md` 列出的工具，再去掉生成类的脚本和评测脚本自己；测试 `test_judge_freshness.py` 也加进了机械闸门跑的名单。
它带来的一个后果是：在工具索引里加一个工具或删一个工具，语料就变了。
被放弃的方案：UNKNOWN，这个提交没有提到别的做法；要问 cicidi。
出处：commit `6337632`，提交说明里有一句 "judge corpus uses the SDD tools manifest (unrelated tools no longer stale the judgments); freshness test now in run_mechanical.sh"。

<a id="ard-b"></a>

### ARD-B

`tools/tst_g_real_tree.py` 把每个列出的路径上的问题个数和 `skills/spec-organize/tests/tst_g_baselines.txt` 比，有任何不同就失败。
旁边的说明 `TST-G.md` 写着，只有用户同意了 spec 的改动才更新基线。
按 commit `660a6b1`，列出的路径只有 SDD 这一个 feature，0 个问题。
理由：UNKNOWN，提交说明只说加了什么；要问 cicidi 为什么用个数而不是逐条比。
被放弃的方案：UNKNOWN，同上。
出处：commit `9acdd59`。

<a id="ard-a"></a>

### ARD-A

脚本 `skills/spec-organize/tests/run_mechanical.sh` 里是检查的名单。
workflow `sdd-mechanical.yml` 是为了调用它而加的；同一天又在 `tools/` 下加了一层包装 `tools/run_sdd_mechanical.sh`。
理由：UNKNOWN，两个提交说明都只说加了什么；要问 cicidi。
被放弃的方案：UNKNOWN，同上。
出处：commit `38f4f68`（workflow）和 commit `145fa8a`（包装）。

## 别处定下、本 feature 跟着做的决定

下表每一行是别的 feature 的一条决定，本 feature 的工具照着它做。
这里只给一个标签和链接，规则本身和理由在链接的那一条里；第三栏是本 feature 的 design 里写到它的条款。
「SDD」后面的链接指 [SDD 的决策记录](../../../decision-history/spec-driven-development-decision-history.md)；「skill-builder」指 skill-factory 的子 feature skill-builder 的决策记录。

| 主题 | 定下它的决定 | 本 feature 写到它的地方 |
|---|---|---|
| 测试和工具放在哪 | SDD 的 [ARD-Q](../../../decision-history/spec-driven-development-decision-history.md#ard-q) | 范围分篇的 DSGN-X |
| 评测的两个分数 | SDD 的 [ARD-R](../../../decision-history/spec-driven-development-decision-history.md#ard-r) | 评测分篇的 DSGN-N |
| 外部的参照 spec | SDD 的 [ARD-BD](../../../decision-history/spec-driven-development-decision-history.md#ard-bd) | 评测分篇的 DSGN-L |
| 规则分 MUST 和 NICE 两级 | SDD 的 [ARD-BN](../../../decision-history/spec-driven-development-decision-history.md#ard-bn) | spec 检查分篇的 DSGN-C |
| 判分跑几次、几票算数、谁来核对 | SDD 的 [ARD-CJ](../../../decision-history/spec-driven-development-decision-history.md#ard-cj) | 评测分篇的 DSGN-M |
| 模型写的、模型判的用例跑几次、整套怎么算 | SDD 的 [ARD-EJ](../../../decision-history/spec-driven-development-decision-history.md#ard-ej) | spec 检查分篇的 DSGN-H-A，评测分篇的 DSGN-Y |
| 改 spec 的提交要带的两行 | SDD 的 [ARD-CQ](../../../decision-history/spec-driven-development-decision-history.md#ard-cq) 和 [ARD-CT](../../../decision-history/spec-driven-development-decision-history.md#ard-ct) | 闸门分篇的 DSGN-S |
| 只改任务状态和测试结果的提交 | SDD 的 [ARD-DE](../../../decision-history/spec-driven-development-decision-history.md#ard-de) | 闸门分篇的 DSGN-S |
| spec 网站在哪里部署 | SDD 的 [ARD-DA](../../../decision-history/spec-driven-development-decision-history.md#ard-da) | 闸门分篇的 DSGN-V |
| 本机的功能开关 | SDD 的 [ARD-DF](../../../decision-history/spec-driven-development-decision-history.md#ard-df) | 评测分篇的 DSGN-K 和 DSGN-M |
| 判分用哪个模型、怎么调用 | SDD 的 [ARD-DG](../../../decision-history/spec-driven-development-decision-history.md#ard-dg) | 评测分篇的 DSGN-M 和 DSGN-Q |
| 流程图代码和行数上限 | SDD 的 [ARD-DH](../../../decision-history/spec-driven-development-decision-history.md#ard-dh) | spec 检查分篇的 DSGN-D |
| 未决问题清单放哪里、算不算行数 | SDD 的 [ARD-DJ](../../../decision-history/spec-driven-development-decision-history.md#ard-dj) | spec 检查分篇的 DSGN-D |
| skill 检查脚本，以及它进 CI 和 `pre-commit` 钩子 | skill-builder 的 [ARD-K](../../../../skill-factory/features/skill-builder/decision-history/skill-builder-decision-history.md#ard-k) 和 [ARD-L](../../../../skill-factory/features/skill-builder/decision-history/skill-builder-decision-history.md#ard-l) | 闸门分篇的 DSGN-W 和 DSGN-S |
| skill 检查脚本后来加的检查项 | skill-builder 的 [ARD-M](../../../../skill-factory/features/skill-builder/decision-history/skill-builder-decision-history.md#ard-m) 和 [ARD-N](../../../../skill-factory/features/skill-builder/decision-history/skill-builder-decision-history.md#ard-n)；skill-factory 的 [ARD-I](../../../../skill-factory/decision-history/skill-factory-decision-history.md#ard-i) 和 [ARD-J](../../../../skill-factory/decision-history/skill-factory-decision-history.md#ard-j) | 闸门分篇的 DSGN-W |

## Change Log

| Version | Date | Description |
|---|---|---|
| 0.1 | 2026-12-25 | 新建：ARD-A 到 ARD-E，以及一张别处定下的决定的对照表 |
| 0.2 | 2026-12-25 | 对照表加一行：SDD 的 ARD-DJ |
| 0.3.0 | 2026-12-26 | 新增 ARD-F：`master` 有分支保护 |
| 0.4.0 | 2026-12-27 | 新增 ARD-G：BAD-A 由脚本判 |
| 0.5.0 | 2026-12-27 | 来源说明里的「skill」改成「skill-builder」：skill-factory 的那个子 feature 已改名 |
| 0.6.0 | 2026-12-27 | 对照表加一行：SDD 的 ARD-EJ |
