---
feature: implement
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-25
---

# implement — ticket 状态：规则在哪里，两份记录，谁来把关

本篇是 [implement design](implement-design.md) 的分篇（part），补充入口文件里的 DSGN-J。13 个必备章节只在入口文件里。
需求是 [PRD](../prd/implement-prd.md) 的 PRD-H，决策是 [decision-history](../decision-history/implement-decision-history.md#ard-h) 的 ARD-H。

先说明几个词。
ticket（工单）指 spec-ticket 这个 skill 按 impl-plan 开出的一张张任务单。
tracker 指存放工单的地方，可以是 GitHub 的 issue、Jira，或者本机的 markdown 文件。
认领（claim）指在工单上写明「这一张我在做」，免得两个会话做同一件事。
agent 指读 `SKILL.md` 并照着做事的 AI 编程助手。
hook 指 Claude Code 在固定时机自动运行的脚本；git 钩子指 git 在提交时自动运行的脚本，两者不是一回事。
检出指 git 仓库的主目录，或者它的一个 worktree（同一个仓库另开的工作目录）。
SDD 是 spec-driven development 的缩写，指本仓库从 spec 驱动开发的那套做法。

implement 每一步怎么走，已经画在入口文件的 [Flow 一节](implement-design.md#flow)里：先接手、挑工单、认领、标成完成、写交接，以及用哪个 tracker。本篇不再讲一遍。
本篇只写流程图和 DSGN-J 没有说的三件事：这些规则各写在哪里（DSGN-J-A），implement 手里的两份进度记录各管什么（DSGN-J-B），哪些规则有程序检查、哪些只靠 agent 照着做（DSGN-J-C）。
本篇按 commit `660a6b1`（2026-12-25）的 `import-skills/implement/SKILL.md`（下称 SKILL.md）和 `skills/spec-ticket/SKILL.md` 核对。

## DSGN-J-A — 规则各写在哪里

implement 自己不直接改 tracker。SKILL.md 的 Ticket status 一节规定，每一次改动都通过 spec-ticket 的操作完成，所以大部分规则不归本 feature 管。
下表说明想查一件事的时候该看哪里。

| 想知道的事 | 写在哪里 |
|---|---|
| implement 在什么时候做哪一步 | 入口文件 Flow 一节的三张图：「第一次编辑之前」「收尾」「提前停下、PR 合并之后，或会话快结束时」 |
| 用的是哪个 tracker | 入口文件 Flow 一节的「用的是哪个 tracker」。先问命令 `ww tracker resolve`；它答不了时读哪里，规则在 SDD pipeline design 的 [PIPE-H-A](../../../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md#pipe-h-a--tracker-放在哪里)，spec-ticket 照着做的那一条是它 design 的 [DSGN-C](../../spec-ticket/design/spec-ticket-design.md) |
| 认领、完成、交接、接手在 tracker 里各写下什么 | spec-ticket design 的 [DSGN-O](../../spec-ticket/design/spec-ticket-design.md)，和它 Flow 一节的 claim、done、handoff、resume 四张图；命令写下的每种评论见同一篇的 DSGN-Q。格式定在 SDD pipeline design 的分篇 [tracker 和交接](../../../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md)（PIPE-H-D 到 PIPE-H-F） |
| tracker 是本机文件时，文件在哪里、状态怎么写 | spec-ticket design 的 [DSGN-J](../../spec-ticket/design/spec-ticket-design.md)，和它 Flow 一节的「local tracker（本地 tracker）」。文件在仓库外面的 `~/.ww/tracker/<f>/` 下，`<f>` 是 feature 的名字 |
| GitHub 上的 issue 为什么分机器 | 分篇「tracker 和交接」的 [PIPE-H-B](../../../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md#pipe-h-b--issue-和标签)：每个 issue 带一个本机的 `host:` 标签 |
| tracker 是 Jira 时怎么办 | 入口文件 Flow 一节各图里标着 Jira 的分支：同样运行 spec-ticket 的操作，Jira 上没有测过（入口文件的 QUES-F） |

## DSGN-J-B — 两份进度记录

implement 做完一件事，要在两个地方记下来。两处记的东西不一样，谁也代替不了谁。

| | ticket 的状态 | 进度标记 |
|---|---|---|
| 记的是什么 | 一张工单有没有会话在做、做完没有、停下时还剩什么 | impl-plan 里一个 `IMPL-*` 任务的状态，和 test-plan 里一个 `TST-*` 用例的结果 |
| 放在哪里 | tracker 里，不进代码仓库 | 代码仓库 `docs/features/` 下的 spec 文档里，随提交一起走 |
| 谁来写 | implement 调用 spec-ticket 的 `claim`、`done`、`handoff` | implement 自己用 Edit 工具改（入口文件的 DSGN-K） |
| 给谁看 | 下一个会话。它先运行 spec-ticket 的 `resume`，从 tracker 找到该从哪里接着做 | walter-worker dashboard（walter-worker 的分析面板），它按这些标记统计进度 |

这张表的每一格都出自 SKILL.md 的 Ticket status 和 Progress marks 两节。
SKILL.md 还用三条规则把两份记录连起来：

- tracker 从不写回 spec 文档。进度标记由 implement 写，不由 tracker 写。
- 一张做完了却没有标成完成的工单，会被下一个会话再做一遍，所以做完以后两处都要记。
- 两份记录对不上时，先查 commit 和测试，再把两边都改对（入口文件 Flow 一节的「工单和标记对不上时」）。

两份记录还有一个差别：ticket 的状态是分机器的。
GitHub 上，spec-ticket 按本机的 `host:` 标签挑 issue 来读（[PIPE-H-B](../../../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md#pipe-h-b--issue-和标签)）；本机文件的 tracker 只在这一台机器上。
进度标记提交并推送以后，每台机器都看得到。
所以换一台机器接着做的时候，能依靠的是进度标记，不是 ticket 的状态。这一句是本篇的推断，SKILL.md 没有写。

## DSGN-J-C — 哪些规则有程序把关

「程序」指有脚本或测试自动检查；「只靠 agent」指规则只写在 SKILL.md 里，agent 不照做也没有东西拦住它。

| 规则 | 靠什么保证 | 出处 |
|---|---|---|
| 检出里没有写明 feature 时不能改文件 | 程序。walter-worker 安装的 hook 拒绝这次修改，agent 运行 `git commit` 时再查一次 | SDD pipeline design 的分篇[每个会话都有 feature](../../../../spec-driven-development/features/pipeline/design/pipeline-design-feature-context.md)（PIPE-H-I） |
| 不开工被别的工单挡住的工单 | 只靠 agent | SKILL.md 的 Pick 一条 |
| 不开工别的会话占着的工单 | 只靠 agent。spec-ticket 的 skill 现在写给 agent 的仍是手工的几步。命令 `tools/sdd_tracker.py claim`（spec-ticket 的 [DSGN-P](../../spec-ticket/design/spec-ticket-design.md)）会拒绝认领别人占着的、被挡住的和已关闭的工单，但要 agent 去运行它；到 2026-12-28 skill 还没有调用它 | `skills/spec-ticket/SKILL.md` 的 claim 一节；分篇「tracker 和交接」的 [PIPE-H-D](../../../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md#pipe-h-d--认领) |
| 做完以后把工单标成完成 | 只靠 agent | SKILL.md 的 Mark it done 一条 |
| 停下之前写交接 | 一半有程序。agent 没写时，hook 在会话关闭后补一条自动交接。自动交接不释放认领，所以那张工单要等认领满 24 小时，别的会话才能接手；这后半句是本篇的推断，由 PIPE-H-L 和 PIPE-H-D 两条合起来得出 | 分篇「每个会话都有 feature」的 PIPE-H-L；PIPE-H-D |
| 只改进度标记的提交要有 `Tracker:` 一行，不用 `Spec-Review:` 一行 | 程序。git 钩子 `tools/git-hooks/commit-msg` 调用 `tools/check_commit_gates.py` | SDD 的 ARD-DE；入口文件 Flow 一节的「收尾」 |
| SKILL.md 里一直写着这些规则 | 程序。测试 `skills/spec-organize/tests/test_tst_af_tracker.py` 检查 implement 的 SKILL.md 里有五句话：先接手、用 spec-ticket 认领、停下时写交接、没有 feature 不改文件、读全局的 `tracker:` 一行 | SDD test-plan 的 TST-AF；2026-12-25 运行这个文件，4 个测试全部通过 |

标着「只靠 agent」的三条，没有程序会自己去查。2026-12-25 在 `tools/`、`skills/` 和 `import-skills/` 的 Python 和 shell 脚本里搜 `claimed`，只找到两个检查 SKILL.md 文字的测试文件（上表的 TST-AF，和查 wayfinder 的 `test_tst_aa_wayfinder.py`）。
2026-12-28 起有了 `tools/sdd_tracker.py`。agent 运行 `claim` 时它检查前两条，运行 `done` 时它把工单标成完成；agent 不运行，还是没有东西拦住。
walter-worker 在会话开始时运行的 hook 会数本机工单里还有几张没有 `Status: done`。cicidi/walter-worker#167 合并以前，这个 hook 找的是工单搬家以前的目录，见入口文件 Open Questions 的 [QUES-E](implement-design.md)。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-12-25 | 初版：只写入口文件和 Flow 一节没有说的三件事：规则各写在哪里、两份进度记录、哪些规则有程序把关 |
| — | 2026-12-25 | Jira 一行改成现在的做法：同样用 spec-ticket 的操作（入口文件的 QUES-F） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.1.2 | 2026-12-27 | 找 tracker 的顺序、按 `host:` 标签读 issue 不再抄，改成引用 SDD 的 PIPE-H-A、PIPE-H-B；DSGN-C、DSGN-O、DSGN-J、PIPE-H-D、QUES-E 带上链接（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.2.0 | 2026-12-27 | 订正 DSGN-J-C：说法和出处、现在的实现对齐 |
| 0.3.0 | 2026-12-27 | 命令改用 `ww`，文件夹先看 `~/.ww` 再看 `~/.coworker`（walter-worker 的 ARD-Q） |
| 0.4.0 | 2026-12-28 | DSGN-J-A、DSGN-J-C：`claim` 和 `done` 现在有命令，但 skill 还没有调用它（spec-ticket 的 ARD-Y）。按例外做（ARD-ED；这次改动是用户要求的） |
