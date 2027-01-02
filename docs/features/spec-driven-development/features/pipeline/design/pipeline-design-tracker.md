---
feature: pipeline
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-14
---

# Pipeline — tracker 和交接（Design）

本篇是 [pipeline design](pipeline-design.md) 的分篇，把 PIPE-H（进度记录）写细：进度和交接放在哪里、怎么写、新的工作目录怎么接手。依据是 [ARD-CT](../../../decision-history/spec-driven-development-decision-history.md#ard-ct)。认领、完成、交接、接手这些固定步骤有一个脚本 `tools/sdd_tracker.py`，命令见 [spec-ticket design](../../../../skill-factory/features/spec-ticket/design/spec-ticket-design.md) 的 DSGN-P；规则仍以本篇为准。术语见 [parent design 的术语表](../../../design/spec-driven-development-design.md#glossary)。

## 三个概念

| 概念 | 是什么 | 数量关系 |
|---|---|---|
| feature | 一件要交付的事，有自己的 spec 目录 `docs/features/<f>/` | — |
| 分支和工作目录 | git 的分支（branch），以及检出这个分支的目录（worktree） | 一个 feature 可以同时或先后有好几个 |
| 会话 | 一次和 AI 的对话（session）。对话结束，上下文就没了 | 一个分支可以有好几个 |

会话会结束，分支会合并或放弃，只有 feature 一直在。所以进度和交接属于 feature，不能只存在某个会话的上下文里，也不能只存在某个工作目录里不提交的文件中。

## PIPE-H-A — tracker 放在哪里

tracker 是记录待办事项的地方。所有项目共用一个私有 GitHub 仓库 `cicidi/agent-job-tracker`，只用它的 issue，不放代码。

用私有仓库，是因为代码仓库可能是公开的：issue 写在公开仓库里会公开半成品，陌生人写的评论也会被 AI 当成进度读进来。

脚本 `sdd_tracker.py` 先跑 walter-worker 的命令行工具 `ww`（Jira 没有脚本，由模型照 spec-ticket 的 `JIRA.md` 自己跑）：`ww tracker resolve`。它按 walter-worker install-and-uninstall 的 DSGN-E 决定 tracker：项目 `AGENTS.local.md` 里有 `tracker:` 一行就用它；没有时看全局 `~/.claude/CLAUDE.md` 的 `tracker:` 一行；再没有时，用 walter-worker 的 `tracker_repo` 选项指定的私有仓库（`gh` 要已登录）；都没有就用本地 tracker。它同时给出本机的 `host:` 标签（PIPE-H-B）。还没有搬家的机器上，`~/.ww` 仍叫 `~/.coworker`，本篇其他地方也一样。`ww` 不在 PATH 上、没有 `tracker` 命令、退出码不是 0、或者没输出一个 JSON 对象时，按下面的顺序找 `tracker:` 一行，找到第一个就用：

1. 项目的 `AGENTS.local.md`，它没写时是 `CLAUDE.local.md`（skill-factory 的 [DSGN-BV](../../../../skill-factory/design/skill-factory-design.md)）；
2. 全局的 `~/.claude/CLAUDE.md`；
3. 都没有时用 `local`。

| 写法 | 意思 |
|---|---|
| `tracker: github:cicidi/agent-job-tracker` | 用这个 GitHub 仓库的 issue（SDD 的默认写法） |
| `tracker: github` | 用当前代码仓库自己的 issue（旧写法，仍然支持） |
| `tracker: jira` | 用 Jira |
| `tracker: local` | 用本地 markdown 文件，放在仓库外的 `~/.ww/tracker/<f>/`，只给测试和离线时用 |

## PIPE-H-B — issue 和标签

| 东西 | 在 tracker 里是什么 | 标签 |
|---|---|---|
| 地图（map） | 一个 issue，正文开头三行是 `phase:`、`feature:`、`last_action:` | `wayfinder:map`、`feature:<f>` |
| brief（地图里一个要定的问题） | 地图 issue 的子 issue（sub-issue） | `wayfinder:<类型>`、`feature:<f>` |
| 母工单（parent ticket） | 一个 issue，只放链接，指向 spec 目录 | `feature:<f>` |
| ticket（impl-plan 的一步，或一个清楚的小改动） | 总 issue（地图，没有时是母工单）的子 issue | `feature:<f>`、`project:<代码仓库>` |

每个 issue 都必须带 `feature:<f>` 标签。读 tracker 时一律按这个标签过滤，免得读进别的 feature 的 issue。ticket 另外带 `project:<代码仓库>`，说明代码改在哪个仓库。feature 名字还没定时，标签用暂定名；定了以后把标签改成正式名。

地图 issue 的 `phase:` 写 Create、Map、Converge、Downstream 之一。feature 名字还没定时，正文还记粗略需求、Map 笔记和未定事项；名字定了以后，未关闭的 brief 就是未完成事项。

每个 issue 还带本机的 `host:<机器名>` 标签，机器名是 `~/.ww/machine.yaml` 里 `name:` 的值。这样工作机和个人机共用一个 tracker 仓库时，各自只读到自己的 issue，同一个 feature 在每台机器上各有一个总 issue。读的时候先按 `feature:<f>` 取出 issue，再从里面只留两种：带本机标签的 issue，和没有任何 `host:` 标签的旧 issue（有这个标签之前建的）；没有机器名时不加标签，也不过滤（walter-worker install-and-uninstall 的 ARD-G、DSGN-E）。

子 issue（sub-issue）是挂在一个上级 issue 下面的 issue；blocked-by 表示「这个 issue 要等另一个关闭才能开始」，两种关系都是 GitHub 自带的。`<f>` 是 feature 自己的名字（sub-feature 用自己的名字）。GitHub 的标签名最长 50 个字符。

阻塞关系用 GitHub 自带的 blocked-by。代码仓库的提交说明或 PR 用 `cicidi/agent-job-tracker#<编号>` 指向 issue。

## PIPE-H-C — 什么时候建地图

有要定的事，才用 wayfinder 建地图。要定的事是指还不清楚该怎么做、需要访谈、调研或者做个原型才能决定的问题。

需求已经清楚的小改动不建地图，由 spec-ticket 直接开一个 ticket，进度和交接都挂在它的母工单上，粗略需求写在 ticket 正文里。CLAUDE 层的 `Tracker issue:` 一行记这个 feature 的总 issue：有地图时是地图，否则是母工单。已经有地图的 feature 不再另开母工单，ticket 直接挂在地图下（ARD-DC）。

总 issue 定了就不换，feature 结束才关。先开了母工单、后来又有要定的事时，在同一个 issue 上加地图标签和正文，不另开地图。

## PIPE-H-D — 认领

开始做一个 brief 或 ticket 之前，先认领它，免得两个会话做同一件事。认领有两步：

1. 给 issue 加 `claimed` 标签；
2. 写一条评论 `claimed-by: <会话别名> <分支> @ <工作目录> <时间>`。

GitHub 和本机用会话别名核对归属，分支和工作目录只供辨认。没有会话标识不能认领，旧认领没有别名，等交接或过期后再接手。所有会话都用同一个 GitHub 账号，所以 assignee（GitHub 上的负责人一栏）分不出是哪个会话，要靠这条评论。

在 GitHub 上写完评论后再读一遍：如果有另一条仍然有效的 `claimed-by:` 写在自己的前面，就是两个会话同时认领了，先写的算数，后写的一方评论 `released:` 后停下。

本地 tracker 用 feature 目录锁串行处理认领、完成和交接放行。读状态、核对归属及写入均在同一把锁内。每次新认领在工单头部记录它之前已有的事件条数，按追加顺序区分本次认领前后的交接，同一秒内也能重领。旧工单没有这个字段时仍按时间处理。

认领在两种情况下可以被接手：一是认领后有匹配的 `handed-off:`（见 [PIPE-H-E](#pipe-h-e--交接清单)）；二是认领超过 24 小时，算过期。没有会话别名的历史交接只放开同一分支和工作目录中可唯一匹配的更早旧认领。GitHub 保留认领历史，同一上下文有多条旧认领时，交接不放开它们。本地文件只保留最近一次认领，按这一条和交接记录匹配。接手时写一条新的 `claimed-by:` 评论。

## PIPE-H-E — 交接清单

spec-ticket 在总 issue 下写交接评论，时机见 [PIPE-H-L](pipeline-design-feature-context.md#pipe-h-l--交接什么时候读什么时候写)。评论的第一行是 `## Handoff`，格式如下：

```markdown
## Handoff — <日期> — <分支> @ <工作目录>
- phase: <Create | Map | Converge | Downstream>
- 本次做了: <3 到 6 条，写结果>
- 还没做的: <每件一条> | 无
- 已认领没做完: #<编号>（Note: <还剩什么>）| 无
- 已决定还没写进 spec: <内容> | 无
- 没提交、没推送或没合并的改动: <说明，PR 写完整网址> | 无
- 重要决定和原因: <决定 — 原因> | 无
- 阻塞中的问题: QUES-<x> | 无
- 文件在哪: <分支、工作目录、主要文件>
- 怎么运行和测试: <命令>
- 容易踩的坑: <说明> | 无
- 下一步: <接下来先做什么，再做什么>
<!-- session:<会话编号> -->
```

每一项都要写。没有就写「无」，不能留空。接手的人只看这一条就要能继续干活，不用回头翻旧会话。最后一行的会话编号在会话开始时由 hook 告诉 Claude，用来判断这个会话写没写过交接（ARD-DC）。

命令写完整，能直接复制运行；路径写绝对路径；引用别处定的清单（例如「五项核对」）时写明在哪个文件（ARD-DD）。

「已认领没做完」里的每个 issue，还要各写一条评论 `handed-off: <会话别名> <分支> @ <工作目录> <时间> — 见 #<地图或母工单>`（「见」也可以写成 `see`）。它表示认领已经交出去，下一个会话可以直接接手，不用等 24 小时（PIPE-H-D）。自动生成的交接不写这条评论（[PIPE-H-L](pipeline-design-feature-context.md#pipe-h-l--交接什么时候读什么时候写)）。评论只追加，不改旧的，所以几个工作目录同时写也不会互相覆盖，评论列表本身就是交接的历史。地图正文（`last_action:`、Decisions so far）要改写，改之前先重新读一遍，只改要改的那一行；正文和评论不一致时，以评论为准。

## PIPE-H-F — 新的分支或工作目录接手

一个新的分支或工作目录开始做一个已有的 feature 时：

1. 读地图 issue（没有地图时读 parent ticket）和最新的一条交接评论，再找出这个 feature 里还带 `claimed` 标签的 issue；
2. 写一条评论登记自己：`branch: <分支> @ <工作目录> — <这次要做什么>`；
3. 按 [PIPE-A-E](pipeline-design.md) 给用户一份进度回顾，再开始干活。比最新交接还新的、别的分支写的登记或交接，说明那个工作目录可能还在做，不去抢它仍然有效的认领。

这个 feature 在 tracker 里还什么都没有时，接手不建任何东西，只告诉用户；地图由 wayfinder 建，ticket 由 spec-ticket 开。

## PIPE-H-G — 提交说明里的 `Tracker:` 一行

改了 `docs/features/` 下 spec 文档的提交，提交说明要有一行 `Tracker:`，指向这次工作所属的地图 issue 或 ticket，例如 `Tracker: cicidi/agent-job-tracker#12`。git 钩子只检查这一行的格式，不联网（ARD-CT 改 ARD-CQ）。

用本地 tracker 时写 `Tracker: local:<路径>`，路径必须指向仓库目录下存在的文件（可以是被 git 忽略的文件），或本地 tracker `~/.ww/tracker/`（改名前是 `~/.coworker/tracker/`，两个都认）下存在的文件（写成 `local:~/.ww/tracker/...` 或绝对路径）。

## PIPE-H-H — 旧的本地地图

ARD-CT 之前的地图放在 `docs/state/wayfinder-<暂定名>/` 或 `docs/features/<f>/raw/state/wayfinder/`。每一份都搬成 tracker 里的一个地图 issue，brief 搬成子 issue。同一个 feature 在几个工作目录里各有一份时，先合并成一个 issue。搬完以后，本地目录可以删掉。ARD-CT 之前开在别处的工单没有 `feature:` 标签，不搬，留在原来的 tracker。本仓库的旧地图已经搬完，见 parent impl-plan 的 [IMPL-AN](../../../impl-plan/spec-driven-development-impl-plan.md#impl-an--旧的本地地图搬进-tracker)。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-12-07 | 初版：tracker 放在私有仓库，认领、交接清单、接手和 `Tracker:` 一行的规则（ARD-CT） |
| — | 2026-12-14 | 交接加四项；一个 feature 只有一个总 issue（ARD-DC） |
| — | 2026-12-14 | 交接里命令写完整，路径写绝对路径（ARD-DD） |
| — | 2026-12-16 | PIPE-H-A 先问 `coworker tracker resolve`（写明它的顺序和何时退回 `tracker:` 一行），本地 tracker 在 `~/.coworker/tracker/`；PIPE-H-B 加 `host:` 标签，写明机器名从哪来、为什么分机器；PIPE-H-G 接受本地 tracker 的路径（walter-worker install-and-uninstall 的 ARD-G、DSGN-E） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-27 | PIPE-H-E 两句注明出处 PIPE-H-D、PIPE-H-L；PIPE-H-F 的 PIPE-A-E 加链接（SDD 的 ARD-EF） |
| 0.1.2 | 2026-12-27 | PIPE-H-D 里的 PIPE-H-E 带上链接；PIPE-H-E 里 PIPE-H-L 的链接带上锚点（SDD 的 ARD-EF） |
| 0.2.0 | 2026-12-27 | PIPE-H-G：本地 tracker 的新旧两个文件夹名都认 |
| 0.3.0 | 2026-12-27 | 命令和文件夹改用现在的名字 `ww`、`~/.ww`（walter-worker 的 ARD-Q） |
| 0.3.1 | 2026-12-27 | 按 ARD-EK 删减 pipeline design 时，把它的 PIPE-H 里「地图记什么」那几句移到这里的 PIPE-H-B；PIPE-H-H 写明本仓库的旧地图已经搬完；本篇没有删内容；按例外做（ARD-ED；这次改动是用户要求的） |
| 0.4.0 | 2026-12-28 | 开头指向做这些步骤的脚本 `sdd_tracker.py`；PIPE-H-E：`handed-off:` 里的「见」也可以写成 `see`，脚本就这样写（SDD 的 ARD-EM） |
| 0.4.1 | 2026-12-28 | PIPE-H-A：找 tracker 的是脚本，Jira 才由模型自己找（ARD-EM）。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.4.2 | 2026-12-28 | 改掉读起来别扭或指代不清的句子，意思没有变 |
| 0.5.0 | 2026-12-28 | 项目的文件改用新名字 `AGENTS.local.md` 和 `AGENTS.md`（skill-factory 的 DSGN-BV、issue #138） |
| 0.6.0 | 2026-12-28 | 旧文件名什么时候算数，跟上 skill-factory 的 DSGN-BV（issue #138） |
| 0.7.0 | 2027-01-02 | PIPE-H-D：本地认领、完成和交接放行共用一把锁，按事件顺序区分同秒认领与交接（#167） |
| 0.8.0 | 2027-01-02 | PIPE-H-D：旧交接只放开可唯一匹配的旧认领（#167） |
| 0.8.1 | 2027-01-02 | PIPE-H-D 区分 GitHub 的旧认领历史和本地文件保留的最近一次认领（#167） |
