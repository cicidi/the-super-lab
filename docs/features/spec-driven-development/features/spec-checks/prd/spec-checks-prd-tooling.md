---
feature: spec-checks
type: prd
state: draft
health: active
owner: cicidi
last_verified: 2026-12-25
---

# Spec Checks — PRD 分篇：检查、评测和闸门

本篇是 [PRD 入口](spec-checks-prd.md)的一个分篇。
入口只点了 spec 检查器的名。本篇补上其余那些自动检查 spec 和 skill 的工具的需求。
skill 指放在仓库里、教 AI 编程助手怎么做一类事的说明文件夹；spec 指一个 feature 的那组 spec 文档。

这些需求是 2026-12-25 按 commit `660a6b1` 的代码倒推写下的：代码现在这样做，本篇把它写成「应该这样做」。
2026-12-26 又按 commit `ab64b7d` 的代码补写了 PRD-O 到 PRD-V，并补全了 PRD-E（tracker #156）。
这是写本篇的 agent（照说明做事的 AI 编程助手）的推断，没有找到用户逐条确认的记录，见 [design 的未决问题](../design/spec-checks-design.md#open-questions)里的 QUES-N。

## Overview

这个仓库里有 skill，也有规定它们的 spec 文档。有三类自动化守着它们的质量。

- **检查**：读 spec 文档、报告违规的脚本，不调用语言模型。
- **评测**：用语言模型生成样例 spec，给它们打分，再请模型判断脚本查不了的规则。
- **闸门**：检查失败时会拦下一个动作的地方。动作可以是一次提交、一次 push，或者一次 CI 运行；CI 指 push 之后 GitHub 自动执行的 workflow。

这些工具大部分是为 spec-driven-development 这个 feature（下面叫 SDD，本仓库先写 spec 再开发的那套做法）做的。它们执行的规则、测试用例和分数，由 SDD 的文档规定，不是本 feature 的需求，这里不重复。
本 feature 要求的是这些工具能被运行、能被信任：每个工具的启动方式和报告方式是可预期的；闸门拦下该拦的动作；没有哪个命令在用户不知道的情况下调用模型。
[design](../design/spec-checks-design.md) 写了代码现在的行为，包括它没达到需求的地方。

## Goals and Success Metrics

| 目标 | 怎样算达到 |
|---|---|
| 违反规则的改动在进 `master` 之前被发现 | 每道闸门在它该失败的情况下以非 0 的退出码结束；碰了 skill、工具或 spec 的每个 pull request 和每次到 `master` 的 push，CI 都运行机械闸门 |
| 在自己的机器上和在 CI 里得到同一个答案 | CI 运行的就是开发者运行的那个脚本，不另加自己的步骤 |
| 不会在不知情时调用模型 | 只有 design 点名的工具调用模型；它们都经 `claude` 命令行调用，自己不读密钥；CI 里不调用 |
| 一个检查只有被证明过才被信任 | 每个检查模块都有一个它必须查出来的样例；仓库里的每条模型结论都对得上它判的那份内容 |

退出码是一个命令结束时交给 shell 的数字，0 表示成功。机械闸门是把所有不调用模型的检查按固定顺序跑一遍的脚本。

## User Stories

1. 作为维护者，我想用一条命令知道我的改动能不能过 CI，这样我不用等 push 以后看到红的检查才知道。
2. 作为写 spec 的人，我想让忘了 tracker 一行或审查记录（提交信息里写审查结果的那一行 `Spec-Review:`）的提交当场被拦下，并看到能被接受的写法，这样我能在提交建立之前改好。tracker 指记工单和进度的地方。
3. 作为仓库的主人，我想确切知道哪些命令会把我的文件发给模型、发了什么，这样我能决定什么时候运行它们。
4. 作为改了一个检查模块的贡献者，我想让过期的模型结论在我的 push 到达服务器之前被刷新，这样 CI 不会因为一个和我的改动无关的原因失败。

## Functional Requirements

编号接着入口的 PRD-B 往下排。字母 F 和 N 跳过，因为入口里较早的编号 PRD-F4 和 PRD-N1 是以它们开头的。PRD-A 和 PRD-F1 到 PRD-F3 已删，编号不再用。

| ID | 需求 |
|---|---|
| **PRD-C** | spec 检查器用一条命令检查一个 feature 目录或整棵 `docs/features/`。它把每个问题打印成检查编号、路径和说明；当且仅当至少违反了一条 MUST 规则时，以非 0 的退出码结束。MUST 规则指违反了就算失败的规则。 |
| **PRD-D** | 每个检查模块都由样例证明：一个它必须报出来的反例，和任何检查都不能报的正例。没有被任何运行器用到的样例目录或审查案例，会让闸门失败。 |
| **PRD-E** | MUST 清单保持完整、前后一致：扫描到的每条 MUST 规则都在清单里，扫描范围是 SDD 的 design 入口、document-standard 和 pipeline 两个子 feature 的 design 和分篇；每条由脚本判断的规则写的检查模块都存在；每条规则的出处那一行仍然是它的原文；其中任何一点不成立，闸门失败。MUST 清单是列出这些规则的那个文件。 |
| **PRD-G** | 有一份已提交的基线，记着真实的 spec 目录预期报出多少个问题。个数不一样，闸门失败。 |
| **PRD-H** | 由一个脚本，也就是机械闸门，运行所有不需要模型的检查。CI 运行的是同一个脚本。 |
| **PRD-I** | 每种错误在最早能看见它的地方被拦下：暂存了格式不对的 skill 文件的提交；改了 spec 却没带那两行记录的提交；模型结论已经过期的 push；以及一次 CI 运行，CI 不过就不能合并到 `master`。被拦下的动作要打印哪里不对、怎样才能通过；只有用户能决定绕过一道闸门。 |
| **PRD-J** | 只有 design 点名的工具调用模型。调用都经 `claude` 命令行；工具自己不读、不保存任何 API 密钥，只把运行时的环境变量原样交给命令行。找不到命令行时，工具报一句话就停，什么都不写。没有任何 CI 任务调用模型。 |
| **PRD-K** | 模型的结论和它判的那份内容的指纹一起提交。内容变了，闸门失败，直到重新得出结论。指纹是那份内容的摘要，内容变一个字它就变。 |
| **PRD-L** | 评测生成的产出，也就是样例 spec 和报告，从不提交。为评测做准备的检查不调用模型。 |
| **PRD-M** | 每个 Python 工具都在仓库里用 `python3` 启动，用退出码表示失败，并且不改任何文件，除非 design 把它列为会写文件的工具。 |
| **PRD-O** | push 前重新判分以后，有条目没通过时，新结论留在工作目录里，不提交，也不丢弃，等人核对以后再提交。 |
| **PRD-P** | 判分只统计问到的条目：模型多答的不算，问了没答的那一票算没通过。发给模型的材料里，每个文件都标明行数。 |
| **PRD-Q** | 判分时，把要判的每一条的原文交给模型，MUST 规则还带上出处。模型的回答里没有条目列表时，这次判分不算数，不写结论文件。 |
| **PRD-R** | 判 MUST 规则有一个严格模式，由本机开关（只在这台机器上生效的设置）`judge-strict` 控制，默认关闭。打开以后，只有真的有步骤、检查或测试在执行，并且没有文档违反的规则，才算通过。 |
| **PRD-S** | 生成样例 spec 时，把 spec-write 的说明一起交给模型。检查脚本查出的问题交回模型修改，默认最多两轮；本机开关 `gold-eval-repair` 关掉时不改。 |
| **PRD-T** | 指纹只盖住被判的内容。`docs/INDEX.md` 里只算和这些内容有关的行，所以别的 feature 加、删、改自己的行，不会让结论过期。 |
| **PRD-U** | 机械闸门对每个顶层 feature 目录都运行 spec 检查器，并运行仓库里两个测试目录的全部测试。已提交的 MUST 结论里有没通过的条目时，它也失败。 |
| **PRD-V** | spec 检查器检查 impl-plan 里任务状态和 test-plan 里测试结果的写法。没写状态或结果的旧任务和旧用例不报。 |

PRD-J 没有规定命令行用哪个凭据：环境里同时有登录和密钥变量时它用哪一个，是 UNKNOWN，见 design 评测分篇的 [DSGN-Q](../design/spec-checks-design-evaluation.md#dsgn-q--每一处调用模型的地方)。
PRD-M 只管 Python 工具。机械闸门和三个 git 钩子是 shell 脚本，不在这条需求里；另有一个已知的例外，`tools/tst_a_registry_stats.py` 只报告数字，退出码永远是 0。

## Out of Scope

- spec 文档必须遵守的规则、测试用例和打分公式：归 SDD。
- 判分用哪个模型、怎么投票：归 SDD（它的 [ARD-DG](../../../decision-history/spec-driven-development-decision-history.md#ard-dg) 和 [ARD-CJ](../../../decision-history/spec-driven-development-decision-history.md#ard-cj)）。
- 生成和发布 spec 网站，以及给 skill 盖版本戳：归 SDD。
- auto-tdd、bug、spec-review 这几个 skill 本身，以及 skill 文件的格式规则：归 skill-factory 和 SDD。对照表是 [design 范围和风险分篇](../design/spec-checks-design-scope-and-risks.md)的 DSGN-X。
- 检查脚本怎么装、怎么用在别的仓库上：归 SDD（[SDD 的 ARD-CP](../../../decision-history/spec-driven-development-decision-history.md#ard-cp) 和 [ARD-DU](../../../decision-history/spec-driven-development-decision-history.md#ard-du)）。
- Cursor 的云端 Bugbot，入口里已经写了。

## Resources Needed

入口的 [Resources Needed](spec-checks-prd.md#resources-needed) 写了五项，其中三项是 `UNKNOWN`。本篇补上工具这一部分：

- 限制：UNKNOWN。要问 cicidi：模型调用有没有用量上限。push 前刷新一次结论是 10 次调用；每次发多少字符，见 design 闸门分篇的 [DSGN-T](../design/spec-checks-design-gates.md#dsgn-t--pre-push-钩子)。
- 偏好：判分用 Claude Haiku，经 `claude` 命令行调用，不用 DeepSeek（[SDD 的 ARD-DG](../../../decision-history/spec-driven-development-decision-history.md#ard-dg)）。别的偏好：UNKNOWN，要问 cicidi。
- 时间：UNKNOWN。要问 cicidi：design 里列为未决问题的那些缺口，有没有要补上的期限。
- 资源：一个能用的 `claude` 命令行，供判分、生成 gold（打分用的参照案例）和可读性运行使用。工具自己不读 API 密钥。
- 工具：Python 3、Bash、git、pytest（Python 的测试运行器）和 PyYAML（读写 YAML 文件的 Python 包）。哪个工具需要哪个包，见 [design 范围和风险分篇](../design/spec-checks-design-scope-and-risks.md#implementation-decisions)。

## Change Log

| Version | Date | Description |
|---|---|---|
| 0.1 | 2026-12-25 | 新建，PRD-C 到 PRD-M |
| 0.2 | 2026-12-26 | 跟上入口删掉的四条需求（SDD 的 ARD-DL） |
| 0.2.1 | 2026-12-26 | 脚本用在别的仓库上已经做了（SDD 的 ARD-DU） |
| 0.3.0 | 2026-12-26 | 新增 PRD-O 到 PRD-V；PRD-E 加上「清单要完整」。都是按代码补写的，不是用户逐条定的（tracker #156） |
| 0.3.1 | 2026-12-26 | 解释审查记录和本机开关 |
| 0.4.0 | 2026-12-26 | PRD-I：CI 不过就不能合并（ARD-F） |
| 0.4.1 | 2026-12-27 | Resources Needed：每次调用的字数不再写出，改为引用 design 的 DSGN-T；PRD-J 的说明和 Out of Scope 里三处编号补上链接（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
