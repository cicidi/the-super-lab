---
feature: spec-driven-development
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-11-20
---

# Spec-Driven Development — Skill 契约

本篇是 [整体设计 spec-driven-development-design.md](spec-driven-development-design.md) 的一个分篇，只讲三个交付的 skill 各自做什么。术语见 [术语表](spec-driven-development-design.md#glossary)。

## Problem Statement

交付物是 spec-write、spec-review，以及负责进度规则的 wayfinder（[ARD-CH](../decision-history/spec-driven-development-decision-history.md#ard-ch)）。如果它们的职责只写在各自的 `SKILL.md` 里，改 skill 的人可以随手改掉职责边界，而没人察觉。所以需要一份独立的契约：说清每个 skill 什么时候用、要什么输入、产出什么、不能做什么。

## Solution

本篇是三个交付 skill 行为的权威来源，`SKILL.md` 只是它的实现。两者不一致时，以本篇为准：先改本篇，再改 `SKILL.md`。具体的写作规则不在本篇重复，以三份标准文件 `SPEC-STANDARD.md`、`SPEC-PRESENTATION.md`、`SPEC-HTML-STANDARD.md` 为准（[ARD-AJ](../decision-history/spec-driven-development-decision-history.md#ard-aj)、[ARD-CH](../decision-history/spec-driven-development-decision-history.md#ard-ch)）。

## Design

| Skill | 什么时候用 | 输入 | 产出 | 不能做的事 |
|---|---|---|---|---|
| spec-write | 新建或修改 spec 文档 | 用户的意图；三份标准文件 | 改好的文档；改完告诉用户网页没更新、问要不要重建，commit 前必须重建（[ARD-CF](../decision-history/spec-driven-development-decision-history.md#ard-cf)） | 没有先启动 wayfinder、建或读地图就动笔（[ARD-CQ](../decision-history/spec-driven-development-decision-history.md#ard-cq)）；动笔前没判断「新建哪篇、还是改哪几篇」；修改已有文件时一次超过 10 行或超过 200 字符而没有授权（parent design 的 DSGN-A；新建文件不算，挪出内容算修改，[ARD-CE](../decision-history/spec-driven-development-decision-history.md#ard-ce)）；悄悄改动上游文档 |
| spec-review | 提交前；或者有人要求审查设计 | 要审的文档目录或改动；三份标准文件，加三份审查参考（[ARD-CI](../decision-history/spec-driven-development-decision-history.md#ard-ci)） | 一张问题表，每个问题有严重度和修改建议，写成 `raw/review/` 下的一份报告（文档通过时也写）；一次只问用户一个问题 | 直接改文档；改写别人的结论；讨论严重度 1 或 2 的小问题 |
| wayfinder | 有要定的事时（ARD-CT）；Map 阶段规划；重新开始时；提交前 | 用户的目标；本 feature 的地图 issue | 更新后的地图、进度回顾、提交说明里的 `Spec-Review:` 一行（ARD-CQ） | design 问题清单里有标「阻塞」的 QUES 没解决时进入 Downstream；把地图提交进仓库 |
| spec-organize（内部工具，不交付） | 检查或整理路径、格式、INDEX（document-standard 的 DSGN-L） | 文档目录 | 格式问题的修正（受 parent design 的 DSGN-A 改动上限约束，[ARD-BV](../decision-history/spec-driven-development-decision-history.md#ard-bv)），或一份问题清单 | 改动文档的内容；当作交付物或入口（[ARD-CH](../decision-history/spec-driven-development-decision-history.md#ard-ch)） |

几项能力落在哪里：

| 能力 | 落点 |
|---|---|
| 子问题归属表（PRD-L） | 每个有子问题的 feature 的 design 里；spec-write 写，spec-review 查 |
| 结论要有依据，查不到写 `UNKNOWN`（PRD-N） | spec-write 写，spec-review 查 |
| 本科生读得懂（PRD-M） | spec-write 写的时候遵守；spec-review 发现读不懂的地方，作为问题报出来；最终由 TST-V 判定 |
| mock MCP 服务器（PRD-O） | `skills/spec-organize/tests/mock-mcp/` |
| 研究类题目的文档（research-standard design，[ARD-CM](../decision-history/spec-driven-development-decision-history.md#ard-cm)、[ARD-CO](../decision-history/spec-driven-development-decision-history.md#ard-co)） | spec-write 按研究类的名字写；spec-review 查格式、一致和依据，不判断结论对不对 |
| 四个例子（PRD-Q） | 写进 spec-write、spec-review 的 `SKILL.md` 正文，由 TST-S 检查；wayfinder 不需要 |

## Flow

本节画出下面每个 skill 从开始到结束的每一步和每一个分支，一个 skill 一小节。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

### spec-write

图按 `skills/spec-write/SKILL.md` 和它旁边的方法文件画成（commit 98ae80f，2026-12-25 又按 `3e291d5` 核对）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

#### Process：第 1 到 5 步

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：skill 被调用"])
  s1[["1. 先为这个 feature 运行 spec-ticket resume，<br/>在做任何别的事之前"]]
  kind{"有还没定的决定，<br/>还是明确的小工作？"}
  wf[["wayfinder 在 tracker 里新建或读取<br/>这个 feature 的 map issue"]]
  tk[["spec-ticket 开一张 ticket"]]
  s2["2. 读 SPEC-STANDARD.md、SPEC-PRESENTATION.md<br/>和 SPEC-HTML-STANDARD.md（Site 一节）"]
  res{"3. 这个题目是研究吗？（它交付的是知识和<br/>判断，不是做出来的系统；由人在确认<br/>feature 名字时一起确认）"}
  rtypes["用 SPEC-STANDARD.md 的 Research topics<br/>一节里的研究类文档类型"]
  stypes["用软件类的文档类型"]
  newOrEdit{"新建一篇文档，<br/>还是修改已有的文档？"}
  name14["14. 新建 feature 或文件之前，<br/>把它的名字和已有的名字对一遍"]
  dir{"需要新建 feature 目录吗？"}
  conf{"人已经在 Map 阶段确认了<br/>它的名字和拆分吗？"}
  mkdir["新建 feature 目录"]
  hold(["停止：还不建 feature 目录；暂用名、<br/>粗略的 PRD 和进度留在 wayfinder 的<br/>map issue 里，用暂用名做标签"])
  newdoc["按路径规则<br/>新建文档"]
  resume{"这是一次续做（resume）吗？"}
  readmap["读 CLAUDE 层指明的 map issue<br/>和它最新的 Handoff 评论"]
  s4q{"4. 是修改吗？"}
  s4["列出写了同一个事实的每一篇文档；<br/>改权威的那一篇；<br/>其余各处换成链接"]
  s5["5. 把每处修改归为 prose、format、style、<br/>table 或 icon，再按 SPEC-PRESENTATION 处理"]
  next(["转到：Process：第 6 到 9 步"])
  start --> s1
  s1 --> kind
  kind -->|"有还没定的决定"| wf
  kind -->|"明确的小工作"| tk
  wf --> s2
  tk --> s2
  s2 --> res
  res -->|"是"| rtypes
  res -->|"否"| stypes
  rtypes --> newOrEdit
  stypes --> newOrEdit
  newOrEdit -->|"新文档"| name14
  newOrEdit -->|"修改已有的"| resume
  name14 --> dir
  dir -->|"是"| conf
  dir -->|"否"| newdoc
  conf -->|"是"| mkdir
  conf -->|"否"| hold
  mkdir --> newdoc
  newdoc --> resume
  resume -->|"是"| readmap
  resume -->|"否"| s4q
  readmap --> s4q
  s4q -->|"是"| s4
  s4q -->|"否"| s5
  s4 --> s5
  s5 --> next
```

#### Process：第 6 到 9 步

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Process：第 6 到 9 步"])
  s6{"6. 这处修改是在 docs 下已有的文件里，<br/>还是一个新文件？"}
  moved{"内容是从已有文件里<br/>搬出来的吗？"}
  onego["新文件可以一次写完"]
  fits{"这处修改不超过 10 行，也不超过<br/>200 个字符吗（两条都要满足）？"}
  doEdit["做这处修改"]
  how{"拆开，还是申请 restructure？"}
  split["拆成几处修改，每一处<br/>都在两条上限之内"]
  askR[/"申请做一次 restructure（重组）"/]
  auth{"得到授权了吗？"}
  recARD["把这次授权记成一条 ARD"]
  s7["7. 只用字母前缀的 ID：PRD-A、DSGN-B、<br/>ARD-C、IMPL-A、TST-A、QUES-A"]
  rs{"是研究类 feature 吗？"}
  rids["用 RQ-A、SYN-A、KJ-A、<br/>MON-A、VER-A、EV-A"]
  oq["Open Questions 的条目写成 QUES-A，不写<br/>OQ-1 或 QUES-1，并带上问题、目前的答案、<br/>负责人、是否 blocking（yes 或 no）"]
  s8{"8. 新建或移动之后：<br/>目录树变了吗？"}
  idx["重新生成 INDEX"]
  s9["9. 收尾前交叉核对：每个 PRD id 都出现在<br/>design 里；每个 TST 用例写明它覆盖的需求；<br/>来自别的 feature 的 ID 写明是哪个 feature"]
  next(["转到：Process：第 10 到 13 步"])
  start --> s6
  s6 -->|"新文件"| moved
  s6 -->|"已有文件"| fits
  moved -->|"是：它算作<br/>一处修改"| fits
  moved -->|"否"| onego
  fits -->|"是"| doEdit
  fits -->|"否"| how
  how -->|"拆开"| split
  how -->|"restructure"| askR
  askR --> auth
  auth -->|"是"| recARD
  auth -->|"否"| split
  onego --> s7
  doEdit --> s7
  split --> s7
  recARD --> s7
  s7 --> rs
  rs -->|"是"| rids
  rs -->|"否"| oq
  rids --> oq
  oq --> s8
  s8 -->|"是"| idx
  s8 -->|"否"| s9
  idx --> s9
  s9 --> next
```

#### Process：第 10 到 13 步

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Process：第 10 到 13 步"])
  s10{"10. 这是一篇有子问题的 design 吗？"}
  s11a{"11. 它是纯标准类<br/>或编排类的 design 吗？"}
  may["它可以写明归属表<br/>不适用"]
  s11b{"11. tracker 的每一行都有<br/>Owner 和 Evidence 吗？"}
  link["链接到 tracker，<br/>不复制那张表"]
  tbl["10. 写「子问题归属」表，列是子问题、<br/>归属、依据。归属写 AI 查、<br/>人决定，或 AI 查完人决定"]
  basis["依据写 raw 路径、<br/>URL 或 ARD id"]
  found{"事实查到了吗？"}
  unk["写 UNKNOWN；不要猜"]
  blind["为人没有问到的盲点和风险<br/>加上几行"]
  s12a{"12. 有 file:line 形式的引用吗？"}
  commit["引用里写明是哪个 commit"]
  s12b{"12. 有标题改了名吗？"}
  anchor["在新标题上方保留旧的锚点"]
  s13["13. 可读性检查：把每个改过的章节重读一遍，<br/>把自己当成手上只有这篇文档和术语表的<br/>本科程序员"]
  kw{"有关键词罗列或箭头串吗？"}
  sent["改写成句子"]
  term["每个术语第一次出现时解释或加链接"]
  miss{"有术语不在术语表里吗？"}
  addg["把它加进术语表"]
  next(["转到：Process：第 14 到 16 步"])
  start --> s10
  s10 -->|"是"| s11a
  s10 -->|"否"| s12a
  s11a -->|"是"| may
  s11a -->|"否"| s11b
  may --> s12a
  s11b -->|"是"| link
  s11b -->|"否"| tbl
  link --> s12a
  tbl --> basis
  basis --> found
  found -->|"是"| blind
  found -->|"否"| unk
  unk --> blind
  blind --> s12a
  s12a -->|"是"| commit
  s12a -->|"否"| s12b
  commit --> s12b
  s12b -->|"是"| anchor
  s12b -->|"否"| s13
  anchor --> s13
  s13 --> kw
  kw -->|"是"| sent
  kw -->|"否"| term
  sent --> term
  term --> miss
  miss -->|"是"| addg
  miss -->|"否"| next
  addg --> next
```

#### Process：第 14 到 16 步

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Process：第 14 到 16 步"])
  s14["14. 名字检查在新建之前做（第 1 到 5 步）；<br/>提交的规则在「提交之前」一节"]
  s15["15. 改了 markdown 之后：告诉用户<br/>哪些 HTML 页面已经过期"]
  askB[/"问要不要现在用<br/>python3 tools/build_sdd_site.py 重建"/]
  now{"现在重建吗？"}
  build[["运行 python3 tools/build_sdd_site.py<br/>（它重建站点和 reader）"]]
  site["每个页面是目录里的一行；feature 页面<br/>左边是这个 feature 的目录，<br/>右边是页面"]
  hand{"有手工维护的 HTML 文件吗？"}
  sha["它保留 spec-source-sha256"]
  s16{"16. 装了 diagram-design 这个 skill 吗？<br/>（它不随 SDD 交付）"}
  match{"有一节符合 SPEC-PRESENTATION.md 的<br/>Diagram 一节里的某种图形，<br/>而且还没有图吗？"}
  add["加一张图，并引用这个 SVG"]
  none["保留已有的图，不新加图"]
  redraw{"用户要求重画<br/>已有的图了吗？"}
  doRedraw["可以重画已有的图"]
  noRedraw["不重画已有的图"]
  done(["结束：任何提交之前，转到「提交之前」一节"])
  start --> s14
  s14 --> s15
  s15 --> askB
  askB --> now
  now -->|"是"| build
  now -->|"否"| site
  build --> site
  site --> hand
  hand -->|"是"| sha
  hand -->|"否"| s16
  sha --> s16
  s16 -->|"是"| match
  s16 -->|"否"| none
  match -->|"是"| add
  match -->|"否"| done
  add --> done
  none --> redraw
  redraw -->|"是"| doRedraw
  redraw -->|"否"| noRedraw
  doRedraw --> done
  noRedraw --> done
```

#### 提交之前

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：提交之前（第 1、14、15 步）"])
  only{"14. 这次提交只改了任务状态<br/>和测试结果吗？"}
  skipQ["既不用问那个问题，<br/>也不用写 Spec-Review 行"]
  ask[/"14. 问要不要运行 spec-review"/]
  ans{"用户怎么回答？"}
  rev[["运行 spec-review"]]
  path["commit message 里的 Spec-Review 行：<br/>审查报告的路径"]
  skipped["commit message 里的 Spec-Review 行：<br/>skipped by user（用户没有这样说，<br/>就绝不这样写）"]
  trk["再加一行 Tracker：写明第 1 步的<br/>map issue 或 ticket"]
  reb[["15. 用 python3 tools/build_sdd_site.py 重建，<br/>让提交的 HTML 和 markdown 一致"]]
  hooks{"这个 repo 装了 SDD 的 git hook 吗？"}
  both{"这次 spec 提交带齐了该有的行吗<br/>（Spec-Review、Tracker）？"}
  byp{"用户说了要绕过吗？"}
  nov["用 --no-verify 提交"]
  stopped{"hook 拦下了这次提交：<br/>缺的是哪一行？"}
  done(["结束：提交继续进行"])
  start --> only
  only -->|"是"| skipQ
  only -->|"否"| ask
  skipQ --> trk
  ask --> ans
  ans -->|"运行"| rev
  ans -->|"不运行"| skipped
  rev --> path
  path --> trk
  skipped --> trk
  trk --> reb
  reb --> hooks
  hooks -->|"是"| both
  hooks -->|"否"| done
  both -->|"是"| done
  both -->|"否"| byp
  byp -->|"是"| nov
  byp -->|"否"| stopped
  stopped -->|"Spec-Review"| ask
  stopped -->|"Tracker"| trk
  nov --> done
```

#### By type（按类型）：prd、design 和 decision-history

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：要写某一种类型的文档"])
  type{"哪一种类型？"}
  prd["prd：问题、目标、<br/>带 PRD id 的需求"]
  defer{"有内容被推迟吗？"}
  ard["把这次推迟记成 decision-history<br/>里的一条 ARD"]
  five["进入 Downstream 之前：Resources Needed<br/>写明五项：限制、偏好、时间、<br/>资源、工具"]
  appl{"五项里有不适用的吗？"}
  na["那一项写 not apply，不能留空"]
  design["design：行为、契约、边界、归属表或指向<br/>question tracker 的链接、证据或 UNKNOWN；<br/>每个 feature 只有一个 Open Questions tracker"]
  eff{"decision-history：这个方向<br/>已经生效了吗？（MUST 门槛）"}
  noard["不加 ARD"]
  askh[/"问人"/]
  told(["结束：按人说的继续"])
  row["在 Log 的最上面加一行新的 ARD，并在<br/>Evidence Appendix 里加一条，<br/>写明理由和被否决的选项"]
  rel{"新的 ARD 改动了旧的某一条吗？"}
  strike["Supersede（取代）：划掉旧的那一行，链接到<br/>新的（划线只用在这里，以及研究类的<br/>judgment-log 和 evidence 文件里）"]
  sent["不划掉：新的 ARD 指明是哪一句，<br/>旧的 appendix 条目加一行<br/>「后来的修改」"]
  other(["转到：By type：impl-plan、test-plan 和 any"])
  done(["结束"])
  start --> type
  type -->|"prd"| prd
  type -->|"design"| design
  type -->|"decision-history"| eff
  type -->|"impl-plan、test-plan<br/>或 any"| other
  prd --> defer
  defer -->|"是"| ard
  defer -->|"否"| five
  ard --> five
  five --> appl
  appl -->|"是"| na
  appl -->|"否"| done
  na --> done
  design --> done
  eff -->|"是"| row
  eff -->|"否"| noard
  eff -->|"不确定"| askh
  noard --> done
  askh --> told
  row --> rel
  rel -->|"整条取代它"| strike
  rel -->|"只改一两句"| sent
  rel -->|"否"| done
  strike --> done
  sent --> done
```

#### By type（按类型）：impl-plan、test-plan 和 any

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：By type：impl-plan、test-plan 和 any"])
  type{"哪一种类型？"}
  impl["impl-plan：每个 IMPL 有一行「依赖」、<br/>一行「挡住」和一行完成条件；<br/>A 挡住 B，B 就依赖 A"]
  nonedep{"它不依赖任何东西，<br/>或者不挡住任何东西吗？"}
  wu["在那一行写「无」"]
  order["先做读的一侧，再做写的一侧"]
  live{"有另一个团队或服务负责的接口<br/>还没有上线吗？"}
  mock["用 mock 代替它"]
  built{"这个任务已经做完了吗？"}
  donest["状态行：「已完成」，带上日期<br/>和 commit 或 PR"]
  todo["任务以这一行开头：<br/>「状态：未开始」（Status: todo）"]
  test["test-plan：TST 用例；执行顺序；通过门槛；<br/>一张列出每个 PRD id 的 Traceability 表；<br/>它和代码在同一个 PR 里改"]
  auto{"有自动化测试跑这个用例吗？"}
  nameT["用例写明是哪个自动化测试"]
  hand["用例写明是手工做（by hand），并给出步骤"]
  result["它的「结果」（Result）一开始写<br/>「未跑」（not run）"]
  any{"any 类型：已有的一句话里<br/>改的是什么？"}
  typo["错别字可以直接改"]
  rule["写现在的规则，并链接到<br/>改动它的那条 ARD"]
  strk{"这篇文档在哪里？"}
  ok["可以用划线"]
  nostrike["不用划线"]
  done(["结束"])
  start --> type
  type -->|"impl-plan"| impl
  type -->|"test-plan"| test
  type -->|"any"| any
  impl --> nonedep
  nonedep -->|"是"| wu
  nonedep -->|"否"| order
  wu --> order
  order --> live
  live -->|"是"| mock
  live -->|"否"| built
  mock --> built
  built -->|"是"| donest
  built -->|"否"| todo
  donest --> done
  todo --> done
  test --> auto
  auto -->|"是"| nameT
  auto -->|"否"| hand
  nameT --> result
  hand --> result
  result --> done
  any -->|"错别字"| typo
  any -->|"其他任何改动"| rule
  typo --> done
  rule --> strk
  strk -->|"decision-history，或研究类的<br/>judgment-log、evidence 文件"| ok
  strk -->|"其他任何地方"| nostrike
  ok --> done
  nostrike --> done
```

#### Section headings (MUST)：章节标题

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：写或改一个章节标题"])
  req{"它是标准要求的<br/>必备标题吗？"}
  exact["用标准里一字不差的英文，不加编号；<br/>不翻译、不改名、不删掉，<br/>也不在前面加数字"]
  addok["可以另外加章节"]
  done(["结束"])
  start --> req
  req -->|"是"| exact
  req -->|"否"| addok
  exact --> done
  addok --> done
```

#### 篇幅上限（MUST）

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：一篇文档要满足篇幅上限"])
  l1{"这次修改会删掉 L1 内容吗？"}
  stop(["停止：不能为了满足篇幅上限删 L1 内容"])
  done(["结束：可以做这次修改"])
  start --> l1
  l1 -->|"是"| stop
  l1 -->|"否"| done
```

#### 本 skill 和 skill 契约不一致时

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：正在按 SKILL.md 的正文做"])
  dis{"正文和 skill 契约<br/>不一致吗？"}
  wins["以契约为准"]
  body["按正文做"]
  done(["结束"])
  start --> dis
  dis -->|"是"| wins
  dis -->|"否"| body
  wins --> done
  body --> done
```

#### Research features（研究类 feature）：按类型

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：要写研究类 feature 的一篇文档"])
  type{"哪一种类型？"}
  prop["proposal：研究什么、为什么，RQ 问题，<br/>做到多深，约束，不研究什么；<br/>五项和 prd 一样"]
  syn["synthesis：先写摘要；本次研究的 Method；<br/>一步步的 Analysis，链接到每个 KJ；<br/>回答每个 RQ 的 Conclusions；Limitations"]
  mon["monitoring-plan：每个有日期或由事件触发<br/>的事项写一个 MON，链接到它的 KJ"]
  due{"verification：有事项到期了吗？"}
  ver["写一个带结果的 VER；然后 supersede<br/>那个 KJ，重写 synthesis 里的那一段，<br/>并在 Follow-up 里记一笔"]
  ev["evidence 文件：每项一行 EV，带「来源级别」<br/>（原文、转述或百科）、URL 或 raw 路径、<br/>取得日期、用自己的话写的摘要；不贴全文；<br/>「支持的判断」一列可选"]
  wrong{"有一行写错了吗？"}
  strike["划掉它，写明取代它的 EV；<br/>不重写它的摘要"]
  jl(["转到：Research features：judgment-log"])
  done(["结束"])
  start --> type
  type -->|"proposal"| prop
  type -->|"synthesis"| syn
  type -->|"judgment-log"| jl
  type -->|"evidence 文件"| ev
  type -->|"monitoring-plan"| mon
  type -->|"verification"| due
  prop --> done
  syn --> done
  mon --> done
  due -->|"是"| ver
  due -->|"否"| done
  ver --> done
  ev --> wrong
  wrong -->|"是"| strike
  wrong -->|"否"| done
  strike --> done
```

#### Research features：judgment-log

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Research features：judgment-log"])
  kj["每个判断或预测写一个 KJ，<br/>放在 Log 的最上面"]
  app["Appendix 条目：依据、反面证据、局限、<br/>信心、什么会推翻它，<br/>以及一行「确认」"]
  basis{"这个依据有对应的 EV 行吗？"}
  evb["依据写 EV id"]
  unk["依据写 UNKNOWN"]
  pred{"它是一个预测吗？"}
  duep["加上「到期日」（YYYY-MM-DD 形式的日期）<br/>和「什么结果算错」（到那一天谁都能<br/>核对的结果）"]
  monp["给它配一个写明它的 MON"]
  ai{"这个判断是 AI 提出的，<br/>或者信心是 AI 给的吗？"}
  pend["写上「待确认」"]
  hc{"人确认过了吗？"}
  who["写明谁确认的和日期"]
  nofinal(["停止：只要还有一条是「待确认」，就不能把<br/>judgment-log 或 synthesis 的 state 标成 final"])
  done(["结束"])
  start --> kj
  kj --> app
  app --> basis
  basis -->|"是"| evb
  basis -->|"否"| unk
  evb --> pred
  unk --> pred
  pred -->|"是"| duep
  pred -->|"否"| ai
  duep --> monp
  monp --> ai
  ai -->|"是"| pend
  ai -->|"否"| done
  pend --> hc
  hc -->|"是"| who
  hc -->|"否"| nofinal
  who --> done
```

#### Research features：继续之前

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：继续做一个研究类 feature 之前"])
  read["读 monitoring-plan 的 Schedule"]
  due{"有事项到期了吗？"}
  verify["核实每一个到期的事项"]
  done(["结束：继续"])
  start --> read
  read --> due
  due -->|"是"| verify
  due -->|"否"| done
  verify --> done
```

#### Research features：审查报告

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：有一份审查报告<br/>（devil's advocate、content review）"])
  stay["报告留在 raw/review 里"]
  acc{"人对每条提议<br/>是怎么处理的？"}
  write["写进那个判断的反面证据和局限里，<br/>不加日期前缀；<br/>日期由 Change Log 记"]
  wait["还在等的提议，在 synthesis 的<br/>Open Questions 里记一行"]
  rej["不写进那个判断，只留在报告里；<br/>它在 Open Questions 里有一行的话，<br/>写明已拒绝并关掉"]
  done(["结束"])
  start --> stay
  stay --> acc
  acc -->|"已接受"| write
  acc -->|"还在等"| wait
  acc -->|"已拒绝"| rej
  rej --> done
  write --> done
  wait --> done
```

#### Research features：收集资料

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：需要收集资料<br/>或质疑结论"])
  note["这不是本 skill 的工作；用哪个工具<br/>看题目是哪一种。不要问用户是哪一种"]
  pers{"用户说过这个题目是个人的吗？或者项目的<br/>CLAUDE.local.md 明明白白写了<br/>这个项目是个人的吗？"}
  work["工作题目：绝不用<br/>academic-research-skills 插件"]
  wsrc[["用 research skill 收集资料：稳定的事实<br/>查官方文档，探索性的问题<br/>做公开搜索"]]
  wch["用别的办法质疑结论"]
  inst{"个人题目：装了 academic-research-skills<br/>插件吗？"}
  deep[["它的 deep-research skill 收集资料并评级；<br/>它的 devil's advocate<br/>质疑结论"]]
  write["所有情况下：把结果写进研究文档，<br/>并在 synthesis 的 Method 里<br/>写明用了什么"]
  done(["结束"])
  start --> note
  note --> pers
  pers -->|"否"| work
  pers -->|"是"| inst
  work --> wsrc
  wsrc --> wch
  wch --> write
  inst -->|"是"| deep
  inst -->|"否：和工作题目<br/>用同样的办法"| wsrc
  deep --> write
  write --> done
```

### spec-review

图按 `skills/spec-review/SKILL.md` 和它旁边的方法文件画成（commit 98ae80f，2026-12-25 又按 `3e291d5` 核对）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

#### spec-review：分流

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：skill 被调用"])
  s0["Step 0：一次只问一个选择<br/>（图在 Step 0 一节）"]
  which{"要做哪一种审查？"}
  toA(["转到：Branch A：设计审查"])
  toB(["转到：Branch B：工作完成审查"])
  start --> s0
  s0 --> which
  which -->|"在实现之前，对 spec、设计文档<br/>或提案做压力测试"| toA
  which -->|"对照验收标准<br/>核实已完成的工作"| toB
```

#### Step 0：一次只问一个选择

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Step 0：一次只问一个选择"])
  z1["1. 读 SPEC-STANDARD.md 第 1 到 3 章<br/>和 SPEC-PRESENTATION.md"]
  html{"审查的是 HTML 吗？"}
  addHtml["加读 SPEC-HTML-STANDARD.md"]
  z2["2. 判断这次工作是<br/>新文档还是修改"]
  kind{"新文档还是修改？"}
  same["列出写了同一个事实的<br/>每一篇文档"]
  named{"用户点名了要审查的文档吗？"}
  z5[/"3. 先问第一个选择：<br/>审查哪一棵文档树"/]
  z3["3（续）. 把严重度 3 及以上的问题写进表里<br/>（编号、问题、严重度、选项 A、选项 B、<br/>建议、附加题）；不改 spec"]
  z4[/"4. 只问第 1 行"/]
  extra{"这一行的附加题一格<br/>有内容吗？"}
  askExtra[/"用户回答后，问这一行的<br/>附加题（可选的追问）"/]
  more{"还有下一行吗？"}
  next[/"问下一行"/]
  done(["结束：每一行都问过了"])
  start --> z1
  z1 --> html
  html -->|"是"| addHtml
  html -->|"否"| z2
  addHtml --> z2
  z2 --> kind
  kind -->|"是修改"| same
  kind -->|"是新文档"| named
  same --> named
  named -->|"否"| z5
  named -->|"是"| z3
  z5 --> z3
  z3 --> z4
  z4 --> extra
  extra -->|"是"| askExtra
  extra -->|"否"| more
  askExtra --> more
  more -->|"是"| next
  more -->|"否"| done
  next --> extra
```

#### 哪些情况记为问题

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：在被审查的 spec 里<br/>发现了一处情况"])
  research{"是研究类 feature 吗？"}
  rNote["审查格式、一致性、每个结论有没有证据；<br/>不判断结论对不对；它的根目录只需要<br/>proposal、synthesis 和 judgment-log"]
  what{"发现的是什么？"}
  sevMust["严重度 3 或以上"]
  sevSelf["严重度 3 或以上"]
  sevParent["严重度 3 或以上"]
  sevRes["严重度 3 或以上"]
  nice["严重度 2：列为已跳过，<br/>不讨论"]
  read["严重度 3：引用原句，<br/>给出直白的改写"]
  mech["引用时带上检查 id 和路径"]
  l1["记为一个问题"]
  done(["结束：只提修改建议；不悄悄改写 spec<br/>或代码；不动手改"])
  start --> research
  research -->|"是"| rNote
  research -->|"否"| what
  rNote --> what
  what -->|"违反了 SPEC-STANDARD 的一条 MUST 规则<br/>（reader HTML：没有划线开关，或者章、<br/>小节、条款用同一个字号）"| sevMust
  what -->|"违反了一条 NICE 规则"| nice
  what -->|"可读性：一个术语没有解释、术语表里<br/>也没有，或者有一节本科程序员读不懂"| read
  what -->|"自洽：spec 违反了<br/>它自己的一条规则"| sevSelf
  what -->|"parent initiative 的根目录缺 prd、design、<br/>decision-history、impl-plan、test-plan<br/>中的任何一篇"| sevParent
  what -->|"研究类 feature 违反了格式、<br/>一致性或证据的规则"| sevRes
  what -->|"缺 L1 内容，有不该出现的实现细节，<br/>或者关于当前实现的说法<br/>在代码里找不到依据"| l1
  what -->|"机械检查查出的<br/>一个问题"| mech
  sevMust --> done
  sevSelf --> done
  sevParent --> done
  sevRes --> done
  nice --> done
  read --> done
  mech --> done
  l1 --> done
```

#### Branch A：设计审查

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Branch A：设计审查"])
  pick["不问用户，自己选模式"]
  big{"目标是 parent spec 或 skill 契约，<br/>或者用户要的是对抗审查或签字确认吗？"}
  toFull(["转到：Full Adversarial Review：Phase 1"])
  toQuick(["转到：Quick Scan：快速扫描"])
  start --> pick
  pick --> big
  big -->|"是"| toFull
  big -->|"否"| toQuick
```

#### Branch A：Severity Gate（严重度门槛）和提问

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：一个问题按 5 级标度<br/>评了严重度"])
  level{"是哪一级？"}
  l5["必须改"]
  l4["应该改"]
  l3["讨论后决定"]
  skip2["跳过：过滤掉，不辩论"]
  skip1["跳过：过滤掉，不辩论"]
  allLow{"每个问题都在 2 级或以下吗？"}
  pass["说明这篇文档通过"]
  write["仍然把报告写到 raw/review/ 下；<br/>commit 的 Spec-Review: 行引用它"]
  stop(["停止"])
  ask["提问只能走 Step 0：一次问表里的一行；<br/>不另加一个菜单，把所有问题一起<br/>归到 quick scan 或 full review"]
  toS0(["转到：Step 0（表和表里的行）"])
  start --> level
  level -->|"5 - Critical（严重）"| l5
  level -->|"4 - Important（重要）"| l4
  level -->|"3 - Worth discussing（值得讨论）"| l3
  level -->|"2 - Minor（次要）"| skip2
  level -->|"1 - Nitpick（小毛病）"| skip1
  l5 --> allLow
  l4 --> allLow
  l3 --> allLow
  skip2 --> allLow
  skip1 --> allLow
  allLow -->|"是"| pass
  allLow -->|"否"| ask
  pass --> write
  write --> stop
  ask --> toS0
```

#### Quick Scan：快速扫描

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Quick Scan：快速扫描"])
  q1["1. 读目标文档"]
  mech[["运行机械检查：<br/>python3 tools/run_spec_checks.py<br/>对象是 docs/features/F/ 或被审查的文档树"]]
  q2["2. 质疑每一个说法：假设成立吗？<br/>边界情况有没有覆盖？有没有忽略业界的<br/>其他做法？spec 守不守自己的规则？<br/>本科生能读懂每一节吗？"]
  q3["3. 上网找相反的证据或更好的做法<br/>（每个主要说法至少搜一次）"]
  q4["4. 按严重度标度给每个问题评 1 到 5 级<br/>（见 Branch A：Severity Gate 和提问一节）"]
  q5["5. 把缺口报告（Gap Report）写到<br/>docs/features/F/raw/review/ 下<br/>（不要提交 raw/）"]
  done(["结束：缺口报告已写好，<br/>结论是 PASS 或 NEEDS WORK"])
  start --> q1
  q1 --> mech
  mech --> q2
  q2 --> q3
  q3 --> q4
  q4 --> q5
  q5 --> done
```

#### Full Adversarial Review：Phase 1（独立评审）

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Full Adversarial Review，<br/>Phase 1：独立评审"])
  launch["同时启动两个 reviewer"]
  a1["Reviewer A，1. 读目标文档"]
  a2["Reviewer A，2. 对每一节提出质疑：<br/>假设、可行性、风险、边界情况"]
  a3["Reviewer A，3. 为每个主要说法或决定上网查；<br/>找业界做法、相反的证据或更好的方案；<br/>写出 URL"]
  a4["Reviewer A，4. 输出有结构的问题：<br/>章节、疑点、带 URL 的证据、<br/>严重度 1 到 5、建议的改法"]
  b1["Reviewer B，1. 独立读目标文档<br/>（不看 Reviewer A 的输出）"]
  b2["Reviewer B，2. 从正确、完整、清楚、<br/>一致四个方面评审"]
  b3["Reviewer B，3. 核对每一条声称的约束：<br/>是真的，还是假设的？"]
  b4["Reviewer B，4. 输出有结构的问题：<br/>章节、疑点、证据（文档行号或代码引用）、<br/>严重度 1 到 5、建议的改法"]
  to2(["转到：Full Adversarial Review：<br/>Phase 2 和 Phase 3"])
  start --> launch
  launch --> a1
  launch --> b1
  a1 --> a2
  a2 --> a3
  a3 --> a4
  b1 --> b2
  b2 --> b3
  b3 --> b4
  a4 --> to2
  b4 --> to2
```

#### Full Adversarial Review：Phase 2 和 Phase 3（裁决和报告）

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Phase 2：裁决，由协调者<br/>（主持这次审查的 agent）来做"])
  p1["1. 按严重度过滤"]
  lvl{"这个问题在 3 级或以上吗？"}
  drop["丢掉：两个 reviewer 的 1 到 2 级问题<br/>都不辩论"]
  p2["2. 对比两边的问题"]
  both{"两个 reviewer 各自独立地<br/>指出了同一个问题吗？"}
  ev{"简短复查：这个问题<br/>有具体证据吗？"}
  acc["接受这个问题，记下改法"]
  skip["跳过它"]
  p3["3. 分歧"]
  dis{"两个 reviewer 对严重度<br/>或改法有分歧吗？"}
  r1["集中辩论（最多 3 轮）。第 1 轮：<br/>双方各用最多 3 句话说明理由"]
  r2["第 2 轮：带证据反驳<br/>（引用出处或代码）"]
  r3["第 3 轮：最终立场，每方最多 2 句；<br/>不加新证据"]
  p4["4. 辩论后由裁判裁定；<br/>裁定是最终的"]
  rule{"裁定是什么？"}
  ruled["记下裁定"]
  defer["在报告里标为暂缓；<br/>不再辩论"]
  rep["Phase 3：把审查报告写到<br/>docs/features/F/raw/review/ 下<br/>（不要提交 raw/）"]
  done(["结束：报告已写好，结论是<br/>APPROVED、NEEDS REVISION 或 BLOCKED"])
  start --> p1
  p1 --> lvl
  lvl -->|"否"| drop
  lvl -->|"是"| p2
  p2 --> both
  both -->|"是"| acc
  both -->|"否，只有一个 reviewer"| ev
  ev -->|"是"| acc
  ev -->|"否"| skip
  acc --> p3
  p3 --> dis
  dis -->|"是"| r1
  dis -->|"否"| rep
  r1 --> r2
  r2 --> r3
  r3 --> p4
  p4 --> rule
  rule -->|"接受提议、驳回<br/>或折中"| ruled
  rule -->|"平局"| defer
  ruled --> rep
  defer --> rep
  drop --> rep
  skip --> rep
  rep --> done
```

#### Branch B：工作完成审查

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Branch B：工作完成审查"])
  c1["Phase 1 Collector（收集），1. 读用户给的<br/>PRD、设计文档、spec 和实现计划"]
  c2["2. 搜相关的 GitHub issue<br/>（按主题关键词过滤）"]
  c3["3. 读 git log<br/>（从 base 分支以来的 commit）"]
  c4["4. 扫一遍测试目录<br/>和已有的测试文件"]
  syn["汇总成 raw/review/ 下的验收文件：<br/>Acceptance Criteria、Test Plan、<br/>Regression Guard"]
  exec["Phase 2 Reviewer（审查）：执行测试计划；<br/>真的把测试跑起来，不只是读代码"]
  v1[["1. 跑已有的测试集；<br/>记下通过和失败的数量"]]
  e2e{"有 E2E 场景吗？"}
  v2["2. 按测试计划的 Steps 写 Playwright 脚本，<br/>启动 dev server，跑测试，<br/>给失败的地方截图"]
  api{"有 API 场景吗？"}
  v3[["3. 用 curl 或 httpie 请求各个 endpoint；<br/>核对响应"]]
  man{"有手工场景吗？"}
  v4["4. 沿代码路径走一遍；核对逻辑"]
  v5["5. 对照验收标准检查 git diff 的覆盖：<br/>每个改动的文件都应该<br/>对得上一条标准"]
  v6["6. 查有没有调试代码、写死的密钥、<br/>遗留的 console.log"]
  rep["Phase 3 Sign-Off（签字）：在 raw/review/ 下<br/>写出报告文件（不要提交 raw/）"]
  res{"各条标准的结果怎样？"}
  rej["REJECTED：未通过标准的表（编号、标准、<br/>状态 FAIL 或 MISSING、原因、该改哪里），<br/>加上给实现者的待办事项"]
  acc["ACCEPTED：已签字的标准表（编号、标准、<br/>状态 PASS、证据写成 file:line<br/>和测试结果）；没过的 SHOULD、NICE 标准<br/>另列一张表（状态、原因），不挡验收"]
  sign["在验收文件里给每条通过的标准<br/>加上 SIGNED 标记"]
  endRej(["结束：不通过"])
  endAcc(["结束：通过"])
  start --> c1
  c1 --> c2
  c2 --> c3
  c3 --> c4
  c4 --> syn
  syn --> exec
  exec --> v1
  v1 --> e2e
  e2e -->|"是"| v2
  e2e -->|"否"| api
  v2 --> api
  api -->|"是"| v3
  api -->|"否"| man
  v3 --> man
  man -->|"是"| v4
  man -->|"否"| v5
  v4 --> v5
  v5 --> v6
  v6 --> rep
  rep --> res
  res -->|"有 MUST 标准<br/>是 FAIL 或 MISSING"| rej
  res -->|"所有 MUST<br/>标准都通过"| acc
  rej --> endRej
  acc --> sign
  sign --> endAcc
```

#### 附带规则

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：审查过程中的任何时候"])
  what{"遇到了什么？"}
  contract["以契约为准；<br/>先改契约"]
  code["报告这个冲突；<br/>不悄悄选一边"]
  raw["它不能被提交"]
  done(["结束"])
  start --> what
  what -->|"本 SKILL.md 的正文和<br/>skill 契约不一致"| contract
  what -->|"spec 和代码<br/>有冲突"| code
  what -->|"本地有一个<br/>raw/ 目录"| raw
  contract --> done
  code --> done
  raw --> done
```

#### When NOT to Use：什么时候不用

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：来了一个请求"])
  what{"是什么情况？"}
  endPr(["结束：不用这个 skill"])
  endTrivial(["结束：不用这个 skill"])
  endNoDoc(["结束：不用这个 skill"])
  endTalk(["结束：不用这个 skill"])
  start --> what
  what -->|"代码层面的 PR review<br/>（逐行看 diff）"| endPr
  what -->|"很小的一行改动，<br/>不影响架构"| endTrivial
  what -->|"没有具体的文档或验收标准<br/>可以对照"| endNoDoc
  what -->|"纯聊天式的头脑风暴，<br/>不需要正式产出"| endTalk
```

### spec-organize

图按 `skills/spec-organize/SKILL.md` 和它旁边的方法文件画成（commit 98ae80f，2026-12-25 又按 `3e291d5` 核对）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

#### spec-organize：分流

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：skill 被调用"])
  amb{"Step 0：能从用户的话里推断出模式，<br/>还是确实有歧义？"}
  ask[/"问一个问题"/]
  sig{"是哪一种信号？"}
  toA(["转到：Mode A：Organize"])
  toB(["转到：Mode B：Lint"])
  toC(["转到：Mode C：Consolidate"])
  toD(["转到：Mode D：Sync"])
  rev(["停止：那是 spec-review 的事，不是本 skill"])
  start --> amb
  amb -->|"能推断"| sig
  amb -->|"有歧义"| ask
  ask --> sig
  sig -->|"「where should this go」，<br/>或者一篇新文档"| toA
  sig -->|"「check the docs」「is this valid」，<br/>审查一个文件，或者<br/>「review the file and fix the format」"| toB
  sig -->|"「too many files」「merge these」<br/>「consolidate」"| toC
  sig -->|"「docs disagree」「spec is stale」<br/>「out of sync」"| toD
  sig -->|"「review the file」：问的是<br/>内容写得好不好"| rev
```

#### Mode A：Organize（给文档定位置）

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Mode A：Organize"])
  a1{"1. 从上下文能看出是哪个 feature 吗？"}
  askF[/"问是哪个 feature"/]
  a2["2. 从六种提交类型里认出文档类型<br/>（研究题目：五种研究类型）"]
  span{"内容跨了类型吗：产品意图<br/>和技术细节写在一起？"}
  splitT["拆开：意图放进 prd，<br/>技术细节放进 design"]
  a3["3. 把 feature 名字和打算用的文件名<br/>同已有的对一遍<br/>（NAMING.md 列出了撞名信号）"]
  col{"有撞名信号触发吗？"}
  fixN["合并、改名，或者先和用户确认，<br/>再往下做（见「撞名」一节）"]
  a4["4. 算出路径<br/>docs/features/FEATURE/TYPE/FEATURE-TYPE.md"]
  a5{"5. 这个文件已经存在吗？"}
  cap{"已有的文件到了它这个类型的<br/>DSGN-B 硬上限吗？"}
  merge["不建第二个文件：优先并进<br/>已有的文件，放在对的章节里"]
  parts["上限逼着拆分：这个类型有了分篇，<br/>按拆分规则起名<br/>（见「拆分文档」一节）"]
  a6["6. 写 frontmatter 和这个类型的<br/>必备章节"]
  a7["7. 在 Change Log 里追加一条"]
  a8["8. 重新生成 INDEX.md"]
  done(["结束"])
  start --> a1
  a1 -->|"是"| a2
  a1 -->|"否"| askF
  askF --> a2
  a2 --> span
  span -->|"是"| splitT
  span -->|"否"| a3
  splitT --> a3
  a3 --> col
  col -->|"是"| fixN
  col -->|"否"| a4
  fixN --> a4
  a4 --> a5
  a5 -->|"是"| cap
  a5 -->|"否"| a6
  cap -->|"是"| parts
  cap -->|"否"| merge
  parts --> a6
  merge --> a7
  a6 --> a7
  a7 --> a8
  a8 --> done
```

#### Mode B：Lint（检查格式）

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Mode B：Lint"])
  b1["1. 走一遍 docs/features，收集<br/>每一个 markdown 文件"]
  ex{"这个文件是豁免的吗（docs/INDEX.md、<br/>docs/book、CONTEXT.md、README.md）？"}
  exr["只有它的链接断了，或者它列了一个已经<br/>不存在的文件，才报告；不加 frontmatter"]
  scr{"它在 raw 或 .scratch 下面吗？"}
  noscr["Lint 不报告这两棵目录树"]
  b2["2. 对照标准检查每个文件<br/>（见 Mode B：Lint，第 1 到 8 项检查<br/>和第 9 到 16 项检查两节）"]
  kind{"3. 这个问题能机械地改吗：名字不合规、<br/>目录不对、缺 frontmatter、<br/>Change Log 不在末尾？"}
  valid{"这样会给一个合规的分篇<br/>或辅助文件（supporting file）改名吗？"}
  never["绝不给它改名"]
  b3["3. 直接改：改成标准的文件名，移到标准的<br/>目录，补上缺的 frontmatter，<br/>把 Change Log 移到末尾"]
  capE["文件内部的修改，每一处不超过 10 行，<br/>也不超过 200 个字符"]
  rest["留给报告：<br/>其余的 Lint 只报告"]
  b4["4. 报告改了什么、什么要人来决定：<br/>必须拆到几个类型里的内容，<br/>或者在标准里找不到对应的章节"]
  b5["5. 重新生成 INDEX.md"]
  b6["6. 给每个动过的文件<br/>追加一条 Change Log"]
  done(["结束"])
  start --> b1
  b1 --> ex
  ex -->|"是"| exr
  ex -->|"否"| scr
  exr --> b4
  scr -->|"是"| noscr
  scr -->|"否"| b2
  noscr --> b4
  b2 --> kind
  kind -->|"是"| valid
  kind -->|"否"| rest
  valid -->|"是"| never
  valid -->|"否"| b3
  never --> b4
  b3 --> capE
  capE --> b4
  rest --> b4
  b4 --> b5
  b5 --> b6
  b6 --> done
```

#### Mode B：Lint，第 1 到 8 项检查

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Mode B：Lint，第 2 步，<br/>一个文件或目录"])
  k1{"根目录不对：有文档树在 docs/initiatives<br/>或 docs/FEATURE 下面，<br/>不在 docs/features 里吗？"}
  f1["问题：根目录不对"]
  k2{"类型目录不对：有一个提交的目录既不是<br/>六种类型，也不是五种研究类型吗？<br/>（raw 和 .scratch 只在本地，不算错）"}
  f2["问题：类型目录不对，例如 plan、reference、<br/>mockups、work-review、issues-found、<br/>devil-advocate（绝不移动或改名<br/>研究类型的目录）"]
  k3{"文件名不对：它既不是入口文件<br/>FEATURE-TYPE.md，也不是分篇，<br/>也不是辅助文件吗？"}
  f3["问题：文件名不对"]
  k4{"Frontmatter：四个字段缺了一个，state 不是<br/>draft 或 final，或者是 final<br/>却没有 final_date 吗？"}
  f4["问题：frontmatter 缺失或不合规"]
  k5{"缺这个类型的必备章节吗？"}
  f5["问题：缺必备章节"]
  k6{"Change Log：没有、不在最后，或者后面<br/>还跟着一个不是表格的章节吗？"}
  f6["问题：Change Log"]
  k7{"标题跳级：二级标题上面没有一级标题，<br/>或者四级标题直接在二级标题下面吗？"}
  f7["问题：标题跳级"]
  k8{"死链接：有相对链接指向<br/>不存在的目标吗？"}
  f8["问题：死链接"]
  next(["转到：Mode B：Lint，第 9 到 16 项检查"])
  start --> k1
  k1 -->|"是"| f1
  k1 -->|"否"| k2
  f1 --> k2
  k2 -->|"是"| f2
  k2 -->|"否"| k3
  f2 --> k3
  k3 -->|"是"| f3
  k3 -->|"否"| k4
  f3 --> k4
  k4 -->|"是"| f4
  k4 -->|"否"| k5
  f4 --> k5
  k5 -->|"是"| f5
  k5 -->|"否"| k6
  f5 --> k6
  k6 -->|"是"| f6
  k6 -->|"否"| k7
  f6 --> k7
  k7 -->|"是"| f7
  k7 -->|"否"| k8
  f7 --> k8
  k8 -->|"是"| f8
  k8 -->|"否"| next
  f8 --> next
```

#### Mode B：Lint，第 9 到 16 项检查

按 `SKILL.md` 画成；health 字段的检查来自 `SPEC-HEALTH.md`。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Mode B：Lint，第 9 到 16 项检查"])
  k9{"INDEX.md：有文件没被列进去（孤儿），<br/>或者列出的文件不存在（死链接）吗？"}
  f9["问题：INDEX.md 里有孤儿或悬空的条目"]
  k10{"有 docs/adr 目录吗（旧布局）？"}
  f10["把它并进这个 feature 的 decision-history"]
  kh{"可选的 health 字段都没有吗？"}
  fh["文档仍然合规：按 NICE 报告，<br/>不按 MUST"]
  k11{"核实过期：last_verified 比<br/>大约 90 天之前还早吗？"}
  f11["只报告；绝不为了挪时间戳<br/>去改文件"]
  k12{"实现细节过多：spec 写的是类结构、<br/>私有方法或内部算法，<br/>而不是行为吗？"}
  f12["问题：实现细节过多"]
  k13{"引用漂移：spec 引用了一个已经不存在的<br/>API、组件或文件吗？"}
  f13["报告它；不猜替代它的是什么"]
  k14{"过大：文档超过了 DSGN-B 硬上限吗？<br/>（decision-history 豁免）"}
  f14["报告它，等待拆分"]
  k15{"撞名：有两个 feature 或两个文件触发了<br/>NAMING.md 里的撞名信号吗？"}
  f15["问题：撞名"]
  k16{"重复陈述：同一个事实在两篇文档里<br/>都写了一遍吗？"}
  f16["问题：第二处<br/>应该换成链接"]
  back(["结束：回到 Mode B：Lint 的第 3 步"])
  start --> k9
  k9 -->|"是"| f9
  k9 -->|"否"| k10
  f9 --> k10
  k10 -->|"是"| f10
  k10 -->|"否"| kh
  f10 --> kh
  kh -->|"是"| fh
  kh -->|"否"| k11
  fh --> k12
  k11 -->|"是"| f11
  k11 -->|"否"| k12
  f11 --> k12
  k12 -->|"是"| f12
  k12 -->|"否"| k13
  f12 --> k13
  k13 -->|"是"| f13
  k13 -->|"否"| k14
  f13 --> k14
  k14 -->|"是"| f14
  k14 -->|"否"| k15
  f14 --> k15
  k15 -->|"是"| f15
  k15 -->|"否"| k16
  f15 --> k16
  k16 -->|"是"| f16
  k16 -->|"否"| back
  f16 --> back
```

#### Mode C：Consolidate（合并）

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Mode C：Consolidate"])
  c1["1. 对每个 feature，按类型列出文件"]
  c2["2. 找出哪些要合并"]
  multi{"同一个 feature 有好几个 prd、design、<br/>impl-plan、test-plan 或 how-to 文件吗？"}
  reach{"这个文件是从入口文件能走到的<br/>分篇或辅助文件吗？"}
  leave["它不合并"]
  one["它们并成每个类型一个文件"]
  dec{"有好几份决定记录吗？"}
  oneDH["它们并成一篇 decision-history：Decision Log<br/>按时间顺序，每份原文都留在 Evidence Appendix<br/>里；什么都不丢，包括被取代的<br/>和错误的决定"]
  top{"有顶层的 research、discussion<br/>或 devil-advocate 目录吗？"}
  mv["它们移到 raw 下面（不要把 raw 移进<br/>.scratch）；删掉一份笔记之前，<br/>先写明它支持过什么"]
  ref{"是一个 reference 文件吗？<br/>（它不是提交类型）"}
  stay{"它必须保持不提交吗？"}
  raw["把它移到 raw 下面"]
  beside["把它移到引用它的文档旁边"]
  c3[/"3. 给出计划：每一处移动、合并<br/>和删除，以及各自的目标"/]
  ok{"4. 批准了吗？"}
  stop(["停止：只提议，然后等；没有批准<br/>绝不动手"])
  c4["4. 动手做，重新生成 INDEX.md，<br/>并追加 Change Log 条目"]
  c5{"5. 合并会盖掉一个决定吗？"}
  sup["加一条取代它的条目，<br/>不去改原来的那条"]
  done(["结束"])
  start --> c1
  c1 --> c2
  c2 --> multi
  multi -->|"是"| reach
  multi -->|"否"| dec
  reach -->|"是"| leave
  reach -->|"否"| one
  leave --> dec
  one --> dec
  dec -->|"是"| oneDH
  dec -->|"否"| top
  oneDH --> top
  top -->|"是"| mv
  top -->|"否"| ref
  mv --> ref
  ref -->|"是"| stay
  ref -->|"否"| c3
  stay -->|"是"| raw
  stay -->|"否"| beside
  raw --> c3
  beside --> c3
  c3 --> ok
  ok -->|"是"| c4
  ok -->|"否"| stop
  c4 --> c5
  c5 -->|"是"| sup
  c5 -->|"否"| done
  sup --> done
```

#### Mode D：Sync（查不一致）

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Mode D：Sync"])
  d1["1. 读每个 feature 的文档"]
  d2["2. 检查文档内部和文档之间的漂移<br/>（见 Mode D：Sync，第 2 步的检查一节）"]
  d3["3. 按漂移涉及的关注点（concern）给每处<br/>漂移分类，再按权威来源说出哪一边要改<br/>（只写进报告）"]
  later{"先看 Change Log：有一篇文档记的改动<br/>比另一篇更晚吗？"}
  wins["以更晚的那篇为准<br/>（这是文档对文档的问题）"]
  concern{"这处漂移涉及哪个关注点？"}
  ib["预期行为：以 spec 为准；<br/>代码和预期行为矛盾时，<br/>要改的是代码"]
  ci["当前实现：以代码为准；<br/>spec 写的实现和代码不一样时，<br/>要改的是 spec"]
  cs["契约或 schema：以机器可读的那份产物为准；<br/>绝不手工改 spec 去照抄它"]
  unres[/"查出来、解释清楚、摆出两边的证据，然后问；<br/>绝不悄悄选一边，绝不默认把 spec<br/>改成和代码一致"/]
  d4["4. 这个模式里什么都不修"]
  item{"它是哪一类事项？"}
  fmt["格式归 Lint 来修（Mode B）；死链接只报告，<br/>由 spec-write 改"]
  tone["语气和用词属于内容：把每处差别连同<br/>两种写法一起报告；<br/>由 spec-write 来改"]
  d5["5. 报告每一处语义冲突，写明两种立场<br/>和各自的证据；<br/>不改写任何决定"]
  done(["结束：这个模式不改文件，<br/>所以不追加 Change Log"])
  start --> d1
  d1 --> d2
  d2 --> d3
  d3 --> later
  later -->|"是"| wins
  later -->|"否"| concern
  wins --> d4
  concern -->|"预期行为"| ib
  concern -->|"当前实现"| ci
  concern -->|"契约或 schema"| cs
  concern -->|"解决不了：哪个决定<br/>或行为才是对的"| unres
  ib --> d4
  ci --> d4
  cs --> d4
  unres --> d4
  d4 --> item
  item -->|"格式或死链接"| fmt
  item -->|"语气和用词"| tone
  item -->|"语义冲突"| d5
  fmt --> done
  tone --> done
  d5 --> done
```

#### Mode D：Sync，第 2 步的检查

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Mode D：Sync，第 2 步的检查"])
  k1{"语气和用词：同一个概念在两处叫法不同，<br/>或者没有用 CONTEXT.md 术语表里的<br/>术语吗？"}
  f1["漂移：语气和用词"]
  k2{"决定冲突：两篇文档<br/>写了不同的决定吗？"}
  f2["漂移：决定冲突"]
  k3{"spec 漂移：文档和代码对同一个关注点<br/>说法不一，或者文档写的行为<br/>代码已经没有了吗？"}
  f3["漂移：spec 漂移"]
  k4{"引用漂移：文档引用了一个已经不存在的<br/>API、组件或文件吗？"}
  f4["漂移：引用漂移"]
  k5{"重复的事实：同一个事实在两处<br/>靠手工维护吗？"}
  f5["漂移：重复的事实"]
  back(["结束：回到 Mode D：Sync 的第 3 步"])
  start --> k1
  k1 -->|"是"| f1
  k1 -->|"否"| k2
  f1 --> k2
  k2 -->|"是"| f2
  k2 -->|"否"| k3
  f2 --> k3
  k3 -->|"是"| f3
  k3 -->|"否"| k4
  f3 --> k4
  k4 -->|"是"| f4
  k4 -->|"否"| k5
  f4 --> k5
  k5 -->|"是"| f5
  k5 -->|"否"| back
  f5 --> back
```

#### 每个模式都适用的规则

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：任何模式要改一个文件之前"])
  prot{"内容在 PROTECTED 和 END PROTECTED<br/>（或 PROTECTED START 和 PROTECTED END）<br/>两个标记之间吗？"}
  stop(["停止：任何模式都不改它"])
  exm{"这个文件是豁免的吗（docs/INDEX.md、<br/>docs/book、CONTEXT.md、README.md）？"}
  nofm["它不是有类型的文档：不加 frontmatter、<br/>type 或 Change Log"]
  fin{"文档的 state 是 final 吗？"}
  maint["必须有 final_date；维护这篇文档，不重写它；<br/>权威来源按 AUTHORITY-BY-CONCERN.md，<br/>不默认以代码为准"]
  secs["章节可以加，绝不改名或删掉；<br/>必备标题不加编号"]
  supd{"有决定被取代了吗？"}
  strike["它留在 log 里，证据条目也留着：<br/>划掉旧的那一行，链接到取代它的条目；<br/>id 绝不重用"]
  cl["Change Log 是最后一节：往后面追加，<br/>绝不加在前面，绝不删条目"]
  tree{"有文件被新建、移动、<br/>改名或删除吗？"}
  idx["重新生成 INDEX.md"]
  scr{"它是 raw 下面的草稿吗：研究、讨论<br/>或对抗审查的材料？"}
  local["只留在本地：不提交，<br/>也不把 raw 移进 .scratch"]
  std{"SKILL.md 和 SPEC-STANDARD.md 在类型、<br/>路径或名字上不一样吗？"}
  right["以 SPEC-STANDARD.md 为准"]
  done(["结束"])
  start --> prot
  prot -->|"是"| stop
  prot -->|"否"| exm
  exm -->|"是"| nofm
  exm -->|"否"| fin
  nofm --> tree
  fin -->|"是"| maint
  fin -->|"否"| secs
  maint --> secs
  secs --> supd
  supd -->|"是"| strike
  supd -->|"否"| cl
  strike --> cl
  cl --> tree
  tree -->|"是"| idx
  tree -->|"否"| scr
  idx --> scr
  scr -->|"是"| local
  scr -->|"否"| std
  local --> std
  std -->|"是"| right
  std -->|"否"| done
  right --> done
```

#### Change-Driven Sync：由改动带动的同步

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：有东西改了"])
  beh{"是行为变了，还是只有代码变了？"}
  nospec(["结束：spec 不改"])
  ident["找出相关的 spec"]
  review["把它审阅一遍"]
  int{"预期行为变了吗？"}
  upd["更新 spec"]
  code["更新代码"]
  tests["更新测试"]
  verify["验证"]
  done(["结束"])
  start --> beh
  beh -->|"行为"| ident
  beh -->|"只有代码：重构、改名、<br/>内部优化、调整类结构、<br/>迁移框架、换掉<br/>一个实现细节"| nospec
  ident --> review
  review --> int
  int -->|"是"| upd
  int -->|"否"| code
  upd --> code
  code --> tests
  tests --> verify
  verify --> done
```

#### 改动检查清单

按 `SPEC-HEALTH.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：一次实现改动做完了"])
  h1["相关的 spec 已找出"]
  h2["每个受影响的关注点<br/>都找出了权威来源"]
  h3{"已判断：预期行为变了吗？"}
  yesb["spec 已更新"]
  nob["只改了实现：没有改 spec"]
  h4["代码不和预期行为矛盾"]
  h5["测试验证了 spec 里重要的要求"]
  h6["机器可读的契约保持一致"]
  h7["没有引入重复的事实来源"]
  ver{"真的做过一次核实吗？"}
  lv["在核实过的地方更新 last_verified"]
  nolv["不更新 last_verified"]
  conf{"有 spec 和代码的冲突还没解决吗？"}
  rep["报告它；不悄悄解决"]
  done(["结束"])
  start --> h1
  h1 --> h2
  h2 --> h3
  h3 -->|"是"| yesb
  h3 -->|"否"| nob
  yesb --> h4
  nob --> h4
  h4 --> h5
  h5 --> h6
  h6 --> h7
  h7 --> ver
  ver -->|"是"| lv
  ver -->|"否"| nolv
  lv --> conf
  nolv --> conf
  conf -->|"是"| rep
  conf -->|"否"| done
  rep --> done
```

#### 该读哪一种产物

按 `AUTHORITY-BY-CONCERN.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：为了确定一个事实，<br/>动手读任何东西之前"])
  q{"我要确定的是哪个关注点？"}
  des["读这个 feature 的 design<br/>（系统应该做什么）"]
  api{"有机器可读的契约吗：OpenAPI、protobuf、<br/>GraphQL、JSON Schema、event schema、<br/>AsyncAPI？"}
  apir["读契约（它的准确形状）；不要在<br/>Markdown spec 里把它再写一遍"]
  noapi["没有契约：应该是什么样读 design，<br/>现在是什么样读代码；两边不一致按<br/>「权威来源之间有冲突」处理"]
  db["读 migration 和 schema 定义<br/>（数据库实际是什么样）"]
  code["读代码<br/>（系统现在做什么）"]
  tests["读测试（实现是否满足预期行为）；<br/>一个通过的测试不等于一条需求"]
  done(["结束"])
  start --> q
  q -->|"预期行为"| des
  q -->|"API 契约"| api
  q -->|"数据库结构"| db
  q -->|"当前实现"| code
  q -->|"可执行的验证"| tests
  api -->|"是"| apir
  api -->|"否"| noapi
  noapi --> done
  des --> done
  apir --> done
  db --> done
  code --> done
  tests --> done
```

#### 权威来源之间有冲突

按 `AUTHORITY-BY-CONCERN.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：两份权威产物对同一个关注点<br/>说法不一"])
  nov["两边都不悄悄覆盖"]
  w1["逐条过一遍：1. 预期行为是什么？<br/>2. 最近有没有说到它的需求或改动？<br/>3. 有没有明确的产品或业务决定？"]
  w2["4. 代码是有意改的吗？<br/>5. 测试是不是只是记录了当前实现？<br/>6. 有没有线上行为或兼容性的要求？"]
  w3["7. 对这个关注点，<br/>哪份产物是权威？"]
  prod{"是线上系统吗？"}
  keep["绝不因为 spec 读起来更权威，<br/>就自动破坏已有的行为"]
  det{"答案能确定吗？"}
  stop[/"STOP：解释这个冲突，摆出两边的证据，<br/>然后问"/]
  never(["结束：绝不悄悄选一边；预期行为确定之前，<br/>绝不把 spec 或代码改成<br/>和另一边一致"])
  fix(["结束：报告依据，改不权威的那一边：<br/>spec 由 spec-write 改，代码走正常的<br/>改代码流程；不顺手改"])
  start --> nov
  nov --> w1
  w1 --> w2
  w2 --> w3
  w3 --> prod
  prod -->|"是"| keep
  prod -->|"否"| det
  keep --> det
  det -->|"否"| stop
  det -->|"是"| fix
  stop --> never
```

#### 撞名

按 `NAMING.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：给一篇文档定位置（Organize 在新建<br/>之前查，Lint 在整棵树里查）"])
  s1{"两个名字规范化之后一样吗？<br/>（Payment、payment）"}
  s2{"一个名字的词是另一个的子集吗？<br/>（auth 包含在 auth-service 里）"}
  s3{"是同一个词的单数、复数<br/>或常见缩写吗？（doc、docs）"}
  s4{"带连字符的名字，编辑距离不超过 2 吗？<br/>（payment-api、payments-api）"}
  none(["结束：没有撞名"])
  col["撞名：按意图解决，<br/>不是挑一个赢家"]
  which{"是哪一种情况？"}
  merge["并进一个 feature 目录，再按方面<br/>拆它的 design"]
  ren["两个都改名，让每个都认得出（单独的 auth<br/>改成 payment-auth 和 user-auth）"]
  rec["把改名记进受影响的 feature 的<br/>decision-history"]
  logit["改名是一个决定：记下来，<br/>不悄悄做"]
  file["让各个方面的名字互不相同"]
  can{"能让它们互不相同吗？"}
  generic[/"feature 的名字太笼统：提出一个更具体的<br/>新名字，等人确认后再改名"/]
  done(["结束"])
  start --> s1
  s1 -->|"是"| col
  s1 -->|"否"| s2
  s2 -->|"是"| col
  s2 -->|"否"| s3
  s3 -->|"是"| col
  s3 -->|"否"| s4
  s4 -->|"是"| col
  s4 -->|"否"| none
  col --> which
  which -->|"同一个限界上下文<br/>（bounded context）"| merge
  which -->|"不同的上下文，<br/>名字容易混"| ren
  which -->|"一个 feature 里面的<br/>文件撞名"| file
  merge --> done
  ren --> rec
  rec --> logit
  logit --> done
  file --> can
  can -->|"是"| done
  can -->|"否"| generic
  generic --> rec
```

#### 内容分级

按 `CONTENT-PRIORITY.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：给一段内容分级"])
  lost{"把它拿掉：会丢什么？"}
  l1["L1 Decisive（决定性的）：绝不删"]
  l2["L2 Rationale（理由）：移出去或压缩"]
  l3["L3 Alternatives（备选方案）：最先删"]
  l4["L4 Support（支撑材料）：最先删"]
  four{"它是范围之外或非目标、一个假设、<br/>兼容或迁移的约束，<br/>或者一个未决问题吗？"}
  mis["它是 L1，虽然容易被错放成 L2"]
  done(["结束"])
  start --> four
  four -->|"是"| mis
  four -->|"否"| lost
  mis --> l1
  lost -->|"读者会实现出<br/>不一样的东西"| l1
  lost -->|"规则还成立，但<br/>没人知道为什么"| l2
  lost -->|"规则还成立，但没走的<br/>那条路丢了"| l3
  lost -->|"行为方面<br/>什么都没丢"| l4
  l1 --> done
  l2 --> done
  l3 --> done
  l4 --> done
```

#### 精简文档

按 `CONTENT-PRIORITY.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：一篇文档需要变短"])
  t1["1. 清理 feature 的 raw 和 research 下面<br/>超过 90 天、又没有任何地方引用的东西<br/>（见「清理：第 1 到 6 步」一节）"]
  t2["2. 把每一处重复陈述的事实换成链接，<br/>指向拥有它的文档"]
  t3{"3. 剩下的 L4 内容：是研究材料<br/>或很长的日志吗？"}
  mvs["把它移到 feature 的被 git 忽略的 scratch 里，<br/>不直接删"]
  cite{"spec 引用了它吗？"}
  keepl["留一个链接"]
  del4["删掉它"]
  t4{"4. L3 内容：有某个被否决的备选方案，<br/>是唯一能防止这个决定<br/>被重新争论的东西吗？"}
  keep3["留下那个备选方案；<br/>删掉其余的 L3 内容"]
  del3["删掉 L3 内容"]
  t5["5. 压缩 L2：留下理由，<br/>去掉叙述"]
  t6["6. 绝不删 L1"]
  t7{"7. 文档还超过它这个类型的<br/>DSGN-B 硬上限吗？"}
  wrongb["边界划错了"]
  toSplit(["转到：拆分文档"])
  done(["结束"])
  start --> t1
  t1 --> t2
  t2 --> t3
  t3 -->|"是"| mvs
  t3 -->|"否"| del4
  mvs --> cite
  cite -->|"是"| keepl
  cite -->|"否"| t4
  keepl --> t4
  del4 --> t4
  t4 -->|"是"| keep3
  t4 -->|"否"| del3
  keep3 --> t5
  del3 --> t5
  t5 --> t6
  t6 --> t7
  t7 -->|"是"| wrongb
  t7 -->|"否"| done
  wrongb --> toSplit
```

#### 拆分文档

按 `NAMING.md` 和 `SKILL.md` 的 Splitting and collisions 一节画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：拆分文档"])
  dh{"它是 decision-history 吗？"}
  dhn["它不受篇幅上限限制，也绝不精简；<br/>它可以拆成分篇"]
  cap{"一个文件会超过它这个类型的<br/>DSGN-B 硬上限吗？"}
  nosplit(["结束：不拆；默认每个 feature<br/>每个类型一个文件"])
  bnd{"有一条边界吗：限界上下文、领域、<br/>归属的分界或生命周期？"}
  never(["停止：绝不为了凑行数而拆"])
  type{"哪一种类型？"}
  noun["分篇用一个限界上下文的名词命名，绝不用<br/>数字（payment-design-authorization.md）"]
  seq["分篇用补零的序号加上阶段<br/>或时期的名字命名<br/>（payment-impl-plan-01-schema.md）"]
  entry["入口文件 FEATURE-TYPE.md 必须存在：<br/>它放全局的 L1 约束和到每个分篇的链接，<br/>绝不是空壳"]
  partl["分篇文件只需要一个回到<br/>design 入口的链接"]
  chk["把每个新文件名同已有的对一遍<br/>（见「撞名」一节）"]
  done(["结束"])
  start --> dh
  dh -->|"是"| dhn
  dh -->|"否"| cap
  dhn --> seq
  cap -->|"是"| bnd
  cap -->|"否"| nosplit
  bnd -->|"是"| type
  bnd -->|"否"| never
  type -->|"prd、design、<br/>test-plan、how-to"| noun
  type -->|"impl-plan"| seq
  noun --> entry
  seq --> entry
  entry --> partl
  partl --> chk
  chk --> done
```

#### 什么该写进 spec

按 `SPEC-SCOPE.md` 和 `CONTENT-PRIORITY.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：一段内容可能要写进 spec"])
  impl{"实现可以变，而外部看得见的行为<br/>不变吗？"}
  code["它是实现细节：属于代码，<br/>不属于任何内容级别；<br/>spec 不应该改"]
  home{"同一个事实已经出现在<br/>另一篇文档里吗？"}
  link["不要再写一遍：放一个链接，指向<br/>拥有它的文档（链接算 L4）"]
  desc["把它写出来：是什么和为什么、契约、<br/>不变量、约束、预期行为、错误语义、<br/>状态转换、对外交互"]
  done(["结束"])
  start --> impl
  impl -->|"是"| code
  impl -->|"否"| home
  home -->|"是"| link
  home -->|"否"| desc
  code --> done
  link --> done
  desc --> done
```

#### 加载 spec 上下文

按 `SPEC-SCOPE.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：agent 做一个任务需要 spec 上下文"])
  load["按这个顺序加载下一项：1. 全局规则，<br/>2. 相关的领域 spec，3. 架构，4. 契约，<br/>5. 例子和测试，6. 代码"]
  ans{"任务能回答了吗？"}
  most{"一个窄的问题经常要读<br/>大半篇 spec 吗？"}
  recut["spec 的边界划错了：重新划，<br/>不要去加大上下文预算"]
  done(["结束：停止加载"])
  start --> load
  load --> ans
  ans -->|"是"| most
  ans -->|"否"| load
  most -->|"是"| recut
  most -->|"否"| done
  recut --> done
```

#### 清理：第 1 到 6 步

按 `CLEANUP.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：用户要清理 raw 或 research，<br/>或者 docs/state/spec-cleanup 下面<br/>有一份清理清单在等"])
  k1[["1. 扫描：python3 spec_cleanup_scan.py REPO<br/>（它只读；它为每个 worktree 打印<br/>一份清单的路径）"]]
  nt{"有清单写着「没有查 tracker」吗？"}
  fixT["这样的清单不能用：用 gh 登录，<br/>或者传 --tracker OWNER/REPO"]
  k2["2. 读清单上「内容已读」一格为空的<br/>每个文本文件<br/>（见「清理：第 2 步，一行」一节）"]
  k3["3. 「部分清理」而且「保留」一格为空的行<br/>（见「清理：第 3、4 步，一行」一节）"]
  k4["4. 「可能被引用」的行<br/>（见「清理：第 3、4 步，一行」一节）"]
  k5[/"5. 把清单交给用户：它的完整路径、<br/>每个类别有多少行，<br/>以及你会保留什么、为什么"/]
  how{"用户怎样确认？"}
  self["用户在一行的最后一格<br/>写「确认」"]
  fill["只给用户点名的行填上「确认」，<br/>别的行不填"]
  cells["「引用」「引用校验」「校验和」三格保持原样：<br/>第二个脚本会比对它们"]
  k6[/"6. 请用户在终端里运行第二个脚本；<br/>给出带完整路径的两条命令：<br/>先带 --dry-run，再不带"/]
  done(["结束：由人来运行 spec_cleanup_apply.py"])
  start --> k1
  k1 --> nt
  nt -->|"是"| fixT
  nt -->|"否"| k2
  fixT --> k1
  k2 --> k3
  k3 --> k4
  k4 --> k5
  k5 --> how
  how -->|"自己写在清单里"| self
  how -->|"告诉你是哪几行"| fill
  self --> cells
  fill --> cells
  cells --> k6
  k6 --> done
```

#### 清理：第 2 步，一行

按 `CLEANUP.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：清理：第 2 步，「内容已读」<br/>一格为空的一行"])
  conf["没有人确认过这一行，也要读：<br/>用户做决定之前，<br/>需要知道里面有什么"]
  folder{"是一个目录的行吗？"}
  rf["读目录里的文本文件"]
  r1["读这个文本文件"]
  readq{"文件读过了吗？"}
  nofill(["停止：没读过的文件，<br/>绝不填这一格"])
  look["找出结论和决定；每一条都到<br/>同一个 feature 的 spec 文档里<br/>去查"]
  miss{"有结论不在<br/>spec 文档里吗？"}
  okc["在「内容已读」里写<br/>「没有未进规格的结论」"]
  mv["把「类别」改成「先搬再清」，清空「建议」，<br/>在「内容已读」里写明是哪条结论、<br/>该进哪篇文档"]
  never["这样的行绝不会被执行"]
  sw[["spec-write 把这条结论搬进去"]]
  again(["结束：重新扫描"])
  done(["结束"])
  start --> conf
  conf --> folder
  folder -->|"是"| rf
  folder -->|"否"| r1
  rf --> readq
  r1 --> readq
  readq -->|"是"| look
  readq -->|"否"| nofill
  look --> miss
  miss -->|"否：都在，<br/>或者没有结论"| okc
  miss -->|"是：缺了一条"| mv
  okc --> done
  mv --> never
  never --> sw
  sw --> again
```

#### 清理：第 3、4 步，一行

按 `CLEANUP.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：清理：第 3、4 步，一行"])
  cat{"这一行是哪个类别？"}
  empty{"3. 「保留」一格是空的吗？"}
  chk["脚本填的范围来自引用里的<br/>锚点或行号：<br/>核对它对不对"]
  read["读引用这个文件的那句话，<br/>判断它依据的是哪几节"]
  tell{"判断得出来吗？"}
  wr["把它们的行号写进「保留」，形如<br/>3-20, 41-60，「建议」里也写同样的"]
  leave["让这一格空着：<br/>这一行就会被跳过"]
  m1["4. 这个名字在某处出现，但不能确定指的是<br/>这个文件：打开「引用」里列的每篇文档，<br/>不只看清单里给出的句子"]
  m2[/"告诉用户你的判断，<br/>以及依据的是哪一句"/]
  m3["不要把它当作建议写进清单"]
  other(["结束：第 3、4 步不动这一行"])
  done(["结束"])
  start --> cat
  cat -->|"部分清理"| empty
  cat -->|"可能被引用"| m1
  cat -->|"其他类别"| other
  empty -->|"是"| read
  empty -->|"否"| chk
  chk --> done
  read --> tell
  tell -->|"是"| wr
  tell -->|"否"| leave
  wr --> done
  leave --> done
  m1 --> m2
  m2 --> m3
  m3 --> done
```

#### 清理：绝不做的事

按 `CLEANUP.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：清理过程中的任何时候"])
  q1{"你正要运行 spec_cleanup_apply.py 吗？<br/>比如因为用户说：这些我确认了，<br/>去删掉吧"}
  s1(["停止：不要运行；由人在终端里运行；<br/>不要替它模仿一个终端"])
  q2{"你正要用别的任何办法删除、移动<br/>或裁剪清单上的文件吗？"}
  s2(["停止：不要做"])
  done(["结束：继续"])
  start --> q1
  q1 -->|"是"| s1
  q1 -->|"否"| q2
  q2 -->|"是"| s2
  q2 -->|"否"| done
```

#### 清理：scan 脚本列出什么

按 `spec_cleanup_scan.py` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：运行 spec_cleanup_scan.py REPO"])
  trk{"读得到 tracker 里未关闭的 issue 吗<br/>（gh、--tracker 或 --issues）？"}
  mark["每份清单都标上「没有查 tracker」：<br/>可以读，但不能用来删除"]
  each["对每个 worktree：看 feature 的 raw 或<br/>research 下面的每个文件"]
  site{"这个文件属于一个导出的<br/>网页目录吗？"}
  fold{"目录里的文件全都超过 90 天、都属于<br/>这个 checkout 自己，而且没有一个<br/>被明确引用吗？"}
  fmaybe{"目录里有名字在某处出现，<br/>但不能确定指的是这个文件吗？"}
  dup{"有另一个文件内容相同吗<br/>（不管多旧）？"}
  role{"它是哪一份副本？"}
  duprow["「重复」行：删除，留另一份副本"]
  old{"它超过 90 天，而且属于<br/>这个 checkout 自己吗？"}
  notl(["结束：不上清单"])
  asset{"它是某个旧页面还在用的<br/>样式、脚本或图片吗？"}
  sure{"它被明确引用了吗？"}
  big{"它是超过 200 行的文本文件吗？"}
  known{"引用写明了是哪一节吗<br/>（锚点或行号）？"}
  part1["「部分清理」行，「保留」里写要留的行<br/>（要留的是整个文件时，不出这一行）"]
  part2["「部分清理」行，「保留」为空：由 agent 读<br/>引用它的那句话，再填上"]
  maybe{"它的名字在某处出现，<br/>但不能确定指的是这个文件吗？"}
  mrow["「可能被引用」行，不给建议"]
  wrow["「整份可删」行：删除（网页目录<br/>整个一起走）"]
  done(["结束：这一行写进<br/>docs/state/spec-cleanup/DATE-candidates.md"])
  start --> trk
  trk -->|"是"| each
  trk -->|"否"| mark
  mark --> each
  each --> site
  site -->|"是"| fold
  site -->|"否"| dup
  fold -->|"是"| fmaybe
  fold -->|"否"| notl
  fmaybe -->|"是"| mrow
  fmaybe -->|"否"| wrow
  dup -->|"是"| role
  dup -->|"否"| old
  role -->|"要留的那一份：最新的，<br/>有被引用的优先"| notl
  role -->|"另一份副本，<br/>没有被引用"| duprow
  role -->|"另一份副本，被引用了"| old
  duprow --> done
  old -->|"是"| asset
  old -->|"否"| notl
  asset -->|"是：那个页面没了之后，<br/>它才会上清单"| notl
  asset -->|"否"| sure
  sure -->|"是"| big
  sure -->|"否"| maybe
  big -->|"是"| known
  big -->|"否"| notl
  known -->|"是"| part1
  known -->|"否"| part2
  part1 --> done
  part2 --> done
  maybe -->|"是"| mrow
  maybe -->|"否"| wrow
  mrow --> done
  wrow --> done
```

#### 清理：apply 脚本，清单

按 `spec_cleanup_apply.py` 和 `CLEANUP.md` 画成；这个脚本由人运行，skill 绝不运行它。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：人运行 spec_cleanup_apply.py"])
  tty{"它是在终端里运行的，<br/>或者带了 --dry-run 吗？"}
  ref1(["停止：拒绝；只有人在终端里<br/>才能运行它"])
  lock{"同一个脚本正在<br/>另一个窗口里运行吗？"}
  ref2(["停止：拒绝"])
  haslist{"给了清单吗？"}
  valid{"清单能用吗：是为这个工作目录做的，<br/>不到 7 天，查过 tracker，行读得懂，<br/>docs/state 被 git 忽略？"}
  ref3(["停止：整份清单被拒绝；<br/>什么都不移动"])
  conf{"有哪一行的最后一格写了「确认」吗？"}
  nothing["什么都不做"]
  reach{"连得上 tracker，<br/>能把引用再查一遍吗？"}
  rows["每个确认过的行再检查一遍（见「清理：<br/>apply 脚本，一行」一节）；它打印<br/>哪些会处理、哪些被跳过"]
  dry{"带了 --dry-run 吗？"}
  dryend["只是演练：什么都不移动"]
  good{"还有要处理的行吗？"}
  ask[/"它请人输入<br/>行数"/]
  num{"数字对吗？"}
  nomove["什么都不移动"]
  carry["每一行再检查一次，然后执行；<br/>log.md 为每个被清走的文件和<br/>每个被跳过的行各记一行"]
  trash(["转到：清理：apply 脚本，回收站"])
  start --> tty
  tty -->|"是"| lock
  tty -->|"否"| ref1
  lock -->|"是"| ref2
  lock -->|"否"| haslist
  haslist -->|"是"| valid
  haslist -->|"否"| trash
  valid -->|"是"| conf
  valid -->|"否"| ref3
  conf -->|"是"| reach
  conf -->|"否"| nothing
  nothing --> trash
  reach -->|"是"| rows
  reach -->|"否"| ref3
  rows --> dry
  dry -->|"是"| dryend
  dry -->|"否"| good
  dryend --> trash
  good -->|"是"| ask
  good -->|"否"| trash
  ask --> num
  num -->|"是"| carry
  num -->|"否"| nomove
  nomove --> trash
  carry --> trash
```

#### 清理：apply 脚本，一行

按 `spec_cleanup_apply.py` 和 `CLEANUP.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：清理：apply 脚本，<br/>一个确认过的行"])
  cat{"类别是「整份可删」「部分清理」<br/>「重复」或「可能被引用」吗？"}
  sk1["「先搬再清」的行必须先搬进 spec；<br/>不认识的类别不处理"]
  path{"路径是 raw 或 research 里面真实的文件<br/>或目录，不是链接，而且还在吗？"}
  same{"内容和扫描时一样，<br/>而且没有未提交的改动吗？"}
  readc{"「内容已读」一格填了吗<br/>（对文本文件）？"}
  cited{"「整份可删」或「重复」的行现在被引用了，<br/>「可能被引用」的行被明确引用了，<br/>或者引用和扫描时不一样了吗？"}
  kind{"哪个类别？"}
  partk{"「保留」里写的是行号吗，<br/>例如 3-20, 41-60？"}
  cut["只留下要保留的行，顶上加一条说明；<br/>整个文件在 git 历史里，<br/>或者有一份副本进回收站"]
  dupk{"要留的那份副本还在，<br/>而且没变吗？"}
  ign{"这个文件是被 git 忽略的，<br/>还是已提交的？"}
  mvt["它移到 docs/state/spec-cleanup/trash/<br/>TIME/OLD-PATH；要拿回来，<br/>就把它移回原来的路径"]
  rm["git rm，不提交；提交按<br/>仓库的规则来"]
  skip(["结束：这一行被跳过，原因记在<br/>log.md 里；要处理它就重新扫描"])
  done(["结束：log.md 为这个文件记一行"])
  start --> cat
  cat -->|"是"| path
  cat -->|"否"| sk1
  sk1 --> skip
  path -->|"是"| same
  path -->|"否"| skip
  same -->|"是"| readc
  same -->|"否"| skip
  readc -->|"是"| cited
  readc -->|"否"| skip
  cited -->|"是"| skip
  cited -->|"否"| kind
  kind -->|"部分清理"| partk
  kind -->|"重复"| dupk
  kind -->|"整份可删或<br/>可能被引用"| ign
  partk -->|"是"| cut
  partk -->|"否"| skip
  cut --> done
  dupk -->|"是"| ign
  dupk -->|"否"| skip
  ign -->|"被 git 忽略"| mvt
  ign -->|"已提交"| rm
  mvt --> done
  rm --> done
```

#### 清理：apply 脚本，回收站

按 `spec_cleanup_apply.py` 和 `CLEANUP.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：清理：apply 脚本，回收站"])
  due{"回收站里有放满<br/>30 天的东西吗？"}
  none(["结束：没有要删的"])
  list["它列出这些文件：一旦删除，<br/>就找不回来"]
  dry{"带了 --dry-run 吗？"}
  dend(["结束：什么都不删"])
  ask[/"它再问一次：人输入<br/>文件数"/]
  num{"数字对吗？"}
  keep(["结束：回收站保持原样"])
  del["这些文件被永久删除；<br/>log.md 为每个文件记一行"]
  done(["结束"])
  start --> due
  due -->|"是"| list
  due -->|"否"| none
  list --> dry
  dry -->|"是"| dend
  dry -->|"否"| ask
  ask --> num
  num -->|"是"| del
  num -->|"否"| keep
  del --> done
```

## User Stories

- 作为调用 skill 的人，我想知道每个 skill 什么时候用、要给它什么、它会产出什么。
- 作为审查的人，我希望写和审的职责不重叠，每条标准规则只在一个地方有正式说法。
- 作为维护 skill 的人，我希望修改 `SKILL.md` 不会悄悄改变契约；契约要变，先改本篇。

## Implementation Decisions

- **以谁为准：** 以本篇为准。`SKILL.md` 和本篇冲突时，先改本篇，再改 `SKILL.md`。这条沿用「按关注点分权威」的原则（document-standard 的 DSGN-G）。
- **故意不定义：** 失败处理、迁移、信息来源可信度分级、数据清理；版本只是来源标记，每次 build 末位加 1（[ARD-CK](../decision-history/spec-driven-development-decision-history.md#ard-ck)，重述已划掉的 ARD-AF）。
- **四个例子：** spec-write、spec-review 的正文都要提到盖 shed、北京旅游、数学题、股票（PRD-Q）。它们只是说明用的例子，不是本仓库的 gold。
- **暂时测不了的：** 阶段编排的执行效果（wayfinder 写没写规则由 TST-AA 检查）、单次改动大小、不同模型之间的偏差，按 PRD-I 标为 `Unverified`。

## Testing Decisions

- TST-S：spec-write、spec-review 的 `SKILL.md` 都包含四个例子。
- TST-O、TST-P：PRD 的每条需求都能在 design 里找到对应；归属、证据、`UNKNOWN` 写得对。
- TST-Q：mock MCP 调用打印出记录，并且没有真实副作用。
- TST-V：每篇文档本科生读得懂。
- TST-AA：wayfinder 的 `SKILL.md` 写明进度规则。
- TST-AE：提交说明里缺 `Tracker:` 一行或 `Spec-Review:` 一行时，git 钩子拦下提交。
- 暂时测不了：阶段编排的执行效果（pipeline design 的 PIPE-A-D、PIPE-A-E、PIPE-H）、单次改动大小（PRD-C）、不同模型之间的偏差（[ARD-CJ](../decision-history/spec-driven-development-decision-history.md#ard-cj)）。

## Out of Scope

- 故意不定义的事项，见上面 Implementation Decisions。
- 已有不合规文档的迁移。
- 每个 skill 具体的 prompt 措辞，由 `SKILL.md` 自己决定。

## Further Notes

- 新增 skill 时，先在本篇的表里加一行，再写它的 `SKILL.md`。
- 契约改了，要同步检查 document-standard 和 pipeline 里相关的 DSGN、PIPE 规则。

## Alternatives Considered

- **合成一个 skill：** 放弃。写和审必须分开，自己审自己写的东西看不出问题（[ARD-AJ](../decision-history/spec-driven-development-decision-history.md#ard-aj)）。
- **把契约直接写进 `SKILL.md`：** 放弃。那样 `SKILL.md` 就成了权威，契约没有独立的位置，改 skill 时也没有东西能拦住越界的修改。

## Drawbacks

- 多了一层：改 skill 的行为，要同时改本篇和 `SKILL.md`。

## Risks and Mitigations

- **`SKILL.md` 和本篇慢慢不一致：** 冲突时以本篇为准；spec-review 审 skill 时对照本篇。

## Open Questions

本 feature 的未决问题统一记在 [parent design 的 Open Questions](spec-driven-development-design.md#open-questions)。和本篇有关的是 QUES-A（交付的 skill 怎么带上标准文件）和 QUES-C（新工具要不要进契约表）。

## Reversibility

- 契约修改可以撤回：改回本篇和 `SKILL.md` 即可，没有数据要迁移。
- 新增 skill 只要在表里加一行；去掉一个 skill，要同一批修改 pipeline design 和 test-plan。

## Change Log

| Date | Change |
|------|--------|
| 2026-11-04 | Initial creation; four skill contracts, shared capabilities, testing pointers |
| 2026-11-07 | 契约改为 spec-write 与 spec-review；标准两份文档（ARD-AJ） |
| 2026-11-07 | part 链回 spec-driven-development-design.md（ARD-AV） |
| 2026-11-20 | 全文改写为完整句子；Problem Statement 写明为什么需要契约；Alternatives 不再引用已推翻的 ARD-AB；Open Questions 链到 parent 的唯一问题清单；加入可读性的落点与 TST-V（ARD-BK、ARD-BO） |
| 2026-11-20 | 第 1 轮审查后：契约表加 spec-organize 一行，写明它是内部工具、不交付；PIPE 子条款编号改为字母（ARD-BR） |
| 2026-11-20 | 第 2 轮审查后：标准文件改为三份（ARD-BX）；spec-organize 修格式同样受改动上限约束（ARD-BV）；改动上限写成「超过 10 行或超过 200 字符」都算超 |
| 2026-11-20 | 第 3 轮审查后：交付物改链 ARD-BX（ARD-BH 已被它取代） |
| 2026-11-24 | 故意不定义：版本改为来源标记（ARD-CC） |
| 2026-11-24 | 交付物加上 wayfinder（ARD-CH）；spec-review 另读三份审查参考（ARD-CI） |
| 2026-11-24 | 第 8 轮审查后：spec-write 加重建网页职责（ARD-CF）；四个例子只要求 spec-write、spec-review；wayfinder 阻塞以 QUES 为准 |
| 2026-11-24 | 第 9 轮审查后：开头改为三个交付 skill；链到已划掉 ARD 的地方改链 |
| 2026-11-24 | 第 12 轮审查后：spec-write 的改动上限写上新建文件例外（ARD-CE） |
| 2026-11-24 | 第 19 轮审查后：Testing Decisions 加 TST-AA |
| 2026-11-25 | 第 25 轮审查后：wayfinder 每个 SDD 任务都用 |
| 2026-11-26 | 能力表加一行：研究类题目的文档（ARD-CM） |
| 2026-11-27 | 研究类题目一行加上 ARD-CO |
| 2026-12-05 | spec-write 动笔前先启动 wayfinder；审查记录写进提交说明；Testing Decisions 加 TST-AE（ARD-CQ） |
| 2026-12-05 | 审查后：spec-review 的产出写明报告文件，供提交说明的 `Spec-Review:` 一行引用 |
| 2026-12-07 | wayfinder 有要定的事才用，读地图 issue；TST-AE 改查 `Tracker:` 一行（ARD-CT） |
| 2026-12-25 | 新增 Flow 一节：spec-write、spec-review、spec-organize 的流程图（ARD-DH）；改 skill 先改 spec |
| 2026-12-25 | Flow 消除自相矛盾（tracker #94）：Sync 不改文件，也不追加 Change Log（IMPL-AK）；spec-review 先问审查哪棵树。没有改的两处：Lint 修不修死链见 parent 的 QUES-G，REJECTED 和 ACCEPTED 的条件见 QUES-H |
| 2026-12-25 | spec-review 的 Flow：只有 MUST 标准不过才 REJECTED；没过的 SHOULD、NICE 另列一张表；SIGNED 只加在通过的标准上（ARD-DK） |
| 2026-12-25 | spec-write 的 Flow 补上 3 个「没有写」的分支（tracker #94）。依据：重组没得到授权就拆开，按 PRD-C；被拒绝的提议不写进判断，按「Write what the human accepted」；个人题目没装插件时按 ARD-CV。提交被 hook 拦下后补上缺的那一行再提交，和 wayfinder 一致（PIPE-A-D）。写成规则的是 agent |
| 2026-12-25 | 补上三个「没有写」的分支（没有契约、冲突有答案、feature 名太笼统），死链接改为只报告（parent 的 QUES-G）；都是 agent 定的 |
