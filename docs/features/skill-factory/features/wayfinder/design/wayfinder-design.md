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
- 作为开发者，我不想用默认的某个 skill 时，在地图的 Notes 里写明换成哪一个。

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
建地图和 brief、找前沿、认领、记录答案、划到范围外，都用 spec-ticket 的命令做，见它的 [DSGN-P](../../spec-ticket/design/spec-ticket-design.md)。本 skill 装在另一个 plugin 里，那里没有 `tools/`，所以先加载 spec-ticket，由它给出脚本的路径；脚本拒绝或不能运行时，也照 spec-ticket 写的做。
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

**DSGN-F 默认用哪个 skill，怎么换。** 访谈用 research 的访谈方法加 domain-modeling，查资料用 research 的 lookup 方法，做原型用 prototype（PRD-E、ARD-M）。
要换掉其中一个，用户在地图的 Notes 里写明换成哪个 skill。写的 skill 不存在时，告诉用户没有这个 skill，再问一次，不自己改用默认的（PRD-N；用户 2026-12-25 定，原 QUES-I）。
原来有一套安装时的设置：四个接口各问一句，回答记在 `CLAUDE.local.md` 的 `wayfinder interfaces:` 一行。2026-12-28 删掉了，因为在本机没有找到用过它的项目，而它占了约 270 个英文词（agent 按建议做的，等用户确认，见 QUES-K）。
tracker 用哪个，由 spec-ticket 的命令决定（SDD pipeline design 的 [PIPE-H-A](../../../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md#pipe-h-a--tracker-放在哪里)）。
不是 SDD 的仓库，先看它自己的说明文档有没有写地图操作；没有写时，GitHub 和本地文件也用同一个命令，带上 `--feature <这次工作的短名字>`，别的系统停下问用户（PRD-O；用户 2026-12-25 定，原 QUES-H）。
原来在这种 GitHub 仓库里认领是指派给自己，现在和 SDD 一样由命令写评论（agent 2026-12-28 改的，为了只有一种做法）。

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

**DSGN-J 文档能直接上网站。** 会话里建或移的文档都由 spec-write 写，路径、文件名、INDEX.md 和网页照它的规则（PRD-H）。合并以后用 spec-publish 部署。

**DSGN-K spec 和文档审查关口。** 地图走完后先跑 spec-ingest，把所有 brief 的结论分拣好，交给 spec-write 写进 `docs/features/<f>/`（ARD-L）。
接着 spec-review 审 spec、所有已关闭的 brief、CONTEXT.md 和 ADR，查一致、完整、无矛盾。
通过后才能跑 spec-ticket。数量关系是 N 个 brief 合成 1 份 spec，再开 M 张执行工单，挂在地图下；没有地图时才另开 1 张母工单（PRD-G、ARD-L，spec-driven-development 的 ARD-DC）。

**DSGN-L 流水线。** 顺序是 wayfinder（决定）、spec-ingest（分拣）、spec-write（写）、spec-review（核对）、spec-ticket（开工单）、implement（实现，写代码这一步它转给 auto-tdd）（PRD-L、ARD-L；最后一步由 agent 改，skill-factory design 的 QUES-M）。

**DSGN-M 出处。** frontmatter 写 `source_author: mattpocock` 和指向原文件的 `source_url`（PRD-A）。

**DSGN-N 只写在导入 spec 里的需求。** 完整生命周期示例只在导入 spec 第 8 节，SKILL.md 没有（PRD-I），见 QUES-F。
"先写测试计划，再写实现计划"只约束当时的导入工作，不是 skill 的行为（PRD-K）。
"定终点是第一个 challenge"写成了画地图的一步，不是一个 brief（PRD-D），见 QUES-A。

**DSGN-O SDD 一节写什么。** SKILL.md 的 SDD progress record 一节只留下命令代替不了的事：什么时候建地图、每个 phase 是什么意思（Map 里先访谈用户，查资料的 skill 只能帮忙，不能代替访谈）、怎么拆 feature、进入 Downstream 之前判断什么、提交之前问什么。
建地图、建 brief、认领、关闭这些步骤只写命令的名字。命令没有做的三件事由模型手工做：改地图正文里的 `phase`、迷雾和背景；名字确认以后改标签；给两个已有的 brief 补一条阻塞关系。后两件用 `gh`，要写明 tracker 的仓库，因为它通常不是代码所在的仓库。补阻塞关系的参数要 gh 2.94.0 以上，更旧的改发 GitHub 的 mutation `addBlockedBy`。SKILL.md 只用一句话说这件事，并写明最低版本（spec-ticket 的 DSGN-I）。
刚画好的地图在 Map；feature 目录建好以后才进入 Converge，决定从这时起写进 spec，在这之前留在它的 brief 里。建目录用 `ww feature create`，没有 walter-worker、或者它已经认识这个名字时用 `mkdir -p`，因为那时它不建文件夹（agent 2026-12-28 核对过）。
进入 Downstream 之前运行 `run_spec_checks.py --ready`（SDD 的 spec-checks 写了它查什么）；它查阻塞的问题、缺的文档和 PRD 的五项；只有以 `ready` 开头的行才拦住 Downstream，写成 UNKNOWN 的项不拦，没问过用户的才去问。design 够不够开始实现仍由模型判断。
提交说明要带哪几行，由 git hook 检查并说明写法；要不要审查必须问用户。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 2026-12-28 的 `import-skills/wayfinder/SKILL.md` 画成。「脚本」指 spec-ticket 的 `tools/sdd_tracker.py`，它里面的步骤画在 spec-ticket design 的 [Flow](../../spec-ticket/design/spec-ticket-design.md#flow) 里。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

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
  doc{"仓库里有一份 tracker 文档，里面有<br/>Wayfinding operations 这一节吗？"}
  consult(["结束：查这份文档，看这个仓库<br/>怎么表达这些操作"])
  load[["加载 spec-ticket，用它给出的脚本；<br/>不是 SDD 的仓库带上 --feature，<br/>写这次工作的短名字"]]
  which{"脚本找到的 tracker 是哪一种？"}
  gh(["结束：GitHub 上那个仓库的 issue"])
  local(["结束：本地文件，在仓库外的 ~/.ww/tracker/F 下，<br/>绝不提交；没有配置 tracker 时也是这一种。<br/>map.md 里已有的交接都留着"])
  askT(["停止：告诉用户没有写这个系统的<br/>做法，问用户怎么办"])
  no(["停止：照 spec-ticket 写的，告诉用户；<br/>不在 tracker 上手工写"])
  start --> sdd
  sdd -->|"是"| load
  sdd -->|"否"| doc
  doc -->|"是"| consult
  doc -->|"否"| load
  load --> which
  which -->|"GitHub"| gh
  which -->|"本地文件"| local
  which -->|"别的系统"| askT
  which -->|"脚本不在，<br/>或者不能运行"| no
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
  turn["脚本把那个 issue 变成地图，<br/>不另开一个"]
  c3[["3. 建地图：脚本 add，类型是 map。正文填好<br/>Destination 和 Notes，Decisions so far 留空，<br/>迷雾先粗略写进 Not yet specified"]]
  sddH{"这是 SDD 仓库吗？"}
  hdr["正文开头有头部块（phase、feature、<br/>last_action），缺了脚本会拒绝；<br/>feature 目录建好之前，还要写<br/>粗略的 PRD 和背景"]
  hostL["每张地图和每个 brief 的标签<br/>由脚本加（见「标签」一节）"]
  c4[["4. 把现在能说清的 brief 建成地图的子 issue：<br/>脚本 add，类型是 research、prototype、<br/>grilling 或 task；还说不清的<br/>留在 Not yet specified 里"]]
  wire["第二遍：连上阻塞关系，互相引用用真实的 id<br/>（用脚本时先建挡路的，再用 --blocked-by）；<br/>每个 research brief 都挡住一个 grilling brief；<br/>这样 brief 就分成了<br/>前沿上的和被阻塞的"]
  native{"tracker 有原生的阻塞关系吗？"}
  nat["用它原生的依赖关系"]
  body["退一步，用正文里的约定：<br/>写一行 Blocked by: NN, NN"]
  resq{"5. 刚才建了 research brief 吗？"}
  c5[["用脚本时，本会话先认领每个 research brief；<br/>再启动通用的子 agent：每个 brief 一个，<br/>告诉它加载 research 这个 skill、<br/>用 lookup 方法，并行运行"]]
  fd{"feature 目录存在吗？"}
  raw["调研结果放在地图所属 feature 的<br/>raw/research 下"]
  state["调研结果放在 docs/state/research 下"]
  concl["结论写进这个 brief 的解决评论里<br/>（用脚本时由本会话运行 done，<br/>因为子 agent 不认识 tracker）"]
  sddE{"这是 SDD 仓库吗？"}
  hand[["停下之前：在地图 issue 上<br/>运行 spec-ticket handoff"]]
  c6(["停止：6. 画地图是一个会话的工作；<br/>它不亲手解决任何 brief"])
  start --> c1
  c1 --> c2
  c2 --> fog
  fog -->|"否"| noMap
  fog -->|"是"| c3
  noMap --> sddA
  sddA -->|"是"| stopT
  sddA -->|"否"| stopN
  c3 --> sddH
  sddH -->|"是"| parent
  parent -->|"是"| turn
  parent -->|"否"| hdr
  turn --> hdr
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
  resume[["先运行 spec-ticket resume，带上 --goal：<br/>它读地图和最新的交接，<br/>并登记这个分支"]]
  recap["给出回顾（recap）"]
  w1["1. 读入地图：只看低分辨率的概览，<br/>不读每个 brief 的正文"]
  named{"2. 选 brief：<br/>用户指明了一个吗？"}
  use["就用它"]
  any{"脚本 next MAP：有前沿上的 brief 吗<br/>（打开、没被阻塞、没被认领）？"}
  first["取脚本列在「能做的」里的第一个 brief"]
  clear{"所有 brief 都解决了，而且<br/>通往终点的路清楚了吗？"}
  toSpec(["转到：Spec Creation and<br/>Spec-Review Checkpoint"])
  sdd{"用的是 spec-ticket 的脚本吗<br/>（见「地图放在哪里」）？"}
  claimS[["动手之前先认领：脚本 claim N；<br/>它拒绝就不做这一个"]]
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
  post["把答案发成一条解决评论，关闭 issue，<br/>并在 Decisions so far 标题下加一行<br/>指向它的记录（用脚本时：done N，<br/>带上 --answer-file 和 --gist）"]
  dir{"SDD 仓库：这是一个带方向的决策，<br/>而且 feature 目录已经有了吗？"}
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
  dir -->|"否（目录还没有时，决定留在 brief 里，<br/>最后由 spec-ingest 分拣）"| to5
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
  sdd{"用的是 spec-ticket 的脚本吗？"}
  close["关闭它：关闭的 brief<br/>不在前沿上"]
  closeS[["脚本 done N --out-of-scope WHY：按 not planned<br/>关闭，给地图加上那一行，<br/>说出它挡着哪几个"]]
  blocks{"它阻塞着别的 brief 吗？"}
  rescope["关闭并不会解除阻塞：把每一个<br/>重新划定范围（去掉这个阻塞），<br/>或者也划到范围外"]
  line["地图的 Out of scope 一节有一行：<br/>要点加上为什么在范围外，<br/>并链接到这个关闭的 brief"]
  done(["结束：它不进 Decisions so far"])
  start --> sdd
  sdd -->|"否"| close
  sdd -->|"是"| closeS
  close --> blocks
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

### 换掉一个默认的 skill

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：要用到访谈、查资料<br/>或做原型的 skill"])
  notes{"地图的 Notes 里写了<br/>换成哪个 skill 吗？"}
  dflt["用默认的：research 的访谈方法加 domain-modeling、<br/>research 的 lookup 方法、prototype"]
  method["调用 research 时点明方法，<br/>它就不再判断目的"]
  exists{"写的 skill 存在吗？"}
  useN(["结束：用写的那个 skill"])
  miss[/"告诉用户没有这个 skill，再问一次；<br/>绝不自己改用默认的"/]
  done(["结束：用默认的"])
  start --> notes
  notes -->|"没有"| dflt
  notes -->|"写了"| exists
  dflt --> method
  method --> done
  exists -->|"是"| useN
  exists -->|"否"| miss
  miss --> notes
```

### SDD：什么时候建地图

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：SDD 仓库，来了一项工作"])
  decisions{"这项工作有待定的决策吗：要先做访谈、<br/>调研或原型，才知道<br/>该做什么的那种问题？"}
  ticket[["不建地图：spec-ticket 的 add<br/>为它开一张工单"]]
  hang(["结束：进度和交接<br/>都挂在这张工单上"])
  parent{"这个 feature 已经<br/>有母工单了吗？"}
  turn[["脚本 add，类型是 map：把那个 issue<br/>变成地图，不另开一个"]]
  create[["脚本 add，类型是 map：<br/>开一个地图 issue"]]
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
  change(["结束：把标签 feature:暂用名 改成正式名：<br/>gh label edit（脚本没有这个命令）；<br/>本地 tracker 改文件夹的名字"])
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
  map["Map：先访谈用户，别的 skill 不能代替访谈；<br/>找出已知和未知，决定要不要拆分<br/>（一个人 20 小时内能搞清楚的算一个 feature，<br/>超过就拆成 peer feature 或 sub-feature）"]
  confirm{"人确认拆法和名字了吗？"}
  dir[["用 ww feature create 建 feature 目录（没有 ww，<br/>或者它已经认识这个名字时用 mkdir -p），<br/>用 ww feature activate 激活它，<br/>把地图的标签改成正式名"]]
  rm["从地图里去掉<br/>Rough PRD and background 一节"]
  conv["Converge：打磨 PRD、design 和<br/>decision-history（research feature：<br/>proposal、synthesis 和 judgment-log）"]
  stable{"它们稳定了吗？"}
  gates["通过关口（见「SDD：进入<br/>Downstream 之前的关口」一节）"]
  down(["结束：Downstream：写 test-plan 和 impl-plan<br/>（research feature：monitoring-plan 条目<br/>和 Verification Schedule），再开工单和实现"])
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

### 找前沿

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：找出前沿"])
  f1[["脚本 next MAP：一页页读完地图的子 issue，<br/>只看打开的、带 wayfinder:TYPE<br/>标签的（工单不算）"]]
  found{"有打开的 brief 吗？"}
  none(["结束：它说没有打开的 brief"])
  more{"还有下一个打开的 brief 吗？"}
  claimed{"它有有效的认领吗：不到 24 小时，<br/>之后没有 handed-off？"}
  blk{"每个阻塞它的 issue 都按<br/>completed 关闭了吗？"}
  keep["列在「能做的」里"]
  wait["列在「在等」里，写明被谁认领、<br/>在等哪一个"]
  np{"有阻塞它的 issue 是<br/>按 not planned 关闭的吗？"}
  rescope["那个阻塞项是范围外，不是已解决：<br/>给这个 brief 重新划定范围，用脚本打印的办法<br/>去掉那个阻塞项，或者也划到范围外"]
  f4(["结束：取「能做的」里的第一个"])
  start --> f1
  f1 --> found
  found -->|"没有"| none
  found -->|"有"| more
  more -->|"是"| claimed
  more -->|"否"| f4
  claimed -->|"有"| wait
  claimed -->|"没有"| blk
  blk -->|"是"| keep
  blk -->|"否"| np
  np -->|"是"| rescope
  np -->|"否"| wait
  wait --> more
  keep --> more
  rescope --> more
```

### 对地图和 brief 的操作

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：对地图或一个 brief 做操作"])
  op{"哪个操作？"}
  addM[["脚本 add，类型是 map"]]
  addB[["脚本 add，类型是 research、prototype、<br/>grilling 或 task；要等别的 brief<br/>时加 --blocked-by"]]
  cl[["脚本 claim N：写 claimed 标签和<br/>claimed-by: 评论（本地写在文件头）"]]
  res[["脚本 done N --answer-file FILE --gist LINE：<br/>写下答案，关闭，在 Decisions so far<br/>标题下加一行"]]
  oos[["脚本 done N --out-of-scope WHY：<br/>按 not planned 关闭，在 Out of scope<br/>标题下加一行"]]
  rule["在阻塞关系上它不算已解决：<br/>脚本说出的每个 brief 都要重新划定范围，<br/>或者也划到范围外"]
  hand["脚本没有的：改地图正文的 phase、迷雾和背景，<br/>给两个已有的 brief 补阻塞关系（gh 命令带上<br/>--repo 和 tracker 的仓库；早于 2.94.0 的<br/>gh 用 gh api graphql）。手工改：<br/>改之前重新读一遍正文，只改那几行；<br/>正文和评论不一致时以评论为准"]
  refuse{"脚本拒绝了吗？"}
  why["照它说的修；不用 gh 绕过去"]
  done(["结束"])
  start --> op
  op -->|"建地图"| addM
  op -->|"建 brief"| addB
  op -->|"claim"| cl
  op -->|"resolve"| res
  op -->|"out of scope"| oos
  op -->|"改正文或补阻塞关系"| hand
  addM --> refuse
  addB --> refuse
  cl --> refuse
  res --> refuse
  oos --> rule
  rule --> refuse
  refuse -->|"是"| why
  refuse -->|"否"| done
  why --> op
  hand --> done
```

### 标签

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：地图和 brief 的标签，<br/>都由脚本加和过滤"])
  what{"这时在做什么？"}
  put["脚本加上 feature:F 和 wayfinder:map，<br/>或者 wayfinder:TYPE；缺的标签先建好"]
  has{"这台机器有名字吗？"}
  noHost(["结束：不加 host 标签，脚本说出来；<br/>查询也不按 host 过滤"])
  own(["结束：再加上 host:机器名，<br/>每台机器有自己的地图"])
  list["脚本按 feature:F 查询"]
  mine{"issue 的标签里有这台机器的 host 标签，<br/>或者一个 host: 标签都没有<br/>（有这种标签之前建的）吗？"}
  keep(["结束：留下它"])
  drop(["结束：不要它"])
  start --> what
  what -->|"建一张地图或一个 brief"| put
  what -->|"按 feature 查询"| list
  put --> has
  has -->|"没有"| noHost
  has -->|"有"| own
  list --> mine
  mine -->|"是"| keep
  mine -->|"否"| drop
```

### SDD：handoff、resume 和 recap

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：SDD 仓库"])
  what{"发生了什么？"}
  hand[["运行 spec-ticket handoff"]]
  resume[["先运行 spec-ticket resume，带上 --goal：<br/>同时登记这个分支"]]
  read[["运行 spec-ticket resume，不带 --goal：<br/>什么都不写；再读已提交的文档"]]
  recap["给出回顾（recap）：做了什么、现在到哪里、<br/>还剩什么、建议的下一步（脚本按 phase<br/>说出下一个 skill）；回顾不提交"]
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
  save["地图在 GitHub 上时：先把已关闭的 brief 的答案<br/>连同各自的链接存进一个本地 .md 文件，不提交，<br/>因为 spec-ingest 只读文件和对话"]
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
  start --> save
  save --> topic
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
  chk[["run_spec_checks.py --ready docs/features/F/"]]
  what{"它以 ready 开头的行报告了什么<br/>（写成 UNKNOWN 的项不拦住工作，<br/>没问过用户的才去问）？"}
  stop[/"有标了 blocking = yes 的 QUES<br/>（本级或子 feature）：请用户回答"/]
  ask[/"PRD 的限制、偏好、时间、资源、工具缺一项：<br/>向用户要，绝不自己填；<br/>不适用的写 not apply"/]
  addB[["design 或 decision-history 不存在：<br/>让 spec-write 写出缺的那一篇"]]
  sw[["让 spec-write 把它写进去"]]
  design{"design 列出了它依赖的决策和还没定的事，<br/>并写明了需要的<br/>接口和边界吗？"}
  addD[["不开始 Downstream，留在 Converge：<br/>先让 spec-write 把 design 补齐"]]
  ticket[["Downstream 可以开始：写 test-plan 和 impl-plan，<br/>然后 spec-ticket 为每个<br/>IMPL 条目建一张工单"]]
  done(["结束"])
  start --> chk
  chk --> what
  what -->|"阻塞的问题"| stop
  what -->|"PRD 缺一项"| ask
  what -->|"缺一篇文档"| addB
  what -->|"没有"| design
  stop --> sw
  ask --> sw
  sw --> chk
  addB --> chk
  design -->|"否"| addD
  addD --> chk
  design -->|"是"| ticket
  ticket --> done
```

### SDD：提交之前的审查关口

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：SDD 仓库，要提交或推送<br/>一个对已提交文档的改动"])
  site[["文档由 spec-write 写；提交之前要不要<br/>重建网页，照它说的做"]]
  only{"这次提交只改了<br/>任务状态和测试结果吗？"}
  ask[/"问用户要不要先运行 spec-review"/]
  ans{"用户说要吗？"}
  run[["运行 spec-review"]]
  lineR["在提交信息里写一行<br/>Spec-Review: 加上审查报告的路径"]
  lineS["在提交信息里写一行<br/>Spec-Review: skipped by user；<br/>绝不悄悄跳过"]
  tracker["再加一行 Tracker:，写明地图 issue 或工单；<br/>脚本的 resume 和 claim 会打印这一行"]
  commit["提交"]
  stopped{"装了 SDD git hook 的仓库：提交<br/>因为缺一行而被拦下了吗？"}
  bypass{"用户说要绕过吗？"}
  noVerify[["git commit --no-verify"]]
  after(["结束：合并之后，spec-publish 把站点部署到<br/>localhost，不是 GitHub Pages；在地图 issue 上<br/>运行 spec-ticket handoff"])
  addL{"hook 说缺的是哪一行？"}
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

`import-skills/wayfinder/` 下只有 SKILL.md 和原作者的 LICENSE，没有评测集。
自动测试查两件事：`skills/spec-organize/tests/test_tst_aa_wayfinder.py` 和 `test_tst_af_tracker.py` 查 SKILL.md 里留着命令代替不了的规则；`tests/test_wayfinder_frontier.py` 查找前沿的命令只列 brief，不列工单，本地地图留着已有的交接。
导入时写过 12 条检查用例，覆盖 frontmatter、出处、术语、接口、审查关口和冒烟测试（commit 0f3ede7 的 test plan）。
这些用例是否逐条跑过，git 里没有记录，属于 UNKNOWN。
SDD 的 [TST-J](../../../../spec-driven-development/test-plan/spec-driven-development-test-plan.md) 计划比较追问时加不加 wayfinder 的效果。

## Out of Scope

不执行（DSGN-A）；不写 spec（spec-ingest、spec-write）；不开执行工单（spec-ticket）；不写代码（implement）。
一个会话能做完的工作、需求已完整且有工单的工作，都不用本 skill（SKILL.md 的 When NOT to Use 一节）。

## Further Notes

需求见 [PRD](../prd/wayfinder-prd.md)，决策见 [decision-history](../decision-history/wayfinder-decision-history.md)。
导入 spec、实现计划和测试计划已在 c44e983 删除，可用 `git show 0f3ede7` 查看。
用户后来真用过它：2026-08-25 规划一份硬件产品的 PRD 和交付合同（会话 09bbe239），2026-09-13 问"当前做到哪里了"（fbb18112）。
2026-09-25 用户发现已安装的 skill 里"wayfinder 有两个"，随后要求给 install.sh 加清理旧目录的 prune（631b8662）。

## Alternatives Considered

原样导入 matt 的 wayfinder：被否决，改写了术语、接口和关口（ARD-J）。
把术语整体换成《绝命毒师》的词：被否决（ARD-F、ARD-K）。
依赖写死为 matt 的 skill：被否决，改为可替换接口（ARD-H）；现在换 skill 的办法见 DSGN-F。
spec 写完直接拆工单：被否决，中间加 spec-review 关口（ARD-E）。

## Drawbacks

tracker 的说法曾经不统一：接口表默认 GitHub Issues，没配置时又默认 `.scratch/` 下的本地 markdown，审查关口图和实体关系却写 Jira，见 QUES-B（2026-12-07 已定）。现在 SKILL.md 不写 Jira，本地文件在 `~/.ww/tracker/<f>/`（2026-12-16 起）。
SKILL.md 引用的 /grilling 曾找不到；2026-11-24 补导到 `skills/grilling/`；2026-12-12 它并入 research 的访谈方法，这个目录已删除（ARD-M，commit a2021172），见 QUES-D。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| 引用的 skill 改了名：本仓库的 doc-review 已改名 spec-review（c44e983） | 688cace 已改用新名；见 QUES-D |
| 换用的 skill 没处保存，下次调用读不到 | 写在地图的 Notes 里（DSGN-F） |
| 多个会话同时编辑 tracker，抢同一个 brief | 开工前先 claim；两个会话同时认领，早的算数（DSGN-C） |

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
| QUES-K | 「安装时逐个问四个接口」这段设置删掉，换 skill 改成写在地图的 Notes 里，用户同意吗（PRD-E、DSGN-F）？ | 未定：agent 2026-12-28 按建议先删了，因为没有找到用过它的项目；等用户确认。不同意就从 git 里取回 | cicidi | no |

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
| 0.9.0 | 2026-12-28 | `SKILL.md` 改用 spec-ticket 的命令（SDD 的 ARD-EM）：DSGN-C、F、J、K 照改，新增 DSGN-O 和 QUES-K；Flow 里找 tracker、前沿、操作、标签、关口几张图改成新的步骤，「第一次安装时的配置」换成「换掉一个默认的 skill」。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.9.1 | 2026-12-28 | DSGN-O：Map 里先访谈用户，别的 skill 不能代替访谈。这条规则原来写在 spec-pipeline 里，那几个文件删掉以后由本 skill 写。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.10.0 | 2026-12-28 | 试用后修改 DSGN-O 和 Flow：什么行拦住 Downstream，目录怎么建，谁认领 research brief，决定何时写进 spec，分拣前先存答案。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.10.1 | 2026-12-28 | Out of Scope：引用的 `when_not_to_use` 字段已移到正文，改称 When NOT to Use 一节（skill-builder 的 ARD-P） |
| 0.11.0 | 2026-12-28 | DSGN-O 和 Flow：补阻塞关系时，早于 2.94.0 的 gh 用 `gh api`；写明最低版本（issue #141） |
