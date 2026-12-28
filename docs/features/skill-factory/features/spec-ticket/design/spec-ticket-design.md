---
feature: spec-ticket
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-11-24
---

# spec-ticket — 把 impl-plan 的每一步发成工单

本篇说明 `spec-ticket` 这个 skill 怎么工作。源文件：`skills/spec-ticket/SKILL.md`。
需求见 [PRD](../prd/spec-ticket-prd.md)，决策见 [decision-history](../decision-history/spec-ticket-decision-history.md)。
审查报告指 `docs/features/skill-factory/raw/review/2026-11-24-spec-review-spec-ingest-spec-ticket-gaps.md`。

## Problem Statement

impl-plan 已经把工作切成一条条 `IMPL-*`，但它们只在 markdown 里，tracker 上看不到（PRD-A）。
用户想用 GitHub issue 或 Jira 演示和跟踪这些步骤，并由自己的配置决定用哪个（PRD-B）。
当时用的 to-tickets 会重新切分工作，并且每次都要用户审拆法，和 impl-plan 的切分重复（ARD-B）。

## Solution

一个只做"搬运"的 skill：读 impl-plan，一条 IMPL 开一张工单，照 IMPL 写的依赖连阻塞边（PRD-A、PRD-C）。
它把 IMPL 和工单的对应关系记在本机，重跑时只加新的（PRD-D、PRD-E）。
它只往 tracker 写，不往 spec 写回（PRD-F）。
它还负责 tracker 上的认领和交接（PRD-K、DSGN-O）。

## User Stories

- 作为开发者，spec-review 通过后，我对一个 feature 运行 spec-ticket，tracker 上出现每条 IMPL 的工单（PRD-A）。
- 作为开发者，我没配置 tracker 时，工单写成本地 markdown 文件，不会意外发到网上（PRD-B）。
- 作为开发者，design 里还有 blocking 的问题时，spec-ticket 拒绝运行并告诉我是哪几条（PRD-H）。

## Implementation Decisions

skill 由一份 SKILL.md 加三个 tracker 适配器组成；适配器指把同一套操作翻译成某个 tracker 的具体命令的部分。
三个适配器提供同一组操作：查找已有工单、创建工单、加阻塞边（DSGN-I、DSGN-J、DSGN-K）。
GitHub 和本地这两种，步骤固定的部分另有一个命令 `tools/sdd_tracker.py`（DSGN-P）。
发到 GitHub 或 Jira 之前，先列出将要创建的工单并请用户确认一次；写本地文件不用确认。
这是本设计自己的选择，不是用户的决定：发到网上的工单删起来麻烦（见 Reversibility），见 QUES-F。
spec-ingest 的 spec 用 `docs/features/skill-factory/features/spec-ingest/design/spec-ingest-design.md`；两者不共享代码。

## Design

**DSGN-A 触发与流水线位置。** 输入是一个 feature 名，或一份 impl-plan 的路径（PRD-A）。
在流水线里，它排在 spec-review 通过之后、implement 之前，占的是 to-tickets 原来的位置（PRD-I）。
上游是 spec-ingest 和 spec-write 写好的 spec；spec-ticket 自己不写任何 spec 文档（PRD-F）。
找不到 impl-plan，或 impl-plan 里没有 `IMPL-*` 时，停下并提示先用 spec-write 写 impl-plan。

**DSGN-B 阻塞问题闸（PIPE-E-A）。** 开工单前，读该 feature 入口 design（`<f>-design.md`）的 Open Questions 表（PRD-H）；清单只放在入口 design 里（spec-driven-development 的 ARD-DJ）。
只要有一行 `QUES-*` 的 Blocking 列是 `yes` 或 `是`，就停下（不看目前答案一栏，ARD-M），列出这些 QUES，不开任何工单。
这条规则来自 `import-skills/wayfinder/SKILL.md`；spec-ticket 自己再查一次，因为它可能不经 wayfinder 被直接调用。
feature 是一棵树：它下面每一级子 feature（`features/<sub>/`）的入口 design 也读，规则相同；父 feature 和同级 feature 的表不读（ARD-U）。
停下时，每一行 QUES 都写明它在哪个文件里。

**DSGN-C 读 tracker 配置。** 用哪个 tracker 由 `ww tracker resolve` 输出的 JSON 和 CLAUDE 文件里的 `tracker:` 一行决定，这一行可以写在项目和全局两处（PRD-B、ARD-C、ARD-T）；先问谁、什么时候改读这一行、两处都没有时用什么，见 SDD 的 [PIPE-H-A](../../../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md#pipe-h-a--tracker-放在哪里)（walter-worker install-and-uninstall 的 DSGN-E）。`tracker:` 的值是 `github`、`github:<owner>/<repo>`、`jira` 或 `local`。
值不是这四种之一时，停下报错，不猜；JSON 里的 `kind` 不是 github、jira、local 时同样停下报错（推断，agent 2026-12-25：把 Fallback 的 "Any other value → stop" 用到 JSON 这条路上；ww 现在只输出这三种，walter-worker `src/coworker/tracker.py:39`）。
这一行与 wayfinder 共用；DSGN-M 改指向时，wayfinder 的 tracker 说明也改成读这一行（ARD-J）。
用户 2026-12-07 确认；SDD 用 `github:cicidi/agent-job-tracker`（ARD-T）。
SDD 仓库（有 `docs/features/spec-driven-development/` 的仓库）里结果是 local 时，报告最上面写一句警告：工单开在本机，不在私有 tracker。
`ww` 答的、配置行写的、两处都没有才退回的，三种情况都写（PRD-M、ARD-V）。

**DSGN-D 解析 IMPL。** impl-plan 里每个 `## IMPL-X — 标题`（或 `###`）小节算一条 IMPL（PRD-A、ARD-R）。
每条读出：ID、标题、正文、依赖、挡住、完成标准（`Verify:` 或 `完成标准`，见 `skills/spec-organize/SPEC-STANDARD.md`）。
在整个 IMPL 小节里找 `依赖`、`挡住` 标签（或英文 Depends on、Blocks），不限行首，取其后的所有 `IMPL-*` ID（ARD-L）。
带条件的依赖（如"报告部分还依赖 IMPL-L"）也算依赖，宁可多连，不漏连。
写"无"的，就没有这一项。
不是 IMPL ID 的依赖文字（如"本批 spec 修改完成"）不丢，原样列进报告。
小节写明已完成（"已完成""已经完成""已于…完成"，或状态行写 `已完成`、`不做`、英文 `Status: done`、`dropped`）的 IMPL 不开工单；状态行不抄进工单，列进报告（ARD-L）。

**DSGN-E 工单内容。** 标题是 `[<feature>] IMPL-X — <IMPL 标题>`；带上 feature 和 IMPL ID，重跑时能按标题找回（PRD-A、PRD-E）。
正文有三部分：IMPL 的原文（含完成标准），impl-plan 的仓库内路径和小节锚点，以及"Blocked by"一行（本地必写；GitHub 只作退路，见 DSGN-I；Jira 用链接，见 DSGN-K）。
原文里的相对链接改成从仓库根算起的路径，GitHub 上改成完整网址；锚点按 GitHub 规则从小节标题算出（ARD-Q）。
正文末尾注明"由 spec-ticket 生成，以 impl-plan 为准，工单上的修改不会写回"（PRD-F）。
沿用 to-tickets 的 `ready-for-agent` 标签，表示 agent 可以直接认领；只打在 IMPL 工单上，母工单不打（ARD-R）；仓库里没有这个标签时不打，并在报告里说明。

**DSGN-F 阻塞边。** 甲挡住乙，条件是乙的依赖里写了甲，或者甲的挡住里写了乙；两边取并集（PRD-C）。
两边写得不一致时照样连，并在报告里列出不一致的地方，供作者修 impl-plan。
依赖指向一个不存在的 IMPL ID 时，跳过这条边并报告。被依赖的 IMPL 已完成时，它不再挡人，这条边也跳过并报告。依赖成环时，停下并报告环上的 IMPL，不开工单。
按依赖顺序一遍开完：被依赖的先开，开后面的工单时前面的编号已经有了，当场就能连边（ARD-K）。

**DSGN-G 对应表。** 只在 github、jira 模式下用（本地模式见 DSGN-J）；每个 feature 一份，放在 `docs/features/<f>/raw/state/spec-ticket-map.md`（PRD-D、ARD-E）。
内容是一张表，列为 IMPL、tracker、工单号或路径、标题、创建日期。
每开成一张工单就立即写一行，所以中途失败后重跑，也不会给已开的再开一张。
这个目录被 git 忽略，换一台机器或重新 clone 时表会丢；丢了靠 DSGN-H 的按标题查找兜底。

**DSGN-H 幂等重跑。** 幂等指同样的输入跑多少次，结果都和跑一次一样（PRD-E）。
对每条 IMPL，先查对应表；表里没有，再让适配器按 DSGN-E 的标题去 tracker 上找。
两处都没有才新开。找到的补写进对应表。
已有的工单一律不改，包括标题和正文；只在新 IMPL 挡住旧 IMPL 时，给旧工单补一条阻塞边（见 QUES-E）。
impl-plan 里被删掉或改了文字的 IMPL，只在报告里列出，不关闭也不修改它的工单（PRD-F）。

**DSGN-I GitHub 适配器。** 用 gh 命令行（2.94 以上，本机 2.101）操作 `github:<owner>/<repo>` 指定的仓库，只写 `github` 时操作当前仓库（PRD-B、ARD-K、ARD-T）。
查找：`gh issue list --state all --label feature:<f> --json number,title --limit 1000`，按标题精确匹配。
每个 issue 都加 `feature:<f>` 标签，IMPL 工单再加 `project:<代码仓库>`；标签不存在时先建（ARD-T）。
每个 issue 还带本机的 `host:<机器名>` 标签，查询也按它过滤；机器名从哪里来、过滤留下哪些 issue、没有机器名时怎么办，见 SDD 的 [PIPE-H-B](../../../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md#pipe-h-b--issue-和标签)。在这里，没有机器名指 `host_label` 是空的，或 Fallback 时没有 `machine.yaml`、文件里没有 `name:`；遇到时在报告里说明（`host_label` 是空的这一种是推断，agent 2026-12-25：把 Fallback「没有机器名就不加标签」用到 JSON 这条路上；walter-worker install-and-uninstall 的 ARD-G、DSGN-E）。
创建：`gh issue create --parent <母工单号> --blocked-by <编号>`，创建时直接带上子工单和依赖关系（DSGN-N）。
只有旧的自建 GitHub（GHES）不认这些参数时，才退回在正文写 `Blocked by: #编号` 和 `Parent: #母工单号` 两行（ARD-Q）。
gh 没装或没登录时，停下并提示，不自动退回本地。

**DSGN-J 本地适配器。** 还没有搬家的机器上，`~/.ww` 仍叫 `~/.coworker`，本篇其他地方也一样。每张工单一个文件：`~/.ww/tracker/<f>/issues/IMPL-X-<slug>.md`，和 wayfinder 的本地地图同在仓库外的 `~/.ww/tracker/<f>/` 下（PRD-B、PRD-D、ARD-J；walter-worker install-and-uninstall 的 DSGN-E）。
slug 是标题转小写后，非 `a-z0-9` 的连续字符换成一个短横线、去掉首尾短横线；结果为空（如纯中文标题）就省略，文件名为 `IMPL-X.md`。文件名带 IMPL ID，所以文件名本身就是对应关系，本地模式不用对应表；"查找"就是看文件在不在。
母工单是同目录的 `_feature.md`；每个 IMPL 文件带一行 `Parent: _feature`（DSGN-N）。
"Blocked by"行写被依赖工单的 IMPL ID 和文件名。这个目录在仓库外，不会被提交。
单独一张工单（`ticket`，PRD-O）放在同一个目录，文件名 `TICKET-NN-<slug>.md`，NN 是下一个没用过的两位编号；不叫 `NN-<slug>.md`，因为那是 wayfinder 的 brief。做法由用户 2026-12-25 同意（原 QUES-I），文件名是 agent 定的。

**DSGN-K Jira 适配器。** 用 Jira REST API v3（curl 调用），连接信息来自环境变量（PRD-G、ARD-I）：
JIRA_BASE_URL、JIRA_EMAIL、JIRA_API_TOKEN、JIRA_PROJECT_KEY；缺任何一个就停下，不退回本地。
查找：`POST /rest/api/3/search/jql` 按项目和标签 `spec-ticket-<f>` 搜，再按标题精确匹配；不用标题搜，因为它会分词，可能漏（ARD-S）。
母工单建成 Epic；每张 IMPL 工单的 `parent` 字段设为这个 Epic（DSGN-N）。
创建：`POST /rest/api/3/issue`，正文用 ADF（Atlassian 的 JSON 文档格式），标签 `ready-for-agent`。
每次运行的第一条阻塞链接建好后读回来核对方向，反了就删掉重建并对调后续链接（ARD-S）。
阻塞边：开完被挡住的工单，立即用 `POST /rest/api/3/issueLink` 建类型为 Blocks 的链接。
本机没有 Jira，这一路只对照模拟服务器跑过（Testing Decisions），没有对着真的 Jira 测过，链接方向要先在测试项目里核对（见 Risks）。v3 只适用于云版；自建版不支持（ARD-P）。

**DSGN-L 运行报告。** 结束时在对话里报告，不写进任何 spec 文档（PRD-F）。
内容有：用了哪个 tracker；新开了哪些工单（IMPL 对工单号）；跳过了哪些已有的；
依赖不一致、指向不存在 ID、被删或改动的 IMPL；以及没打上的标签。

**DSGN-M 取代 to-tickets。** SKILL.md 写好、用户确认可用后，在同一次改动里删除 `skills/to-tickets/`（PRD-I、ARD-H）。
要改的文件就是 `grep -rln 'to-spec\|to-tickets'` 找到的每一个（to-spec 同时由 spec-ingest 取代）。
改前搜一次定清单，逐处改；改完再搜一次，确认没有残留。
这一步已经做完：to-tickets 在 commit `5370f61` 移除。

**DSGN-N 母工单。** 没有地图的 feature 各一张；有地图时不开，工单挂在地图下（spec-driven-development 的 ARD-DC）。标题 `[<f>] feature`，正文只放已存在的 PRD、design、impl-plan 的链接（PRD-J、ARD-O、ARD-R）。
最先建它，之后每张 IMPL 工单建时都挂在它下面。重跑时按对应表或标题找回它，不重建。

**DSGN-O 认领和交接。** 格式和时机按 SDD pipeline design 的分篇「tracker 和交接」（[PIPE-H-D](../../../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md#pipe-h-d--认领) 到 [PIPE-H-F](../../../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md#pipe-h-f--新的分支或工作目录接手)）和「每个会话都有 feature」（[PIPE-H-L](../../../../spec-driven-development/features/pipeline/design/pipeline-design-feature-context.md#pipe-h-l--交接什么时候读什么时候写)），这里不重复（PRD-K、ARD-T）。
spec-ticket 提供五个操作：`ticket`（为清楚的小改动开一张工单，PRD-O）、`claim`（认领）、`done`（完成）、`handoff`（写交接）、`resume`（接手）。地图和 brief 由 wayfinder 自己写。
tracker 是 jira 时五个操作也有写法，没有测过；步骤见 Flow 的「jira：五个操作」（PRD-N、ARD-W）。
三种 tracker 都守下面几条：

- 还没有总 issue 时，`handoff` 和 `ticket` 先建母工单，`resume` 什么都不建（PRD-J）。
- 交接的每一项都写，空的写「无」（PRD-L）；交接列出的每张没做完的工单都放开认领（PRD-P）；命令有一个例外，见 DSGN-T。
- 本地的交接一律写进 `map.md`，总 issue 是 `_feature.md` 时也一样（ARD-X）。
- 已经关闭或完成的工单不能再认领（PRD-Q）；工作提交以后才能 `done`，并写下提交号（PRD-R）。

**DSGN-P 固定的步骤有一个命令。** `tools/sdd_tracker.py` 做 tracker 上步骤固定的事：认领、完成、建工单、找下一张、按计划开工单、交接、接手（PRD-S、ARD-Y）。照着说明手工做容易漏一步；由命令做，步骤的先后、标签和评论的格式每次都一样。
总 issue 指 feature 的地图，没有地图时是母工单（PRD-J）；brief 是地图里一个要定的问题，由 wayfinder 开。
工单的内容、交接写什么、小改动要不要开工单，由模型定；feature 的名字、重新打开一张已关闭的 issue，由用户定。命令缺了这些就停下，不代填。
到 2026-12-28 为止，`SKILL.md` 还没有调用这个命令，Flow 一节画的也是手工步骤；改用它是 SDD 的 [IMPL-BU](../../../../spec-driven-development/impl-plan/spec-driven-development-impl-plan.md#impl-bu--skill-改用脚本)：先改图，再改 `SKILL.md`。

在写代码的那个检出里运行 `python3 ${CLAUDE_PLUGIN_ROOT}/tools/sdd_tracker.py <命令>`。它处理当前目录所在的仓库，不是脚本自己所在的仓库。

| 命令 | 做什么 | 什么时候停下，tracker 上什么都不写 |
|---|---|---|
| `claim <n>` | 认领一张工单或 brief，然后打印标题、网址、提交说明要用的 `Tracker:` 一行和正文 | 已关闭；还在等别的 issue；别的会话占着；它是总 issue |
| `done <n>` | 工单：写下提交号，关闭，去掉 `claimed` 标签。默认用最后一个提交，`--commit <sha>` 指定别的；没有提交的工作用 `--no-commit "<做了什么>"`。brief：用 `--answer-file <文件> --gist "<一行>"`，答案写在 brief 上，那一行写进地图。不做了：用 `--out-of-scope "<为什么>"` | 它是总 issue；没有指定提交，而最后一个提交比认领还早；brief 没有给答案；已经以另一种结果关闭（做完了却要标成不做，或者反过来） |
| `add "<标题>" --type <类型> --body-file <文件>` | 建一张工单（`ticket`）、一张地图（`map`）或一个 brief（`research`、`prototype`、`grilling`、`task`）；`--blocked-by <n>,<n>` 写它要等谁。工单的标题前面自动加上 `[<feature>] ` | 工单没有 `Verify:` 一行（只认这个英文写法）；地图没有 `phase:` 一行，或者已经有地图；要建 brief 却没有地图；有一张同名的还开着；总 issue 已关闭 |
| `next [<feature> 或 <地图>]` | 给 feature 列工单，给地图列 brief：先列现在能做的，再列其余的在等什么。不写任何东西 | — |
| `open <feature 或 impl-plan 的路径> [--yes]` | 按 impl-plan 开工单（DSGN-S） | 见 DSGN-S |
| `handoff --start`、`handoff --file <文件>` | 打印交接表；检查填好的表并发出（DSGN-T） | 见 DSGN-T |
| `resume [--goal "<目标>"]` | 汇总现状；给了 `--goal` 才登记分支（DSGN-T） | 有两张开着的总 issue（DSGN-U） |

feature 默认是 `CLAUDE.local.md` 里正在做的那个，`--feature <名字>` 换成别的。用哪个 tracker 照 DSGN-C。支持 GitHub 和本地文件，本地的 `<n>` 是文件名，也可以只写开头的编号，例如 `TICKET-01`；Jira 会停下，仍按 `SKILL.md` 的 Jira 一节手工做（ARD-W）。tracker 不是私有仓库时先打印警告。没有机器名时不带 `host:` 标签，开工单时命令会说出来，模型把这一句写进报告（DSGN-I）。
退出码：0 是做完了，也包括「没有可做的」；1 是拒绝或失败，文字说明原因和怎么修；2 是命令写错了。

**DSGN-Q 标签和评论的写法。** 标签见 SDD 的 [PIPE-H-B](../../../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md#pipe-h-b--issue-和标签) 和 [PIPE-H-D](../../../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md#pipe-h-d--认领)，另有 DSGN-E 的 `ready-for-agent`。除了 `ready-for-agent`，缺的标签由命令建好。
每种评论的开头固定，命令靠开头认出它。walter-worker 的 `ww` 也认其中五种：`claimed-by:`、`released:`、`handed-off:`、`done:` 和 `## Handoff`，所以这几种不能改写法。

| 开头 | 谁写，什么意思 | 完整写法 |
|---|---|---|
| `claimed-by:` | `claim`：这一张有人在做 | PIPE-H-D |
| `released:` | `claim`：两个会话同时认领，晚的一方退出 | `released: <分支> @ <工作目录>` |
| `handed-off:` | `handoff`：认领交出去了 | [PIPE-H-E](../../../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md#pipe-h-e--交接清单)；命令用 `see`，后面是总 issue。交接没有写到 tracker 上时，后面是它所在的文件 |
| `done:` | `done`：做完了 | `done: <代码仓库>@<短提交号>`；没有提交时是 `done: <做了什么>` |
| `out-of-scope:` | `done`：不做了，按 not planned 关闭 | `out-of-scope: <为什么>` |
| `branch:` | `resume --goal`：登记分支 | [PIPE-H-F](../../../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md#pipe-h-f--新的分支或工作目录接手) |
| `## Handoff` | `handoff`：交接 | PIPE-H-E |

`<工作目录>` 只写文件夹名，不写完整路径。brief 的答案没有固定开头，本地写在 `## Answer` 标题下面。
本地文件没有评论，同样的文字写在文件末尾，有两处不同。认领是文件头的 `Claimed-by:` 一行，只留最后写的那一行；写完再读，不是自己的就停下，不写 `released:`。状态是文件头的 `Status:` 一行，取值 `open`、`claimed`、`done`、`resolved`（brief 有了答案）、`out-of-scope`；没有这一行就算 `open`。

**DSGN-R 认领和完成的规则。** 认领什么时候有效、两个会话同时认领谁算数，见 PIPE-H-D。命令另外守下面几条：

- 只看评论，不看标签：标签被人去掉了，有效的认领照样算；后面有 `done:` 的认领不算。
- GitHub 上按评论自己的时间算，不看文字里写的时间，因为那是写的人填的。本地文件只有文字里的时间，就按它算。
- 同一个分支和工作目录再认领一次，保留原来的认领。
- `done` 中途停下，再跑同一条命令就会补完，不会重复写。提交号写错了，用 `done <n> --commit <sha>` 再跑一次，它补上正确的一条。
- 别的会话占着的工单也能标完成，命令会说出是谁占着。
- 标成不做的 issue 挡着别的 issue 时，命令列出它们：要改那几张的内容，或者也标成不做。

**DSGN-S 按计划开工单。** `open` 照 DSGN-B、DSGN-D 到 DSGN-I 和 DSGN-N 做。在 GitHub 上，不带 `--yes` 只列出要开的工单，把清单给用户看过、用户同意以后再带 `--yes` 运行；本地直接写文件。
有阻塞的问题、依赖成环，或者一个 `IMPL-*` 编号出现两次，就停下，说出位置和修法。
和前面几条有两处不同：

- 按编号 `[<feature>] IMPL-X —` 找旧工单，不比较整个标题，所以改过标题的任务不会再开一张。
- DSGN-I 给旧的自建 GitHub 留的退路没有做。

两张旧工单之间新出现的依赖，和手工步骤一样不自动加；命令报告它，并写明怎么补。

**DSGN-T 交接和接手。** `handoff --start` 打印 PIPE-H-E 的十二项，并填好查得到的几项：phase、本分支的认领、没提交没推送没合并的改动、阻塞的问题、文件在哪。模型把这张表存成一个文件，填好其余几项，再交给 `handoff --file`。它按这个顺序做：

1. 第一行不是 PIPE-H-E 的写法，缺一项或有一项没填，就拒绝并说出是哪里。
2. 核对「已认领没做完」里的编号。写错的编号在发出之前就被挡住，改好再跑不会发两次。
3. 用 `ww handoff write` 发出。失败时停下，文字留在原文件里，并打印重新发送的命令。
4. 给列出的每张没关的工单写 `handed-off:`（PRD-P）。括号里的备注提到的编号不算；已经被别的会话接手的不动，并说出来。
5. 总 issue 是地图时，更新它的 `last_action:` 一行：日期，加上「本次做了」的第一条。

没有 `ww` 时，私有的 tracker 直接写评论，否则写进本机的 `map.md`。文字里像密钥的内容，有 `ww` 时由它去掉；没有时，命令看到几种常见的密钥写法就拒绝发送，别的写法它认不出。
tracker 是公开仓库时，交接的正文不发上去，也不为它建母工单。第 4、5 步照做，但地图的 `last_action:` 只写日期和「handoff kept off this public tracker」，不写「本次做了」的内容。
`resume` 打印最近的交接、各文档和任务的状态、阻塞的问题、有人认领的工单、可能还在做的其他分支，以及这个阶段接下来用哪个 skill。没有记录时照 DSGN-O，什么都不建。

**DSGN-U 总 issue 和限制。** 在 GitHub 上，命令按这个顺序找总 issue：feature 的记录（正在做的 feature 看 `CLAUDE.local.md` 的 `Tracker issue:` 一行，其他的看 `ww` 自己的记录）；开着的地图；DSGN-N 的母工单。没有记录，又有两张开着的地图，或者没有地图却有两张开着的母工单，就停下，问用户留哪一张。本地只看文件：`map.md` 里有 `phase:` 一行时它就是总 issue，否则是 `_feature.md`。
在 GitHub 上，`add`、`open --yes` 和 `handoff --file` 找到或新建总 issue 以后，用 `ww` 记进 feature 的记录；feature 不是这个检出里正在做的那个时，不切换过去。
用 `add --type map` 建地图时已经有母工单，GitHub 上就把那一张变成地图：标题不变，正文换成地图的，原来的链接移到末尾的 `## Documents` 一节。
总 issue 已关闭时，不在它下面建新的，也不另开一个，因为一个 feature 只有一个总 issue（[PIPE-H-C](../../../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md#pipe-h-c--什么时候建地图)）；要不要重新打开，问用户。

命令做不到的事：

- `done` 只能证明有提交，不能证明测试通过，也不查还有没有没提交的文件。
- 连不上 GitHub 时，交接在发送之前就停下，文字只留在原文件里。
- 每张 issue 只读最后 50 条评论，更早的认领和登记看不到。一张总 issue 下最多 100 个子 issue，这是 [GitHub 的上限](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/adding-sub-issues)；超过时 GitHub 拒绝，命令打印它的原话。
- 总 issue 既没有地图标签、标题也不是 `[<f>] feature` 时，`next` 和 `claim` 会把它当成普通工单。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 `skills/spec-ticket/SKILL.md` 和它旁边的方法文件画成（commit 98ae80f，2026-12-25 又按 `3e291d5` 核对）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

### 分流

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：调用这个 skill，带上一个<br/>feature 名字或一个 impl-plan 路径"])
  which{"要做的是什么？"}
  toPlan(["转到：第 1 到第 3 步"])
  rd["按第 3 步的办法读出 tracker"]
  trk{"是哪个 tracker？"}
  toLocal(["转到：local tracker"])
  toJira(["转到：jira：五个操作"])
  op{"哪个操作？"}
  toTicket(["转到：ticket"])
  toClaim(["转到：claim"])
  toDone(["转到：done"])
  toHandoff(["转到：handoff"])
  toResume(["转到：resume"])
  start --> which
  which -->|"impl-plan 里的 IMPL 步骤<br/>要变成工单"| toPlan
  which -->|"claim、done、handoff、resume<br/>或单独一张工单"| rd
  rd --> trk
  trk -->|"local"| toLocal
  trk -->|"github 或<br/>github:OWNER/REPO"| op
  trk -->|"jira"| toJira
  op -->|"给清楚的小工作<br/>建一张工单"| toTicket
  op -->|"在 brief 或工单上<br/>第一次修改之前"| toClaim
  op -->|"这项工作的测试通过，<br/>审查做完，工作也提交了"| toDone
  op -->|"会话停下之前、工作暂停时、<br/>PR 合并之后、<br/>放弃一个分支时"| toHandoff
  op -->|"新的分支、worktree 或<br/>会话接手这个 feature"| toResume
```

### 第 1 到第 3 步

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：从 impl-plan 生成工单"])
  s1["1. Locate：在 FEATURE DIR/impl-plan/<br/>里找 impl-plan 文件"]
  has{"有文件带着 IMPL-X 加标题的<br/>标题行（2 级或 3 级）吗？"}
  stopPlan(["停止：先用 spec-write<br/>写出 impl-plan"])
  s2["2. Blocking-question gate：读本 feature 的 design<br/>和它下面每一级子 feature 的 design 的<br/>Open Questions 表（阻塞那一列的<br/>表头是 Blocking 或 阻塞）；<br/>不读父 feature 和同级 feature 的"]
  tbl{"这些 design 文件里，有带<br/>Open Questions 表的吗？"}
  none["没有东西挡路；在报告里说明"]
  blk{"有 QUES 行在阻塞列里写着 yes 或 是 吗<br/>（不分大小写）？"}
  stopQ(["停止：列出这些行和各自所在的文件；<br/>不要评判答案那一格；什么都不创建"])
  s3[["3. Tracker：先问 walter-worker：<br/>ww tracker resolve --project，<br/>带上 git rev-parse --show-toplevel 的结果"]]
  okJson{"ww 在 PATH 上、有 tracker 命令、退出码是 0，<br/>并且打印出一个 JSON 对象（kind、repo、path、<br/>host_label、source、message）吗？"}
  toFb(["转到：第 3 步的 Fallback"])
  msg{"message 不是空的吗？"}
  tell["告诉用户，并把它一字不差地<br/>写在报告的最上面"]
  hl["host_label（host: 加机器名）就是<br/>github 适配器的 host 标签；是空的就不带<br/>host 标签，并在报告里说明"]
  kind{"kind 是哪一个？"}
  kGh["用 repo（OWNER/REPO）的 GitHub issues；<br/>repo 是空的就用当前仓库"]
  kLoc["用 path 下的本地 tracker<br/>（通常是 ~/.ww/tracker）"]
  sddL{"是 SDD 仓库（有 docs/features/<br/>spec-driven-development/ 的仓库）吗？"}
  topL["在报告的最上面写警告：工单开在本机，<br/>不在私有 tracker；有 message 时<br/>写在 message 后面"]
  stopKind(["停止，并报错"])
  env{"JIRA_BASE_URL、JIRA_EMAIL、JIRA_API_TOKEN<br/>和 JIRA_PROJECT_KEY 都设置了吗？"}
  stopEnv(["停止：什么都不创建"])
  to4(["转到：第 4 和第 5 步"])
  start --> s1
  s1 --> has
  has -->|"否"| stopPlan
  has -->|"是"| s2
  s2 --> tbl
  tbl -->|"否"| none
  tbl -->|"是"| blk
  none --> s3
  blk -->|"是"| stopQ
  blk -->|"否"| s3
  s3 --> okJson
  okJson -->|"否，有任何一条不满足"| toFb
  okJson -->|"是"| msg
  msg -->|"是"| tell
  msg -->|"否"| hl
  tell --> hl
  hl --> kind
  kind -->|"github"| kGh
  kind -->|"jira"| env
  kind -->|"local"| kLoc
  kind -->|"其他值"| stopKind
  kGh --> to4
  kLoc --> sddL
  sddL -->|"是"| topL
  sddL -->|"否"| to4
  topL --> to4
  env -->|"是"| to4
  env -->|"否，缺了任何一个"| stopEnv
```

### 第 3 步的 Fallback

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：第 3 步的 Fallback：ww 不在 PATH 上、<br/>没有 tracker 命令、退出码不是 0，<br/>或者没有打印出一个 JSON 对象"])
  fb["找写着 tracker: VALUE 的一行；<br/>先找到的那一行算数"]
  inProj{"这一行在项目的<br/>CLAUDE.local.md 里吗？"}
  inUser{"这一行在 ~/.claude/CLAUDE.md 里吗？"}
  fall["用 local，本地 tracker 在<br/>~/.ww/tracker 下"]
  sdd{"是 SDD 仓库（有 docs/features/<br/>spec-driven-development/ 的仓库）吗？"}
  top["在报告的最上面写警告：工单开在本机，<br/>不在私有 tracker"]
  mach{"有 ~/.ww/machine.yaml 这个文件，<br/>而且里面有 name: 的值吗？"}
  hostY["host 标签是 host: 加上<br/>这个文件里 name: 的值"]
  hostN["创建 issue 时不带 host 标签，<br/>并在报告里说明"]
  val{"值是哪一个？"}
  stopVal(["停止，并报错"])
  env{"JIRA_BASE_URL、JIRA_EMAIL、JIRA_API_TOKEN<br/>和 JIRA_PROJECT_KEY 都设置了吗？"}
  stopEnv(["停止：什么都不创建"])
  to4(["转到：第 4 和第 5 步"])
  start --> fb
  fb --> inProj
  inProj -->|"是"| mach
  inProj -->|"否"| inUser
  inUser -->|"是"| mach
  inUser -->|"否"| fall
  fall --> mach
  mach -->|"是"| hostY
  mach -->|"否"| hostN
  hostY --> val
  hostN --> val
  val -->|"github 或<br/>github:OWNER/REPO"| to4
  val -->|"local"| sdd
  sdd -->|"是"| top
  sdd -->|"否"| to4
  top --> to4
  val -->|"jira"| env
  val -->|"其他任何值"| stopVal
  env -->|"是"| to4
  env -->|"否，缺了任何一个"| stopEnv
```

### 第 4 和第 5 步

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：4. Parse every IMPL（解析每个 IMPL）"])
  s4["4. 对每个 IMPL 小节，一直读到下一个<br/>同级或更高级的标题"]
  deps["deps：依赖 或 Depends on 标签之后的每个<br/>IMPL id，在小节的任何位置，到下一个标签<br/>或行尾为止；带条件的依赖也算"]
  blocks["blocks：挡住 或 Blocks 标签<br/>之后的每个 IMPL id"]
  frag{"依赖或 blocks 里有一段文字，<br/>既不是 IMPL id，也不是 无 或 none 吗？"}
  qual{"它只是引出另一个标签的限定语，<br/>或者是跟在某个 id 后面的限定语吗？"}
  notItem["不算一项；跟在 id 后面的限定语<br/>是一条指向那个 id 的边"]
  keep["留着写进报告；<br/>绝不悄悄丢掉"]
  fin{"有一句讲这一项本身或它的状态的话，<br/>说它已经完成、不做 或 dropped 吗？"}
  noTicket["不建工单：把它列在报告里；状态那一行<br/>不抄进工单"]
  s5["5. Edges and order（边和顺序）：如果 B 的 deps<br/>提到 A，或 A 的 blocks 提到 B，<br/>那么 A 挡住 B（取并集）"]
  one{"有一条边只在一边写了吗？"}
  repOne["报告它"]
  bad{"有一条边指向未知的 id，<br/>或者它的某一端已经完成吗？"}
  skipE["跳过这条边，并报告它"]
  sort["对剩下的 IMPL 做拓扑排序：挡路的<br/>排在前面，并列时按 IMPL id 的顺序"]
  cyc{"有环吗？"}
  stopCyc(["停止：报告环上的那些 IMPL；<br/>什么都不创建"])
  to6(["转到：第 6 步"])
  start --> s4
  s4 --> deps
  deps --> blocks
  blocks --> frag
  frag -->|"是"| qual
  frag -->|"否"| fin
  qual -->|"是"| notItem
  qual -->|"否"| keep
  notItem --> fin
  keep --> fin
  fin -->|"是"| noTicket
  fin -->|"否（一个说另一项完成了的<br/>条件，不算已完成）"| s5
  noTicket --> s5
  s5 --> one
  one -->|"是"| repOne
  one -->|"否"| bad
  repOne --> bad
  bad -->|"是"| skipE
  bad -->|"否"| sort
  skipE --> sort
  sort --> cyc
  cyc -->|"是"| stopCyc
  cyc -->|"否"| to6
```

### 第 6 步

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：6. Confirm（只用于 github 和 jira）"])
  trk{"是哪个 tracker？"}
  any{"有新的工单，<br/>或者有要加的边吗？"}
  s6[/"6. 列出将要创建的东西（母工单，如果是新的；<br/>然后是每个新 IMPL 和挡住它的项），以及要加到<br/>已有工单上的每条阻塞边；<br/>只问用户一次"/]
  ok{"用户确认了吗？"}
  stopNo(["停止：什么都不创建；要改内容就先改<br/>impl-plan，再重新运行"])
  to7(["转到：第 7 和第 8 步"])
  start --> trk
  trk -->|"local（不问）"| to7
  trk -->|"github 或 jira"| any
  any -->|"是"| s6
  any -->|"否（不要问）"| to7
  s6 --> ok
  ok -->|"是"| to7
  ok -->|"否"| stopNo
```

### 第 7 和第 8 步

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：7. Publish（发布）"])
  p1["7.1 先处理母工单（下面的对应表只用于 github<br/>和 jira；local 模式没有对应表：<br/>找就是看文件在不在，文件本身就是记录）"]
  map{"这个 feature 有<br/>开着的 map issue 吗？"}
  useMap["把这个 map 当作母工单"]
  findP["找母工单：先查对应表文件，再按标题找<br/>（方括号里的 F，后面是 feature）"]
  fp{"母工单是在哪里找到的？"}
  rowP["现在就补上它在对应表里的那一行<br/>（found DATE）"]
  mkP["创建母工单，<br/>并立刻记下来"]
  p2["7.2 按顺序处理子工单：对每个 IMPL，先找它<br/>（先查对应表文件，再按完全相同的标题找）"]
  fc{"这个 IMPL 的工单是在哪里找到的？"}
  rowC["补上它在对应表里的那一行（found DATE）"]
  rec["记下来，接着做下一个；绝不修改<br/>已有的工单（只有一个例外：7.4）"]
  mkC["创建它，带上它的母工单和挡住它的项"]
  p3["7.3 立刻记下这次创建：写对应表的一行，<br/>local 模式下文件本身就是记录"]
  blocksOld{"这个新 IMPL 挡住一个<br/>已经有工单的 IMPL 吗？"}
  p4["7.4 创建新工单之后，马上把这一条阻塞边<br/>加到旧工单上；<br/>旧工单的其他内容一概不动"]
  more{"顺序里还有下一个 IMPL 吗？"}
  old{"有一条新边，它两端的 IMPL<br/>都早就有工单了吗？"}
  repOld["v1 不加这条边：报告它"]
  gone{"有 IMPL 从 plan 里消失了吗？"}
  p5["7.5 只报告；绝不关闭或修改<br/>（v1 检测不出 IMPL 文字的改动）"]
  s8(["结束：8. Report，写在对话里，绝不写进<br/>spec 文档：tracker、新建的、已存在的、跳过的<br/>已完成项、边的问题、未知的 id、不是 IMPL 的<br/>文字、消失的 IMPL、没打上的标签"])
  start --> p1
  p1 --> map
  map -->|"是"| useMap
  map -->|"否"| findP
  findP --> fp
  fp -->|"在对应表文件里"| p2
  fp -->|"按标题找到，<br/>但对应表里没有"| rowP
  fp -->|"没有"| mkP
  useMap --> p2
  rowP --> p2
  mkP --> p2
  p2 --> fc
  fc -->|"在对应表文件里"| rec
  fc -->|"只按标题找到"| rowC
  fc -->|"没找到"| mkC
  rowC --> rec
  rec --> more
  mkC --> p3
  p3 --> blocksOld
  blocksOld -->|"是"| p4
  blocksOld -->|"否"| more
  p4 --> more
  more -->|"是"| p2
  more -->|"否"| old
  old -->|"是"| repOld
  old -->|"否"| gone
  repOld --> gone
  gone -->|"是"| p5
  gone -->|"否"| s8
  p5 --> s8
```

### Ticket content：标题、正文和链接

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：写一张工单的内容"])
  kind{"母工单还是子工单？"}
  pBody["母工单：标题是方括号里的 F，后面是 feature；<br/>正文只放链接，不抄内容；<br/>只列出存在的文档"]
  cBody["子工单：标题是方括号里的 F，后面是 IMPL-X<br/>和 IMPL 的标题；正文是 IMPL 小节的原文<br/>（不带标题行），然后是 Source 行<br/>和 Generated by 行"]
  noBlk["挡住它的项不写进正文：<br/>每个适配器用自己的办法记录"]
  src["Source 的锚点 = GitHub 给 IMPL 标题<br/>生成的 slug：转成小写；去掉字母、数字、<br/>空格、连字符、下划线以外的每个字符；<br/>每个空格变成一个连字符"]
  link{"IMPL 的文字里有<br/>markdown 链接吗？"}
  rel["以 impl-plan 文件为基准解析它，<br/>改写成从仓库根开始的路径"]
  anc["它变成 impl-plan 文件从仓库根开始的路径<br/>加上那个锚点"]
  trk{"是哪个 tracker？"}
  url["这些路径（子工单：Source 的路径和<br/>那些链接）变成默认分支上的<br/>完整 GitHub URL"]
  remote{"这个仓库有 GitHub remote 吗？"}
  keep["这些路径保持从仓库根开始的写法"]
  done(["结束：内容准备好了"])
  start --> kind
  kind -->|"母工单"| pBody
  kind -->|"子工单"| cBody
  pBody --> trk
  cBody --> noBlk
  noBlk --> src
  src --> link
  link -->|"相对链接"| rel
  link -->|"只有锚点的链接"| anc
  link -->|"否"| trk
  rel --> trk
  anc --> trk
  trk -->|"github"| url
  trk -->|"jira"| remote
  trk -->|"local"| done
  remote -->|"是"| url
  remote -->|"否"| keep
  keep --> done
  url --> done
```

### Ticket content：标签

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：给一张工单设置标签"])
  trk{"是哪个 tracker？"}
  lk{"母工单还是子工单？"}
  lNo["不加标签：母工单不是<br/>给 agent 做的工作"]
  lYes["文件里带着这一行：<br/>Labels: ready-for-agent"]
  jAll["每个 issue 都加 spec-ticket-F（F 里 a-z、<br/>0-9 和连字符以外的每个字符<br/>都变成连字符）"]
  jk{"Epic 还是子 Task？"}
  jT["再加 ready-for-agent"]
  jE["不加 ready-for-agent"]
  gAll["每个 issue 都加 feature:F 和第 3 步得到的 host 标签<br/>HOST（第 3 步没有得到 host 标签时不加）；子工单<br/>还要加 project:CODE REPO（标签名<br/>最多 50 个字符）"]
  miss{"仓库里缺 feature:F、HOST 或<br/>project:CODE REPO 吗？"}
  mk[["创建它：<br/>gh label create NAME --force"]]
  gk{"母工单还是子工单？"}
  gP["不加 ready-for-agent"]
  has{"仓库里有 ready-for-agent 吗<br/>（gh label list --json name）？"}
  apply["加上 ready-for-agent"]
  skipL["跳过它，并报告：<br/>label not applied"]
  done(["结束：标签设置好了"])
  start --> trk
  trk -->|"local"| lk
  trk -->|"jira"| jAll
  trk -->|"github"| gAll
  lk -->|"母工单"| lNo
  lk -->|"子工单"| lYes
  lNo --> done
  lYes --> done
  jAll --> jk
  jk -->|"子 Task"| jT
  jk -->|"Epic"| jE
  jT --> done
  jE --> done
  gAll --> miss
  miss -->|"是"| mk
  miss -->|"否"| gk
  mk --> gk
  gk -->|"母工单"| gP
  gk -->|"子工单"| has
  gP --> done
  has -->|"是"| apply
  has -->|"否"| skipL
  apply --> done
  skipL --> done
```

### Adapter：local（本地适配器）

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：local 适配器"])
  dir["目录：PATH/F/issues/，PATH 是第 3 步得到的本地<br/>tracker 根目录（通常是 ~/.ww/tracker），在所有<br/>仓库之外，只留在这台机器上；wayfinder 的本地 map<br/>和 brief 也在这个文件夹里；没有对应表文件：<br/>文件名本身就是对应关系"]
  op{"哪个操作？"}
  find{"有以 IMPL-X 开头、后面跟着<br/>连字符或 .md 的文件吗？"}
  found(["结束：找到了"])
  notFound(["结束：没找到"])
  ck{"母工单还是子工单？"}
  pFile["写 _feature.md：标题行、一个空行、<br/>母工单的正文（不加标签）"]
  slug["Slug：把 IMPL 的标题转成小写，把每一串<br/>a-z 和 0-9 以外的字符换成一个连字符，<br/>去掉两头的连字符"]
  empty{"slug 是空的吗？"}
  f1["文件名：IMPL-X.md"]
  f2["文件名：IMPL-X-SLUG.md"]
  head["文件开头是标题行、Parent: _feature、<br/>Blocked by:（id 和它们的文件，或 none）<br/>和 Labels: ready-for-agent；然后是<br/>子工单的正文"]
  isNone{"旧工单的 Blocked by: 那一行<br/>写的是 none 吗？"}
  repl["把 none 换成 IMPL-X (FILE.md)"]
  app["在那一行后面加上一个逗号<br/>和 IMPL-X (FILE.md)"]
  done(["结束"])
  start --> dir
  dir --> op
  op -->|"find（查找）"| find
  op -->|"create（创建）"| ck
  op -->|"add edge（加边）"| isNone
  find -->|"是"| found
  find -->|"否"| notFound
  ck -->|"母工单"| pFile
  ck -->|"子工单"| slug
  pFile --> done
  slug --> empty
  empty -->|"是"| f1
  empty -->|"否"| f2
  f1 --> head
  f2 --> head
  head --> done
  isNone -->|"是"| repl
  isNone -->|"否"| app
  repl --> done
  app --> done
```

### Adapter：github

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：github 适配器"])
  ok{"gh 的版本至少是 2.94，<br/>并且 gh auth status 正常吗？"}
  stop(["停止：不退回到 local"])
  repo{"tracker 的值是<br/>github:OWNER/REPO 吗？"}
  addRepo["给每个 gh issue 和 gh label 调用加上<br/>--repo OWNER/REPO；Source 和文档链接<br/>仍然指向代码仓库"]
  host{"第 3 步得到 host 标签 HOST<br/>（比如 host:laptop）了吗？"}
  hostOn[["第一次创建之前：gh label create HOST --force；<br/>这个 skill 创建的每个 issue 都带 --label HOST，<br/>这样每台机器在一个 feature 下有自己的 issue"]]
  hostOff["创建 issue 时不带 host 标签"]
  op{"哪个操作？"}
  find[["find：gh issue list --state all，带标签 feature:F，<br/>--json number,title,labels --limit 1000；<br/>绝不把 --label HOST 传给 gh issue list"]]
  filt["host 过滤（每次查询都做）：只留下标签里有 HOST 的<br/>issue，和没有任何以 host: 开头的标签的 issue<br/>（有 host 标签之前建的）；没有 host 标签时<br/>每个 issue 都留下"]
  match["标题要完全相同"]
  lag{"刚 create 完就 find，<br/>结果什么都没返回吗？"}
  wait["等 5 秒再试一次，然后才创建，<br/>这样不会建出重复的工单"]
  parent[["母工单：gh issue create，带标题、正文文件<br/>和标签 feature:F、HOST<br/>（不加 ready-for-agent）"]]
  child[["子工单：gh issue create，带 --parent、标签，<br/>有挡住它的项时再带 --blocked-by"]]
  oldGh{"旧版的自托管 GitHub 拒绝<br/>--blocked-by 或 --parent 吗？"}
  body["不带这两个参数创建，改为把 Blocked by:<br/>和 Parent: 两行写进正文"]
  edge[["add edge：gh issue edit OLD<br/>--add-blocked-by NEW"]]
  done(["结束"])
  start --> ok
  ok -->|"否"| stop
  ok -->|"是"| repo
  repo -->|"是"| addRepo
  repo -->|"否"| host
  addRepo --> host
  host -->|"是"| hostOn
  host -->|"否（Fallback，<br/>没有 machine.yaml）"| hostOff
  hostOn --> op
  hostOff --> op
  op -->|"find（查找）"| find
  op -->|"创建母工单"| parent
  op -->|"创建子工单"| child
  op -->|"add edge（加边）"| edge
  find --> filt
  filt --> match
  match --> lag
  lag -->|"是"| wait
  lag -->|"否"| done
  wait --> done
  parent --> done
  child --> oldGh
  oldGh -->|"是"| body
  oldGh -->|"否"| done
  body --> done
  edge --> done
```

### Adapter：jira

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：jira 适配器（环境变量在第 3 步查过；<br/>只对着 Cloud v3 API 的 mock 测试过）"])
  dc{"是 Jira Cloud 还是 Data Center？"}
  stopDc(["停止：不支持 Data Center"])
  miss{"有 IMPL 或母工单<br/>不在对应表里吗？"}
  srch[["在第一次创建之前搜索一次：POST search/jql，<br/>按标签 spec-ticket-F 搜，跟着 nextPageToken<br/>翻页直到 isLast，再找 summary 完全相同的<br/>（对应表文件仍然是最先查的地方）"]]
  mk[["创建：母工单建成 Epic；子工单建成 Task，<br/>parent 是那个 Epic，description 用 ADF"]]
  edge[["加边，在创建被挡住的 issue 之后马上做<br/>（7.4 的边：在新建挡路的工单之后马上做）：<br/>POST issueLink，type 是 Blocks，outwardIssue =<br/>挡路的，inwardIssue = 被挡住的"]]
  first{"这是这次运行的第一条边吗？"}
  get[["核对方向：GET 挡路那个 issue 的 issuelinks"]]
  how{"新的链接是怎么显示的？"}
  fix["这个 Jira 上方向是反的：DELETE 这个链接，<br/>对这条边和之后的每条边交换 outwardIssue<br/>和 inwardIssue，并在报告里<br/>说明这件事"]
  get2[["再 GET 一次，确认重新发出的链接"]]
  conf{"现在它是怎么显示的？"}
  stopLink(["停止并报告：写明缺哪一条边，<br/>要人手工加；重跑不会补它"])
  done(["结束"])
  start --> dc
  dc -->|"Data Center"| stopDc
  dc -->|"Cloud"| miss
  miss -->|"是"| srch
  miss -->|"否"| mk
  srch --> mk
  mk --> edge
  edge --> first
  first -->|"是"| get
  first -->|"否"| done
  get --> how
  how -->|"outwardIssue.key<br/>= 被挡住的 issue"| done
  how -->|"反而是 inwardIssue.key<br/>= 被挡住的 issue"| fix
  how -->|"两种形式都不是"| stopLink
  fix --> get2
  get2 --> conf
  conf -->|"确认了"| done
  conf -->|"两种形式都不是"| stopLink
```

### Anchor issue（总 issue）

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：找出这个 feature 唯一的总 issue<br/>（工单挂在它下面；交接是<br/>它上面的评论）"])
  slug{"F 能从用户说的话、CLAUDE.local.md 里的<br/>active feature 或 spec 路径得到吗？"}
  askF[/"问是哪个 feature"/]
  line{"这个 checkout 的 CLAUDE.local.md 里<br/>有 Tracker issue: 这一行吗？"}
  useLine["那个 issue 就是总 issue"]
  map{"有开着的 map issue，带着标签 wayfinder:map<br/>和 feature:F，并且通过了 host 过滤吗？"}
  useMap["这个 map issue 就是总 issue"]
  par{"有母工单吗<br/>（方括号里的 F，后面是 feature）？"}
  usePar["母工单就是总 issue"]
  op{"正在运行的是哪个操作？"}
  mkPar["先创建母工单<br/>（第 7.1 步，只放链接）"]
  stopRes(["停止：resume 什么都不创建，并报告<br/>这个 feature 在 tracker 里还没有记录"])
  rec[["记下它：ww feature edit F<br/>--tracker-issue，带上 OWNER/REPO 和 issue 编号，<br/>然后运行 ww feature activate F<br/>-p CHECKOUT"]]
  done(["结束：总 issue 已经确定；总 issue 永远<br/>不换（wayfinder 之后会把 map 的标签<br/>和正文加到同一个 issue 上）"])
  start --> slug
  slug -->|"是"| line
  slug -->|"否"| askF
  askF --> line
  line -->|"是"| useLine
  line -->|"否"| map
  map -->|"是"| useMap
  map -->|"否"| par
  par -->|"是"| usePar
  par -->|"否"| op
  op -->|"handoff 或 ticket"| mkPar
  op -->|"resume"| stopRes
  useLine --> rec
  useMap --> rec
  usePar --> rec
  mkPar --> rec
  rec --> done
```

### ticket：单独一张工单

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：ticket"])
  cond{"这项工作没有未定的决定，<br/>也没有 impl-plan 吗？"}
  other(["停止：有未定的决定就先用 wayfinder；<br/>这项工作有 impl-plan 就走<br/>从 impl-plan 生成工单的流程"])
  anchor["母工单就是总 issue，map 也算<br/>（见 Anchor issue 一节；只有两者都没有的<br/>feature 才先建一个母工单）"]
  body["正文：要做什么、一行 Verify:，以及<br/>Generated by spec-ticket."]
  mk[["gh issue create：标题是方括号里的 F，<br/>后面是要做的事；标签 feature:F、HOST 和<br/>project:CODE REPO；--parent PARENT"]]
  done(["结束：建好了一张工单"])
  start --> cond
  cond -->|"是"| anchor
  cond -->|"否"| other
  anchor --> body
  body --> mk
  mk --> done
```

### claim：认领

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：claim"])
  c1[["1. 读这个 issue：<br/>gh issue view N --json state,labels,comments"]]
  closed{"issue 已经关闭了吗？"}
  stopClosed(["停止：报告它已经关闭；<br/>要不要重新打开由用户定"])
  has{"它有 claimed 标签吗？"}
  c2["2. 找出以 claimed-by: 开头的<br/>最新一条评论"]
  live{"那次认领还不到 24 小时，并且它之后<br/>没有以 handed-off: 开头的评论吗？"}
  stopHeld(["停止：报告是谁占着它"])
  take["它已经被交出，或者已经过期：接手它，<br/>并在报告里说明"]
  c3[["3. gh issue edit N --add-label claimed，再用<br/>gh issue comment N 写评论，正文是<br/>claimed-by: BRANCH @ WORKTREE TIME"]]
  c4["4. 再读一遍评论"]
  race{"在你的评论之前，有另一条有效的 claimed-by:<br/>（比最后一条 handed-off: 新）吗？"}
  lost(["停止：你没抢到；写评论<br/>released: BRANCH @ WORKTREE；<br/>最早的有效认领算数"])
  done(["结束：认领成功"])
  start --> c1
  c1 --> closed
  closed -->|"是"| stopClosed
  closed -->|"否"| has
  has -->|"是"| c2
  has -->|"否"| c3
  c2 --> live
  live -->|"是"| stopHeld
  live -->|"否"| take
  take --> c3
  c3 --> c4
  c4 --> race
  race -->|"是"| lost
  race -->|"否"| done
```

### done：完成

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：done"])
  close[["gh issue close N，带评论<br/>done: CODE REPO@SHORT SHA"]]
  rm[["gh issue edit N --remove-label claimed"]]
  fin(["结束"])
  start --> close
  close --> rm
  rm --> fin
```

### handoff：交接

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：handoff"])
  anchor["找出总 issue<br/>（见 Anchor issue 一节）"]
  rules["把 Handoff 块的每一行都填上（空的写<br/>无 或 none）：还剩什么、下一步是什么；<br/>命令写完整，路径写绝对路径；<br/>绝不写 key、token 或密码"]
  sess["块的最后写上 session id 注释；<br/>没有它，hook 会再加一条自动交接"]
  write[["在总 issue 上写评论；评论<br/>只追加，绝不修改"]]
  unf{"这次交接列出了<br/>没做完的 issue 吗？"}
  rel[["在每一个上面写评论 handed-off: BRANCH @<br/>WORKTREE TIME，后面写 see 和总 issue 的编号：<br/>这样就释放了认领；claimed 标签留在上面"]]
  map{"总 issue 是 map issue 吗？"}
  la[["重新读一遍正文，只改写 last_action: 那一行<br/>（gh issue view N --json body，编辑，<br/>gh issue edit N --body-file TMP）；<br/>正文和评论不一致时以评论为准"]]
  done(["结束：交接写好了"])
  start --> anchor
  anchor --> rules
  rules --> sess
  sess --> write
  write --> unf
  unf -->|"是"| rel
  unf -->|"否"| map
  rel --> map
  map -->|"是"| la
  map -->|"否"| done
  la --> done
```

### resume：接手

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：resume"])
  r1[["1. 找出总 issue；用<br/>gh issue view N --comments 读它"]]
  found{"有总 issue 吗？"}
  stopRes(["停止：什么都不创建；报告这个 feature<br/>在 tracker 里还没有记录"])
  r2["2. 取以 Handoff 标题开头的最新一条评论；<br/>列出这个 feature 带着 claimed 的<br/>开着的 issue，再做 host 过滤"]
  auto{"那条交接的标题写着是自动生成的<br/>（自动生成）吗？"}
  chk["先对照 git 核实，再依靠它；<br/>同时读最新的一条手写交接"]
  others["再列出比那条交接新的 branch: 登记<br/>和其他分支的交接：那些 worktree 可能<br/>还在工作，所以不要接手<br/>它们有效的认领"]
  r3[["3. 登记这个分支：gh issue comment ANCHOR，<br/>正文是 branch: BRANCH @ WORKTREE<br/>加上这次会话的目标"]]
  r4["4. 根据交接、开着的 issue 和已提交的文档<br/>给出 recap：做了什么、现在到哪里、<br/>还剩什么、建议的下一步；recap 不提交"]
  done(["结束"])
  start --> r1
  r1 --> found
  found -->|"否"| stopRes
  found -->|"是"| r2
  r2 --> auto
  auto -->|"是"| chk
  auto -->|"否"| others
  chk --> others
  others --> r3
  r3 --> r4
  r4 --> done
```

### local tracker（本地 tracker）

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：local tracker（离线和测试用）；<br/>这里的东西都不提交"])
  anchor["总 issue 是 PATH/F/map.md（wayfinder）或<br/>PATH/F/issues/_feature.md；PATH 是第 3 步得到的<br/>本地 tracker 根目录（通常是 ~/.ww/tracker）"]
  op{"哪个操作？"}
  held{"已经 done，或者 Claimed-by: 不到 24 小时、<br/>而且没有时间比它新的 handed-off: 行吗？"}
  halt(["停止：报告已完成，或是谁认领的"])
  claim["设置 Status: claimed，Status: 下面只留一行<br/>Claimed-by: BRANCH @ WORKTREE TIME；<br/>重读一遍，不是自己的就停止并报告"]
  dn["设置 Status: done，文件末尾加一行 done:<br/>（仓库和提交号）"]
  ho["把 Handoff 块追加到 map.md，没有就新建；在它列出的<br/>每张没做完的工单末尾加一行 handed-off:"]
  rs["读 map.md 里最后一个 Handoff 块，没有就看<br/>_feature.md；列出 Status: claimed 的<br/>工单；在总 issue 的文件末尾加一行 branch:；<br/>给出回顾"]
  small{"没有未定的决定，<br/>也没有 impl-plan 吗？"}
  other(["停止：和 GitHub 上的<br/>ticket 操作一样分流"])
  hasA{"总 issue 的文件存在吗？"}
  mkA["先建 _feature.md，只放链接"]
  tk["新建 TICKET-NN-SLUG.md：Status: open、<br/>Parent:、要做什么、Verify:、<br/>Generated by；已有的文件绝不覆盖"]
  done(["结束"])
  start --> anchor
  anchor --> op
  op -->|"claim"| held
  held -->|"是"| halt
  held -->|"否"| claim
  op -->|"done"| dn
  op -->|"handoff"| ho
  op -->|"resume"| rs
  op -->|"ticket"| small
  small -->|"否"| other
  small -->|"是"| hasA
  hasA -->|"否"| mkA
  hasA -->|"是"| tk
  mkA --> tk
  tk --> done
  claim --> done
  dn --> done
  ho --> done
  rs --> done
```

### jira：五个操作

没有对着真的 Jira 跑过（ARD-W）。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：tracker 是 jira；在报告里<br/>写明这些步骤没有测过"])
  op{"哪个操作？"}
  epic["总 issue 是 feature 的 Epic：先看对应表，<br/>再按标签 spec-ticket-F 和标题查找"]
  hasE{"找到 Epic 了吗？"}
  what{"是 resume 吗？"}
  none(["结束：报告这个 feature<br/>还没有 tracker 记录"])
  mkE[["先建 Epic（第 7.1 步）"]]
  next{"哪个操作？"}
  small{"没有未定的决定，<br/>也没有 impl-plan 吗？"}
  other(["停止：和 GitHub 上的<br/>ticket 操作一样分流"])
  tk[["建一张 Task，parent 是 Epic，<br/>标签 spec-ticket-F"]]
  ho[["在 Epic 上写 Handoff 评论；在每张没做完的<br/>工单上写 handed-off: 评论"]]
  rs[["读 Epic 最新的 Handoff 评论，列出带 claimed、<br/>还没完成的工单；写 branch: 评论；给出回顾"]]
  held{"已经是「完成」类状态，或者有 claimed 标签<br/>而且认领还有效吗（24 小时内、之后<br/>没有 handed-off:）？"}
  halt(["停止：报告已完成，或是谁认领的"])
  cl[["加 claimed 标签，写 claimed-by: 评论"]]
  race{"重读评论：别人更早的<br/>有效认领在前面吗？"}
  lost(["停止：写 released: 评论"])
  prog["有转到「进行中」类状态的转换<br/>就执行它，没有就跳过"]
  dn{"有转到「完成」类状态的转换吗？"}
  noDone(["停止并报告：要人手工关闭"])
  close[["执行转换，写 done: 评论，<br/>去掉 claimed 标签"]]
  fin(["结束"])
  start --> op
  op -->|"claim"| held
  op -->|"done"| dn
  op -->|"ticket"| small
  op -->|"handoff 或 resume"| epic
  small -->|"否"| other
  small -->|"是"| epic
  epic --> hasE
  hasE -->|"是"| next
  hasE -->|"否"| what
  what -->|"是"| none
  what -->|"否"| mkE
  mkE --> next
  next -->|"ticket"| tk
  next -->|"handoff"| ho
  next -->|"resume"| rs
  tk --> fin
  ho --> fin
  rs --> fin
  held -->|"是"| halt
  held -->|"否"| cl
  cl --> race
  race -->|"是"| lost
  race -->|"否"| prog
  prog --> fin
  dn -->|"否"| noDone
  dn -->|"是"| close
  close --> fin
```

### 附带规则

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：任何时候"])
  what{"遇到了什么？"}
  design["以 design 为准"]
  person[["只在 feature 记录里写一次，不写进交接：<br/>ww feature edit F --add-person<br/>或 --add-dependency"]]
  label[["用之前先创建：<br/>gh label create NAME --force"]]
  done(["结束"])
  start --> what
  what -->|"这份 SKILL.md 和<br/>design 说法不一致"| design
  what -->|"你得知了一个人<br/>或一个依赖"| person
  what -->|"缺一个标签（feature:F、project:REPO、<br/>HOST、claimed、wayfinder:TYPE）"| label
  design --> done
  person --> done
  label --> done
```

### 什么时候不用这个 skill

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：来了一个请求"])
  what{"是哪种情况？"}
  noPlan[["先用 spec-write<br/>写出 impl-plan"]]
  slice["怎么切分归 impl-plan 管"]
  done(["结束：不归这个 skill 管"])
  endQues(["结束：不归这个 skill 管"])
  endDocs(["结束：永远不归这个 skill 管"])
  start --> what
  what -->|"要从 impl-plan 生成工单，<br/>但还没有 impl-plan"| noPlan
  what -->|"要从 impl-plan 生成工单，但有一个<br/>阻塞的 QUES 还开着"| endQues
  what -->|"你想把工作重新切分"| slice
  what -->|"要写或更新 spec 文档"| endDocs
  noPlan --> done
  slice --> done
```

### Checking a local run：检查一次本地运行

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：检查一次本地运行"])
  run[["运行 python3 tools/check_spec_ticket_fixture.py<br/>ISSUES DIR EXPECTED.txt"]]
  done(["结束：把 IMPL 文件以及它们的 Parent: 和<br/>Blocked by: 两行，和预期清单<br/>做比较"])
  start --> run
  run --> done
```

## Testing Decisions

2026-11-24 实测：agent 照 SKILL.md 手写跑完本地 6 个夹具，全过；GitHub 沙盒仓库 cicidi/spec-ticket-sandbox 开真 issue，全过；Jira 只对照模拟服务器跑过，两种链接方向都通过（ARD-R、ARD-S）。

只测外部行为：给定 impl-plan 和配置，看 tracker 上（或本地 issues 目录里）出现了什么，不测内部怎么解析。
主要测试用一个固定的小 feature 做夹具（fixture，即事先准备好的测试输入），放在 `skills/spec-ticket/tests/` 下。
夹具的 impl-plan 有四条 IMPL：一条无依赖，两条依赖它，一条依赖那两条；其中一处只在一边写了依赖。
用 `tracker: local` 跑一次，期望得到 `_feature.md` 加四个 IMPL 文件、正确的 "Blocked by" 行，报告里列出那处不一致。
再跑一次，期望文件都不变。加一条新 IMPL 后再跑，期望只多一个文件。
第二个夹具是真实的 `docs/features/spec-driven-development/impl-plan/`：期望已完成的 IMPL（如 IMPL-A）不开工单，非 IMPL 的依赖文字都进报告。
另备两份反例夹具：design 里有一行 Blocking 写 `是` 的中文 QUES，期望拒绝运行；依赖成环，期望停下并报出环。
第三份反例夹具 `blocking-sub` 测子 feature：父 feature 和它的一个子 feature 各有一行阻塞的 QUES，期望在父 feature 上拒绝运行并列出这两行。
在它另一个没有阻塞问题的子 feature 上运行，期望照常开出一张工单（ARD-U；2026-12-25 由 agent 实跑，两处都符合）。
`tracker: jira` 但缺环境变量时，期望停下报错、不产生任何文件；真正的 Jira 没有测试环境（见 Risks）。
GitHub 适配器只在一个专门的测试仓库里人工跑一次，不进自动测试，因为它会在网上真的开 issue；人工跑时删掉对应表再跑一次，期望不开重复 issue（DSGN-H）。
本地结果由 `tools/check_spec_ticket_fixture.py` 检查：agent 跑完后，它把 issues 目录的文件名和 Blocked by 行与夹具的期望清单比对（ARD-N）。
选脚本不选人工清单：重跑、删表这类检查要反复做，人工逐个比对容易漏。

`tools/sdd_tracker.py`（DSGN-P 到 DSGN-U）由三个测试文件查，用假的 `gh` 和 `ww`（在 `tests/test_sdd_tracker_fakes.py`），2026-12-28 跑过，92 个都通过。三个文件各查：

- `tests/test_sdd_tracker.py`：`claim`、`done`、`add`、`next`，GitHub 和本地两种。
- `tests/test_sdd_tracker_open.py`：`open`，也用上面那些夹具和它们的期望清单。
- `tests/test_sdd_tracker_handoff.py`：`handoff` 和 `resume`。

2026-12-28 又在真的 GitHub 和真的 `ww` 上把七个命令各跑了一遍，都通过；做法见 SDD 的 [IMPL-BT](../../../../spec-driven-development/impl-plan/spec-driven-development-impl-plan.md#impl-bt--在真的-github-上跑一遍)。
审查时故意把脚本改坏 26 处，有两处没有测试发现：等 5 秒再查一次（GitHub 的查询会慢几秒），和两个会话同时新建同一个本地文件。

## Out of Scope

双向同步、把工单状态写回 spec（PRD-F）。
重新切分工作（纵向切片）；写 spec 文档（spec-ingest、spec-write）；写代码（implement）。
`docs/features/downstream-delivery/` 已原地改写为新 skill（spec-ingest 的 ARD-N）；2026-12-25 用户又决定删除，见 skill-factory 的 [ARD-M](../../../decision-history/skill-factory-decision-history.md#ard-m)。

## Further Notes

用户对本 skill 的定位是演示和跟踪，还没发现效率或准确度上的实际收益（PRD 的 Goals 一节）。
上游 skill 的需求见 `docs/features/skill-factory/features/spec-ingest/prd/spec-ingest-prd.md`。
被取代的旧 skill 的现状见 [to-tickets design](../../to-tickets/design/to-tickets-design.md)。

## Alternatives Considered

沿用 to-tickets 的纵向切片加用户审拆法：被否决，impl-plan 已切好（ARD-B）。
把工单号写回 impl-plan，或同步工单状态：被否决，用途只是演示，同步代价大（ARD-D）。
Jira 只留接口（ARD-F）：被取代，用户要保留给其他人用，改为真实适配器（ARD-I）。
Jira 改用 ankitpokhrel/jira-cli：没采用，要多装一个工具；REST API 只要 curl（ARD-I）。
没配置 tracker 时报错停下：被否决，改为缺省写本地（ARD-C）。
固定的步骤继续写成说明、由模型照做：被否决，改用一个命令（ARD-Y）。

## Drawbacks

依赖是从中文或英文的散文行里读出来的，写法稍有变化就可能漏读（DSGN-D）。
对应表不进 git，多台机器各有一份；只能靠按标题查找来避免重复（DSGN-G、DSGN-H）。
工单不跟着 impl-plan 更新：IMPL 改了文字，工单上还是旧的（DSGN-H）。
用户自己说还没看到实际收益；维护这个 skill 的成本可能高于它的价值。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| 依赖读错，阻塞边连错或漏连 | 两边取并集，不一致的地方写进报告（DSGN-F）；夹具专门测单边依赖 |
| 换机器后对应表丢失，GitHub 上开出重复 issue | 开新工单前按带 feature 和 IMPL ID 的标题查找（DSGN-E、DSGN-H） |
| 误把工单发到公开仓库 | 缺省写本地（DSGN-C）；发到网上前请用户确认一次（QUES-F） |
| `docs/features/downstream-delivery/` 还描述 to-spec 和 to-tickets，新 skill 上线后成为过时的重复文档 | 已原地改写（spec-ingest 的 ARD-N）；2026-12-25 用户又决定删除，见 skill-factory 的 ARD-M |
| Jira 这一路只对照模拟服务器跑过，没有对着真的 Jira 测过（本机没有 Jira），链接方向或字段格式可能不对 | 第一次用真实 Jira 时，先在测试项目开两张票核对（DSGN-K） |
| `tools/sdd_tracker.py` 在真的 GitHub 上只跑过一遍，两个会话同时认领、公开的 tracker、把 brief 划出范围都没有试 | 这几种情况只有假的 `gh` 测过（Testing Decisions） |
| 移除 to-tickets 后有残留引用，形成断链 | 改前改后各全仓搜索一次（DSGN-M） |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 除了每条 IMPL，要不要也为 spec 本身开一张工单？用户以前说过"spec 本身也得有一个ticket"（to-spec PRD-D） | 已定：每个 feature 一张只放链接的母工单（ARD-O、DSGN-N）；spec 仍是文档（`import-skills/wayfinder/SKILL.md` 第 282、292 行） | cicidi | no |
| QUES-B | 将来接的 Jira 是云版（Jira Cloud）还是自建（Data Center）？ | 已定：只支持云版（ARD-P） | cicidi | no |
| QUES-C | tracker 配置放在 CLAUDE.local.md 的一行 `tracker:`、缺省用本地，用户同意吗（Q4 未答）？ | 已定：用户 2026-12-07 确认，还可以写仓库名（ARD-T） | cicidi | no |
| QUES-D | downstream-delivery 的 spec 在新 skill 上线后怎么处理：删除、标为过时，还是改写？ | 已定：原地改写（spec-ingest 的 ARD-N）；2026-12-25 用户又决定删除，见 skill-factory 的 ARD-M | cicidi | no |
| QUES-E | 新 IMPL 挡住旧 IMPL 时，给旧工单补阻塞边，算不算违反"不改已有工单"？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不算；只加阻塞边，不改标题和正文（DSGN-H） | cicidi | no |
| QUES-F | 发到 GitHub 或 Jira 前，要不要先请用户确认一次清单？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：要，发到 GitHub 或 Jira 之前确认一次清单 | cicidi | no |
| QUES-G | tracker 是 jira 时，`ticket`、`claim`、`done`、`handoff`、`resume` 怎么做（tracker #94）？`skills/spec-ticket/SKILL.md:290` 写 "Read the tracker as in step 3"（第 3 步可以得出 jira），但 `:313` 到 `:390` 这五个操作的每条命令都是 `gh`；local 另有 `:392` 一小节，jira 没有 | 已定：用户 2026-12-25 选了补全、不测，出问题再提 issue（ARD-W）；`SKILL.md` 已补 | cicidi | no |
| QUES-H | SDD 仓库落到 local 的提示，coworker 答 `local` 时也要写吗（tracker #94）？`skills/spec-ticket/SKILL.md:90` 到 `:91` "In an SDD repo …, falling back to `local` is not silent: put it at the top of the report" 写在 Fallback 一段（`:83` 起）里 | 已定：用户 2026-12-25 选了要写；SDD 仓库里结果是 local 时，哪条路得到的都在报告最上面写警告（ARD-V）；`SKILL.md` 已照改 | cicidi | no |
| QUES-I | tracker 是 local 时，`ticket`（为清楚的小改动开一张工单）怎么做？ | 已定：用户 2026-12-25 说「要补，本机测一遍」；做法见 DSGN-J 和 Flow 的「local tracker」 | cicidi | no |

## Reversibility

本 spec、`SKILL.md` 和移除 to-tickets 的那次改动都在 git 里，用 `git revert` 可撤回，to-tickets 可从历史取回。
本地工单在仓库外的 `~/.ww/tracker/<f>/issues/`（DSGN-J），对应表在被 git 忽略的 `raw/state/`（DSGN-G），直接删文件即可。
GitHub 和 Jira 上已开的工单通常只能关闭，删除需要管理员权限，这是最难撤回的一步，所以缺省不发到网上（DSGN-C）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：spec-ticket 的前瞻式 design，DSGN-A 到 DSGN-M，引用 PRD-A 到 PRD-I |
| — | 2026-11-24 | 按审查报告改 DSGN-B、C、D、E、F、G、I、J、K、M，测试与风险；Jira 改真实适配器（ARD-I 到 ARD-N） |
| — | 2026-11-24 | 加 DSGN-N 母工单，改 DSGN-I、J、K；QUES-A 由 ARD-O 回答 |
| — | 2026-11-24 | 写 SKILL.md 时补：已完成的判定和它的边（DSGN-D、F）、slug 规则（DSGN-J）；本地测试去掉对应表 |
| — | 2026-11-24 | QUES-D 已定：downstream-delivery 原地改写（spec-ingest 的 ARD-N） |
| — | 2026-11-24 | QUES-B 已定：Jira 只支持云版（ARD-P） |
| — | 2026-12-07 | 加 DSGN-O 认领和交接；DSGN-C 读全局配置、可写仓库名；DSGN-I 加标签；QUES-C 已定（ARD-T） |
| — | 2026-11-24 | DSGN-E 加链接和锚点规则，DSGN-I 写明 Parent 退路（ARD-Q） |
| — | 2026-11-24 | DSGN-D、DSGN-N 按实跑结果补清（ARD-R） |
| — | 2026-11-24 | DSGN-K：按标签查找、核对链接方向（ARD-S） |
| — | 2026-11-24 | SKILL.md 第 6–8 步补清：补边时机、两张旧工单间的新边只报告、按标题找到的补写对应表（ARD-R） |
| — | 2026-11-24 | 母工单不打 ready-for-agent；Jira 方向核对后再读一次（ARD-R、ARD-S） |
| — | 2026-11-24 | Testing Decisions 记下本地、GitHub、模拟 Jira 的实测结果 |
| — | 2026-12-14 | DSGN-N、DSGN-O：一个 feature 一个总 issue，交接时机见 PIPE-H-L（spec-driven-development 的 ARD-DC） |
| — | 2026-12-14 | DSGN-O：交接里命令写完整、路径写绝对路径；人和依赖写进 feature 记录（spec-driven-development 的 ARD-DD） |
| — | 2026-12-16 | DSGN-C 先问 `coworker tracker resolve`；DSGN-I 加 `host:` 标签和过滤；DSGN-J 本地目录搬到 `~/.coworker/tracker/<f>/issues/`（walter-worker install-and-uninstall 的 ARD-G、DSGN-E；本篇 ARD-J、ARD-T 加「后来的修改」） |
| — | 2026-12-25 | 新增 Flow 一节，画出每一步和每个分支；改 skill 先改 spec |
| — | 2026-12-25 | Flow 一节按新的 SKILL.md 重画：第 3 步先问 `coworker tracker resolve`，Fallback 另画一图；github 加 host 标签和 host 过滤；本地目录和本地总 issue 改到 `~/.coworker/tracker/<f>/` 下 |
| — | 2026-12-25 | 消除自相矛盾（tracker #94）：第 7 步的对应表只用于 github、jira（DSGN-G）；DSGN-C 补未知 `kind`、DSGN-I 补 `host_label` 是空的（两处都是推断，照 Fallback 的规则）和 `machine.yaml` 里没有 `name:`；`done` 的时机加上工作已提交（命令要写 commit） |
| — | 2026-12-25 | 加 QUES-G：jira 上的认领和交接没有写，证据不足，先不改。加 QUES-H：SDD 落到 local 的提示在 coworker 答 `local` 时要不要写，也不改 |
| — | 2026-12-25 | DSGN-B 和 Flow：阻塞问题闸读入口 design，也读每一级子 feature 的，不读父 feature 的（ARD-U）；加夹具 `blocking-sub` |
| — | 2026-12-25 | DSGN-B 写明清单只在入口 design（spec-driven-development 的 ARD-DJ） |
| — | 2026-12-25 | QUES-H 已定：SDD 仓库里结果是 local 时都在报告最上面写警告；DSGN-C 和第 3 步的两张图照改（ARD-V） |
| — | 2026-12-25 | Flow 补上 4 个「没有写」的分支（tracker #94）。依据：第 6 步按 PRD-F（以 impl-plan 为准）；没有 remote 时按 ARD-Q 的仓库根路径；jira 方向核对按同一段第二次 GET 的写法；`ticket` 按 spec-write 第 1 步的分工（有未定的决定）和本 skill 的主流程（有 impl-plan）。写成规则的是 agent |
| — | 2026-12-25 | 新增 QUES-I：local 模式下的 `ticket` 操作没有写 |
| — | 2026-12-25 | QUES-G 已定：Flow 加「jira：五个操作」，DSGN-O 写明没有测过（ARD-W） |
| — | 2026-12-25 | QUES-I 已定：DSGN-J 和 Flow 补上 local 模式的 `ticket` |
| — | 2026-12-25 | 本机实测（夹具 `blocking-sub` 也跑了，结果符合期望）发现 local 的交接不放手、接手不登记：Flow 的「local tracker」照 GitHub 的规则补齐；已完成的工单不能再认领是 agent 加的 |
| — | 2026-12-25 | QUES-E、F 由 agent 定下；GitHub 和 Jira 的 claim 先看工单是不是已经关闭，关闭了就停下（agent 加的，和 local 一致） |
| — | 2026-12-26 | downstream-delivery 已删除，几处说法跟着改（skill-factory 的 ARD-M） |
| — | 2026-12-26 | 改掉过时的话（tracker #156）：skill 已经实现，to-tickets 已移除，Reversibility 按现状写；DSGN-C、J、O 引用 PRD-D 和新的 PRD-L 到 PRD-R |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-26 | 本地的交接写进 `map.md`（ARD-X） |
| 0.1.2 | 2026-12-27 | DSGN-C 的读取顺序、DSGN-I 的 `host:` 标签不再抄一遍，改成引用 SDD 的 PIPE-H-A、PIPE-H-B；DSGN-O 的 PIPE-H-D、PIPE-H-F、PIPE-H-L 和 Out of Scope 的 ARD-M 带上链接；Reversibility 的两个路径注明 DSGN-J、DSGN-G（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.2.0 | 2026-12-27 | 订正 DSGN-K、Risks and Mitigations：说法和出处、现在的实现对齐 |
| 0.3.0 | 2026-12-27 | SKILL.md 不再写死 tracker 仓库（skill-factory 的 DSGN-B） |
| 0.4.0 | 2026-12-27 | Flow 两个节点：改 `last_action:` 一行前先重读正文，正文和评论不一致时以评论为准；recap 里写哪四项。这些规则原来只在 SDD 的 pipeline design 里，现在 skill 里也写（skill-factory 的 ARD-S） |
| 0.5.0 | 2026-12-27 | 命令和文件夹改用现在的名字 `ww`、`~/.ww`（walter-worker 的 ARD-Q） |
| 0.6.0 | 2026-12-28 | 新增 DSGN-P 到 DSGN-U：`tools/sdd_tracker.py` 的命令、标签和评论的写法、退出码、规则和限制（PRD-S、ARD-Y）；Implementation Decisions、Testing Decisions、Alternatives Considered、Risks 各补一处。Flow 没有动，等 `SKILL.md` 改用命令时一起改。按例外做（ARD-ED；这次改动是用户要求的） |
