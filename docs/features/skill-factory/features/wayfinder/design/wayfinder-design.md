---
feature: wayfinder
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-27
---

# wayfinder — 规划大任务的决策地图

本篇说明 `wayfinder` 这个 skill 现在怎么工作。
2026-12-12 的 ARD-M 改了两个接口和调研结果的位置；`import-skills/wayfinder/SKILL.md` 要等 research 的 IMPL-D 做完才跟上。
源文件：`import-skills/wayfinder/SKILL.md`（commit 43cb1ef 定稿；2026-12-14 移到现在的位置，skill-factory 的 ARD-G）。

## Problem Statement

一个大任务塞不进一个 agent 会话，而且从起点到终点的路还看不清。
直接动手容易冲错方向；换了会话，前面定下的决策又会丢（PRD 的目标一）。
用户学习时问过"how does the issue tracker persist state across sessions?"（d8d2da7f，2026-08-02 14:30）。

## Solution

把规划写成 tracker 上的一张地图（map）和一组决策问题（brief），每个会话只解决一个 brief。
brief 全部定完后，交给 spec-ingest、spec-write、spec-review、spec-ticket、implement 这条流水线（PRD-L、ARD-L）。

## User Stories

- 作为开发者，我带着一个模糊的大想法调用 wayfinder，它和我一起定下终点，画出第一版地图。
- 作为开发者，我在新会话里给出地图链接，它自己挑下一个能做的 brief。
- 作为开发者，我在安装时决定四个依赖分别用谁。

## Implementation Decisions

正文在 matt 原版上改写，只有 SKILL.md 和原作者的 LICENSE 两个文件（ARD-J）。兄弟 skill to-spec、to-tickets、implement 只加了 frontmatter。
导入后正文只改过一次：43cb1ef 加了 Pipeline 一节；8d451059、93d4a4a 只搬目录。
SKILL.md 说 research、matt-code-review 来自 ai-coworker；research 现在就在本仓库 `skills/research/`。

## Design

**DSGN-A 只规划，不执行。** 每个 brief 解决一个决定；没有要决定的事了，地图就算走完，交给下游（PRD 的 Out of Scope）。
地图的 Notes 一节可以写明例外，把执行也放进地图。

**DSGN-B 地图。** 地图是 tracker 上一个带 `wayfinder:map` 标签的 issue。它是索引：每个决策只存在它的 brief 里，地图只写一行要点加链接。
正文五节：Destination、Notes、Decisions so far、Not yet specified、Out of scope（PRD-C）。
打开的 brief 不列在地图上，靠查询找。给人看的地方都用 issue 标题称呼，不用裸编号。

**DSGN-C brief。** 每个 brief 是地图的子 issue，正文只有一个 Question，大小按一个 100K token 的会话来定（PRD-B）。
claim（占用）：开工前先把 brief 指派给自己，指派就是占用，别的会话会跳过它。SDD 里所有会话共用一个账号，改为加标签并写评论，写法见 SDD pipeline design 的 [PIPE-H-D](../../../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md#pipe-h-d--认领)（spec-driven-development 的 ARD-CT）。
阻塞用 tracker 原生的依赖关系。frontier（前沿）指打开、没被阻塞、也没被占用的 brief。
SDD 里，建地图和 brief、找前沿、认领、记录答案、划到范围外，都有命令可用：spec-ticket 的 [DSGN-P](../../spec-ticket/design/spec-ticket-design.md)。到 2026-12-28，本 skill 还没有改用它，Flow 里仍是手工步骤。
工单也挂在地图下（spec-driven-development 的 ARD-DC），所以只有带 `wayfinder:<类型>` 标签的子 issue 才算 brief。
本地文件里，工单和 brief 也在同一个文件夹，按文件名区分。交接可能比地图先写进 `map.md`，建地图时正文写在交接前面，交接都留着。

**DSGN-D 四类 brief。** HITL（human in the loop）指要人在场回答；AFK 指 agent 单独完成（PRD-B）。
HITL 的 brief 里，agent 不能替人回答自己提的问题。
research（AFK）由一个通用的子 agent 查资料：它加载 research 这个 skill，用 lookup 方法。没有名叫 research 的 agent 类型（ARD-O）。这类 brief 总是挡住一个 grilling brief，查到的东西在那里和人讨论（ARD-N）；
prototype（HITL）做一个粗糙的原型给人看；
grilling（HITL）一次问一个问题地追问，是默认类型。这个类型名不改，虽然同名的 skill 已并入 research（ARD-M）。
task（两种都可）是做决定前必须先完成的手工活，比如注册一个服务才能评估它的 API；它不交付终点本身。

**DSGN-E 迷雾和范围外。** 能把问题说精确，就建 brief，哪怕它暂时被阻塞；说不精确，就写进 Not yet specified（PRD-C）。
超出终点的工作写进 Out of scope，永远不会变成 brief。已建的 brief 若超出终点，就关闭它，并在这一节留一行。

**DSGN-F 可替换接口。** 四个接口和默认实现：interview 用 research 的访谈方法加 domain-modeling，lookup 用 research（PRD-E、ARD-M）。lookup 这个接口原名 investigate。
prototype 用 prototype，tracker 用 `gh` 命令行操作 GitHub Issues；没有配置 tracker 时用本地文件，SDD 仓库用 `ww tracker resolve` 给的那个（SDD pipeline design 的 [PIPE-H-A](../../../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md#pipe-h-a--tracker-放在哪里)）。
首次安装时每个接口问一句，回答可以是 keep、use <name> 或 skip；skip 表示那类 brief 不可用。
点名的 skill 在项目里不存在时，告诉用户没有这个 skill，再问一次，不自己改用默认的（PRD-N；用户 2026-12-25 定，原 QUES-I）。
选择记在项目的 `CLAUDE.local.md`，一行 `wayfinder interfaces:`；有这一行就不再问（agent 定，原 QUES-C）。
不是 SDD 的仓库没有写明地图操作时：GitHub 照 SDD 一节已有的 `gh` 做法，别的系统停下问用户（PRD-O；用户 2026-12-25 定，原 QUES-H）。
本地文件照 SDD 一节已有的本地写法；GitHub 上认领仍用指派给自己（这两点是 agent 照原有规则写的）。

**DSGN-G 画地图（第一种调用）。** 用户带着模糊的想法调用。先用 research 的访谈方法和 domain-modeling 定下终点（PRD-D）。
再广度优先地追问一轮，找出所有待定的决策。没有迷雾、一个会话就能做完时，不建地图，停下问用户；SDD 仓库里由 spec-ticket 为这项工作开一张工单（SDD pipeline design 的 [PIPE-H-C](../../../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md#pipe-h-c--什么时候建地图)）。
然后建地图和能说清的 brief，第二遍再连阻塞关系、写互相引用，因为 issue 要先有 id；用占位的 `#编号` 会链到不相干的 issue（ARD-N）。
最后为每个 research brief 并行启动子 agent，结果写到地图所属 feature 的 `raw/research/`（ARD-M）；原来是放在临时的 `research/<name>` 分支。
本地文件只是全文。调研的结论必须写进那条 brief 的解决评论，因为被 git 忽略的本地文件，别的工作目录看不到（ARD-M）。到此停止，不亲手解决任何 brief。

**DSGN-H 走地图（第二种调用）。** 用户给出地图的链接或编号，brief 可给可不给；没给就取 frontier 上的第一个，先 claim（PRD-J）。
没有打开着的 brief、路还不清楚，又没有能说清楚的内容时，再跟用户做一轮大范围的访谈（PRD-M；用户 2026-12-25 定，原 QUES-J）。
访谈也没找出新的事，就停下问用户，和画地图第 2 步一样（这一条是 agent 照那一步补的）。
按标签写的类型来解决；类型要看标签，正文里不写（ARD-N）。需要时读相关 brief 的全文，调用 Notes 里点名的 skill。
记录结果：在 issue 下评论答案，关闭它，在地图的 `## Decisions so far` 标题下加一行，不加在正文末尾（ARD-N）。
接着建新浮现的 brief，把变清楚的迷雾升级成 brief。除 research 外，每个会话只解决一个 brief。

**DSGN-I 交付审查关口。** 走地图第 4a 步：task 类 brief 产出了文件、代码或文档时，关闭前必须过审查（PRD-F）。
`docs/features/` 下的 spec 文档用 spec-review（688cace 起），别的 `.md` 文件用 Claude 默认审查，代码用 matt-code-review；这两个 skill 用不了时也用 Claude 默认审查；没通过就修了再审。
其余三类 brief 跳过这一步，因为它们产出的是知识和决策。

**DSGN-J MkDocs-ready。** 每次建或移文档都顺手跑 doc-organize：维护 INDEX.md，文件名用 kebab-case（小写加连字符）（PRD-H）。
目录结构对应网站导航；加了新栏目就更新 `mkdocs.yml` 的导航。

**DSGN-K spec 和文档审查关口。** 地图走完后先跑 spec-ingest，把所有 brief 的结论分拣好，交给 spec-write 写进 `docs/features/<f>/`（ARD-L）。
接着 spec-review 审 spec、所有已关闭的 brief、CONTEXT.md 和 ADR，查一致、完整、无矛盾，并确认 MkDocs-ready。
通过后才能跑 spec-ticket。数量关系是 N 个 brief 合成 1 份 spec，再开 M 张执行工单，挂在地图下；没有地图时才另开 1 张母工单（PRD-G、ARD-L，spec-driven-development 的 ARD-DC）。

**DSGN-L 流水线。** 顺序是 wayfinder（决定）、spec-ingest（分拣）、spec-write（写）、spec-review（核对）、spec-ticket（开工单）、implement（实现，写代码这一步它转给 auto-tdd）（PRD-L、ARD-L；最后一步由 agent 改，skill-factory design 的 QUES-M）。

**DSGN-M 出处。** frontmatter 写 `source_author: mattpocock` 和指向原文件的 `source_url`（PRD-A）。

**DSGN-N 只写在导入 spec 里的需求。** 完整生命周期示例只在导入 spec 第 8 节，SKILL.md 没有（PRD-I），见 QUES-F。
"先写测试计划，再写实现计划"只约束当时的导入工作，不是 skill 的行为（PRD-K）。
"定终点是第一个 challenge"写成了画地图的一步，不是一个 brief（PRD-D），见 QUES-A。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 `import-skills/wayfinder/SKILL.md` 和它旁边的方法文件画成（commit 98ae80f，2026-12-25 又按 `3e291d5` 核对）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

### 分流

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：skill 被调用"])
  how{"它是怎么被调用的？"}
  toChart(["转到：Chart the map"])
  toWork(["转到：Work through the map：第 1 到 3 步"])
  toRecap(["转到：SDD：handoff、resume 和 recap"])
  toCommit(["转到：SDD：提交之前的审查关口"])
  start --> how
  how -->|"带着一个模糊的想法"| toChart
  how -->|"带着一张地图（URL 或编号）"| toWork
  how -->|"SDD 仓库：用户接着之前的对话，<br/>或者问进度、要回顾"| toRecap
  how -->|"SDD 仓库：用户<br/>要提交文档了"| toCommit
```

### 地图放在哪里

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：找出地图、它的 brief、<br/>阻塞关系和前沿查询放在哪里"])
  sdd{"这是 SDD 仓库吗（有<br/>docs/features/spec-driven-development）？"}
  conf{"配置过 issue tracker 吗<br/>（由项目的初始化流程配置）？"}
  dflt["默认用本地 markdown 的 tracker：issue 是<br/>~/.ww/tracker/F 下的文件，在仓库之外"]
  doc{"仓库里有一份 tracker 文档，里面有<br/>Wayfinding operations 这一节吗？"}
  consult(["结束：查这份文档，看这个仓库<br/>怎么表达这些操作"])
  res[["按 spec-ticket 第 3 步读 tracker：运行<br/>ww tracker resolve --project ROOT（ROOT 是<br/>git rev-parse --show-toplevel 的输出）"]]
  fail{"ww、它的 tracker 命令或它的 JSON<br/>缺失，或者它以非零退出吗？"}
  msg{"JSON 里的 message 非空吗？"}
  tell["把它告诉用户"]
  host["JSON 里的 host_label 就是 host 标签<br/>（见「SDD：host 标签」一节）"]
  kind{"JSON 里的 kind 是什么？"}
  hostF["退回的路上，host 标签是 host: 加上<br/>~/.ww/machine.yaml 里 name: 的值；没有<br/>机器名就不加 host 标签，也不按 host 过滤"]
  l1{"退回去看 tracker 这一行：项目的<br/>CLAUDE.local.md 里有这一行吗？"}
  l2{"home 目录下 .claude 文件夹里的<br/>CLAUDE.md 有这一行吗？"}
  named["tracker 就是这一行写的那个（SDD 里：<br/>所有项目共用的一个私有仓库）"]
  ops(["结束：每个操作都通过 spec-ticket 做；<br/>wayfinder 自己的地图操作用<br/>gh --repo TRACKER REPO 来做"])
  local(["结束：tracker 是 local（离线和测试用）：<br/>PATH/F/map.md 是地图，每个 brief 一个文件<br/>PATH/F/issues/NN-SLUG.md；PATH 是本地 tracker 的<br/>根目录（resolve 给的 path，通常是 ~/.ww/tracker），<br/>留在这台机器上；绝不提交它。map.md 里已有的交接都留着"])
  which{"tracker 是哪一种？"}
  ghSame(["结束：照 SDD 一节里已有的 gh 做法，在配置的<br/>那个 repo 里做；认领用指派给自己"])
  locSame(["结束：照 SDD 一节里的<br/>本地文件写法"])
  askT(["停止：告诉用户没有写这个系统的<br/>做法，问用户怎么办"])
  start --> sdd
  sdd -->|"否"| conf
  sdd -->|"是"| res
  conf -->|"否"| dflt
  conf -->|"是"| doc
  dflt --> doc
  doc -->|"是"| consult
  doc -->|"否"| which
  which -->|"GitHub"| ghSame
  which -->|"本地文件"| locSame
  which -->|"别的系统"| askT
  res --> fail
  fail -->|"是"| hostF
  hostF --> l1
  fail -->|"否"| msg
  msg -->|"是"| tell
  msg -->|"否"| host
  tell --> host
  host --> kind
  kind -->|"github：tracker 是<br/>repo 的 issue"| ops
  kind -->|"local：tracker 是<br/>path 下的文件"| local
  l1 -->|"是"| named
  l1 -->|"否"| l2
  l2 -->|"是"| named
  l2 -->|"否"| local
  named --> ops
```

### Chart the map：画地图

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：带着一个模糊的想法调用"])
  c1[["1. 定下终点：用 research 这个 skill 做访谈<br/>（interview 方法，depth: until you agree），<br/>加上 domain-modeling"]]
  c2[["2. 画出前沿：再追问一轮，广度优先，<br/>找出待定的决策和<br/>现在就能走的第一步"]]
  fog{"这一轮找出迷雾了吗？"}
  noMap[/"你不需要地图：停下，<br/>问用户想怎么往下走"/]
  sddA{"这是 SDD 仓库吗？"}
  stopT(["停止：也不建地图；spec-ticket 为<br/>这项工作开一张工单"])
  stopN(["停止：不建地图"])
  parent{"SDD 仓库：这个 feature 已经<br/>有母工单了吗？"}
  turn["把那个 issue 变成地图：<br/>加上标签和正文"]
  c3["3. 建地图（标签 wayfinder:map）：填好<br/>Destination 和 Notes，Decisions so far 留空，<br/>迷雾先粗略写进 Not yet specified"]
  sddH{"这是 SDD 仓库吗？"}
  hdr["加上标签 feature:F 和头部块<br/>（phase、feature、last_action）；<br/>feature 目录建好之前，还要写<br/>粗略的 PRD 和背景"]
  hostL["SDD：wayfinder 建的每张地图和每个 brief<br/>还要带上 host 标签（见「SDD：host 标签」一节）"]
  c4["4. 把现在能说清的 brief 建成<br/>地图的子 issue；还说不清的<br/>留在 Not yet specified 里"]
  wire["第二遍：连上阻塞关系，互相引用用真实的 id；<br/>每个 research brief 都挡住一个 grilling brief；<br/>这样 brief 就分成了<br/>前沿上的和被阻塞的"]
  native{"tracker 有原生的阻塞关系吗？"}
  nat["用它原生的依赖关系"]
  body["退一步，用正文里的约定：<br/>写一行 Blocked by: NN, NN"]
  resq{"5. 刚才建了 research brief 吗？"}
  c5[["启动通用的子 agent：每个 brief 一个，<br/>告诉它加载 research 这个 skill、<br/>用 lookup 方法，并行运行"]]
  fd{"feature 目录存在吗？"}
  raw["调研结果放在地图所属 feature 的<br/>raw/research 下"]
  state["调研结果放在 docs/state/research 下"]
  concl["结论写进这个 brief 的<br/>解决评论里"]
  sddE{"这是 SDD 仓库吗？"}
  hand[["停下之前：在地图 issue 上<br/>运行 spec-ticket handoff"]]
  c6(["停止：6. 画地图是一个会话的工作；<br/>它不亲手解决任何 brief"])
  start --> c1
  c1 --> c2
  c2 --> fog
  fog -->|"否"| noMap
  fog -->|"是"| parent
  noMap --> sddA
  sddA -->|"是"| stopT
  sddA -->|"否"| stopN
  parent -->|"是"| turn
  parent -->|"否"| c3
  turn --> hdr
  c3 --> sddH
  sddH -->|"是"| hdr
  sddH -->|"否"| c4
  hdr --> hostL
  hostL --> c4
  c4 --> wire
  wire --> native
  native -->|"是"| nat
  native -->|"否"| body
  nat --> resq
  body --> resq
  resq -->|"是"| c5
  resq -->|"否"| sddE
  c5 --> fd
  fd -->|"是"| raw
  fd -->|"否"| state
  raw --> concl
  state --> concl
  concl --> sddE
  sddE -->|"是"| hand
  sddE -->|"否"| c6
  hand --> c6
```

### Work through the map：第 1 到 3 步

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：带着一张地图（URL 或编号）调用；<br/>可以指明一个 brief，也可以不指明"])
  join{"SDD 仓库：这是一个新加入这个 feature 的<br/>分支或 worktree 吗？"}
  resume[["先运行 spec-ticket resume：它读地图<br/>和最新的 Handoff 评论，<br/>并登记这个分支"]]
  recap["给出回顾（recap）"]
  w1["1. 读入地图：只看低分辨率的概览，<br/>不读每个 brief 的正文"]
  named{"2. 选 brief：<br/>用户指明了一个吗？"}
  use["就用它"]
  any{"有前沿上的 brief 吗<br/>（打开、没被阻塞、没被认领）？"}
  first["按顺序取前沿上的第一个 brief<br/>（SDD：编号最小的先做）"]
  clear{"所有 brief 都解决了，而且<br/>通往终点的路清楚了吗？"}
  toSpec(["转到：Spec Creation and<br/>Spec-Review Checkpoint"])
  sdd{"这是 SDD 仓库吗？"}
  claimS[["动手之前先认领：<br/>spec-ticket claim"]]
  claimA["动手之前先认领：把它指派给自己，<br/>这样同时在跑的会话会跳过它"]
  w3["3. 解决它，需要时放大细看：按需读取任何<br/>相关或已关闭 brief 的全文；<br/>调用 Notes 块里点名的 skill"]
  doubt{"你拿不准吗？"}
  grill[["用 research 的 interview 方法<br/>和 domain-modeling"]]
  byType["按 wayfinder:TYPE 标签写的类型解决<br/>（看标签，正文不写类型；<br/>见 Brief types 一节）"]
  toRecord(["转到：Work through the map：<br/>4. 记录结果"])
  left{"还有打开着的 brief 吗？"}
  halt(["停止：报告哪些 brief 被谁认领、<br/>被什么挡住；不做被认领或被挡住的 brief"])
  np{"有 brief 的挡路项<br/>已关成 not planned 吗？"}
  scope["把这个 brief 重新划范围（去掉那个挡路项），<br/>或者也判为 out of scope"]
  sharp{"Not yet specified 里有<br/>现在能说清楚的内容吗？"}
  fog["把能说清楚的变成新的 brief"]
  again[["再做一轮大范围的访谈，<br/>像画地图第 2 步那样"]]
  found{"访谈找出还没定的事了吗？"}
  askU(["停止：问用户接下来怎么做"])
  start --> join
  join -->|"是"| resume
  join -->|"否"| w1
  resume --> recap
  recap --> w1
  w1 --> named
  named -->|"是"| use
  named -->|"否"| any
  any -->|"是"| first
  any -->|"否"| clear
  clear -->|"是"| toSpec
  clear -->|"否"| left
  left -->|"有"| np
  np -->|"是"| scope
  np -->|"否：都被认领，<br/>或被还没做完的挡住"| halt
  scope --> any
  left -->|"没有，但路还不清楚"| sharp
  sharp -->|"是"| fog
  sharp -->|"否"| again
  again --> found
  found -->|"是：写进地图，<br/>能说清楚的变成 brief"| fog
  found -->|"否"| askU
  fog --> any
  use --> sdd
  first --> sdd
  sdd -->|"是"| claimS
  sdd -->|"否"| claimA
  claimS --> w3
  claimA --> w3
  w3 --> doubt
  doubt -->|"是"| grill
  doubt -->|"否"| byType
  grill --> toRecord
  byType --> toRecord
```

### Work through the map：4. 记录结果

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Work through the map：<br/>4. 记录结果"])
  gate{"4a. Delivery Review Gate：brief 的类型是<br/>task，而且这个 task 产出了交付物<br/>（文件、代码、文档）吗？"}
  dtype{"交付物是哪一种？"}
  hasSr{"有 spec-review 可用吗？"}
  specReview[["调用 spec-review"]]
  hasMatt{"有 matt-code-review 可用吗？"}
  matt[["调用 matt-code-review"]]
  dflt["用 Claude 默认的审查"]
  pass{"审查通过了吗？"}
  fix["修掉这些问题；再审一次"]
  post["把答案发成一条解决评论，关闭 issue，<br/>并在 Decisions so far 标题下加一行<br/>指向它的记录（SDD：resolve 操作）"]
  dir{"SDD 仓库：这是一个带方向的决策吗？"}
  sw[["它通过 spec-write 写进 decision-history、<br/>PRD 或 design；<br/>地图只放链接"]]
  to5(["转到：Work through the map：<br/>5. 更新地图"])
  start --> gate
  gate -->|"否：research、grilling 和 prototype<br/>这三类 brief 跳过这个关口"| post
  gate -->|"是"| dtype
  dtype -->|"docs/features 下的 spec 文档"| hasSr
  dtype -->|"其他 .md 文件"| dflt
  dtype -->|"代码文件"| hasMatt
  hasSr -->|"是"| specReview
  hasSr -->|"否"| dflt
  hasMatt -->|"是"| matt
  hasMatt -->|"否"| dflt
  specReview --> pass
  matt --> pass
  dflt --> pass
  pass -->|"否"| fix
  pass -->|"是"| post
  fix --> dtype
  post --> dir
  dir -->|"是"| sw
  dir -->|"否"| to5
  sw --> to5
```

### Work through the map：5. 更新地图

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Work through the map：<br/>5. 更新地图"])
  newB{"5. 这个答案带出了新的 brief 吗？"}
  add["把它们加上：先建，再连阻塞关系"]
  fog{"这个答案让哪块迷雾能说清了吗？"}
  grad["把它升级成 brief；每块升级了的迷雾<br/>都从 Not yet specified 里清掉"]
  beyond{"这个答案显示有 brief（这一个<br/>或别的）落在终点之外吗？"}
  oos["把它划到范围外，而不是解决它<br/>（见「把一个 brief 划到范围外」一节）"]
  inval{"这个决策让地图的<br/>其他部分失效了吗？"}
  upd["更新或删除那些 brief"]
  sdd1{"这是 SDD 仓库吗？"}
  phase["工作往前走了，<br/>就更新头部的 phase"]
  res{"解决的这个 brief 是 research brief 吗？"}
  more(["结束：research brief 是例外；<br/>一个会话里可以解决不止一个"])
  sdd2{"这是 SDD 仓库吗？"}
  hand[["停下之前：在地图 issue 上<br/>运行 spec-ticket handoff"]]
  stop(["停止：一个会话绝不解决<br/>超过一个 brief"])
  start --> newB
  newB -->|"是"| add
  newB -->|"否"| fog
  add --> fog
  fog -->|"是"| grad
  fog -->|"否"| beyond
  grad --> beyond
  beyond -->|"是"| oos
  beyond -->|"否"| inval
  oos --> inval
  inval -->|"是"| upd
  inval -->|"否"| sdd1
  upd --> sdd1
  sdd1 -->|"是"| phase
  sdd1 -->|"否"| res
  phase --> res
  res -->|"是"| more
  res -->|"否"| sdd2
  sdd2 -->|"是"| hand
  sdd2 -->|"否"| stop
  hand --> stop
```

### Brief types：brief 的四种类型

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：brief 得到它的类型标签，<br/>并按这个类型规定的方式解决"])
  kind{"这个 brief 需要什么？"}
  research["Research（AFK）"]
  proto["Prototype（HITL）"]
  task["Task（HITL 或 AFK）：它是去做事，<br/>而不是做决定"]
  grill["Grilling（HITL）"]
  sub[["由一个通用的子 agent 解决，告诉它<br/>加载 research 这个 skill、用 lookup 方法"]]
  concl["结论必须写进这个 brief 的解决评论；<br/>子 agent 写的文件<br/>只是佐证的细节"]
  talk["它挡住的 grilling brief 解开了：<br/>在那里和人讨论查到的东西"]
  art[["做一个便宜、粗糙、具体的东西给人回应：<br/>一份提纲、一个草稿、一个桩，或者用<br/>prototype skill 做的界面或逻辑代码"]]
  link["把原型作为附件（asset）链接上"]
  conv[["对话：用 research 的 interview 方法<br/>（depth: until you agree）和<br/>domain-modeling，一次问一个问题"]]
  alone{"agent 能独自完成吗？"}
  afk["agent 独自完成（AFK）"]
  checklist[/"交给人一份精确的清单（HITL）"/]
  rec["工作做完就算解决；答案记下<br/>做了什么，以及后面的 brief<br/>要依赖的事实"]
  hitl["HITL：只有通过现场的来回对话才算解决；<br/>agent 绝不替人<br/>说人那一边的话"]
  done(["结束：记录结果"])
  start --> kind
  kind -->|"来自当前工作目录<br/>之外的知识"| research
  kind -->|"关键问题是它该长什么样，<br/>或者该怎么表现"| proto
  kind -->|"做决定之前<br/>必须先做完的手工活"| task
  kind -->|"默认情况"| grill
  research --> sub
  sub --> concl
  concl --> talk
  talk --> done
  proto --> art
  art --> link
  link --> hitl
  grill --> conv
  conv --> hitl
  task --> alone
  alone -->|"是"| afk
  alone -->|"否"| checklist
  afk --> rec
  checklist --> rec
  rec --> done
  hitl --> done
```

### 迷雾、brief，还是范围外

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：一个决策或一项调查<br/>进入视野"])
  scope{"它在终点之外吗？"}
  oos["写进地图的 Out of scope 一节：<br/>有意排除在这次工作之外的事"]
  redrawn{"以后终点重新划定了吗？"}
  fresh(["结束：它作为一次新的工作回来，<br/>不是接着做"])
  never(["结束：它永远不会升级成 brief"])
  have{"它已经定了，或者<br/>已经是一个打开的 brief 吗？"}
  stays(["结束：不把它写进<br/>Not yet specified"])
  sharp{"你现在能把问题说精确吗<br/>（不是问：你现在能回答它吗）？"}
  brief(["结束：把它建成 brief，哪怕它被阻塞、<br/>你现在还动不了它"])
  nys["把它写进 Not yet specified，视野允许<br/>多粗或多细就写多粗多细；不要预先<br/>切成 brief 大小的块"]
  later(["结束：等前沿到了那里，一块迷雾可能<br/>升级成几个 brief，也可能一个都没有"])
  start --> scope
  scope -->|"是"| oos
  scope -->|"否"| have
  oos --> redrawn
  redrawn -->|"是"| fresh
  redrawn -->|"否"| never
  have -->|"是"| stays
  have -->|"否"| sharp
  sharp -->|"是"| brief
  sharp -->|"否"| nys
  nys --> later
```

### 把一个 brief 划到范围外

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：一个已有的 brief<br/>后来发现落在终点之外"])
  sdd{"这是 SDD 仓库吗？"}
  close["关闭它：关闭的 brief<br/>不在前沿上"]
  closeS["SDD 的 out-of-scope 操作：评论<br/>out-of-scope: WHY，并把 issue<br/>按 not planned 关闭"]
  blocks{"它阻塞着别的 brief 吗？"}
  rescope["关闭并不会解除阻塞：把每一个<br/>重新划定范围（去掉这个阻塞），<br/>或者也划到范围外"]
  line["在地图的 Out of scope 一节留一行：<br/>要点加上为什么在范围外，<br/>并链接到这个关闭的 brief"]
  done(["结束：它不进 Decisions so far"])
  start --> sdd
  sdd -->|"否"| close
  sdd -->|"是"| closeS
  close --> line
  closeS --> blocks
  blocks -->|"是"| rescope
  blocks -->|"否"| line
  rescope --> line
  line --> done
```

### Plan, don't do：只规划，不动手

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：你很想<br/>直接动手把活干了"])
  notes{"地图的 Notes 把执行<br/>也放进地图里了吗？"}
  exec(["结束：按这次工作的规定走，不按默认"])
  plan(["结束：产出决策，不产出交付物；这通常<br/>说明你已经走到地图的边缘，<br/>该交接了"])
  start --> notes
  notes -->|"是"| exec
  notes -->|"否"| plan
```

### Configuration：第一次安装时的配置

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：第一次安装"])
  next{"还有下一个接口吗（interview、<br/>lookup、prototype、tracker）？"}
  ask[/"问：For INTERFACE (PURPOSE), default is<br/>DEFAULT. Replace or keep?"/]
  ans{"回答是什么？"}
  dflt["用默认的实现"]
  method{"默认实现是 research 的一个方法吗？"}
  name["每次调用都点明方法：use the<br/>interview method、use the lookup method"]
  exists{"点名的 skill 在项目里存在吗？"}
  useN["用点名的那个 skill"]
  skip["这一类 brief 不可用"]
  rec["记进项目的 CLAUDE.local.md，<br/>wayfinder interfaces: 一行"]
  done(["结束"])
  miss["告诉用户项目里没有这个 skill"]
  start --> next
  next -->|"是"| ask
  next -->|"否"| done
  ask --> ans
  ans -->|"keep 或 default"| dflt
  ans -->|"use NAME"| exists
  ans -->|"skip"| skip
  dflt --> method
  method -->|"是"| name
  method -->|"否"| rec
  name --> rec
  exists -->|"是"| useN
  exists -->|"否"| miss
  miss -->|"同一个问题再问一次"| ask
  useN --> rec
  skip --> rec
  rec --> next
```

### SDD：什么时候建地图

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：SDD 仓库，来了一项工作"])
  decisions{"这项工作有待定的决策吗：要先做访谈、<br/>调研或原型，才知道<br/>该做什么的那种问题？"}
  ticket[["不建地图：spec-ticket 为它开一张工单"]]
  hang(["结束：进度和交接<br/>都挂在这张工单上"])
  parent{"这个 feature 已经<br/>有母工单了吗？"}
  turn["把那个 issue 变成地图（加上标签<br/>和正文），不另开一个"]
  create["开一个地图 issue"]
  keep(["结束：地图一直开着，直到 feature 结束；<br/>它的工单和交接都挂在上面"])
  start --> decisions
  decisions -->|"否：清楚的小工作"| ticket
  decisions -->|"是"| parent
  ticket --> hang
  parent -->|"是"| turn
  parent -->|"否"| create
  turn --> keep
  create --> keep
```

### SDD：暂用名

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：SDD 仓库，地图和它的 brief 上的<br/>标签 feature:F"])
  confirmed{"人确认拆法和名字了吗（和「SDD：phase」<br/>一图里 Map 之后的是同一次确认）？"}
  working(["结束：F 是暂用名；暂用名、粗略的 PRD<br/>和调研背景放在地图的<br/>Rough PRD and background 一节"])
  change(["结束：改掉标签"])
  start --> confirmed
  confirmed -->|"还没有"| working
  confirmed -->|"是"| change
```

### SDD：处理阻塞问题的 brief

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：SDD 仓库，写一个 brief"])
  ques{"这个 brief 处理的是一条标了<br/>blocking = yes 的 QUES 吗？"}
  name(["结束：brief 在正文里<br/>写上它的 QUES id"])
  none(["结束：不需要 QUES id"])
  start --> ques
  ques -->|"是"| name
  ques -->|"否"| none
```

### SDD：phase（阶段）

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：SDD 仓库；工作往前走了，<br/>就更新地图头部的 phase"])
  create["Create：定一个暂用名，<br/>收集背景"]
  map["Map：找出已知和未知，决定要不要拆分<br/>（一个人 20 小时内能搞清楚的算一个 feature，<br/>超过就拆成 peer feature 或 sub-feature）"]
  confirm{"人确认拆法和名字了吗？"}
  dir[["用 walter-worker 的 feature create 建 feature 目录，<br/>把地图的标签改成正式名"]]
  rm["从地图里去掉<br/>Rough PRD and background 一节"]
  conv["Converge：打磨 PRD、design 和<br/>decision-history（research feature：<br/>proposal、synthesis 和 judgment-log）"]
  stable{"它们稳定了吗？"}
  gates["通过关口（见「SDD：进入<br/>Downstream 之前的关口」一节）"]
  down(["结束：Downstream：写 test-plan 和 impl-plan<br/>（research feature：monitoring-plan 条目<br/>和 Verification Schedule）"])
  redo["留在 Map：按人的意见改拆法或名字，<br/>再请人确认；不建目录"]
  start --> create
  create --> map
  map --> confirm
  confirm -->|"是"| dir
  confirm -->|"否"| redo
  redo --> confirm
  dir --> rm
  rm --> conv
  conv --> stable
  stable -->|"否"| conv
  stable -->|"是"| gates
  gates --> down
```

### SDD：Frontier commands（找前沿的命令）

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：SDD 仓库，找出前沿"])
  f1[["1. gh api graphql：一次读出地图的子 issue、<br/>标签和阻塞它们的 issue；只列出打开的、带<br/>wayfinder:TYPE 标签的（工单不算）"]]
  page{"读到的数量少于<br/>子 issue 的总数吗？"}
  next["读下一页"]
  more{"还有下一个打开的 brief 吗？"}
  claimed{"2. 它有 claimed 标签吗？"}
  over{"这个认领可以接手吗：有一条更新的<br/>handed-off 评论，或者<br/>已经过了 24 小时？"}
  drop["它不在前沿上"]
  blk{"每个阻塞它的 issue 都是 CLOSED，<br/>而且 stateReason 是 COMPLETED 吗？"}
  keep["留下它"]
  np{"有阻塞它的 issue 是<br/>按 NOT_PLANNED 关闭的吗？"}
  rescope["3. 那个阻塞项是范围外，不是已解决：给这个<br/>brief 重新划定范围（gh issue edit N<br/>--remove-blocked-by BLOCKER，旧版 gh 用 GraphQL），<br/>或者也划到范围外"]
  f4["4. 取编号最小的"]
  done(["结束：这个 brief 就是下一个"])
  start --> f1
  f1 --> page
  page -->|"是"| next
  next --> page
  page -->|"否"| more
  more -->|"是"| claimed
  more -->|"否"| f4
  claimed -->|"是"| over
  claimed -->|"否"| blk
  over -->|"是"| blk
  over -->|"否"| drop
  blk -->|"是"| keep
  blk -->|"否"| np
  np -->|"是"| rescope
  np -->|"否"| drop
  drop --> more
  keep --> more
  rescope --> more
  f4 --> done
```

### SDD：tracker 操作

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：SDD 仓库，对一个 brief 做操作；<br/>每个查询都按 feature:F 和 host 过滤<br/>（见「SDD：host 标签」一节）"])
  op{"哪个操作？"}
  locC{"tracker 是 local 吗？"}
  claimG[["spec-ticket claim：加上 claimed 标签和<br/>一条 claimed-by 评论，写明分支、<br/>worktree 和时间"]]
  claimL["在这个 brief 的文件里<br/>写 Status: claimed"]
  locR{"tracker 是 local 吗？"}
  resG[["把答案发成评论，gh issue close N；<br/>重新读一遍地图正文，只在 Decisions so far<br/>标题下加一行要点；正文和评论不一致时以评论为准"]]
  resL["加一个 Answer 小节，<br/>并写 Status: resolved"]
  locO{"tracker 是 local 吗？"}
  oosG[["评论 out-of-scope: WHY，并用<br/>gh issue close N 按 not planned 关闭"]]
  oosL["写 Status: out-of-scope"]
  rule["在阻塞关系上它不算已解决：<br/>它阻塞的每个 brief 都要重新划定范围，<br/>或者也划到范围外"]
  done(["结束"])
  start --> op
  op -->|"claim"| locC
  op -->|"resolve"| locR
  op -->|"out of scope"| locO
  locC -->|"否"| claimG
  locC -->|"是"| claimL
  locR -->|"否"| resG
  locR -->|"是"| resL
  locO -->|"否"| oosG
  locO -->|"是"| oosL
  claimG --> done
  claimL --> done
  resG --> done
  resL --> done
  oosG --> rule
  oosL --> rule
  rule --> done
```

### SDD：host 标签

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：SDD 仓库，用到 host 标签 HOST（JSON 里的<br/>host_label；退回的路上是 host: 加 machine.yaml 的<br/>name:；形如 host:机器名）"])
  has{"有机器名吗？"}
  noHost(["结束：不加 host 标签，<br/>查询也不按 host 过滤"])
  what{"这时在做什么？"}
  mk[["先建好这个标签：<br/>gh label create HOST --force"]]
  put["wayfinder 建的这张地图或这个 brief<br/>也带上 HOST 这个标签"]
  own(["结束：每台机器有自己的地图"])
  list[["这次查询按 feature:F 过滤；绝不给 gh issue list<br/>传 --label HOST；在 --json 里加上 labels"]]
  more{"查到的 issue 里还有下一个吗？"}
  mine{"它的标签里有 HOST 吗？"}
  other{"它带着别的 host: 标签吗？"}
  keep["留下它"]
  drop["不要它"]
  done(["结束：留下的就是查询的结果"])
  start --> has
  has -->|"有"| what
  has -->|"没有"| noHost
  what -->|"建一张地图或一个 brief"| mk
  what -->|"做一次查询"| list
  mk --> put
  put --> own
  list --> more
  more -->|"是"| mine
  more -->|"否"| done
  mine -->|"是"| keep
  mine -->|"否"| other
  other -->|"否：它是有 host 标签<br/>之前建的"| keep
  other -->|"是"| drop
  keep --> more
  drop --> more
```

### SDD：handoff、resume 和 recap

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：SDD 仓库"])
  what{"发生了什么？"}
  hand[["在地图 issue 上运行 spec-ticket handoff"]]
  resume[["先运行 spec-ticket resume：它读地图<br/>和最新的 Handoff 评论，<br/>并登记这个分支"]]
  read["读地图 issue、它最新的 handoff<br/>评论和已提交的文档"]
  recap["给出回顾（recap）：做了什么、现在到哪里、<br/>还剩什么、建议的下一步（按阶段表<br/>点名下一个 skill）；回顾不提交"]
  done(["结束"])
  start --> what
  what -->|"你要停下了，<br/>或者有 PR 合并了"| hand
  what -->|"一个新的分支或 worktree<br/>加入这个 feature"| resume
  what -->|"用户问起，或者<br/>一次对话接着进行"| read
  hand --> done
  resume --> recap
  read --> recap
  recap --> done
```

### Spec Creation and Spec-Review Checkpoint：写 spec，过 spec-review 检查点

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：所有 brief 都解决了（SDD：或按范围外<br/>关闭，而且它们阻塞的每个 brief 都已重新<br/>划定范围或划到范围外），地图走完了"])
  topic{"这是一个 research 题目吗？"}
  ingest[["spec-ingest 把所有 brief 的结论分拣成<br/>prd、design、decision-history、<br/>impl-plan 和 test-plan 的条目"]]
  ingestR[["spec-ingest 把所有 brief 的结论分拣成<br/>proposal、synthesis、judgment-log、<br/>monitoring-plan 和 verification 的条目"]]
  write[["它把这些交给 spec-write，<br/>由 spec-write 写出 docs/features/F"]]
  review[["spec-review 检查点：spec、所有已关闭的 brief、<br/>CONTEXT.md 和 ADR；一致、完整、<br/>没有矛盾；路径、INDEX.md、命名"]]
  pass{"审查通过了吗？"}
  fix["改文档，再审一次"]
  sdd{"这是 SDD 仓库吗？"}
  toGates(["转到：SDD：进入 Downstream 之前的关口"])
  ticket[["spec-ticket：每个 feature 一张母工单，<br/>每个 IMPL 条目一张工单"]]
  build(["结束：implement 按工单来构建，<br/>写代码转给 auto-tdd"])
  start --> topic
  topic -->|"否"| ingest
  topic -->|"是"| ingestR
  ingest --> write
  ingestR --> write
  write --> review
  review --> pass
  pass -->|"否"| fix
  pass -->|"是"| sdd
  fix --> review
  sdd -->|"是"| toGates
  sdd -->|"否"| ticket
  ticket --> build
```

### SDD：进入 Downstream 之前的关口

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：SDD 仓库，进入 Downstream（impl-plan、<br/>test-plan、spec-ticket）之前；research feature<br/>看 synthesis、proposal 和 judgment-log"])
  ques{"feature 的 design 里 Open Questions 表中，<br/>还有标了 blocking = yes 的 QUES<br/>没有关掉吗？"}
  stop(["停止：不要开始 Downstream"])
  design{"design 列出了它依赖的决策和还没定的事，<br/>并写明了需要的<br/>接口和边界吗？"}
  prd{"PRD 写明了限制、偏好、时间、资源和工具吗<br/>（不适用的写 not apply，<br/>绝不留空）？"}
  ask[/"向用户要缺的那一项"/]
  sw[["先让 spec-write 把它补上"]]
  both{"design 和 decision-history 都存在吗？"}
  ticket[["Downstream 可以开始：spec-ticket 为每个<br/>feature 建一张母工单，为每个<br/>IMPL 条目建一张工单"]]
  done(["结束"])
  addD[["不开始 Downstream，留在 Converge：<br/>先让 spec-write 把 design 补齐"]]
  addB[["不开始 Downstream：先让 spec-write<br/>写出缺的那一篇"]]
  start --> ques
  ques -->|"是"| stop
  ques -->|"否"| design
  design -->|"是"| prd
  design -->|"否"| addD
  addD --> ques
  prd -->|"否"| ask
  prd -->|"是"| both
  ask --> sw
  sw --> prd
  both -->|"是"| ticket
  both -->|"否"| addB
  addB --> ques
  ticket --> done
```

### SDD：提交之前的审查关口

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：SDD 仓库，要提交或推送<br/>一个对已提交文档的改动"])
  site[["提交之前重建这一个站点：<br/>python3 tools/build_sdd_site.py，<br/>别的仓库按 spec-publish 说的做"]]
  only{"这次提交只改了<br/>任务状态和测试结果吗？"}
  ask[/"问用户要不要先运行 spec-review"/]
  ans{"用户说要吗？"}
  run[["运行 spec-review"]]
  lineR["在提交信息里写一行<br/>Spec-Review: 加上审查报告的路径"]
  lineS["在提交信息里写一行<br/>Spec-Review: skipped by user；<br/>绝不悄悄跳过"]
  tracker["再加一行 Tracker:，写明地图 issue 或工单；<br/>用本地 tracker 时写 Tracker: local:路径"]
  commit["提交"]
  stopped{"装了 SDD git hook 的仓库：提交<br/>因为缺一行而被拦下了吗？"}
  bypass{"用户说要绕过吗？"}
  noVerify[["git commit --no-verify"]]
  after(["结束：合并之后，spec-publish 把站点部署到<br/>localhost，不是 GitHub Pages；在地图 issue 上<br/>运行 spec-ticket handoff"])
  addL{"缺的是哪一行？"}
  start --> site
  site --> only
  only -->|"是：既不用问，也不用加<br/>Spec-Review 一行；Tracker 一行照样要"| tracker
  only -->|"否"| ask
  ask --> ans
  ans -->|"是"| run
  ans -->|"否"| lineS
  run --> lineR
  lineR --> tracker
  lineS --> tracker
  tracker --> commit
  commit --> stopped
  stopped -->|"否"| after
  stopped -->|"是"| bypass
  bypass -->|"是"| noVerify
  bypass -->|"否"| addL
  addL -->|"Spec-Review"| ask
  addL -->|"Tracker"| tracker
  noVerify --> after
```

## Testing Decisions

`import-skills/wayfinder/` 下只有 SKILL.md 和原作者的 LICENSE，没有自动测试或评测集。
导入时写过 12 条检查用例，覆盖 frontmatter、出处、术语、接口、审查关口和冒烟测试（commit 0f3ede7 的 test plan）。
这些用例是否逐条跑过，git 里没有记录，属于 UNKNOWN。
SDD 的 [TST-J](../../../../spec-driven-development/test-plan/spec-driven-development-test-plan.md) 计划比较追问时加不加 wayfinder 的效果。

## Out of Scope

不执行（DSGN-A）；不写 spec（spec-ingest、spec-write）；不开执行工单（spec-ticket）；不写代码（implement）。
一个会话能做完的工作、需求已完整且有工单的工作，都不用本 skill（`when_not_to_use` 字段）。

## Further Notes

需求见 [PRD](../prd/wayfinder-prd.md)，决策见 [decision-history](../decision-history/wayfinder-decision-history.md)。
导入 spec、实现计划和测试计划已在 c44e983 删除，可用 `git show 0f3ede7` 查看。
用户后来真用过它：2026-08-25 规划一份硬件产品的 PRD 和交付合同（会话 09bbe239），2026-09-13 问"当前做到哪里了"（fbb18112）。
2026-09-25 用户发现已安装的 skill 里"wayfinder 有两个"，随后要求给 install.sh 加清理旧目录的 prune（631b8662）。

## Alternatives Considered

原样导入 matt 的 wayfinder：被否决，改写了术语、接口和关口（ARD-J）。
把术语整体换成《绝命毒师》的词：被否决（ARD-F、ARD-K）。
依赖写死为 matt 的 skill：被否决，改为可替换接口（ARD-H）。
spec 写完直接拆工单：被否决，中间加 spec-review 关口（ARD-E）。

## Drawbacks

tracker 的说法曾经不统一：接口表默认 GitHub Issues，没配置时又默认 `.scratch/` 下的本地 markdown，审查关口图和实体关系却写 Jira，见 QUES-B（2026-12-07 已定）。现在 SKILL.md 不写 Jira，本地文件在 `~/.ww/tracker/<f>/`（2026-12-16 起）。
SKILL.md 引用的 /grilling 曾找不到；2026-11-24 补导到 `skills/grilling/`；2026-12-12 它并入 research 的访谈方法，这个目录已删除（ARD-M，commit a2021172），见 QUES-D。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| 引用的 skill 改了名：本仓库的 doc-review 已改名 spec-review（c44e983） | 688cace 已改用新名；见 QUES-D |
| 安装时的接口选择没处保存，下次调用读不到 | 记在项目的 `CLAUDE.local.md`（QUES-C） |
| 多个会话同时编辑 tracker，抢同一个 brief | 开工前先 claim，指派即占用（DSGN-C） |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 定终点（讨论 PRD）要不要做成地图上的第一个 brief（PRD-D）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不做成 brief，维持画地图的第 1 步 | cicidi | no |
| QUES-B | 默认 tracker 是 GitHub Issues、本地 `.scratch/` 还是 Jira？ | 已定：读 `tracker:` 一行，SDD 用私有仓库 `cicidi/agent-job-tracker`，读写交给 spec-ticket（spec-driven-development 的 ARD-CT）；2026-12-16 起先运行 `ww tracker resolve`，它失败才读这一行（pipeline design 的 PIPE-H-A） | cicidi | no |
| QUES-C | 安装时的四个接口选择记在哪里（PRD-E）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：记在项目的 `CLAUDE.local.md`，一行 `wayfinder interfaces:`；已有这一行就不再问 | cicidi | no |
| QUES-D | /grilling 和 doc-review 现在分别指哪个 skill？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：/grilling 指 research 的访谈方法，doc-review 指 spec-review | cicidi | no |
| QUES-E | spec 的 issue 该由 to-spec 还是 to-tickets 建（PRD-G）？ | 已定：spec 是文档，不建 issue；没有地图的 feature 由 spec-ticket 建一张母工单（ARD-L，spec-driven-development 的 ARD-DC） | cicidi | no |
| QUES-F | 完整生命周期示例要不要放进 SKILL.md（PRD-I）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不放，SKILL.md 已经够长 | cicidi | no |
| QUES-G | SDD 里没有地图的小任务，wayfinder 的进度规则（回顾、提交前问审查）还管不管？`import-skills/wayfinder/SKILL.md:4-6` 的 description 写 "for every spec task that has open decisions: it keeps the progress map in the tracker and asks before commit whether to run spec-review"；`:24-25` 的 when_to_use 写 "In an SDD repo, also when the user resumes a conversation, asks for progress or a recap, or is about to commit docs"，不分有没有地图；`:258-259` 的回顾只写 "read the map issue, its latest handoff comment and the committed docs"，没有地图时读什么没有写。 | 已定（agent 按用户 2026-12-25「别再问我了」定）：都管：有没有地图都给回顾、提交前都问审查；没有地图时读总 issue（母工单） | cicidi | no |
| QUES-H | 不是 SDD 的仓库配了 tracker，但仓库里没有写着「Wayfinding operations」一节的说明文档时，地图和 brief 的操作照什么做？ | 已定：用户 2026-12-25（会话 3614a260）：「GitHub 就照已有的做法，别的系统停下问我」；见 DSGN-F | cicidi | no |
| QUES-I | 第一次安装时用户答「use <name>」，但项目里没有这个 skill，怎么办？ | 已定：用户 2026-12-25（会话 3614a260）：「告诉我没有这个 skill，再问一次」；见 DSGN-F | cicidi | no |
| QUES-J | 没有打开着的 brief、路还不清楚，Not yet specified 里又没有能说清楚的内容，怎么办？ | 已定：用户 2026-12-25（会话 3614a260）：「再做一轮大范围的访谈」；见 DSGN-H | cicidi | no |

## Reversibility

所有改动都落在 git 跟踪的 `import-skills/wayfinder/SKILL.md`，用 `git revert` 即可撤回；matt 的原版见 `source_url`。
已安装的副本要更新安装才同步（skill-factory 的 [DSGN-AA](../../../design/skill-factory-design-verify-upgrade.md)）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：按 SKILL.md 写出 wayfinder 的 design，引用 PRD-A 到 PRD-L |
| — | 2026-11-24 | QUES-D 有答案：`/grilling` 已补导；doc-review 已在 688cace 改为 spec-review |
| — | 2026-11-24 | 正文里的 doc-review 改为 spec-review，跟上 688cace |
| — | 2026-11-24 | 流水线、DSGN-K、DSGN-L、范围外改指 spec-ingest / spec-ticket；QUES-E 已定（ARD-L） |
| — | 2026-11-24 | DSGN-F：interview 默认改为 grilling 加 domain-modeling（grill-with-docs 的 ARD-H） |
| — | 2026-12-07 | QUES-B 已定；SDD 的地图放私有 tracker，有要定的事才建，claim 改用标签和评论（spec-driven-development 的 ARD-CT） |
| — | 2026-12-12 | DSGN-D、DSGN-F、DSGN-G、QUES-D：interview 改用 research 的访谈方法，investigate 接口改名 lookup，调研结果写到 feature 的 `raw/research/`（ARD-M） |
| — | 2026-12-12 | spec-review 后：开头注明 SKILL.md 何时跟上；DSGN-G 加一句，调研结论必须写进 brief 的解决评论 |
| — | 2026-12-14 | 有地图的 feature 不再开母工单（spec-driven-development 的 ARD-DC） |
| — | 2026-12-14 | 源文件搬到 `import-skills/`，加原作者的 LICENSE（skill-factory 的 ARD-G） |
| — | 2026-12-16 | SKILL.md：tracker 先问 `coworker tracker resolve`；地图和 brief 带 `host:` 标签并按它过滤；本地布局从 `.scratch/` 搬到 `~/.coworker/tracker/<f>/`；仓库内路径改写成 `${CLAUDE_PLUGIN_ROOT}/...`（walter-worker install-and-uninstall 的 DSGN-A、DSGN-E） |
| — | 2026-12-25 | 回退一节：副本靠更新安装同步，不再是重跑 `install.sh`（walter-worker 的 install-and-uninstall） |
| — | 2026-12-25 | 新增 Flow 一节，画出每一步和每个分支；改 skill 先改 spec |
| — | 2026-12-25 | Flow 一节按新的 SKILL.md 重画：tracker 先问 `coworker tracker resolve`，本地目录改到 `~/.coworker/tracker`，加 host 标签一图 |
| — | 2026-12-25 | tracker #94：SKILL.md 第 67 行跟上「The tracker」一段，SDD 的 tracker 先问 `coworker tracker resolve`（49686d9b 只改了后一处；pipeline design 的 PIPE-H-A）；QUES-B 的答案补上这一句 |
| — | 2026-12-25 | tracker #94：退回 `tracker:` 一行时，host 标签取 `~/.coworker/machine.yaml` 的 `name:`，没有机器名就不加也不过滤（pipeline design 的 PIPE-H-B）；Flow「地图放在哪里」「SDD：host 标签」两图和 SKILL.md 补上 |
| — | 2026-12-25 | tracker #94：改标签和建 feature 目录是同一次确认，人确认的是拆法和名字（pipeline design 的 PIPE-D 第 5 步）；Flow「SDD：暂用名」「SDD：phase」两图和 SKILL.md 的 phase 一条写明 |
| — | 2026-12-25 | tracker #94：「有要定的事才建地图」是现行规则（spec-driven-development 的 ARD-CT；4d23576d 已改掉旧句）。SKILL.md 剩下一句「a map exists only while there are decisions to make」和 ARD-DC 的「开到 feature 结束」（024e8b67）相反，已改；新增 QUES-G |
| — | 2026-12-25 | tracker #94：只改任务状态和测试结果的提交只免 `Spec-Review:` 的询问和那一行，`Tracker:` 一行照样要（spec-driven-development 的 ARD-DE）；SKILL.md 的 Review gate 一条和 Flow「SDD：提交之前的审查关口」的分支写明 |
| — | 2026-12-25 | Flow 补上 4 个「没有写」的分支，另一个（第 1 到 3 步）补了一半（tracker #94）。依据：第 1 到 3 步按前沿的定义、Frontier commands 第 3 步，和用户 2026-12-25（会话 3614a260）说 ticket 主要是为了防止 AI 在「dependency 还没有好的情况下」强行去做；phase 按 PIPE-D 第 5 步；Downstream 两处按 PIPE-E，补完回到阻塞问题那一关；提交按 PIPE-A-D。写成规则的是 agent |
| — | 2026-12-25 | 新增 QUES-H、QUES-I、QUES-J：还没有写、要用户定的三个分支 |
| — | 2026-12-25 | QUES-I 已定：点名的 skill 不存在就说明并再问一次；DSGN-F 和 Flow 照改 |
| — | 2026-12-25 | QUES-J 已定：说不出下一个决定时再做一轮大范围的访谈；DSGN-H 和 Flow 照改 |
| — | 2026-12-25 | QUES-H 已定：仓库没有写明地图操作时，GitHub 照已有做法，别的系统停下问用户；DSGN-F 和 Flow 照改 |
| — | 2026-12-25 | QUES-A、C、D、F、G 由 agent 定下：接口选择记在 `CLAUDE.local.md`；没有地图的小任务也给回顾、也问审查；阻塞问题检查也读子 feature 的清单 |
| — | 2026-12-25 | DSGN-L 和 Flow：流水线最后一步改成 implement，它把写代码转给 auto-tdd（agent 定，downstream-delivery 的 QUES-A） |
| — | 2026-12-26 | DSGN-L 的出处改指 skill-factory design 的 QUES-M（ARD-M） |
| — | 2026-12-26 | DSGN-F、DSGN-H 引用新的 PRD-M、PRD-N、PRD-O |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-27 | DSGN-C 和 Flow：前沿只看 brief，不把挂在地图下的工单当成 brief；本地地图保留先写进去的交接；DSGN-F 写明 SDD 仓库用哪个 tracker |
| 0.3.0 | 2026-12-27 | DSGN-D、G、H 和 Flow：调研结论要和人讨论、按标签认类型、用真实 id 引用、结论写在指定标题下（ARD-N） |
| 0.3.1 | 2026-12-27 | DSGN-D 和 Flow：查资料的是通用的子 agent，由它加载 research（ARD-O） |
| 0.3.2 | 2026-12-27 | 回退一节：副本怎么同步只留一句，规则引用 skill-factory 的 DSGN-AA（SDD 的 ARD-EF） |
| 0.3.3 | 2026-12-27 | DSGN-C：SDD 里认领的写法不再抄，改成引用 SDD 的 PIPE-H-D；DSGN-F：SDD 仓库用哪个 tracker 注明出处 PIPE-H-A（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.4.0 | 2026-12-27 | 订正 DSGN-I、DSGN-G、Drawbacks、Implementation Decisions：说法和出处、现在的实现对齐 |
| 0.5.0 | 2026-12-27 | 图：旧版 `gh` 去掉阻塞关系的办法，别的仓库怎么重建站点；查询 brief 的命令能一页页读完；正文不再写死 tracker 仓库（skill-factory 的 DSGN-B） |
| 0.6.0 | 2026-12-27 | Flow 五个节点：拆分标准、用 feature create 建目录、改地图正文前先重读、回顾里按阶段表点名下一个 skill、本地 tracker 的 `Tracker:` 一行。这些规则原来只在 SDD 的 pipeline design 里，现在 skill 里也写（skill-factory 的 ARD-S） |
| 0.7.0 | 2026-12-27 | 命令和文件夹改用现在的名字 `ww`、`~/.ww`（walter-worker 的 ARD-Q） |
| 0.8.0 | 2026-12-28 | DSGN-C：指出这些操作现在有命令（spec-ticket 的 ARD-Y）。按例外做（ARD-ED；这次改动是用户要求的） |
