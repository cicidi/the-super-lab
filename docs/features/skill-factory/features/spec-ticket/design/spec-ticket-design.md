---
feature: spec-ticket
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-11-24
---

# spec-ticket — 把 impl-plan 的每一步发成工单

本篇说明 `spec-ticket` 这个 skill 怎么工作。源文件：`skills/spec-ticket/SKILL.md`，和只给 Jira 用的 `skills/spec-ticket/JIRA.md`。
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

skill 由 `SKILL.md`、`JIRA.md` 和一个命令 `tools/sdd_tracker.py` 组成，支持三种 tracker。适配器指把同一套操作翻译成某个 tracker 的具体命令的部分。
三个适配器提供同一组操作：查找已有工单、创建工单、加阻塞边（DSGN-I、DSGN-J、DSGN-K）。
GitHub 和本地的适配器在命令里（DSGN-P）；Jira 的是 `JIRA.md` 里的文字，由模型照做，因为没有人在真的 Jira 上跑过（ARD-W）。
`open` 发到 GitHub 或 Jira 之前，先列出将要创建的工单并请用户确认一次；写本地文件不用确认。`add` 只建一张，只有 tracker 是公开仓库时才先问，因为正文谁都看得到。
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
离线开关打开（skill-factory 的 [DSGN-BU](../../../design/skill-factory-design.md)）而 tracker 在 GitHub 上时，每个命令都停下，自己不运行 `gh`，并说出这一行写在哪个文件里（限制见 DSGN-U）。这时告诉用户，不再重跑，也不替用户改这一行；要发的文字，例如交接，写进本机的文件。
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

**DSGN-I GitHub 适配器。** 用 gh 命令行（2.48.0 以上，本机 2.101）操作 `github:<owner>/<repo>` 指定的仓库，只写 `github` 时操作当前仓库（PRD-B、ARD-K、ARD-T）。
查找：`gh api graphql --paginate --slurp` 按标签 `feature:<f>` 一页页读完，再按编号找（DSGN-S）。`--slurp` 从 gh 2.48.0 起才有，所以最低是这一版。
每个 issue 都加 `feature:<f>` 标签，IMPL 工单再加 `project:<代码仓库>`；标签不存在时先建（ARD-T）。
每个 issue 还带本机的 `host:<机器名>` 标签，查询也按它过滤；机器名从哪里来、过滤留下哪些 issue、没有机器名时怎么办，见 SDD 的 [PIPE-H-B](../../../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md#pipe-h-b--issue-和标签)。在这里，没有机器名指 `host_label` 是空的，或 Fallback 时没有 `machine.yaml`、文件里没有 `name:`；遇到时在报告里说明（`host_label` 是空的这一种是推断，agent 2026-12-25：把 Fallback「没有机器名就不加标签」用到 JSON 这条路上；walter-worker install-and-uninstall 的 ARD-G、DSGN-E）。
创建：`gh issue create --parent <母工单号> --blocked-by <编号>`，创建时直接带上子工单和依赖关系（DSGN-N）。
这两个参数和 `gh issue edit --add-blocked-by` 从 gh 2.94.0 起才有。更旧的 `gh` 不认识它们，这时命令先查好上级和挡路的 issue，不带参数建一次，再用 `gh api` 逐条补上（ARD-K）。
有没补上的，命令就停下，说出是哪张 issue、缺什么，并打印补救的命令。先运行它，再往下做。重跑 `open`，带不带 `--yes` 都不会再开一张，只再说一遍缺什么，不替你补。
去掉一条依赖没有退路：命令打印的 `--remove-blocked-by` 要 gh 2.94.0 以上，它自己也这么说。
旧的自建 GitHub（GHES）服务器没有这两种关系（子工单要 3.17，依赖要 3.19，见 [gh 2.94.0 的发布说明](https://github.com/cli/cli/releases/tag/v2.94.0)）。原来定的退路是在正文写 `Blocked by: #编号` 和 `Parent: #母工单号` 两行（ARD-Q），现在没有做：命令停下，打印 GitHub 的原话。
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
tracker 是 jira 时五个操作也有写法，在 `JIRA.md` 里，没有测过；步骤见 Flow 的「jira：五个操作」（PRD-N、ARD-W）。
三种 tracker 都守下面几条：

- 还没有总 issue 时，`handoff` 和 `ticket` 先建母工单，`resume` 什么都不建（PRD-J）。
- 交接的每一项都写，空的写「无」（PRD-L）；交接列出的每张没做完的工单都放开认领（PRD-P）；命令有一个例外，见 DSGN-T。
- 本地的交接一律写进 `map.md`，总 issue 是 `_feature.md` 时也一样（ARD-X）。
- 已经关闭或完成的工单不能再认领（PRD-Q）；工作提交以后才能 `done`，并写下提交号（PRD-R）。

**DSGN-P 固定的步骤有一个命令。** `tools/sdd_tracker.py` 做 tracker 上步骤固定的事：认领、完成、建工单、找下一张、按计划开工单、交接、接手（PRD-S、ARD-Y）。照着说明手工做容易漏一步；由命令做，步骤的先后、标签和评论的格式每次都一样。
总 issue 指 feature 的地图，没有地图时是母工单（PRD-J）；brief 是地图里一个要定的问题，由 wayfinder 开。
工单的内容、交接写什么、小改动要不要开工单，由模型定；feature 的名字、重新打开一张已关闭的 issue，由用户定。命令缺了这些就停下，不代填。
`SKILL.md` 只写四件事：什么时候运行哪个命令，运行之前要判断或要问用户什么，拿到结果以后做什么，什么事绝不做。脚本里面怎么做，`SKILL.md` 不写，见 Flow 里标题以「脚本里」开头的图。
脚本拒绝时，照它说的修，不改用 `gh` 或手工改文件绕过去。脚本不在或者不能运行时，告诉用户，也不手工写评论，因为别的会话和 `ww` 靠固定的写法认评论（DSGN-Q）；这时要交接，就把交接的文字写在回答里。这一段的后一条是 agent 定的。

在写代码的那个检出里运行 `python3 ${CLAUDE_PLUGIN_ROOT}/tools/sdd_tracker.py <命令>`。它处理当前目录所在的仓库，不是脚本自己所在的仓库。

| 命令 | 做什么 | 什么时候停下，tracker 上什么都不写 |
|---|---|---|
| `claim <n>` | 认领一张工单或 brief，然后打印标题、网址、提交说明要用的 `Tracker:` 一行和正文 | 已关闭；还在等别的 issue；缺会话标识；别的会话占着；它是总 issue |
| `done <n>` | 工单：写下提交号，关闭，去掉 `claimed` 标签。默认用最后一个提交，`--commit <sha>` 指定别的；没有提交的工作用 `--no-commit "<做了什么>"`。brief：用 `--answer-file <文件> --gist "<一行>"`，答案写在 brief 上，那一行写进地图。不做了：用 `--out-of-scope "<为什么>"` | 它是总 issue；有效认领归属其他会话或未知；没有指定提交，而最后一个提交比认领还早；brief 没有给答案；已经以另一种结果关闭（做完了却要标成不做，或者反过来） |
| `add "<标题>" --type <类型> --body-file <文件>` | 建一张工单（`ticket`）、一张地图（`map`）或一个 brief（`research`、`prototype`、`grilling`、`task`）；`--blocked-by <n>,<n>` 写它要等谁。工单的标题前面自动加上 `[<feature>] ` | 工单没有 `Verify:` 一行（只认这个英文写法）；地图没有 `phase:` 一行，或者已经有地图；要建 brief 却没有地图；有一张同名的还开着；总 issue 已关闭 |
| `next [<feature> 或 <地图>]` | 给 feature 列工单，给地图列 brief：先列现在能做的，再列其余的在等什么。不写任何东西 | — |
| `open <feature 或 impl-plan 的路径> [--yes]` | 按 impl-plan 开工单（DSGN-S） | 见 DSGN-S |
| `handoff --start`、`handoff --file <文件>` | 打印交接表；检查填好的表并发出（DSGN-T） | 见 DSGN-T |
| `resume [--goal "<目标>"]` | 汇总现状；给了 `--goal` 才登记分支（DSGN-T） | 有两张开着的总 issue（DSGN-U） |

feature 默认是 `AGENTS.local.md`（旧名字见 skill-factory 的 [DSGN-BV](../../../design/skill-factory-design.md)）里正在做的那个，`--feature <名字>` 换成别的。用哪个 tracker 照 DSGN-C。支持 GitHub 和本地文件，本地的 `<n>` 是文件名，也可以只写开头的编号，例如 `TICKET-01`，brief 是 `01`；Jira 会停下，模型改照 `JIRA.md` 手工做（ARD-W）；这份文件只在 tracker 是 Jira 时才读，所以它自己写全了解析、工单内容、评论写法和交接表。tracker 不是私有仓库时先打印警告。新建了母工单时打印它的位置；`add` 建了 brief，而地图的 `## Not yet specified` 一节还有内容时，提醒把这个问题从那里去掉。没有机器名时不带 `host:` 标签，开工单时命令会说出来，模型把这一句写进报告（DSGN-I）。
退出码：0 是做完了，也包括「没有可做的」；1 是拒绝或失败，文字说明原因和怎么修；2 是命令写错了。

**DSGN-Q 标签和评论的写法。** 标签见 SDD 的 [PIPE-H-B](../../../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md#pipe-h-b--issue-和标签) 和 [PIPE-H-D](../../../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md#pipe-h-d--认领)，另有 DSGN-E 的 `ready-for-agent`。除了 `ready-for-agent`，缺的标签由命令建好。
每种评论的开头固定，命令靠开头认出它。walter-worker 的 `ww` 也认其中五种：`claimed-by:`、`released:`、`handed-off:`、`done:` 和 `## Handoff`，所以这几种不能改写法。

| 开头 | 谁写，什么意思 | 完整写法 |
|---|---|---|
| `claimed-by:` | `claim`：这一张有人在做 | PIPE-H-D |
| `released:` | `claim`：两个会话同时认领，晚的一方退出 | `released: <会话别名> <分支> @ <工作目录>` |
| `handed-off:` | `handoff`：认领交出去了 | [PIPE-H-E](../../../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md#pipe-h-e--交接清单)；命令用 `see`，后面是总 issue。交接没有写到 tracker 上时，后面是它所在的文件 |
| `done:` | `done`：做完了 | `done: <代码仓库>@<短提交号>`；没有提交时是 `done: <做了什么>` |
| `out-of-scope:` | `done`：不做了，按 not planned 关闭 | `out-of-scope: <为什么>` |
| `branch:` | `resume --goal`：登记分支 | [PIPE-H-F](../../../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md#pipe-h-f--新的分支或工作目录接手) |
| `## Handoff` | `handoff`：交接 | PIPE-H-E |

`<工作目录>` 只写文件夹名，不写完整路径。brief 的答案没有固定开头，本地写在 `## Answer` 标题下面。
本地文件没有评论，同样的文字写在文件末尾，有两处不同。认领是文件头的 `Claimed-by:` 一行，只留最后写的那一行；写完再读，不是自己的就停下，不写 `released:`。状态是文件头的 `Status:` 一行，取值 `open`、`claimed`、`done`、`resolved`（brief 有了答案）、`out-of-scope`；没有这一行就算 `open`。

**DSGN-R 认领和完成的规则。** 认领什么时候有效、两个会话同时认领谁算数，见 PIPE-H-D。命令另外守下面几条：

- 只看评论，不看标签：标签被人去掉了，有效的认领照样算；后面有 `done:` 的认领不算。
- GitHub 用评论的服务器时间计算过期。本地用文字里的时间计算过期，并按 PIPE-H-D 的事件位置区分认领前后的交接。回读没有有效认领时放弃本次认领，提示重试。
- 同一会话重领保留原认领。别名是客户端名加会话标识的 SHA-256 前 16 位十六进制字符（[ARD-Z](../decision-history/spec-ticket-decision-history.md#ard-z)）。CODEX_THREAD_ID 和 CLAUDE_CODE_SESSION_ID 同时存在时，以 NUL 分隔后一起计算摘要；两者都缺时用 SDD_SESSION_ID。没有标识不能认领。
- 恢复同一 Codex 会话时，如果外围 Claude Code 会话新增、消失或换成另一个，认领别名会变。先在原环境交接，再换环境恢复。原环境已无法使用时，等认领过期。
- `done` 中途停下，再跑同一条命令就会补完，不会重复写。提交号写错了，用 `done <n> --commit <sha>` 再跑一次，它补上正确的一条。
- 有效认领只有原会话能完成或交出。交接表的标题不能证明归属。
- 标成不做的 issue 挡着别的 issue 时，命令列出它们：要改那几张的内容，或者也标成不做。它打印的 `gh` 命令写明 tracker 的仓库，因为代码通常在另一个仓库里。

**DSGN-S 按计划开工单。** `open` 照 DSGN-B、DSGN-D 到 DSGN-I 和 DSGN-N 做。在 GitHub 上，不带 `--yes` 只列出要开的工单，把清单给用户看过、用户同意以后再带 `--yes` 运行；本地直接写文件。
有阻塞的问题、依赖成环，或者一个 `IMPL-*` 编号出现两次，就停下，说出位置和修法。
和前面几条有两处不同：

- 按编号 `[<feature>] IMPL-X —` 找旧工单，不比较整个标题，所以改过标题的任务不会再开一张。
- 旧的自建 GitHub 没有退路（DSGN-I）。

两张旧工单之间新出现的依赖，和手工步骤一样不自动加；命令报告它，并写明怎么补。

**DSGN-T 交接和接手。** `handoff --start` 打印 PIPE-H-E 的十二项，并填好查得到的几项：phase、本会话的认领、没提交没推送没合并的改动、阻塞的问题、文件在哪。模型把这张表存成一个文件，填好其余几项，再交给 `handoff --file`。它按这个顺序做：

1. 第一行不是 PIPE-H-E 的写法，缺一项或有一项没填，就拒绝并说出是哪里。
2. 核对「已认领没做完」里的编号。写错的编号在发出之前就被挡住，改好再跑不会发两次。
3. 用 `ww handoff write` 发出。失败时停下，文字留在原文件里，并打印重新发送的命令。
4. 给列出的每张没关的工单写 `handed-off:`（PRD-P）。括号里的备注提到的编号不算；已经被别的会话接手的不动，并说出来。
5. 总 issue 是地图时，更新它的 `last_action:` 一行：日期，加上「本次做了」的第一条。

没有 `ww` 时，私有的 tracker 直接写评论，否则写进本机的 `map.md`。文字里像密钥的内容，有 `ww` 时由它去掉；没有时，命令看到几种常见的密钥写法就拒绝发送，别的写法它认不出。
tracker 是公开仓库时，交接的正文不发上去，也不为它建母工单。第 4、5 步照做，但地图的 `last_action:` 只写日期和「handoff kept off this public tracker」，不写「本次做了」的内容。
「没提交、没推送或没合并的改动」一项先看 remote：一个都没有，就写「no remote」，不数没推送的提交，也不查 PR。有 remote 时，两种情况不查 PR，写 UNKNOWN 和原因：离线开关打开；tracker 在本地，而且没有一个 remote 的主机名里有 github。
`resume` 打印最近的交接、各文档和任务的状态、阻塞的问题、有人认领的工单、可能还在做的其他分支，以及这个阶段接下来用哪个 skill。没有记录时照 DSGN-O，什么都不建。
本地的交接在 `map.md`，登记的分支可能在 `_feature.md`（ARD-X），两边都没有可比的时间；所以在本地，一个分支只要写过交接，就不再说它可能还在做。

**DSGN-U 总 issue 和限制。** 在 GitHub 上，命令按这个顺序找总 issue：feature 的记录（正在做的 feature 看 `AGENTS.local.md` 的 `Tracker issue:` 一行，其他的看 `ww` 自己的记录）；开着的地图；DSGN-N 的母工单。没有记录，又有两张开着的地图，或者没有地图却有两张开着的母工单，就停下，问用户留哪一张。本地只看文件：`map.md` 里有 `phase:` 一行时它就是总 issue，否则是 `_feature.md`。
在 GitHub 上，`add`、`open --yes` 和 `handoff --file` 找到或新建总 issue 以后，用 `ww` 记进 feature 的记录；feature 不是这个检出里正在做的那个时，不切换过去。
用 `add --type map` 建地图时已经有母工单，GitHub 上就把那一张变成地图：标题不变，正文换成地图的，原来的链接移到末尾的 `## Documents` 一节。
总 issue 已关闭时，不在它下面建新的，也不另开一个，因为一个 feature 只有一个总 issue（[PIPE-H-C](../../../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md#pipe-h-c--什么时候建地图)）；要不要重新打开，问用户。

命令做不到的事：

- `done` 只能证明有提交，不能证明测试通过，也不查还有没有没提交的文件。
- 连不上 GitHub 时，交接在发送之前就停下，文字只留在原文件里。
- 离线开关打开时，只有 `tracker:` 一行写着 GitHub，命令才在问 `ww` 之前停下。有两种情况，`ww tracker resolve` 可能先运行 `gh repo view`。一是仓库写在 walter-worker 自己的设置里；它连不上就答 local，命令就写本地文件。二是 `AGENTS.local.md` 写着 `tracker: local`，而全局文件只写 `tracker: github`，因为 `ww` 还不读 `AGENTS.local.md`。这要在 walter-worker 里改。
- 离线开关只写在另一个检出的私有文件里时，命令看不到；新建的 worktree 没有私有文件。写在 `~/.claude/CLAUDE.md` 里，对每个检出都算，除非那个检出自己写了别的值。
- 每张 issue 只读最后 50 条评论，更早的认领和登记看不到。一张总 issue 下最多 100 个子 issue，这是 [GitHub 的上限](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/adding-sub-issues)；超过时 GitHub 拒绝，命令打印它的原话。
- 总 issue 既没有地图标签、标题也不是 `[<f>] feature` 时，`next` 和 `claim` 会把它当成普通工单。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 2026-12-28 的 `skills/spec-ticket/SKILL.md`、它旁边的 `JIRA.md`，和它们调用的脚本 `tools/sdd_tracker.py` 画成。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`、`JIRA.md` 或脚本。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。

图分三组。前一组是模型做的步骤，写在 `SKILL.md` 里。标题以「脚本里」开头的一组画脚本怎么做，`SKILL.md` 不再重复这些步骤。标题里有 jira 的一组写在 `JIRA.md` 里，由模型手工做；它也用「脚本里」那几张图的第 4、5、7 步和工单内容的规则，步骤编号和 `JIRA.md` 里的一致。

### 分流

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：要在 tracker 上做一件事"])
  which{"要做的是什么？"}
  open(["转到：open"])
  dec{"有没定的决定吗？"}
  wf(["停止：先用 wayfinder"])
  add(["转到：add"])
  next(["转到：next 和 claim"])
  done(["转到：done"])
  hand(["转到：handoff"])
  res(["转到：resume"])
  start --> which
  which -->|"impl-plan 写好了，<br/>它的任务要变成工单"| open
  which -->|"一件小事，<br/>没有 impl-plan"| dec
  dec -->|"有"| wf
  dec -->|"没有"| add
  which -->|"挑下一张，或者第一次<br/>修改之前要认领"| next
  which -->|"测试通过、审查做完，<br/>工作也提交了"| done
  which -->|"会话停下之前、工作暂停、PR 合并之后、<br/>放弃一个分支"| hand
  which -->|"新的分支、worktree 或会话接手，<br/>或者用户问做到哪里了"| res
```

### 运行脚本：每个命令都一样的部分

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：在写代码的那个检出里"])
  run[["python3 tools/sdd_tracker.py COMMAND"]]
  can{"脚本能运行吗？"}
  miss(["停止：告诉用户；不在 tracker 上手工写；<br/>要交接的话，把交接的文字写在回答里"])
  warn["它打印的每条警告都一字不差地<br/>转告用户"]
  jira{"它说 tracker 是 Jira 吗？"}
  toJira(["转到：adapter：jira"])
  ok{"退出码是哪个？"}
  why{"为什么拒绝？"}
  ask[/"问用户：是哪个 feature（再用 ww feature activate<br/>激活），留哪一张总 issue，或者要不要重新打开。<br/>绝不另开一张总 issue"/]
  half["把同一条命令再运行一次，没有一样东西会写两次；<br/>只有 handoff --file 例外：它已经打印交接在哪里的话，<br/>再运行会把交接再发一次，没有害处，告诉用户"]
  fix["照它说的修，再运行一次；<br/>绝不改用 gh 或手工改文件绕过去"]
  fin(["结束：按这个命令的那张图往下走"])
  start --> run
  run --> can
  can -->|"不能：没有这个文件，<br/>或者没有 python3"| miss
  can -->|"能"| warn
  warn --> jira
  jira -->|"是"| toJira
  jira -->|"否"| ok
  ok -->|"0"| fin
  ok -->|"2：命令写错了，看 --help"| run
  ok -->|"1：拒绝或失败"| why
  why -->|"没有正在做的 feature、有两张开着的<br/>总 issue、总 issue 已关闭"| ask
  why -->|"做到一半停下了"| half
  why -->|"离线开关打开，<br/>tracker 在 GitHub 上"| off(["停止：告诉用户，不再重跑；<br/>要发的文字写进本机的文件"])
  why -->|"别的原因"| fix
  ask --> run
  half --> run
  fix --> run
```

### open：按计划开工单

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：有了 impl-plan"])
  run[["open FEATURE（或者 impl-plan 的路径）"]]
  stop{"它停下了吗？"}
  what{"为什么停下？"}
  plan[["先用 spec-write 写出 impl-plan"]]
  ques[/"有阻塞的问题：问用户，<br/>答案写进 design"/]
  cyc["依赖成环，或者一个编号出现两次：<br/>改 impl-plan"]
  trk{"是哪个 tracker？"}
  new{"有新的工单要开吗？"}
  show[/"把清单给用户看，只问一次"/]
  ok{"用户同意吗？"}
  no(["停止：什么都不创建；要改内容<br/>就先改 impl-plan，再运行"])
  yes[["open FEATURE --yes"]]
  rep["把整份报告告诉用户，写在对话里，<br/>绝不写进 spec 文档"]
  left(["结束：报告里只说了、没有动手的事<br/>（任务从计划里消失、两张旧工单之间<br/>缺一条依赖）由用户决定"])
  start --> run
  run --> stop
  stop -->|"是"| what
  what -->|"没有 impl-plan，<br/>或者里面没有 IMPL"| plan
  what -->|"阻塞的问题"| ques
  what -->|"计划本身有错"| cyc
  plan --> run
  ques --> run
  cyc --> run
  stop -->|"否"| trk
  trk -->|"local：文件已经写好了，不问"| rep
  trk -->|"GitHub：只列出来，还没有创建"| new
  new -->|"没有：不问"| rep
  new -->|"有"| show
  show --> ok
  ok -->|"否"| no
  ok -->|"是"| yes
  yes --> rep
  rep --> left
```

### add：单独一张工单

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：add"])
  cond{"这项工作没有未定的决定，<br/>也没有 impl-plan 吗？"}
  other(["停止：有未定的决定就先用 wayfinder；<br/>这项工作有 impl-plan 就用 open"])
  body["把要做什么和一行 Verify: 写进一个文件"]
  pub{"next 警告 tracker 是公开的吗？"}
  askPub[/"问用户：正文谁都看得到，<br/>要不要建"/]
  noPub(["停止：什么都不创建"])
  run[["add WHAT --type ticket --body-file FILE，<br/>要等别的工单时加 --blocked-by"]]
  anchor{"脚本：feature 有总 issue 吗<br/>（地图也算）？"}
  mk["先建母工单，并记进 feature 的记录"]
  chk{"脚本：缺 Verify: 一行，有同名的还开着，<br/>或者总 issue 已关闭吗？"}
  ref(["停止：它说出原因，什么都不创建"])
  tk["建工单：标题前面加上方括号里的 feature 名，<br/>带上标签、上级和它要等的工单"]
  done(["结束：建好了一张工单"])
  start --> cond
  cond -->|"否"| other
  cond -->|"是"| body
  body --> pub
  pub -->|"是"| askPub
  pub -->|"否，或者是本地的：不问"| run
  askPub -->|"不建"| noPub
  askPub -->|"建"| run
  run --> chk
  chk -->|"是"| ref
  chk -->|"否"| anchor
  anchor -->|"没有"| mk
  anchor -->|"有"| tk
  mk --> tk
  tk --> done
```

### next 和 claim：挑下一张，认领

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：第一次修改之前"])
  has{"已经知道是哪一张吗？"}
  nx[["next FEATURE（给地图的编号就列 brief）：<br/>先列能做的，再列其余的在等什么"]]
  any{"有能做的吗？"}
  none(["停止：把它说的原因告诉用户"])
  run[["claim N"]]
  main{"脚本：它是总 issue 吗？"}
  closed{"脚本：已经关闭了吗？"}
  blk{"脚本：它在等别的 issue 吗？"}
  held{"脚本：有有效认领吗：<br/>不到 24 小时，之后没有取消认领的事件？<br/>历史交接按 PIPE-H-D 的匹配规则处理"}
  mine{"脚本：是这个会话自己的认领吗？"}
  put["写 claimed 标签和 claimed-by: 评论<br/>（本地写在文件头），再读一遍"]
  race{"脚本：回读确认了自己的认领吗？"}
  lost["写 released:（本地不写）"]
  refused["报告原因，不做这一张；已关闭的<br/>要不要重新打开由用户定"]
  asked{"是用户点名要这一张吗？"}
  stop(["停止：等用户决定"])
  done(["结束：认领成功，打印标题、网址、<br/>Tracker: 一行和正文；接手了旧的认领<br/>就在报告里说明"])
  start --> has
  has -->|"否"| nx
  has -->|"是"| run
  nx --> any
  any -->|"没有"| none
  any -->|"有：取第一张"| run
  run --> main
  main -->|"是"| refused
  main -->|"否"| closed
  closed -->|"是"| refused
  closed -->|"否"| blk
  blk -->|"是"| refused
  blk -->|"否"| identity{"有会话标识吗？"}
  identity -->|"否"| refused
  identity -->|"是"| mine
  mine -->|"是：保留原来的认领"| done
  mine -->|"否"| held
  held -->|"是"| refused
  held -->|"否"| put
  put --> race
  race -->|"否（已有其他认领或回读为空）"| lost
  race -->|"是"| done
  lost --> refused
  refused --> asked
  asked -->|"是"| stop
  asked -->|"否"| nx
```

### done：完成

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：done"])
  will{"这项工作做完了，还是决定不做了？"}
  user[/"不做由用户决定"/]
  oos[["done N --out-of-scope WHY：写 out-of-scope:，<br/>按 not planned 关闭"]]
  waits["它挡着的每一张：改内容并去掉这个阻塞，<br/>或者也标成不做"]
  rdy{"测试通过、审查做完，<br/>工作也提交了吗？"}
  notyet(["停止：先做完；脚本只看得到提交，<br/>看不到测试"])
  com{"这项工作有提交吗？"}
  run[["done N"]]
  nocom[["done N --no-commit，写上做了什么"]]
  old{"脚本：最后一个提交比认领还早吗？"}
  shown{"它打印的提交是这项工作的吗？"}
  sha[["done N --commit SHA：<br/>指定正确的提交；写错了也用它更正"]]
  fin(["结束：写了 done:，关闭了，<br/>claimed 标签去掉了"])
  start --> owner{"没有有效认领，或属于本会话吗？"}
  owner -->|"否"| deny(["停止：不能完成其他会话的工单"])
  owner -->|"是"| will
  will -->|"不做了"| user
  user --> oos
  oos --> waits
  waits --> fin
  will -->|"做完了"| rdy
  rdy -->|"否"| notyet
  rdy -->|"是"| com
  com -->|"没有"| nocom
  com -->|"有"| run
  nocom --> fin
  run --> old
  old -->|"是：它拒绝"| sha
  old -->|"否"| shown
  shown -->|"是"| fin
  shown -->|"否"| sha
  sha --> fin
```

### handoff：交接

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：handoff"])
  form[["handoff --start：打印交接表，<br/>查得到的几项已经填好"]]
  file["存成一个不会提交的文件，填好其余几项：<br/>结果、还剩什么、决定和原因、坑、怎么测试、<br/>下一步；空的写 无 或 none"]
  rules["命令写完整，路径写绝对路径；绝不写 key、<br/>token 或密码；最后的 session 一行留着；<br/>「已认领没做完」里写 #N（本地写文件名）"]
  send[["handoff --file FILE"]]
  chk{"脚本：缺一项、有一项没填，<br/>或者编号写错了吗？"}
  sent{"脚本：用 ww handoff write 发出了吗<br/>（没有 ww 时见 DSGN-T）？"}
  again["文字还在原文件里：<br/>运行它打印的命令再发一次"]
  rel["脚本：给列出的每张没关的 issue 写 handed-off:，<br/>认领就放开了；无法确认属于本会话的有效认领不动"]
  map{"脚本：总 issue 是地图吗？"}
  la["脚本：重新读一遍正文，<br/>只改 last_action: 那一行"]
  done(["结束：交接写好了"])
  start --> form
  form --> file
  file --> rules
  rules --> send
  send --> chk
  chk -->|"是：它说出是哪一项，什么都没发"| file
  chk -->|"否"| sent
  sent -->|"否"| again
  again --> send
  sent -->|"是"| rel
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
  goal{"这个会话要在这个 feature 上做事吗？"}
  plain[["resume：什么都不写"]]
  reg[["resume --goal GOAL：同时登记这个分支"]]
  rec{"脚本：有总 issue 吗？"}
  norec["它说还没有记录，什么都不创建；<br/>文档的状态和阻塞的问题照样打印"]
  facts["它打印最近的交接、文档和任务的状态、<br/>阻塞的问题、有人认领的 issue、<br/>可能还在做的其他分支、下一个 skill"]
  auto{"那条交接的标题写着<br/>（自动生成）吗？"}
  chk["先对照 git 核实，再依靠它；<br/>同时读最新的一条手写交接"]
  others["其他会话有效的认领不接手；<br/>正文和评论不一致时以评论为准"]
  recap["给出 recap：做了什么、现在到哪里、<br/>还剩什么、建议的下一步；recap 不提交"]
  done(["结束"])
  start --> goal
  goal -->|"否：用户只是问做到哪里了"| plain
  goal -->|"是"| reg
  plain --> rec
  reg --> rec
  rec -->|"没有"| norec
  rec -->|"有"| facts
  facts --> auto
  auto -->|"是"| chk
  auto -->|"否"| others
  chk --> others
  norec --> recap
  others --> recap
  recap --> done
```

### 附带规则

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：任何时候"])
  what{"遇到了什么？"}
  design["以 design 为准"]
  person[["只在 feature 记录里写一次，不写进交接：<br/>ww feature edit F --add-person<br/>或 --add-dependency"]]
  label["脚本先创建它；只有 ready-for-agent 不建，<br/>没有就不打，并报告"]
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

### 脚本里：找 tracker、计划和阻塞的问题

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：任何一个命令"])
  s3[["先问 walter-worker：ww tracker resolve --project，<br/>带上当前检出的根目录"]]
  okJson{"退出码是 0，并且打印出一个 JSON 对象<br/>（kind、repo、path、host_label、message）吗？"}
  toFb(["转到：脚本里：ww 没有答案时"])
  msg{"message 不是空的吗？"}
  tell["打印它"]
  kind{"kind 是哪一个？"}
  early{"离线开关打开，而且 tracker: 一行<br/>写的是 GitHub 吗？"}
  offl{"离线开关打开了吗？"}
  stopOff(["停止：不运行 gh，说出 offline: 写在哪个文件里"])
  kGh["用 repo 的 GitHub issues，repo 是空的就用<br/>当前仓库；不是私有仓库时打印警告"]
  kLoc["用 path 下的本地 tracker<br/>（通常是 ~/.ww/tracker）"]
  sddL{"是 SDD 仓库（有 docs/features/<br/>spec-driven-development/ 的仓库）吗？"}
  topL["打印警告：工单在本机，<br/>不在 SDD 要的私有 tracker"]
  kJ(["停止：说明 tracker 是 Jira，<br/>按 JIRA.md 手工做"])
  stopKind(["停止：不认识这个 tracker，要问用户"])
  isOpen{"运行的是 open 吗？"}
  other(["转到：这个命令自己的那张图"])
  s1{"feature 的 impl-plan/ 里<br/>有 impl-plan 文件吗？"}
  stopPlan(["停止：先用 spec-write<br/>写出 impl-plan"])
  s2["读本 feature 的 design 和它下面每一级<br/>子 feature 的 design 的 Open Questions 表；<br/>不读父 feature 和同级 feature 的"]
  tbl{"这些 design 文件里，有带<br/>Open Questions 表的吗？"}
  none["没有东西挡路；在报告里说明"]
  blk{"有 QUES 行在阻塞列里写着 yes 或 是 吗<br/>（不分大小写）？"}
  stopQ(["停止：列出这些行和各自所在的文件；<br/>什么都不创建"])
  to4(["转到：第 4 和第 5 步"])
  start --> early
  early -->|"是"| stopOff
  early -->|"否"| s3
  s3 --> okJson
  okJson -->|"否，有任何一条不满足"| toFb
  okJson -->|"是"| msg
  msg -->|"是"| tell
  msg -->|"否"| kind
  tell --> kind
  kind -->|"github"| offl
  offl -->|"是"| stopOff
  offl -->|"否"| kGh
  kind -->|"local"| kLoc
  kind -->|"jira"| kJ
  kind -->|"其他值"| stopKind
  kLoc --> sddL
  sddL -->|"是"| topL
  sddL -->|"否"| isOpen
  topL --> isOpen
  kGh --> isOpen
  isOpen -->|"否"| other
  isOpen -->|"是"| s1
  s1 -->|"否"| stopPlan
  s1 -->|"是"| s2
  s2 --> tbl
  tbl -->|"否"| none
  tbl -->|"是"| blk
  none --> to4
  blk -->|"是"| stopQ
  blk -->|"否"| to4
```

### 脚本里：ww 没有答案时

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：ww 不在 PATH 上、没有 tracker 命令、<br/>退出码不是 0，或者没有打印出一个 JSON 对象；<br/>脚本会说明这一点"])
  fb["找写着 tracker: VALUE 的一行；<br/>先找到的那一行算数"]
  inProj{"这一行在项目的 AGENTS.local.md 里吗？<br/>（它没写时看 CLAUDE.local.md）"}
  inUser{"这一行在 ~/.claude/CLAUDE.md 里吗？"}
  fall["用 local，本地 tracker 在<br/>~/.ww/tracker 下"]
  val{"值是哪一个？"}
  stopVal(["停止，并报错"])
  mach{"有 ~/.ww/machine.yaml 这个文件，<br/>而且里面有 name: 的值吗？"}
  hostY["host 标签是 host: 加上<br/>这个文件里 name: 的值"]
  hostN["创建 issue 时不带 host 标签，<br/>并且说出来"]
  back(["转到：上一张图的 kind 是哪一个"])
  start --> fb
  fb --> inProj
  inProj -->|"是"| val
  inProj -->|"否"| inUser
  inUser -->|"是"| val
  inUser -->|"否"| fall
  fall --> mach
  val -->|"github、github:OWNER/REPO、<br/>local 或 jira"| mach
  val -->|"其他任何值"| stopVal
  mach -->|"是"| hostY
  mach -->|"否"| hostN
  hostY --> back
  hostN --> back
```

### 脚本里：第 4 和第 5 步，解析和排序

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：4. Parse every IMPL（解析每个 IMPL）"])
  s4["4. 对每个 IMPL 小节，一直读到下一个<br/>同级或更高级的标题"]
  dup{"有一个 IMPL 编号出现两次吗？"}
  stopDup(["停止：说出两处的位置；<br/>给其中一个换编号"])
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
  s4 --> dup
  dup -->|"是"| stopDup
  dup -->|"否"| deps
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

### 脚本里：第 6 步，列清单

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：6. 列出要做的事"])
  find["找旧工单：先看对应表文件，再按<br/>方括号里的 F 加 IMPL-X 找"]
  list["打印：已有的工单；要开的每一张和它要等的；<br/>要加到旧工单上的每条依赖；报告里的其他事"]
  trk{"是哪个 tracker？"}
  yes{"带了 --yes 吗？"}
  say{"有新的工单要开吗？"}
  ask(["停止：提醒先给用户看清单、只问一次，<br/>用户同意以后再带 --yes 运行"])
  nothing(["结束：没有新的工单要开"])
  to7(["转到：第 7 和第 8 步"])
  start --> find
  find --> list
  list --> trk
  trk -->|"local"| to7
  trk -->|"github"| yes
  yes -->|"是"| to7
  yes -->|"否"| say
  say -->|"有"| ask
  say -->|"没有"| nothing
```

### 脚本里：第 7 和第 8 步，开工单和报告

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
  p2["7.2 按顺序处理子工单：对每个 IMPL，先找它<br/>（先查对应表文件，再按方括号里的 F<br/>加 IMPL-X 找，不比较整个标题）"]
  fc{"这个 IMPL 的工单是在哪里找到的？"}
  rowC["补上它在对应表里的那一行（found DATE）"]
  rec["记下来，接着做下一个；绝不修改<br/>已有的工单（只有一个例外：7.4）"]
  mkC["创建它，带上它的母工单和挡住它的项"]
  p3["7.3 立刻记下这次创建：写对应表的一行，<br/>local 模式下文件本身就是记录"]
  blocksOld{"这个新 IMPL 挡住一个<br/>已经有工单的 IMPL 吗？"}
  p4["7.4 创建新工单之后，马上把这一条阻塞边<br/>加到旧工单上；<br/>旧工单的其他内容一概不动"]
  more{"顺序里还有下一个 IMPL 吗？"}
  old{"有一条新边，它两端的 IMPL<br/>都早就有工单了吗？"}
  repOld["不加这条边：报告它，<br/>并写明怎么手工补"]
  gone{"有 IMPL 从 plan 里消失了吗？"}
  p5["7.5 只报告；绝不关闭或修改<br/>（检测不出 IMPL 文字的改动）"]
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
  fc -->|"只在 tracker 上找到"| rowC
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

### 脚本里：工单的标题、正文和链接

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：写一张工单的内容"])
  kind{"母工单还是子工单？"}
  pBody["母工单：标题是方括号里的 F，后面是 feature；<br/>正文只放链接，不抄内容；<br/>只列出存在的文档"]
  cBody["子工单：标题是方括号里的 F，后面是 IMPL-X<br/>和 IMPL 的标题；正文是 IMPL 小节的原文<br/>（不带标题行和状态行），然后是 Source 行<br/>和 Generated by 行"]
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

### 脚本里：工单的标签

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
  gAll["每个 issue 都加 feature:F 和 host 标签<br/>HOST（机器没有名字时不加）；子工单<br/>还要加 project:CODE REPO（标签名<br/>最多 50 个字符）"]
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
  gk -->|"母工单，或者 add 建的工单"| gP
  gk -->|"子工单"| has
  gP --> done
  has -->|"是"| apply
  has -->|"否"| skipL
  apply --> done
  skipL --> done
```

### 脚本里：本地 adapter

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：本地 adapter"])
  dir["目录：PATH/F/issues/，PATH 是本地<br/>tracker 根目录（通常是 ~/.ww/tracker），在所有<br/>仓库之外，只留在这台机器上；wayfinder 的本地 map<br/>和 brief 也在这个文件夹里；没有对应表文件：<br/>文件名本身就是对应关系"]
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

### 脚本里：github adapter

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：github adapter"])
  ok{"gh 装了、登录了，<br/>也能打开这个仓库吗？"}
  stop(["停止：打印 gh 的原话；<br/>不退回到 local"])
  repo["每个 gh issue 和 gh label 调用都带上<br/>--repo OWNER/REPO；Source 和文档链接<br/>仍然指向代码仓库"]
  host{"有 host 标签 HOST<br/>（比如 host:laptop）吗？"}
  hostOn["创建的每个 issue 都带上 HOST，这样每台机器<br/>在一个 feature 下有自己的 issue"]
  hostOff["创建 issue 时不带 host 标签，<br/>并且说出来"]
  op{"哪个操作？"}
  find[["find：gh api graphql，按标签 feature:F<br/>一页页读完，开着的和关闭的都读"]]
  filt["host 过滤：只留下标签里有 HOST 的 issue，<br/>和没有任何以 host: 开头的标签的 issue<br/>（有 host 标签之前建的）；没有 host 标签时<br/>每个 issue 都留下"]
  lag{"open --yes，而且有任务<br/>还没找到工单吗？"}
  wait["等 5 秒再查一次，然后才创建，<br/>这样不会建出重复的工单"]
  lab{"缺哪个标签吗？"}
  mkLab[["gh label create NAME --force"]]
  create[["gh issue create：带标题、正文、标签；<br/>有上级时带 --parent，<br/>有挡住它的项时带 --blocked-by"]]
  oldGh{"gh 不认识这些参数吗？"}
  bare[["先查上级和挡住它的项，<br/>再不带这些参数建一次"]]
  bareOk{"都查到了，也建成了吗？"}
  bareNo(["停止：打印 gh 的原话；<br/>没有建 issue"])
  edge[["add edge：gh issue edit OLD<br/>--add-blocked-by NEW"]]
  oldEdge{"gh 不认识这个参数吗？"}
  link[["gh api graphql：逐条补上<br/>上级和挡住它的项"]]
  lost{"有没补上的吗？"}
  need(["停止：说出是哪张 issue、缺什么，<br/>打印补救的命令"])
  done(["结束"])
  start --> ok
  ok -->|"否"| stop
  ok -->|"是"| repo
  repo --> host
  host -->|"是"| hostOn
  host -->|"否"| hostOff
  hostOn --> op
  hostOff --> op
  op -->|"find（查找）"| find
  op -->|"create（创建）"| lab
  op -->|"add edge（加边）"| edge
  find --> filt
  filt --> lag
  lag -->|"是"| wait
  lag -->|"否"| done
  wait --> done
  lab -->|"是"| mkLab
  lab -->|"否"| create
  mkLab --> create
  create --> oldGh
  oldGh -->|"是"| bare
  oldGh -->|"否"| done
  bare --> bareOk
  bareOk -->|"是"| link
  bareOk -->|"否"| bareNo
  edge --> oldEdge
  oldEdge -->|"是"| link
  oldEdge -->|"否"| done
  link --> lost
  lost -->|"是"| need
  lost -->|"否"| done
```

### 脚本里：总 issue

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：找出这个 feature 唯一的总 issue<br/>（工单挂在它下面；交接是<br/>它上面的评论）"])
  slug{"给了 --feature，或者 AGENTS.local.md<br/>里有正在做的 feature 吗？"}
  askF(["停止：要问用户是哪个 feature"])
  loc{"tracker 是 local 吗？"}
  lmap["map.md 里有 phase: 一行时它就是总 issue，<br/>否则是 _feature.md"]
  line{"feature 的记录里写了总 issue 吗<br/>（正在做的看 AGENTS.local.md 的<br/>Tracker issue: 一行，别的看 ww 的记录）？"}
  useLine["那个 issue 就是总 issue"]
  map{"有几张开着的 map issue，带着标签<br/>wayfinder:map 和 feature:F，<br/>并且通过了 host 过滤？"}
  useMap["这个 map issue 就是总 issue"]
  par{"有几张开着的母工单<br/>（方括号里的 F，后面是 feature）？"}
  usePar["母工单就是总 issue"]
  two(["停止：要问用户留哪一张"])
  op{"正在运行的是哪个命令？"}
  mkPar["先创建母工单（只放链接）"]
  stopRes(["resume 什么都不创建，并报告<br/>这个 feature 在 tracker 里还没有记录"])
  rec[["add、open --yes、handoff --file 记下它：<br/>ww feature edit F --tracker-issue；<br/>不切换到别的 feature"]]
  shut{"总 issue 已经关闭了吗？"}
  askO(["停止：不在它下面建新的，也不另开一个；<br/>要不要重新打开问用户"])
  done(["结束：总 issue 已经确定；它永远不换<br/>（以后要地图时，把同一张 issue<br/>变成地图）"])
  start --> slug
  slug -->|"否"| askF
  slug -->|"是"| loc
  loc -->|"是"| lmap
  loc -->|"否"| line
  lmap --> done
  line -->|"是"| useLine
  line -->|"否"| map
  map -->|"一张"| useMap
  map -->|"两张以上"| two
  map -->|"没有"| par
  par -->|"一张"| usePar
  par -->|"两张以上"| two
  par -->|"没有"| op
  op -->|"handoff、add 或 open"| mkPar
  op -->|"resume"| stopRes
  useLine --> rec
  useMap --> rec
  usePar --> rec
  mkPar --> rec
  rec --> shut
  shut -->|"是，而且要建新的"| askO
  shut -->|"否"| done
```

### 脚本里：local tracker（本地 tracker）

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：local tracker（离线和测试用）；<br/>这里的东西都不提交"])
  anchor["总 issue 是 PATH/F/map.md（wayfinder）或<br/>PATH/F/issues/_feature.md；PATH 是<br/>本地 tracker 根目录（通常是 ~/.ww/tracker）"]
  op{"哪个操作？"}
  held{"有拒绝条件吗？见 DSGN-P；<br/>交接按 PIPE-H-D 的事件顺序处理"}
  halt(["停止：报告已完成，或是谁认领的"])
  claim["在同一把锁内设置 Status: claimed、<br/>Claimed-by: ALIAS BRANCH @ WORKTREE TIME<br/>和 Claimed-after:，再重读核对"]
  dn["设置 Status: done，文件末尾加一行 done:<br/>（仓库和提交号）"]
  ho["把 Handoff 块追加到 map.md，没有就新建；在它列出的<br/>每张没做完的工单末尾加一行 handed-off:"]
  rs["读 map.md 里最后一个 Handoff 块，没有就看<br/>_feature.md；列出 Status: claimed 的<br/>工单；给了 --goal 就在总 issue 的文件末尾加一行 branch:；<br/>给出回顾"]
  small{"没有未定的决定，<br/>也没有 impl-plan 吗？"}
  other(["停止：和 add 那张图一样分流"])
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
  op -->|"add（工单）"| small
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

### jira：按计划开工单

脚本遇到 Jira 就停下，模型照 `JIRA.md` 手工做。解析、排序、开工单的顺序和工单的内容，和上面「脚本里」的图一样；这里画不一样的部分。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：脚本说 tracker 是 Jira；<br/>在报告里写明这些步骤没有在<br/>真的 Jira 上试过"])
  env{"JIRA_BASE_URL、JIRA_EMAIL、JIRA_API_TOKEN<br/>和 JIRA_PROJECT_KEY 都设置了吗？"}
  stopEnv(["停止：什么都不创建"])
  what{"要做的是什么？"}
  five(["转到：jira：五个操作"])
  gate["1 和 2. 找 impl-plan，<br/>查阻塞的问题"]
  p45["4 和 5. 解析每个 IMPL，连边，排序"]
  any{"有新的工单，<br/>或者有要加的边吗？"}
  s6[/"6. 列出将要创建的东西（母工单，如果是新的；<br/>然后是每个新 IMPL 和挡住它的项），以及要加到<br/>已有工单上的每条阻塞边；<br/>只问用户一次"/]
  ok{"用户确认了吗？"}
  stopNo(["停止：什么都不创建；要改内容就先改<br/>impl-plan，再重新运行"])
  s7(["7 和 8. 开工单，写报告；<br/>每次调用见 adapter：jira"])
  start --> env
  env -->|"否，缺了任何一个"| stopEnv
  env -->|"是"| what
  what -->|"ticket、claim、done、<br/>handoff 或 resume"| five
  what -->|"按 impl-plan 开工单"| gate
  gate --> p45
  p45 --> any
  any -->|"否（不要问）"| s7
  any -->|"是"| s6
  s6 --> ok
  ok -->|"否"| stopNo
  ok -->|"是"| s7
```

### adapter：jira

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：adapter：jira（环境变量已经查过；<br/>只对着 Cloud v3 API 的 mock 测试过）"])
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
  other(["停止：和 add 那张图一样分流"])
  tk[["建一张 Task，parent 是 Epic，<br/>标签 spec-ticket-F"]]
  ho[["在 Epic 上写 Handoff 评论；在每张没做完的<br/>工单上写 handed-off: 评论"]]
  rs[["读 Epic 最新的 Handoff 评论，列出带 claimed、<br/>还没完成的工单；写 branch: 评论；给出回顾"]]
  nx[["取 Epic 下面还没完成、没有有效认领、<br/>挡着它的 issue 也都完成了的一张"]]
  held{"已经是「完成」类状态，或者挡着它的 issue<br/>还没完成，或者有人的认领还有效吗<br/>（24 小时内、之后没有 handed-off:）？"}
  halt(["停止：报告已完成、在等哪一张，<br/>或是谁认领的"])
  cl[["加 claimed 标签，写 claimed-by: 评论"]]
  race{"重读评论：别人更早的<br/>有效认领在前面吗？"}
  lost(["停止：写 released: 评论"])
  prog["有转到「进行中」类状态的转换<br/>就执行它，没有就跳过"]
  dn{"有转到「完成」类状态的转换吗？"}
  noDone(["停止并报告：要人手工关闭"])
  close[["执行转换，写 done: 评论，<br/>去掉 claimed 标签"]]
  fin(["结束"])
  start --> op
  op -->|"next：不写任何东西"| nx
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
  nx --> fin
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

### 检查一次本地运行

给改这个 skill 或脚本的人用，`SKILL.md` 里不写。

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
本地结果由 `tools/check_spec_ticket_fixture.py` 检查：跑完后，它把 issues 目录的文件名和 Blocked by 行与夹具的期望清单比对（ARD-N）。
选脚本不选人工清单：重跑、删表这类检查要反复做，人工逐个比对容易漏。

`tools/sdd_tracker.py`（DSGN-P 到 DSGN-U）由三个测试文件查，用假的 `gh` 和 `ww`（在 `tests/test_sdd_tracker_fakes.py`），2026-12-28 跑过，92 个都通过。三个文件各查：

- `tests/test_sdd_tracker.py`：`claim`、`done`、`add`、`next`，GitHub 和本地两种。
- `tests/test_sdd_tracker_open.py`：`open`，也用上面那些夹具和它们的期望清单。
- `tests/test_sdd_tracker_handoff.py`：`handoff` 和 `resume`。

`skills/spec-organize/tests/test_tst_af_tracker.py` 查两件事。`SKILL.md` 里留着脚本保证不了的规则，例如先问用户再开工单、脚本拒绝时不绕过去。固定的写法在脚本和 `JIRA.md` 里都对：交接表的十二项、评论的开头。

2026-12-28 又在真的 GitHub 和真的 `ww` 上把七个命令各跑了一遍，都通过；做法见 SDD 的 [IMPL-BT](../../../../spec-driven-development/impl-plan/spec-driven-development-impl-plan.md#impl-bt--在真的-github-上跑一遍)。
同一天用 gh 2.93.0 在测试仓库里跑了 DSGN-I 的退路：开出一张母工单和四张工单，其中一张故意少一条依赖，用打印的命令补上了。再加一条已有的依赖，GitHub 会拒绝（「has already been taken」）。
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
| 0.7.0 | 2026-12-28 | `SKILL.md` 改用脚本（ARD-Y，SDD 的 ARD-EM）：DSGN-P 写明 skill 留下什么、脚本不能运行时怎么办；Jira 的步骤搬到 `JIRA.md`；Flow 重画成三组：模型做的、脚本里的、jira 的。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.8.0 | 2026-12-28 | 试用后修改：公开的 tracker 上 `add` 先问；重跑 `handoff --file` 会再发一次；本地交过班的分支不算在做；打印的 `gh` 写明仓库；jira 加 next。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.9.0 | 2026-12-28 | 项目的文件改用新名字 `AGENTS.local.md` 和 `AGENTS.md`（skill-factory 的 DSGN-BV、issue #138） |
| 0.10.0 | 2026-12-28 | 旧文件名什么时候算数，跟上 skill-factory 的 DSGN-BV（issue #138） |
| 0.11.0 | 2026-12-28 | DSGN-C、DSGN-T、DSGN-U 和 Flow：离线开关打开时命令自己不运行 `gh`，以及它的限制；交接表什么时候不查 PR，没有 remote 时写什么（issue #143） |
| 0.12.0 | 2026-12-28 | DSGN-I 和 Flow：gh 早于 2.94.0 时，上级和依赖用 `gh api` 补上；最低版本改为 2.48.0（issue #141） |
| 0.13.0 | 2027-01-02 | DSGN-P、DSGN-R、DSGN-T 和 Flow：按会话认领、完成和交接（ARD-Z、#167） |
| 0.13.1 | 2027-01-02 | DSGN-R 补明跨环境恢复嵌套 Codex 会话时的认领规则（#167） |
| 0.13.2 | 2027-01-02 | DSGN-R 写明增加、移除或更换外层 Claude Code 会话都会改变 Codex 的认领别名（#167） |
