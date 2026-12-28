---
feature: pipeline
type: design
state: draft
final_date: 2026-10-30
health: active
owner: cicidi
last_verified: 2026-11-20
---

# Spec-Driven Development — 写 spec 的阶段

本篇讲写一套 spec 要经过哪几个阶段、每个阶段做什么、用哪个 skill。它是参考步骤，不是一个要单独调用的 skill：写或改 spec 从 spec-write 开始，提交前由它询问是否跑 spec-review，用户同意就由它调用（PIPE-A-D、[ARD-EI](../../../decision-history/spec-driven-development-decision-history.md#ard-ei)、[ARD-AJ](../../../decision-history/spec-driven-development-decision-history.md#ard-aj)）。

文档的格式、路径、编号、行数见 [document-standard design](../../document-standard/design/document-standard-design.md)，本篇只链过去，不重复。pipeline 没有自己的 PRD 和 test-plan，本篇提到的 `PRD-*`、`TST-*` 都指 parent 的 PRD 和 test-plan。术语见 [parent design 的术语表](../../../design/spec-driven-development-design.md#glossary)。

## Problem Statement

parent PRD 讲了上游的问题（见 [PRD](../../../prd/spec-driven-development-prd.md) 的 Problem Statement）。本篇补充写 spec 这个流程本身的问题：

- 大的需求很难拆成能执行的小 feature，新手不知道先做什么。
- skill 很多，使用者不知道什么时候该用哪个。
- 对话一长，就不知道做到哪了、还剩什么。
- 提交前很容易跳过审查。

## Solution

写 spec 分四个阶段，按顺序走：

1. **Create（立项）**：给 feature 起一个暂定名，写一份粗略的 PRD，把调研到的背景写进 tracker 里的地图 issue（PIPE-C，[ARD-CT](../../../decision-history/spec-driven-development-decision-history.md#ard-ct)）。feature 目录要等 Map 阶段人确认后才建（PIPE-D 第 5 步）。
2. **Map（摸底）**：和人访谈，弄清已知、未知和盲区；由 AI 判断要不要拆分、要不要记决定、哪些只留草稿（PIPE-D）。可以用一个可替换的访谈辅助工具（例如 research 的访谈方法）；进度记在 wayfinder 的地图里（PIPE-H）。
3. **Converge（收敛）**：PRD、design、decision-history 三篇反复打磨，直到满足 [PIPE-E](#pipe-e--converge收敛) 的收敛条件。
4. **Downstream（下游）**：从 design 同时写出 test-plan 和 impl-plan，两篇互不依赖（PIPE-F；和 parent PRD 的 Solution 一致）。

## User Stories

- **拆分大需求：** 作为不熟悉 spec 的人，我希望经过 Map 阶段的访谈后，能把大需求拆成几个小 feature，再一个个写齐文档。
- **恢复进度：** 作为中途离开又回来的人，我希望 AI 给我一份进度回顾（recap）：做了什么、现在在哪个阶段、还剩什么、建议下一步做什么。
- **提交前提醒：** 作为提交改动的人，我希望在准备提交时被问一句：要不要先跑 spec-review。

## Implementation Decisions

- **分工：** 标准写在三份标准文件里（parent design 的 [DSGN-D](../../../design/spec-driven-development-design.md#dsgn-d)）；写文档用 spec-write；审文档用 spec-review。进度规则由 wayfinder 执行，认领、交接和工单由 spec-ticket 执行（ARD-CT）。spec-pipeline 和 spec-organize 都不是入口（[ARD-CH](../../../decision-history/spec-driven-development-decision-history.md#ard-ch)）。
- **Map 以访谈为主：** 由 AI 判断下一步做什么，feature 目录等人确认后才建，见 [PIPE-D](#pipe-d--map摸底) 第 2 步和第 5 步（[ARD-CH](../../../decision-history/spec-driven-development-decision-history.md#ard-ch) 重述 ARD-BU）。
- **访谈辅助可替换：** Map 阶段的访谈辅助工具通过 PIPE-G 的推荐表使用，随时可以换。wayfinder 另外负责进度规则，是交付物（[ARD-CH](../../../decision-history/spec-driven-development-decision-history.md#ard-ch)）。
- **进度记在哪：** 进度和交接记在私有 tracker 的 issue 里，规则见 [PIPE-H](#pipe-h--进度记录)（ARD-CT、[ARD-CH](../../../decision-history/spec-driven-development-decision-history.md#ard-ch)）。
- **进度回顾不是正式记录：** recap 是生成给人看的，不是真相来源。真相来源是 tracker 里的进度记录（issue 和交接评论）加上已提交的文档。
- **不引入重框架：** 后期的任务管理接入别的 skill，本篇不引入 BMAD、GSD 这类完整的项目管理框架。
- **协作：** 读上游文档，不悄悄改。发现冲突时按「发现、报告、问人」处理（document-standard 的 DSGN-G）。
- **编号：** 本篇的规则编号用 `PIPE-` 前缀；DSGN 留给 document-standard。
- **子问题归属表不适用：** 本篇是纯流程的 design，PIPE-L 允许这样注明。还没定的事项和它们的负责人见 [Open Questions](#open-questions)。

## Design

### PIPE-A — 流程必须做到的事

来源：PRD-A（在现有流程上改进，不另造一套）；PRD-J（从 spec-write 开始，提交前询问是否审查，进度记在哪）。

- **PIPE-A-A**：任何「写或改 spec」的任务，都从 spec-write 开始：它先用最多三行告诉用户现在在哪一步、这次做什么、做完以后是什么（[ARD-EI](../../../decision-history/spec-driven-development-decision-history.md#ard-ei)），再按 `SPEC-STANDARD.md` 判断要新建哪篇、还是改哪几篇（[ARD-AJ](../../../decision-history/spec-driven-development-decision-history.md#ard-aj)）。
- **PIPE-A-B**：路径和格式按文档标准检查。检查由检查脚本 `run_spec_checks.py` 或 spec-organize 的 Lint 模式执行。
- **PIPE-A-C**：文档内容的增删改由 spec-write 做。格式类 MUST 的问题（例如标题写法、frontmatter 字段）可以由 spec-organize 的 Lint 模式直接修。任务状态和测试结果这两种标记由 implement 和 auto-tdd 直接写（[ARD-CY](../../../decision-history/spec-driven-development-decision-history.md#ard-cy)）。三者都遵守 parent design 的 [DSGN-A](../../../design/spec-driven-development-design.md#dsgn-a)（每次改动的大小上限）（[ARD-BV](../../../decision-history/spec-driven-development-decision-history.md#ard-bv)）。
- **PIPE-A-D**：提交或推送已提交文档的改动之前，询问是否先跑 spec-review。用户说不跑，就在提交说明里写一行 `Spec-Review: skipped by user`，不能悄悄跳过（MUST）。跑了审查，就在这一行写审查报告的路径（[ARD-CQ](../../../decision-history/spec-driven-development-decision-history.md#ard-cq)）。只改任务状态和测试结果的提交不用问，也不用这一行（[ARD-DE](../../../decision-history/spec-driven-development-decision-history.md#ard-de)）。
- **PIPE-A-E**：用户要求，或者对话中断后重新开始时，给出进度回顾：做了什么、现在的进度、还剩什么、建议下一步。
- **PIPE-A-F**：维护和读取 [PIPE-H](#pipe-h--进度记录) 定义的进度记录；按 [PIPE-G](#pipe-g--每个阶段推荐的-skill) 的表推荐 skill。
- **PIPE-A-G**：停下之前写交接清单；新的分支或工作目录接手 feature 时，先读最新的交接再开始（[tracker 和交接](pipeline-design-tracker.md) 的 PIPE-H-E、PIPE-H-F）。
- **PIPE-A-H**：检出没有 feature 时不改文件，先按 [每个会话都有 feature](pipeline-design-feature-context.md) 的 PIPE-H-J 补上（ARD-DB）。

PIPE-A-D 由 spec-write 执行：用户说要审查，就由它调用 spec-review（[ARD-EI](../../../decision-history/spec-driven-development-decision-history.md#ard-ei)）；wayfinder 的正文仍写着这一条。PIPE-A-E、PIPE-A-F 由 wayfinder 执行（ARD-CH），PIPE-A-G 由 spec-ticket 执行（ARD-CT），PIPE-A-H 由 walter-worker 的 hook 拦，由 Claude 补（ARD-DB）。另外有 git 钩子（git 在提交时自动运行的脚本）检查两件事：改了 spec 文档的提交，提交说明要有 `Tracker:` 一行（[PIPE-H-G](pipeline-design-tracker.md#pipe-h-g--提交说明里的-tracker-一行)，ARD-CT）和 `Spec-Review:` 一行。只改了文档开头 `version:` 一行的提交不查。只改任务状态和测试结果的提交不查 `Spec-Review:` 一行，`Tracker:` 一行照样查（ARD-DE）。缺一件就拦下这次提交；只有用户明确说可以时，才用 `git commit --no-verify` 绕过（ARD-CQ）。

### PIPE-B — 四个阶段总览

| 阶段 | 目的 | 常见的失败 |
|---|---|---|
| Create | 定暂定名，收集背景 | 粗略 PRD 和背景没写进地图，只存在聊天记录里 |
| Map | 弄清已知和未知，判断要不要拆 | 没访谈就建目录 |
| Converge | PRD、design、decision-history 打磨到足够稳定 | 还有没定的决定，design 就写死了 |
| Downstream | 同时写 test-plan 和 impl-plan | test-plan 没有回归检查；impl-plan 没有先后顺序 |

![写 spec 的四个阶段](pipeline-design-fig-four-phases.svg)

### PIPE-C — Create（立项）

1. 给 feature 起一个暂定名；有要定的事时，在 tracker 里建地图 issue，`feature:` 标签用暂定名，CLAUDE 层只记总 issue（ARD-CT、ARD-DC）。这时还不建目录，目录在 Map 阶段人确认后才建（PIPE-D 第 5 步）。
2. 写一份粗略的 PRD，例如「推荐一台 iPhone 并协助购买」。这时还没有目录，粗略 PRD 先写在地图 issue 的正文里；不要求一次写齐 PIPE-E-B 的五项。
3. 把搜索和调研得到的背景也写进地图 issue（没有地图时写进 ticket）。目录建好以后，粗略 PRD 要整理成已提交的 PRD，地图不能代替它。

### PIPE-D — Map（摸底）

1. 访谈用户（评测时用 context 包代替用户），由 AI 整理出已知和未知。
2. AI 判断下一步，没有固定要产出的文件：是否建议拆出新 feature、哪些结论以后要记成决定、是否只在草稿里留个线索，还是先不拆，直接进入 Converge。要记的决定先列在地图 issue 里，第 5 步建好目录后再写进 decision-history。
3. 给出 Map 的结论回顾：判断的要点、建议的拆法、还没定的事项。
4. 可选：调用一个可替换的访谈辅助工具（例如 research 的访谈方法），但它不能代替访谈。
5. 人确认拆法和名字之后（PRD-U），才用 walter-worker 的 feature create 命令建 `docs/features/<f>/` 目录；要不要放进 parent 的 `features/` 下面，见 parent design 的「目录结构」一节。没有人确认，也不能移动已提交的文档（[ARD-CH](../../../decision-history/spec-driven-development-decision-history.md#ard-ch) 重述 ARD-BU）。
6. 拆分标准（暂行）：AI 先给出几种拆法。一个人 20 小时以内能搞清楚的，算一个 feature spec；AI 估算超过 20 小时的，拆成 peer feature 或 sub-feature。估算和判断都由 AI 做（[ARD-Y](../../../decision-history/spec-driven-development-decision-history.md#ard-y)）。
7. 子问题（PRD-L）：每个子问题标明「AI 查」「人决定」或「AI 查完人决定」。人没问到的盲区和风险，AI 必须主动提出来。

### PIPE-E — Converge（收敛）

PRD、design、decision-history 三篇反复打磨（见 parent PRD 的 Solution）。下面三个条件全部满足，才能进入 Downstream：

- **PIPE-E-A**：没有阻塞的未决问题。每个未决问题都写在本 feature 的问题清单里，并在 `Blocking` 一列写 `yes` 或 `no`。检查父 feature 时，每一级子 feature 的清单也要读；检查子 feature 时只读它自己和它下面的（与 spec-ticket 的 ARD-U 相同）。只要还有标「是」的问题没解决，就不能进入 Downstream（MUST）；由 wayfinder 检查（ARD-CH）（[ARD-AG](../../../decision-history/spec-driven-development-decision-history.md#ard-ag)）。
- **PIPE-E-B**：PRD 写清了限制、偏好、时间、资源、工具五项；不适用的写 not apply，不能留空（MUST）。由 wayfinder 在进入 Downstream 前检查。design 和 decision-history 两篇都已存在（[ARD-Z](../../../decision-history/spec-driven-development-decision-history.md#ard-z)）。
- **PIPE-E-C**：design 列出了它依赖的决定和还没定的事项，并写清了实现需要的接口和边界。实现任务的细节留到 Downstream 再定。

### PIPE-F — Downstream（下游）

- test-plan 和 impl-plan 同时开始写，互不依赖，都从 design 总结出来。
- **PIPE-F-A（test-plan）**：每个任务都有完成检查和回归检查。回归检查用来确认改动没有弄坏原来能用的功能。
- **PIPE-F-B（impl-plan）**：每个任务写明依赖谁、挡住了谁；被挡住的后做，没被挡住的先做。

### PIPE-G — 每个阶段推荐的 skill

| 阶段 | 场景 | 推荐 | 是否必须 |
|---|---|---|---|
| Map 结束、人确认后 | 建 feature 目录 | walter-worker 的 feature create | 必须 |
| Create | 补充背景 | research（举例） | 可选 |
| Map | 摸底、辅助拆分 | 可替换的访谈辅助工具（例如 research 的访谈方法） | 可选 |
| Converge | 写或改文档 | spec-write | 有改动时必须 |
| Converge | 检查路径和格式 | `run_spec_checks.py` 或 spec-organize 的 Lint | 新建、移动、合并文档后必须 |
| 任何阶段 | 提交前 | spec-review | spec-write 询问，用户同意就由它调用；结果写进提交说明（PIPE-A-D） |
| Downstream | 写 test-plan 和 impl-plan | spec-write，加上路径和格式检查 | 必须 |

Map 阶段的访谈辅助工具随时可以换；wayfinder 负责进度规则，是交付物（[ARD-CH](../../../decision-history/spec-driven-development-decision-history.md#ard-ch)）。

### PIPE-H — 进度记录

来源：PRD-J、[ARD-CH](../../../decision-history/spec-driven-development-decision-history.md#ard-ch)、[ARD-CT](../../../decision-history/spec-driven-development-decision-history.md#ard-ct)。进度记录是私有 tracker 里带 `feature:<f>` 标签的 issue：总 issue 是地图或母工单，下面挂 brief 和 ticket。细则见 [tracker 和交接](pipeline-design-tracker.md) 和 [每个会话都有 feature](pipeline-design-feature-context.md)。

| 时段 | 记在哪 | 记什么 |
|---|---|---|
| feature 名字还没定 | 地图 issue，`feature:` 标签用暂定名 | 阶段、粗略需求、Map 笔记、未定事项 |
| feature 名字已定 | 同一个地图 issue，标签改成正式名 | 正文开头写 `phase`（Create、Map、Converge、Downstream 之一）、`feature`、`last_action`；未关闭的 brief 就是未完成事项 |

- 进度回顾读取进度记录、最新的交接评论和已提交的文档，发给用户看；回顾本身默认不提交。
- 有方向性的结论，要正式写进 decision-history、PRD 或 design，不能长期只留在进度记录里。

### PIPE-I — 协作、来源和齐备

- 读上游文档，不悄悄改；有分歧就报告并问人（document-standard 的 DSGN-G）。
- 多人的决定冲突时，以 decision-history 里时间较晚的为准；看不出先后就问用户；AI 不猜（PRD-F）。
- 决定变了，要点名哪些下游文档需要复查：PRD、design、impl-plan、test-plan。改了外部能看到的行为、决定、任务或测试，就在同一个 PR 里改后三篇里说到它的地方（PRD-R、ARD-CZ）。
- parent 和 sub-feature 的齐备要求见 parent design 的 [DSGN-E](../../../design/spec-driven-development-design.md#dsgn-e)。这件事由 spec-review 检查，本篇只转交，不重复规则。

### PIPE-J — 本篇管什么、不管什么

| 本篇管 | 本篇不管 |
|---|---|
| 阶段、入口、skill 推荐、进度记录、进度回顾、提交前询问 | frontmatter、路径、编号的细则（见 document-standard） |
| 收敛条件、下游两篇同时写 | 辅助工具和 research 等 skill 的正文 |
| 轻量的进度记录 | 完整的任务管理框架（BMAD、GSD 这类） |

### PIPE-K — 非软件问题对应到五篇文档

依据 PRD-K、PRD-Q：非软件的难题也用同样五篇文档。研究类题目分工相同，但用另一套名字和编号，见 [research-standard design](../../research-standard/design/research-standard-design.md)（[ARD-CM](../../../decision-history/spec-driven-development-decision-history.md#ard-cm)）。下表只适用于不属于研究类的非软件题目。

| 内容 | 放在哪 |
|---|---|
| 调研、学习笔记、原始资料 | `raw/research/<主题>.md`（不提交，不算权威） |
| 决定 | decision-history（`ARD-*`） |
| 方案、执行步骤 | design；需要排先后顺序的执行步骤放 impl-plan |
| 验证 | test-plan |

`raw/` 里的结论要正式写进文档时，在文档里用一句话写出结论，并链到 `raw/` 文件作依据，不把草稿整段搬进来（[ARD-BW](../../../decision-history/spec-driven-development-decision-history.md#ard-bw)）。

执行只做到 mock（PRD-O）：所有例子共用一个 mock MCP 服务器，打印出调用记录就算成功，不真下单、不真订票（[ARD-X](../../../decision-history/spec-driven-development-decision-history.md#ard-x)）。四个例子（盖 shed、北京旅游、数学题、股票）写进 skill 正文，不在本仓库建 gold。

### PIPE-L — 子问题归属和证据

来源：PRD-L（子问题归属）、PRD-N（结论要有依据，查不到写 UNKNOWN）。

有子问题的 feature，它的 design 必须有一张「子问题归属」表。纯标准或纯流程的 design 可以注明不适用。

| 子问题 | 归属 | 依据 |
|---|---|---|
| <问题> | `AI 查`、`人决定` 或 `AI 查完人决定` | `raw/` 路径（其他读者打不开也可以，[ARD-BW](../../../decision-history/spec-driven-development-decision-history.md#ard-bw)）、网址或 `ARD-*` 编号 |

- 归属只能是这三种之一。人没问到的盲区和风险，AI 必须主动加行。
- 依据必须能追溯；查不到写 `UNKNOWN`，不能写推测。同一个问题在未决问题表里可以写「用户没有给出」：那一栏写回答，这一栏写依据，两处不矛盾。
- spec-review 检查两种问题：有结论却没有依据；该写 `UNKNOWN` 的地方写成了事实。
- 允许：如果每个子问题都已经是问题清单里的一行，并且每行都有负责人和依据，design 可以只放一个链接，不再抄一张表（[ARD-AY](../../../decision-history/spec-driven-development-decision-history.md#ard-ay)）。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 `skills/spec-pipeline/SKILL.md` 和它旁边的方法文件画成（commit 98ae80f，2026-12-25 又按 `3e291d5` 核对）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

### 分流

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：这个 skill 被调用"])
  z1["Step 0，1. 在 tracker 里找到这个 feature 的<br/>map issue（标签 wayfinder:map 和 feature:F）<br/>或母工单；slug 还没有时，<br/>F 用暂定名"]
  z2[["Step 0，2. 运行 spec-ticket resume：<br/>先读最新的 Handoff 评论，再做别的事"]]
  z3{"Step 0，3. 推断阶段：<br/>现在是哪一个？"}
  toCreate(["转到：Step 1：Create"])
  toMap(["转到：Step 2：Map"])
  toConv(["转到：Step 3：Converge"])
  toDown(["转到：Step 4：Downstream"])
  start --> z1
  z1 --> z2
  z2 --> z3
  z3 -->|"Create"| toCreate
  z3 -->|"Map"| toMap
  z3 -->|"Converge"| toConv
  z3 -->|"Downstream"| toDown
```

### Step 1：Create（创建）

按 `SKILL.md`、`PHASE-CHECKLISTS.md`、`INTEGRATIONS.md` 和 `PIPE-OPERATIONS.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Step 1：Create（需要时才做）"])
  newf{"F 是一个新的 feature，<br/>还是已经存在？"}
  fc["只起一个暂定名，不建目录；目录在 Map 里<br/>人确认之后才建（PIPE-C、PIPE-D 第 5 步）"]
  conf["确认已经存在的 F"]
  slug[/"检查清单：确认 feature 的 slug，<br/>以及是嵌套放还是并列放"/]
  bg{"需要背景资料吗？（可选）"}
  rsch[["research skill"]]
  sum["把摘要放进 wayfinder map issue，<br/>不要把原始材料当成 PRD"]
  cap["把粗略的 PRD、搜索结果或背景记在<br/>wayfinder map 里；CLAUDE 这一层<br/>只存 map issue"]
  notree["检查清单：人确认名字和拆法之前（PIPE-D 第 5 步），<br/>不提交目录树"]
  split{"Step 2 用于拆分或有未知项的情况：<br/>有其中一种吗？"}
  toMap(["转到：Step 2：Map"])
  toConv(["转到：Step 3：Converge"])
  start --> newf
  newf -->|"新的"| fc
  newf -->|"已经存在"| conf
  fc --> slug
  conf --> slug
  slug --> bg
  bg -->|"是"| rsch
  bg -->|"否"| cap
  rsch --> sum
  sum --> cap
  cap --> notree
  notree --> split
  split -->|"是"| toMap
  split -->|"否"| toConv
```

### Step 2：Map（画地图）

按 `SKILL.md`、`PHASE-CHECKLISTS.md`、`INTEGRATIONS.md` 和 `PIPE-OPERATIONS.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Step 2：Map（要拆分或有未知项时）"])
  iv[/"访谈用户（map skill 排在访谈之后，<br/>绝不能代替访谈）"/]
  plug{"访谈之后用一个可选的 map skill 吗？<br/>（不是必须的）"}
  wfm[["wayfinder：探索怎么拆分和有哪些未知项"]]
  rsm[["research（访谈方法，直到双方一致）：<br/>用户想在 Converge 之前<br/>做一次压力测试时用"]]
  judge["AI 判断拆分、决定和草稿（一个人 20 小时内<br/>能搞清楚的算一个 feature，超过就拆）"]
  rec["检查清单：拆分和决定已经记下来<br/>（记在 map issue 里）"]
  ask[/"创建路径之前先请人确认"/]
  ok{"人确认了吗？"}
  paths[["walter-worker 的 feature create<br/>建 feature 目录（PIPE-D 第 5 步）"]]
  nop["不创建路径：绝不悄悄创建<br/>docs/features 目录树"]
  sum["在 recap 里做总结"]
  toConv(["转到：Step 3：Converge"])
  start --> iv
  iv --> plug
  plug -->|"wayfinder"| wfm
  plug -->|"research"| rsm
  plug -->|"不用"| judge
  wfm --> judge
  rsm --> judge
  judge --> rec
  rec --> ask
  ask --> ok
  ok -->|"是"| paths
  ok -->|"否"| nop
  paths --> sum
  nop --> sum
  sum --> toConv
```

### Step 3：Converge（收敛）

按 `SKILL.md`、`INTEGRATIONS.md` 和 `PIPE-OPERATIONS.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Step 3：Converge"])
  loop["在 PRD、design、decision-history<br/>之间循环着做"]
  ed{"改了已提交的正文吗？"}
  up{"这次修改会重写<br/>上游的产物吗？"}
  nosilent["不要悄悄重写它（MUST，PIPE-I）"]
  sw[["spec-write（每次修改最多 10 行<br/>并且最多 200 个字符）"]]
  mv{"有文件被新建、移动或改名吗？"}
  so[["spec-organize：路径、Lint、INDEX（通过的信号：<br/>run_spec_checks.py 给出 0 个问题）"]]
  conv{"达到 PIPE-E 的收敛了吗？"}
  blk{"有未解决项标着 blocking true 吗？"}
  stay["留在 Converge：blocking true 会挡住<br/>Downstream，blocking false 不会"]
  toDown(["转到：Step 4：Downstream"])
  start --> loop
  loop --> ed
  ed -->|"是"| up
  ed -->|"否"| mv
  up -->|"是"| nosilent
  up -->|"否"| sw
  nosilent --> sw
  sw --> mv
  mv -->|"是"| so
  mv -->|"否"| conv
  so --> conv
  conv -->|"是"| blk
  conv -->|"否"| loop
  blk -->|"是"| stay
  blk -->|"否"| toDown
  stay --> loop
```

### Step 4：Downstream（下游）

按 `SKILL.md`、`PHASE-CHECKLISTS.md`、`INTEGRATIONS.md` 和 `PIPE-OPERATIONS.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Step 4：Downstream"])
  conv{"已经收敛，并且没有未解决项<br/>标着 blocking true 吗？"}
  back(["转到：Step 3：Converge"])
  par[["spec-write 和 spec-organize：test-plan 和<br/>impl-plan 并行写，都从 design 出发"]]
  root{"initiative 的根已经审查过了吗？"}
  five["检查清单：父级的五份文档齐全"]
  gold{"准备了 gold eval 运行吗？（可选）"}
  pre[["python3 tools/eval_preflight.py（在 TST-C<br/>之前；在本地配置 eval.yaml）"]]
  scaf[["python3 tools/check_gold_run_scaffold.py"]]
  toCommit(["转到：Step 5：提交之前"])
  start --> conv
  conv -->|"是"| par
  conv -->|"否"| back
  par --> root
  root -->|"是"| five
  root -->|"否"| gold
  five --> gold
  gold -->|"是"| pre
  gold -->|"否"| toCommit
  pre --> scaf
  scaf --> toCommit
```

### Step 5：提交之前

按 `SKILL.md`、`PHASE-CHECKLISTS.md`、`INTEGRATIONS.md` 和 `SEQUENCE.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Step 5：在 commit 或 push<br/>已提交的 spec 文件之前"])
  froz{"它会改冻结的<br/>document-standard 或 DSGN-N 吗？"}
  appr{"用户批准了吗？"}
  noed(["停止：没有用户批准，不改冻结的<br/>document-standard 或 DSGN-N"])
  opt{"在问审查之前先跑机械检查（脚本，或<br/>spec-organize 的 Lint）吗？（新建、移动或合并过<br/>文档就必须跑，否则可选，PIPE-G）"}
  sdd{"这是 SDD initiative 吗？"}
  full[["python3 tools/run_spec_checks.py docs/features/F/<br/>或完整的 ./tools/run_sdd_mechanical.sh"]]
  lint[["python3 tools/run_spec_checks.py docs/features/F/"]]
  ask[/"问：要对改过的 spec 运行 spec-review 吗？<br/>（push 或 commit 已提交的 spec 之前 MUST 问）"/]
  ans{"用户怎么回答？"}
  rev[["spec-review：机械的 MUST 和语义审查；<br/>它只提建议；带上机械检查的 id"]]
  rec["记下用户拒绝了"]
  done(["结束"])
  start --> froz
  froz -->|"是"| appr
  froz -->|"否"| opt
  appr -->|"是"| opt
  appr -->|"否"| noed
  opt -->|"是"| sdd
  opt -->|"否"| ask
  sdd -->|"是"| full
  sdd -->|"否"| lint
  full --> ask
  lint --> ask
  ask --> ans
  ans -->|"运行"| rev
  ans -->|"拒绝"| rec
  rev --> done
  rec --> done
```

### Recap（用户要求时）

按 `SKILL.md`、`PIPE-OPERATIONS.md`、`INTEGRATIONS.md` 和 `RECAP-TEMPLATE.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：用户要一份 recap<br/>（where am I on spec?）"])
  r1["1. 读 state：tracker 里的 map issue 或母工单，<br/>和它最新的 Handoff 评论"]
  r2["2. 输出 RECAP-TEMPLATE.md 里的各节"]
  phase["phase：Create、Map、Converge 或 Downstream；<br/>以及 state 在哪里"]
  git{"用户允许看最近的 git 或 log 吗？"}
  la1["last actions：来自 state 和<br/>最近的 git 或 log"]
  la2["last actions：来自 state"]
  items["open items：挡路的决定"]
  par{"父级已经审查过了吗？"}
  five["再写上：父级五份文档里缺的那一份"]
  nxt["next skill：INTEGRATIONS.md 的<br/>路由表里的一行"]
  lint{"3. 运行 lint 吗？（新建、移动或合并过文档<br/>就必须跑，否则可选，PIPE-G）"}
  run[["python3 tools/run_spec_checks.py<br/>docs/features/F/ --summary"]]
  keep{"用户要求把 recap<br/>追加到 raw/state 吗？"}
  app["把它追加到 raw/state"]
  nogit["不让 recap 进 git"]
  done(["结束"])
  start --> r1
  r1 --> r2
  r2 --> phase
  phase --> git
  git -->|"是"| la1
  git -->|"否"| la2
  la1 --> items
  la2 --> items
  items --> par
  par -->|"是"| five
  par -->|"否"| nxt
  five --> nxt
  nxt --> lint
  lint -->|"是"| run
  lint -->|"否"| keep
  run --> keep
  keep -->|"是"| app
  keep -->|"否"| nogit
  app --> done
  nogit --> done
```

### Step 6：HTML reader（可选）

按 `SKILL.md` 和 `PIPE-OPERATIONS.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Step 6：给人读的 HTML reader"])
  trig{"用户想要一份好读的 spec 合集，<br/>或者 spec 有过大的更新吗？"}
  skip(["结束：不生成 reader"])
  h1["1. 从 skills/spec-html-standard 读入<br/>SPEC-HTML-STANDARD.md（DSGN-N 的保真要求：<br/>不删减成 executive summary）"]
  h2["2. 收集正式路径：父级的五种类型；<br/>每个 features/SUB（至少有 design）"]
  h3["3. 组装内容丰富的 HTML（标签页、卡片、表格、<br/>流程图），不是抓取或预览 md"]
  err{"组装时暴露出 spec 的错误了吗？"}
  askh[/"问人"/]
  upd["先更新 spec"]
  regen["重新生成 reader"]
  sk["然后再改 skill"]
  h4["4. 写 docs/book/html/PARENT/PARENT-reader.html，<br/>每个标签页带正式路径的页脚（其他 spec HTML：<br/>放在 docs/book/html 下，路径和<br/>它的 markdown 相同）"]
  sty{"5. 已经有 initiative summary HTML<br/>的样式吗？"}
  matchs["和它保持一致"]
  sdd{"6. 这是 SDD 父级，<br/>而且 md 刚更新过吗？"}
  build[["可以运行 python3 tools/build_sdd_reader.py，<br/>然后运行 python3 tools/validate_sdd_reader.py"]]
  pass{"validate 的退出码是 0 吗？"}
  fixr["按 validate 报的错改生成脚本或 spec，<br/>再生成一次；改不好就停下报告，<br/>不提交没通过的 reader"]
  truth["不要把 HTML 当成事实的来源"]
  done(["结束"])
  start --> trig
  trig -->|"是"| h1
  trig -->|"否"| skip
  h1 --> h2
  h2 --> h3
  h3 --> err
  err -->|"是"| askh
  err -->|"否"| h4
  askh --> upd
  upd --> regen
  regen --> sk
  sk --> done
  h4 --> sty
  sty -->|"是"| matchs
  sty -->|"否"| sdd
  matchs --> sdd
  sdd -->|"是"| build
  sdd -->|"否"| truth
  build --> pass
  pass -->|"是"| truth
  pass -->|"否"| fixr
  fixr --> build
  truth --> done
```

### 任何阶段都能做的检查

按 `PIPE-OPERATIONS.md` 和 `INTEGRATIONS.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：需要做一项检查，在任何阶段"])
  which{"哪一项？"}
  gate[["./tools/run_sdd_mechanical.sh<br/>（通过：每一步检查和测试都没有失败）"]]
  tree[["python3 tools/tst_g_real_tree.py<br/>（通过：基线和 --summary 的计数一致）"]]
  reg[["python3 tools/must_registry_coverage.py<br/>（通过：没有未映射的 python MUST）"]]
  must[["python3 tools/run_spec_checks.py docs/features/F/<br/>（目录树：collision、INDEX、no_commit）"]]
  goldp[["eval_preflight.py 和<br/>check_gold_run_scaffold.py（通过：输出 ok 行）"]]
  toReader(["转到：Step 6：HTML reader（可选）"])
  pass{"通过的信号出现了吗？"}
  fixc["改掉报出来的问题，再跑同一项检查；<br/>改不好就停下报告，不进入下一阶段"]
  done(["结束"])
  start --> which
  which -->|"initiative 的总门槛"| gate
  which -->|"真实目录树（TST-G）"| tree
  which -->|"registry 漂移，改了<br/>must_registry.yaml 或检查器之后"| reg
  which -->|"机械的 MUST（TST-B）"| must
  which -->|"gold 的准备"| goldp
  which -->|"reader"| toReader
  gate --> pass
  tree --> pass
  reg --> pass
  must --> pass
  goldp --> pass
  pass -->|"是"| done
  pass -->|"否"| fixc
  fixc --> which
```

### 每次改 spec 都要守的规则（MUST）

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：docs/features 下的一份 feature spec<br/>将要被修改"])
  thru["这次修改从 spec-write 开始（PIPE-A-A）；<br/>本 skill 只是参考，不是入口"]
  who{"这是哪一类工作？"}
  so[["标准归 spec-organize 管"]]
  sw[["正文的修改归 spec-write 管"]]
  done(["结束"])
  start --> thru
  thru --> who
  who -->|"标准"| so
  who -->|"正文的修改"| sw
  so --> done
  sw --> done
```

### 停下来之前（NICE）

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：工作将要停下来"])
  rec{"阶段已经记在<br/>wayfinder map issue 里了吗？"}
  write["把阶段记在 wayfinder map issue 里"]
  hand[["用 spec-ticket handoff 写交接"]]
  done(["结束"])
  start --> rec
  rec -->|"是"| hand
  rec -->|"否"| write
  write --> hand
  hand --> done
```

### 外部的做法

按 `PIPE-OPERATIONS.md`、`INTEGRATIONS.md` 和 `EXTERNAL-SDD-MAP.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：要采用外部 SDD 样例里的<br/>一种做法"])
  kind{"它会在 docs/features 下增加一种提交的<br/>spec 类型、一种 markdown schema<br/>或一个 Spec Kit 文件名吗？"}
  stop(["停止：不要加；只把阶段<br/>对应到这个仓库"])
  adopt["只把这种做法采用到<br/>INTEGRATIONS.md 或 skill 里"]
  done(["结束"])
  start --> kind
  kind -->|"是"| stop
  kind -->|"否"| adopt
  adopt --> done
```

## Testing Decisions

测试见 parent 的 [test-plan](../../../test-plan/spec-driven-development-test-plan.md)。本篇至少要覆盖：

- **阶段编排**：入口、进度回顾、提交前询问、进度记录的切换。wayfinder 写没写这些规则由 parent test-plan 的 TST-AA 静态检查，spec-write 写没写起点和调用审查由 TST-BO 检查；执行效果仍标为 Unverified（PRD-I）。提交说明里有没有 `Tracker:` 一行和审查记录，由 git 钩子检查（parent test-plan 的 TST-AE）。
- **PRD**：五项都写了，或注明 not apply（PIPE-E-B）。
- **decision-history**：方向性的决定都有 ARD 编号；推翻旧决定用删除线加链接（document-standard 的 DSGN-J）。
- **design**：写明依赖的决定，未决事项都在问题清单里。
- **test-plan 和 impl-plan**：两篇都在；test-plan 有完成检查和回归检查。
- **文档之间的追溯**：PRD 的每条需求在 design 里有对应的规则（TST-O），并且在 test-plan 的追溯表里有对应的测试，或者标为 Unverified。
- **PRD-N**：正式结论链到事实；评测时答案只能来自 context 包。
- **PRD-O**：所有例子共用一个 mock MCP 服务器，打印出调用记录就算通过。
- **PRD-M**：可读性由 TST-V 判定。

## Out of Scope

- feature create、research 等 skill 的正文和部署。wayfinder 只改进度规则需要的部分（ARD-CH）。
- BMAD、GSD 这类完整的进度和任务管理框架，以及在仓库里铺满模板文件。
- 流程编排的具体实现（prompt、代码、hook）。
- impl-plan 阶段的任务粒度，以及 parent impl-plan 的内容。
- 重复写 document-standard 的规则。

## Further Notes

Map 的拆分标准见 [PIPE-D](#pipe-d--map摸底) 第 6 步。还没定的事项见 [Open Questions](#open-questions)。

**子条款编号对照。** 2026-11-20 起，子条款从数字改成字母，和 document-standard 的 DSGN-F 一致（[ARD-BR](../../../decision-history/spec-driven-development-decision-history.md#ard-br)）：

| 旧 | 新 |
|---|---|
| PIPE-A1 到 PIPE-A6 | PIPE-A-A 到 PIPE-A-F |
| PIPE-E1、PIPE-E2、PIPE-E3 | PIPE-E-A、PIPE-E-B、PIPE-E-C |
| PIPE-F1、PIPE-F2 | PIPE-F-A、PIPE-F-B |


## Alternatives Considered

- **把 wayfinder-import 固定成一个 sub-feature：** 放弃。辅助工具必须可以替换（[ARD-T](../../../decision-history/spec-driven-development-decision-history.md#ard-t)）。
- **每个阶段一个 skill：** 放弃。从 spec-write 开始、审查可以单独叫，加上负责进度的 wayfinder，已经覆盖了所有阶段（ARD-CH、[ARD-AJ](../../../decision-history/spec-driven-development-decision-history.md#ard-aj)、[ARD-EI](../../../decision-history/spec-driven-development-decision-history.md#ard-ei)），按阶段拆会让职责重复。
- **固定的瀑布流程，跳过 Map：** 放弃。未知很多的问题，会漏掉该拆的部分。

## Drawbacks

- 访谈又贵又慢，小改动也要走一遍。
- Map 阶段的产出没法用脚本检查，只能靠人确认。
- git 钩子只查 `Tracker:` 一行的格式和审查记录在不在，不查内容，也不联网确认 issue 存在；`git commit --amend` 不带新改动时不会再查（ARD-CQ）。

## Risks and Mitigations

| 风险 | 应对 |
|---|---|
| AI 没经确认就创建 `docs/features/<f>/` | PIPE-D 第 5 步规定必须人确认 |
| AI 判断错了当前阶段 | 以地图 issue 或 ticket 和最新的交接为准，不凭记忆 |

## Open Questions

本表是 pipeline 这个 feature 唯一的未决问题清单（[ARD-AO](../../../decision-history/spec-driven-development-decision-history.md#ard-ao)）。

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 阶段编排的执行效果怎么测试？（PRD-I） | 规则写没写由 TST-AA 静态检查；执行效果标为 Unverified。留着：执行效果要真人走一遍才知道，这里测不了 | 人决定 | no |
| QUES-B | 进度回顾的格式是否适用于所有项目 | 已定（agent 按用户 2026-12-25「别再问我了」定）：适用于所有用 SDD 的项目 | 人决定 | no |
| QUES-C | 后期的任务管理接入哪个 skill | 已定（agent 按用户 2026-12-25「别再问我了」定）：开工单用 spec-ticket，写代码用 implement | 人决定 | no |
| QUES-D | PIPE-E 的收敛条件，自动检查怎么实现 | 已定（agent 按用户 2026-12-25「别再问我了」定）：不写脚本，由 AI 对着 PIPE-E 的三条逐条看文档；用户 2026-12-25 说过文档是 Markdown，让 AI 自己走 | AI 查完人决定 | no |

## Reversibility

- 阶段是叠加的：去掉 Map，不影响 Create、Converge、Downstream。
- wayfinder 或 spec-ticket 不可用时，人在 tracker 网页上按 [PIPE-H](#pipe-h--进度记录) 的格式手工维护 issue 和交接评论。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-10-30 | Initial creation; pipeline split out of parent design |
| — | 2026-10-30 | Problem/Solution link to parent PRD; D1–D8 artifact stages |
| — | 2026-11-03 | document-standard 引用 DSGN-A–M；移除 wayfinder-import 引用 |
| — | 2026-11-03 | 重写：spec-pipeline 编排；四阶段；PIPE-*；Map interview；state CLAUDE.local → raw/state |
| — | 2026-11-04 | PIPE-D 第 6 点：20 小时内一个 feature spec，超出拆 peer 或 sub；估算和评判由 AI 做 |
| — | 2026-11-04 | PIPE-E2：PRD 写清五项，没有则 not apply；design 与 decision history 都在才进 Downstream |
| — | 2026-11-04 | PIPE-I：多人 decision 按 history 时间，否则问用户，AI 不猜测 |
| — | 2026-11-04 | PIPE-D 第 7 点：子问题标归属，AI 必须提出人没问的风险 |
| — | 2026-11-04 | PIPE-K 非软件五篇映射；PIPE-L 归属与证据；spec-pipeline 标 Unverified |
| — | 2026-11-04 | PIPE-E1 加 blocking 字段；PIPE-L 标注纯标准/编排 design 可 not apply |
| — | 2026-11-06 | PIPE-F2：impl 写依赖与挡住谁；被挡住的后做 |
| — | 2026-11-07 | 入口改为 spec-write 与 spec-review；本篇步骤不再是入口 skill（ARD-AJ） |
| — | 2026-11-07 | 开头与 PIPE-A1：写改 spec 从 spec-write 进入（ARD-AJ） |
| — | 2026-11-07 | PIPE-L：tracker 已有 Owner 与 Evidence 时，design 可链过去（ARD-AY） |
| — | 2026-11-20 | Solution 不再说 spec-pipeline 是统一入口，四阶段改为编号步骤（ARD-AJ）；PIPE-A2 和 PIPE-G 不再要求调用 spec-organize，改为检查脚本或 Lint；PIPE-C 的「六要素」改为 PIPE-E2 的五项（ARD-Z）；PIPE-E1 写明阻塞标记写在问题清单的「阻塞」列（ARD-AG）；Alternatives 不再引用已推翻的 ARD-AB；删除指向已不存在的 workflow HTML 的链接；Open Questions 改为 QUES 清单；全文改写为完整句子（ARD-BK） |
| — | 2026-11-20 | 第 1 轮审查后：子条款编号改为字母并在 Further Notes 留对照表（ARD-BR）；PIPE-H 链到 ARD-BT；Testing Decisions 改正 TST-O 的说法；「可以（MAY）」改为「允许」 |
| — | 2026-11-20 | 第 2 轮审查后：建目录从 Create 移到 Map 人确认后（ARD-BU）；PIPE-A-C 允许 Lint 直接修格式（ARD-BV）；PIPE-K、PIPE-L 写明 raw/ 可作依据（ARD-BW），PIPE-K 加上 PRD-O 的 mock 规则；开头写明 PRD-*、TST-* 指 parent |
| — | 2026-11-20 | 第 3 轮审查后：粗略 PRD 和要记的决定在目录建好前先写在 CLAUDE.local.md（PIPE-B、PIPE-C、PIPE-D）；PIPE-L 写明来源 PRD-L、PRD-N；子问题归属表不适用的理由改为只引 PIPE-L；标准文件改为三份（ARD-BX） |
| — | 2026-11-24 | 进度规则交给 wayfinder，进度记录改为地图文件（ARD-CH） |
| — | 2026-11-24 | 第 8 轮审查后：地图改为目录；Map 访谈辅助的例子改为 grill-with-docs；改链 ARD-CH |
| — | 2026-11-24 | 第 9 轮审查后：wayfinder 不可用时改为人手维护地图目录 |
| — | 2026-11-24 | 第 15 轮审查后：提交前由 wayfinder 询问审查；PIPE-A-D、PIPE-E-A、PIPE-E-B 标 MUST；放弃按阶段拆的理由跟上 ARD-CH |
| — | 2026-11-24 | 第 19 轮审查后：阶段编排写明 TST-AA 静态检查规则，执行效果 Unverified |
| — | 2026-11-26 | PIPE-K：研究类题目用另一套名字和编号（ARD-CM） |
| — | 2026-12-05 | PIPE-A-D：不跑审查记在提交说明的 `Spec-Review:` 一行；地图和这一行由 git 钩子检查（ARD-CQ） |
| — | 2026-12-05 | 审查后：写明谁能绕过钩子；PIPE-E-B 由 wayfinder 检查；Drawbacks 加钩子的局限 |
| — | 2026-12-07 | 进度和交接改放私有 tracker；新增 PIPE-A-G 和分篇 tracker 和交接；钩子改查 `Tracker:` 一行（ARD-CT） |
| — | 2026-12-14 | 新增 PIPE-A-H 和分篇「每个会话都有 feature」（ARD-DB、ARD-DC） |
| — | 2026-12-12 | 访谈辅助工具的例子改成 research 的访谈方法（find-unknowns 的 IMPL-E） |
| — | 2026-12-13 | PIPE-A-C：状态和结果标记由 implement 和 auto-tdd 写（ARD-CY） |
| — | 2026-12-14 | PIPE-A-D：只改进度标记的提交不用审查（ARD-DE） |
| — | 2026-12-25 | 新增 Flow 一节，画出每一步和每个分支；改 skill 先改 spec |
| — | 2026-12-25 | Flow 消除自相矛盾（tracker #94）：进度读写都在 tracker（PIPE-H）；机械检查何时必须（PIPE-G）；改 spec 从 spec-write 开始（PIPE-A-A） |
| — | 2026-12-25 | 同一处改动的补充（tracker #94）：Map 图里建目录的是 walter-worker 的 feature create（PIPE-D 第 5 步）；recap 的 lint 和 Step 5 的机械检查写成「脚本或 spec-organize 的 Lint」，条件同 PIPE-G。skill 文件：`SKILL.md` 的 When to Use 改成参考用途、删掉把 pipeline 当成 spec-write 前一道闸的 anti-pattern，`INDEX.md` 不再叫它 Agent entry；`INTEGRATIONS.md`、`RECAP-TEMPLATE.md`、`PIPE-OPERATIONS.md` 的机械检查不再只写 optional；`PHASE-CHECKLISTS.md` 的建目录改成 feature create；`TST-C-RUNBOOK.md:16` 的访谈改成 pipeline 的 Map 步骤（没有工具读它的正文：`tools/check_gold_run_scaffold.py:13` 只查文件在不在） |
| — | 2026-12-25 | QUES-B、C、D 由 agent 定下；Create 的图改成只起暂定名、不建目录；补上检查没通过时的两个分支；PIPE-E-A 写明也读子 feature 的清单 |
| — | 2026-12-26 | PIPE-D、PIPE-I 写明对应的 PRD-U、PRD-R；PIPE-I 加上「design、impl-plan、test-plan 在同一个 PR 里一起改」（ARD-CZ） |
| — | 2026-12-26 | 提交前的 Flow：闸门通过的条件写成完整的话 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-26 | PIPE-E-A 和未决问题表的关键字改用英文（parent ARD-DX） |
| 0.2.1 | 2026-12-26 | PIPE-L：写明依据一栏和未决问题的回答一栏分别写什么 |
| 0.2.2 | 2026-12-27 | 「分工」「Map 以访谈为主」和 PIPE-I 的齐备一条改成引用 parent design 的 DSGN-D、本篇的 PIPE-D、parent design 的 DSGN-E；PIPE-A-C 的 DSGN-A 带上链接；Solution、PIPE-A、Testing Decisions 的几句注明出处 PIPE-C、PIPE-D、PIPE-F、PIPE-H-G、PIPE-E-B（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.2.3 | 2026-12-27 | Solution、Implementation Decisions、PIPE-A、Further Notes 和 Reversibility 里的 PIPE-D、PIPE-E、PIPE-G、PIPE-H 带上链接（SDD 的 ARD-EF） |
| 0.3.0 | 2026-12-27 | 订正 Drawbacks、PIPE-A、Step 1：Create（创建）：说法和出处、现在的实现对齐 |
| 0.3.1 | 2026-12-27 | Step 2 的图：判断拆分的节点写上 PIPE-D 第 6 步的标准。spec-pipeline 的 `SKILL.md` 现在也写着这条标准和 PIPE-E 的三个条件（skill-factory 的 ARD-S） |
| 0.4.0 | 2026-12-27 | 开头、PIPE-A-A、PIPE-A 的分工、PIPE-G、Testing Decisions 和 Alternatives Considered 的「每个阶段一个 skill」：从 spec-write 开始，提交前由它询问、用户同意就由它调用 spec-review（ARD-EI）；PIPE-A-D 原文没有改 |
