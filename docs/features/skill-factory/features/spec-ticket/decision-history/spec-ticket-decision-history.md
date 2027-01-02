---
feature: spec-ticket
type: decision-history
state: draft
health: active
owner: cicidi
last_verified: 2026-11-24
---

# spec-ticket — 决策记录

本篇按时间倒序记录 `spec-ticket` 这个 skill 的关键决策。
需求见 [PRD](../prd/spec-ticket-prd.md)，设计见 [design](../design/spec-ticket-design.md)。
skill-factory 层面的旧决策在 [parent decision history](../../../decision-history/skill-factory-decision-history.md)。
ARD-A 到 ARD-S 记于 2026-11-24（会话 80291c19），Q 编号是那次问答的题号；后来的决策各自写明出处。
审查报告指 `docs/features/skill-factory/raw/review/2026-11-24-spec-review-spec-ingest-spec-ticket-gaps.md`，R 编号是协调者转来的条目号。

## Decision Log

| ID | Date | Decision |
|---|---|---|
| ARD-Z | 2027-01-02 | 用会话别名认领，只有持有者能完成或交出；保守处理旧认领 |
| ARD-Y | 2026-12-28 | tracker 上步骤固定的事由命令 `tools/sdd_tracker.py` 做，模型只写内容和做判断；Jira 除外 |
| ARD-X | 2026-12-26 | 本地的交接一律写进 `map.md`，不写进 `_feature.md` |
| ARD-W | 2026-12-25 | tracker 是 jira 时五个操作的写法补全，照官方接口定义写，不测；出问题再提 issue |
| ARD-V | 2026-12-25 | SDD 仓库里 tracker 的结果是 local 时，不管是哪条路得到的，报告最上面都写警告 |
| ARD-U | 2026-12-25 | 阻塞问题闸也读子 feature 的未决问题清单：在哪一级开工单，就读那一级和它下面每一级的；不读父 feature 和同级的 |
| ARD-T | 2026-12-07 | 负责 tracker 上的认领和交接；`tracker:` 可写 `github:<owner>/<repo>`，先读项目再读全局 CLAUDE；每个 issue 带 `feature:<f>` 标签 |
| ARD-S | 2026-11-24 | Jira 按标签 `spec-ticket-<f>` 查找；每次第一条 Blocks 链接读回核对方向，反了就对调；正文按段落写 ADF |
| ARD-R | 2026-11-24 | 按本地和 GitHub 实跑补清 SKILL.md：已完成只认"这一项…完成"；正文不带 Blocked by；母工单只列已存在的文档；确认清单含补边 |
| ARD-Q | 2026-11-24 | 复制的 IMPL 原文里相对链接改成仓库根路径（GitHub 为完整网址）；锚点按标题算；GHES 退路也写 Parent 行 |
| ARD-P | 2026-11-24 | Jira 只支持云版（Jira Cloud，REST API v3）；自建版（Data Center）暂不支持 |
| ARD-O | 2026-11-24 | 每个 feature 一张母工单，正文只放 PRD 和 design 的链接；每张 IMPL 工单是它的子工单 |
| ARD-N | 2026-11-24 | 本地夹具的结果由 `tools/check_spec_ticket_fixture.py` 比对期望清单，不用人工清单 |
| ARD-M | 2026-11-24 | PIPE-E-A 闸只看 Blocking 列：`yes` 或 `是` 就停，不判断答案一栏 |
| ARD-L | 2026-11-24 | 依赖标签在整个 IMPL 小节里找；非 IMPL 的依赖文字进报告；已完成的 IMPL 不开工单 |
| ARD-K | 2026-11-24 | GitHub 用 `gh issue create --blocked-by` 一遍建完，被依赖的先建；按标题精确匹配查找全部 issue |
| ARD-J | 2026-11-24 | 本地工单放 `docs/features/<f>/raw/state/spec-ticket/issues/`，文件名即对应关系；`tracker:` 行与 wayfinder 共用 |
| ARD-I | 2026-11-24 | 保留 local、github、jira 三个选项；Jira 做成真实适配器，用 REST API v3 和环境变量 |
| ARD-H | 2026-11-24 | spec-ticket 可用后移除 to-tickets；引用它的 skill 和文档在同一次改动里改指向 |
| ARD-G | 2026-11-24 | 新 skill 命名为 spec-ticket |
| ~~ARD-F~~ | ~~2026-11-24~~ | ~~Jira 先只定义接口；GitHub 用 gh 命令行；本地写 `.scratch/`~~ 已被 [ARD-I](#ard-i)、[ARD-J](#ard-j) 取代 |
| ARD-E | 2026-11-24 | IMPL 与工单的对应表放在 `docs/features/<f>/raw/state/`；重跑只加新 IMPL |
| ARD-D | 2026-11-24 | 最小范围：不做双向同步，不把工单状态写回 spec |
| ARD-C | 2026-11-24 | tracker 配置是 CLAUDE.local.md 里的一行 `tracker: github \| jira \| local`；缺省用本地（协调者推荐） |
| ARD-B | 2026-11-24 | 工单来源是 impl-plan 的 IMPL，一条 IMPL 一张，不再做纵向切片 |
| ARD-A | 2026-11-24 | 自己新建拆工单的 skill，灵感来自 Matt Pocock 的 to-tickets，不沿用原版 |

## Evidence Appendix

### ARD-Z

出处：[#167](https://github.com/cicidi/the-super-lab/issues/167) 的会话归属要求和 [PR #168](https://github.com/cicidi/the-super-lab/pull/168) 的评审。

修改 ARD-Y 的「别的会话占着的工单，`done` 照样关闭，只说出是谁占着」：有其他会话的有效认领时，`done` 拒绝关闭。

理由：同一检出的两个会话共用分支和目录，无法用这两项区分认领者（#167）。工单只公开会话别名。仅原会话能完成或交出仍有效的认领。旧认领等可唯一匹配的历史交接或过期。

被否决的方案：沿用分支和目录判断归属；公开会话标识原值。

代价：历史交接的归属不明确时，要等最多 24 小时。

**Depends on:** ARD-Y

### ARD-Y

理由：用户 2026-12-27 定的方向是能用代码做的都用代码做。方向和原话记在 SDD 的 [ARD-EM](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-em)，本条是它用在 tracker 上。认领、交接这些步骤和格式每次都一样，写成说明让模型照做，既占篇幅又容易漏一步。
被否决的方案：继续写成说明，由模型照着做；连内容也由脚本写（交接写什么、要不要开工单要靠判断）；连 Jira 也做进命令（本机没有 Jira，写了也没法测）。Jira 的五个操作仍照 ARD-W 手工做。
代价：命令在真的 GitHub 上只跑过一遍（2026-12-28，SDD 的 TST-BT），少见的情况只用假的 `gh` 和 `ww` 测过。`SKILL.md` 从 2026-12-28 起改用它，手工步骤只留给 Jira（`JIRA.md`）。

用户定的是方向。命令和参数的名字、上面否决的方案（Jira 不做进命令也在内），还有下面几条，都是 agent 定的，用户没有逐条确认：

- 最后一个提交比认领还早时，`done` 拒绝；理由是那个提交不会是这张工单的工作。
- 有一张同名的还开着时，`add` 拒绝，免得开重复的。
- 母工单变成地图时，原来的链接留在正文的 `## Documents` 一节。
- 总 issue 已关闭时不建新的，也不另开一个，由用户决定要不要重新打开。
- 交接里列出的工单，已经被别的会话接手的，不放开它的认领。
- 已经以另一种结果关闭的 issue，`done` 拒绝；重新打开由用户定。
- 别的会话占着的工单，`done` 照样关闭，只说出是谁占着。
- 有没有人认领只看评论，不看 `claimed` 标签；GitHub 上用评论自己的时间。
- 给不是正在做的 feature 开工单时，不把检出切换过去。
- 按 `[<feature>] IMPL-X —` 找旧工单，不比较整个标题。
- 不做旧的自建 GitHub 的退路。

出处：用户 2026-12-27 的话（见 ARD-EM）；用户 2026-12-28 放行其余的工作，不用再逐项批准。

**后来的修改。** 「不做旧的自建 GitHub 的退路」只指旧的服务器。旧的 `gh`（早于 2.94.0）现在有退路，见 [ARD-K](#ard-k)（issue #141，2026-12-28）。

**后来的修改。** `done` 拒绝完成其他会话持有的工单，按 [ARD-Z](#ard-z) 判断归属。

**Dependency review:** ARD-K 2026-12-28 keep: 固定的步骤仍由命令做，退路也在命令里。

**Depends on:** ARD-K, ARD-L, ARD-Q, ARD-R, ARD-T, ARD-U, ARD-V, ARD-W, ARD-X, spec-driven-development/ARD-CT, spec-driven-development/ARD-DC, spec-driven-development/ARD-EM

### ARD-X

理由：没有地图时，skill 把交接写进 `issues/_feature.md`；walter-worker 只读 `map.md`，新会话看到的是「还没有交接」（2026-12-26 用 `ww handoff show` 试出）。
被否决：让 walter-worker 两个文件都读。它自动写的交接已经在 `map.md`，读两处还要比先后。
代价：以前写进 `_feature.md` 的交接，只有 `resume` 找得到。
出处：agent 2026-12-26 定的，用户没有看过。

### ARD-W

理由：`ticket`、`claim`、`done`、`handoff`、`resume` 五个操作只有 GitHub 和本地的写法，tracker 是 jira 时没有写（原 QUES-G，tracker #94）。
规则：在 Jira 上用标签 `claimed` 加评论认领，用状态转换关闭，交接是 Epic 上的评论。总 issue 就是那张 Epic；wayfinder 的地图不支持 Jira。
代价：没有对着真的 Jira 或 mock 跑过，可能用不了。`SKILL.md` 和每次报告都要写明这一点；发现问题就提一个 issue。
被否决：遇到 jira 就停下、说不支持（agent 的建议，用户没有选）。
出处：用户 2026-12-25（会话 3614a260）：「Jira 的就是补全就好了，但是不测。然后呢，也不指望它能用，等到如果以后发现问题了，重新提issue 就好了」。接口照 Atlassian 的定义文件 https://developer.atlassian.com/cloud/jira/platform/swagger-v3.v3.json （2026-12-25 读取）；具体步骤是 agent 照 GitHub 的写法定的。状态类别的两个值 `indeterminate`、`done` 是 agent 凭记忆写的，定义文件里没有列出。

### ARD-V

理由：SDD 仓库（有 `docs/features/spec-driven-development/` 的仓库）的工单应该开到私有 tracker，别的机器和会话才看得到。开到本机 `~/.coworker/tracker` 是意外，用户要第一眼看到。改动前只有一种情况写了警告：`coworker` 用不了、两处配置都没有 `tracker:` 一行、退回 local。`coworker` 自己答 `local` 又没带 `message` 时，报告最上面什么都没有（原 QUES-H，tracker #94）。
规则：SDD 仓库里第 3 步的结果是 local 时，报告最上面写一句警告：工单开在本机，不在私有 tracker。三种情况都写：`coworker` 答 `local`；配置里的 `tracker:` 一行写着 `local`；两处都没有这一行而退回 local。`coworker` 带了 `message` 时，`message` 在前，警告在后。
代价：有意用 local 的运行（比如跑本地夹具）也会多这一行。
被否决：只在退回时写（改动前的做法）；`coworker` 这条路只转述它的 `message`。出处：用户 2026-12-25（会话 3614a260）：「要写，最上面写警告」，回答的是「`ww` 回答开到本机、又没带说明时，报告最上面要不要也写那句警告」。「配置行写着 `local` 时也写」是 agent 为了三种情况一个规则补上的，用户没有逐字说。

### ARD-U

理由：一个 feature 下面可以有子 feature（`features/<sub>/`），各有自己的未决问题清单，整个是一棵树。父 feature 的任务常常实现子 feature 的设计（这一句是 agent 的推断，没有逐个任务核对），只读父 feature 自己的清单，会漏掉子 feature 里阻塞的问题。用户要这道闸挡住「问题没答就开工」。
规则：在哪一级 feature 上开工单，就读这一级的入口 design 和它下面每一级子 feature 的入口 design 里的 Open Questions 表；父 feature 和同级 feature 的表不读。
代价：任何一个子 feature 有阻塞的问题，父 feature 就开不了工单。wayfinder 自己的同一道检查（PIPE-E-A）没有跟着改。
被否决：只读本 feature 的清单（改动前的做法）；子 feature 也读父 feature 的清单。出处：用户 2026-12-25（会话 3614a260）：「要看，子 feature 的表也看一遍」；「父类的肯定要看子类的，子类的只看自己的」。

### ARD-T

理由：一个 feature 跨好几个分支和会话，交接要放在各工作目录都看得到的地方；用户指定 spec-ticket 做交接，tracker 用私有仓库 `cicidi/agent-job-tracker`（spec-driven-development 的 ARD-CT）。
被否决：交接交给 wayfinder（它只在有要定的事时才用）；另做一个 handoff skill（tracker 读写会分在两处）。出处：用户 2026-12-07。

**后来的修改。** 「先读项目再读全局 CLAUDE」一句已由 walter-worker install-and-uninstall 的 ARD-G（DSGN-E）改为：先问 `coworker tracker resolve`，它不可用时才按这个顺序找 `tracker:` 一行；GitHub 上每个 issue 另带 `host:<机器名>` 标签，查询按它过滤（2026-12-16）。

### ARD-S

理由：Atlassian 文档说 outwardIssue 是 blocker，但 atlassian-mcp-server issue #112 在真 Jira 上看到相反结果；本机没有 Jira，只能让 skill 自己读回核对。
被否决：照文档写死方向；去掉链接。出处：用户 2026-11-24（会话 80291c19）"验证都做完"；模拟 Jira 实跑。

### ARD-R

理由：两个 agent 照 SKILL.md 实跑（本地全部夹具、GitHub 沙盒仓库）共报出 14 处歧义，逐条补清。
被否决：只改夹具不改 SKILL.md。出处：用户 2026-11-24（会话 80291c19）"验证都做完"。

### ARD-Q

理由：本地测试发现工单里的相对链接全断，`#impl-x` 也对不上真实标题（标题 `IMPL-B — 读侧` 的锚点是 `#impl-b--读侧`）。
被否决：去掉锚点；不复制原文只放链接。出处：用户 2026-11-24（会话 80291c19）"验证都做完"。

**后来的修改。** 「GHES 退路也写 Parent 行」一句，命令 `tools/sdd_tracker.py` 没有做，只有手工步骤里有（[ARD-Y](#ard-y)，2026-12-28）。

### ARD-P

理由：DSGN-K 本来就按 v3 写；自建版用 v2 和别的认证方式，要另写适配器。被否决：两种都做。出处：用户 2026-11-24（会话 80291c19）"按照你的建议来吧".

### ARD-A

理由：用户说"to-spec to-ticket 我认为我自己应该创建一个 skill 灵感是来此matt pccock"。
被否决的方案：继续用导入的 to-tickets 原版（`skills/to-tickets/SKILL.md`）。
出处：用户 2026-11-24（会话 80291c19）的第一条消息。

### ARD-B

理由：用户说"to ticket 可以是impl 也要对应git issue or jira"（Q3）。
impl-plan 已经把工作切成带依赖的步骤（`skills/spec-organize/SPEC-STANDARD.md`），再切一次是重复劳动。
被否决的方案：沿用 to-tickets 的纵向切片，并在发布前让用户审拆法。
出处：用户 2026-11-24（会话 80291c19），Q3、Q8。

### ARD-C

理由：用户没有回答 Q4；本条按协调者的推荐处理，用户尚未确认，信心中等，见 design 的 QUES-C。
一行配置放在 CLAUDE.local.md，是因为不同机器可能用不同 tracker，而这个文件不提交。
缺省用本地，是沿用 to-tickets 和 wayfinder 的做法：没配置就写本地 markdown。本地工单的位置后来定在 `raw/state/` 下，见 ARD-J。
被否决的方案：放进提交的配置文件；没配置时直接报错停下。
出处：会话 80291c19 的协调者推荐；`.gitignore`；`skills/to-tickets/SKILL.md`。

### ARD-D

理由：用户说用途"只是为了demo/track job"（Q3），并同意"按照建议来"的最小方案（Q8）。
同步状态要处理冲突，花费远大于演示用途的收益。
被否决的方案：tracker 状态自动回写到 impl-plan；tracker 上的修改同步回 spec。
出处：用户 2026-11-24（会话 80291c19），Q3、Q8。

### ARD-E

理由：对应表是本机的运行状态，不是需求或设计，所以放在被 git 忽略的 `raw/state/` 下（Q8）。
有了对应表，重跑时就知道哪些 IMPL 已开过工单，只给新的开。本地模式后来不用对应表，见 ARD-J。
被否决的方案：把工单号写进 impl-plan 正文；每次重跑都全部重开。
出处：用户 2026-11-24（会话 80291c19），Q8；`.gitignore` 的 `docs/features/**/raw/` 规则。

### ARD-F

理由：本机没有 Jira 的 MCP 服务，GitHub 有 gh 命令行和 GitHub MCP（Q8）。没有连接就没法测试 Jira 实现。
被否决的方案：v1 就实现 Jira；完全不提 Jira。
用哪种 Jira（云版还是自建）未知，见 design 的 QUES-B。
出处：用户 2026-11-24（会话 80291c19），Q8。

### ARD-G

理由：用户对命名的回答是"可以"（Q6）。名字已通过 document-standard 的 DSGN-K 重名检查，和 `docs/features/*` 下的 feature 不冲突。
被否决的方案：沿用 to-tickets 这个名字。
出处：用户 2026-11-24（会话 80291c19），Q6。

### ARD-H

理由：用户说 Matt 的两个 skill"可以去掉"（Q5）。
顺序是 spec、spec-review、用户审阅、SKILL.md、最后移除旧 skill 并改指向（Q9），避免中间出现断链。
被否决的方案：新旧 skill 长期并存。
出处：用户 2026-11-24（会话 80291c19），Q5、Q9。

### ARD-I

理由：用户说"jira 保留，给其他人用。保留三个选项"（R7）。REST API v3 只要 curl 和三个环境变量。
被否决的方案：只留接口（ARD-F）；改用 ankitpokhrel/jira-cli，要多装工具。本机没有 Jira，未实测。
出处：用户 2026-11-24 审阅回复；审查报告第 7 条。

### ARD-J

理由：`.scratch/` 是要删掉的 to-tickets 的旧布局；放在 wayfinder 进度图旁，每个 feature 一棵被忽略的目录（R6）。
被否决的方案：`.scratch/<feature>/issues/`；本地也另存对应表。出处：用户 2026-11-24 审阅同意；审查报告第 6 条。
`tracker:` 行与 wayfinder 共用，免得改指向后两个 skill 读不同的配置。

**后来的修改。** 「本地工单放 `docs/features/<f>/raw/state/spec-ticket/issues/`」一句已由 walter-worker install-and-uninstall 的 ARD-G（DSGN-E）改为：放在仓库外的 `~/.coworker/tracker/<f>/issues/`，和 wayfinder 的本地地图同一个目录；文件名规则不变（2026-12-16）。

### ARD-K

理由：gh 2.94 起 `gh issue create` 支持 `--blocked-by`（本机 2.101），被依赖的先建就不用第二遍连边（R3）。
`gh issue list --search` 默认只列打开的，且走搜索索引；改用 `--state all --json` 加精确匹配。
被否决的方案：先建后连的两遍做法；经 `gh api` 连依赖。正文 "Blocked by" 行只留给旧的自建 GitHub。
出处：审查报告第 3 条；本机 `gh --version`。这条来自审查，不是用户提出的。

**后来的修改。** 「按标题精确匹配查找」一句，在命令 `tools/sdd_tracker.py` 里改成只比较标题开头的 `[<feature>] IMPL-X —`；给旧的自建 GitHub 写 "Blocked by" 行，命令没有做（[ARD-Y](#ard-y)，2026-12-28）。
否决「经 `gh api` 连依赖」一句，对 2.94.0 以前的 `gh` 不再算数：命令先建 issue，再经 `gh api` 连上级和依赖（DSGN-I，issue #141，2026-12-28）。新的 `gh` 仍用一条命令建完；没有这两种关系的旧 GitHub 服务器仍没有退路。

### ARD-L

理由：SDD impl-plan 里 `**挡住：**` 都在行中间，跟在依赖句后面；IMPL-A 写着"这一项已经完成"（R2）。
被否决的方案：只认行首标签；悄悄丢掉非 IMPL 的依赖；已完成的也开票。
出处：审查报告第 2 条；`docs/features/spec-driven-development/impl-plan/spec-driven-development-impl-plan.md`。

### ARD-M

理由：SDD 的 design 用 `是`/`否` 填 Blocking 列；每行都有目前答案（"暂定…"），"有没有答案"无法判断（R4）。
留在表里的行就算开着（SPEC-STANDARD 的 ARD-BC）。被否决的方案：只认 `yes`；再看答案一栏。
出处：审查报告第 4 条；`skills/spec-organize/SPEC-STANDARD.md`。

### ARD-N

理由：skill 是 agent 读的散文，要有东西检查结果（R10）。重跑、删表要反复比对，脚本比人工清单不易漏。
被否决的方案：人工逐项清单。出处：审查报告第 10 条；协调者 2026-11-24 让二选一。

### ARD-O

理由：用途是演示和跟踪，母工单一眼看出进度（GitHub、Jira 自动显示"3/7 完成"）；满足 to-spec 的 PRD-D。
正文只有链接，spec 仍是文档，不违反 wayfinder"SDD 里 spec 不是 issue"。
被否决的方案：A，不建母工单，只给每张工单打 `feature:<f>` 标签。
出处：用户 2026-11-24 审阅回复"B"；`skills/wayfinder/SKILL.md` 第 282 行。

**后来的修改。** 有地图的 feature 不再开母工单，工单挂在地图下（spec-driven-development 的 ARD-DC，2026-12-14）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：记录用户 2026-11-24 对 spec-ticket 的决策 ARD-A 到 ARD-H |
| — | 2026-11-24 | 按审查报告加 ARD-I 到 ARD-N；ARD-F 被 ARD-I、ARD-J 取代 |
| — | 2026-11-24 | 加 ARD-O：每个 feature 一张母工单（用户选 B） |
| — | 2026-11-24 | 加 ARD-P：Jira 只支持云版 |
| — | 2026-11-24 | 加 ARD-Q：链接、锚点和 Parent 退路 |
| — | 2026-11-24 | 加 ARD-R：实跑后补清 |
| — | 2026-11-24 | 加 ARD-S：Jira 查找、方向核对、ADF 段落 |
| — | 2026-12-14 | ARD-O 加「后来的修改」：有地图就不开母工单（spec-driven-development 的 ARD-DC） |
| — | 2026-12-16 | ARD-J、ARD-T 加「后来的修改」：本地工单搬到 `~/.coworker/tracker/`，tracker 先问 `coworker tracker resolve`，issue 带 `host:` 标签（walter-worker install-and-uninstall 的 ARD-G） |
| — | 2026-12-25 | 新增 ARD-U：阻塞问题闸也读子 feature 的未决问题清单，不读父 feature 的 |
| — | 2026-12-25 | 新增 ARD-V：SDD 仓库里结果是 local 时报告最上面都写警告 |
| — | 2026-12-25 | 新增 ARD-W：jira 上的五个操作补全，不测 |
| — | 2026-12-26 | 开头改成现状：skill 已经实现；2026-11-24 以后的决策各有出处（tracker #156） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-26 | 新增 ARD-X：本地的交接写进 `map.md` |
| 0.3.0 | 2026-12-28 | 新增 ARD-Y：固定的步骤由命令做；ARD-K、ARD-Q 加「后来的修改」。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.3.1 | 2026-12-28 | ARD-Y 的代价一句改成现状：`SKILL.md` 已经改用脚本（SDD 的 IMPL-BU） |
| 0.3.2 | 2026-12-28 | ARD-K、ARD-Y 加「后来的修改」：旧的 `gh` 有退路，旧的 GitHub 服务器没有（issue #141） |
| 0.4.0 | 2027-01-02 | 新增 ARD-Z，修订 ARD-Y 的完成权限（#167） |
| 0.4.1 | 2027-01-02 | 补明 ARD-Z 的出处和它改动的 ARD-Y 原句（#167） |
