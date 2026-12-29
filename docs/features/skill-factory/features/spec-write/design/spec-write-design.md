---
feature: spec-write
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-28
---

# spec-write — 写和改 spec 文档

本篇是 `spec-write` 这个 skill 的权威 spec。源文件是 `skills/spec-write/SKILL.md`；两边不一致时以本篇为准，先改本篇，再改 `SKILL.md`。
需求见 [PRD](../prd/spec-write-prd.md)，决策见 [decision-history](../decision-history/spec-write-decision-history.md)。
它和别的 SDD skill 怎么分工，见 [SDD 的 skill 契约](../../../../spec-driven-development/design/spec-driven-development-design-skill-contracts.md)；它在整条链上的位置，见 [从 spec 到代码的 skill 链](../../../design/skill-factory-design-chain-delivery.md)。

## Problem Statement

spec 文档由不同的会话、不同的模型来写。没有统一的写法时，文档会放错位置、缺章节，或者一次改得太多，让人没法逐处审查。

## Solution

做 spec 的事从这个 skill 开始：它先告诉用户现在在哪一步（DSGN-G）。
一个 skill 负责所有要提交的 spec 文档：先找到这件工作记在 tracker 的哪里，读三份标准文件，再判断新建哪篇或改哪几篇，然后小步修改。

## User Stories

见 [PRD](../prd/spec-write-prd.md) 的 `## User Stories` 一节。

## Implementation Decisions

行为写在 `SKILL.md` 里，规则写在标准文件里，决定写在 SDD 的 decision-history 里。[decision-history](../decision-history/spec-write-decision-history.md#别处定下的决定) 有一张表，写明每件事记在哪一条。

## Design

**DSGN-A 契约。** 下表原来是 SDD 的 skill 契约里的一行，规定这个 skill 的边界（PRD-A 到 PRD-F、PRD-H）。

| 项 | 内容 |
|---|---|
| 什么时候用 | 开始做 spec 的事；新建或修改 spec 文档 |
| 输入 | 用户的意图；三份标准文件 |
| 产出 | 改好的文档；改完告诉用户网页没更新、问要不要重建，commit 前必须重建（[SDD 的 ARD-CF](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-cf)） |
| 不能做的事 | 没有先找到这件工作的地图或工单就动笔（[SDD 的 ARD-CQ](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-cq)、[ARD-CT](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-ct)）；动笔前没判断「新建哪篇、还是改哪几篇」；修改已有文件时一次超过上限而没有申请到例外（SDD 的 ARD-ED；上限多大、什么不算在内，见 SDD 的 [PRD-C](../../../../spec-driven-development/prd/spec-driven-development-prd.md)、SDD design 的 [DSGN-A](../../../../spec-driven-development/design/spec-driven-development-design.md#dsgn-a) 和 [SDD 的 ARD-CE](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-ce)）；悄悄改动上游文档 |

**DSGN-B 标准不写在 skill 里。** 路径、章节、编号和行数的规则在三份标准文件里：`SPEC-STANDARD.md`、`SPEC-PRESENTATION.md` 和 `SPEC-HTML-STANDARD.md`。skill 只说什么时候读、怎么用（PRD-A）。
`SPEC-STANDARD.md` 很长，一次改动通常只用到其中一部分。所以第 2 步有一张表，按这次做的事列出要读哪几节：第一行是每次都要读的，其余各行按文档类型和动作分。一件事对上几行，就把这几行都读；拿不准时读整份。标准里的每一节都必须出现在这张表里，标准加了一节，表也要加（PRD-A）。

**DSGN-C 谁来检查。** 四个例子由 `test_skill_examples.py` 查（PRD-E）。提交说明里的 `Tracker:` 和 `Spec-Review:` 两行由 git 钩子查（PRD-B）。第 2 步的表有没有漏掉标准的某一节，由 `test_tst_bo_spec_write_entry.py` 查（DSGN-B）。单次修改的大小没有自动检查（PRD-C），SDD 按它的 [PRD-I](../../../../spec-driven-development/prd/spec-driven-development-prd.md) 标为 `Unverified`。

**DSGN-D 脚本从哪里运行。** 检查脚本和建站脚本用 plugin 目录 `tools/` 下的那一份，在正在写 spec 的仓库里运行；改 the-super-lab 自己时用那个检出里的 `tools/`（[SDD 的 ARD-DU](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-du)）。仓库没有提交钩子、用户想要时，skill 告诉用户 `enable_commit_hook.sh` 这条命令，不自己运行。

每次做法都一样的步骤由脚本做，skill 只写运行之前要判断什么、脚本回答以后怎么办（[SDD 的 ARD-EM](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-em)）。下表列出每个脚本管哪几步。命令的写法见 document-standard 的 [DSGN-P](../../../../spec-driven-development/features/document-standard/design/document-standard-design.md#dsgn-p--写固定格式的脚本)、spec-ticket 的 [DSGN-T](../../spec-ticket/design/spec-ticket-design.md) 和 spec-checks 的 [DSGN-C](../../../../spec-driven-development/features/spec-checks/design/spec-checks-design-rules.md#dsgn-c--spec-检查器)。

| 脚本 | 在哪一步用 | 留给 AI 判断、或者要问人的 |
|---|---|---|
| `sdd_tracker.py resume` | 第 1 步：交接、文档、阻塞的问题；feature 有了记录才有 `Tracker:` 那一行 | 这件工作要开地图还是开一张工单：剩下的问题要在这次对话之外访谈、调研或做原型，才开地图 |
| `spec.py new` | 第 3 步：建文件；名字和已有的太像就拒绝 | 新建还是修改；feature 的名字由人确认；撞名时合并还是改名由人选 |
| `spec.py cite` | 第 4 步：引用的链接 | 两段话是不是同一个意思，以哪一篇为准 |
| `spec.py id`、`spec.py index` | 第 7、8 步：编号、INDEX | 无 |
| `run_spec_checks.py`、`spec.py log` | 第 9 步：检查；第 13 步以后，正文不再改时：Change Log 的一行和版本号 | 点了需求编号的那一条是不是真的做到了需求；这次改动算哪一种 |
| `build_sdd_site.py --check` | 第 15 步和提交之前：哪些网页过期 | 现在要不要重建，问人 |
| `spec.py decide`、`spec.py mark` | 写决定，写任务、用例和问题的状态 | 要不要记这条决定，原因是什么；测试是不是真的跑过 |
| `run_spec_checks.py --ready` | 写 impl-plan 和 test-plan 之前：还缺什么 | design 写的接口和边界够不够开始做 |

`spec.py new` 只在 feature 目录已经有了的时候建文件；没有时它拒绝，并说出怎么建目录（`ww feature create`，或者 `mkdir -p`）。检查结果里属于别的 feature 的文档的问题，只告诉用户，除非是这次改动引起的。
脚本要的名字、原因和回答只能来自人，AI 不编。脚本拒绝时照它说的做，不绕过它自己手写。脚本不在、或者运行不了时，照 `SPEC-STANDARD.md` 手写，并告诉用户。

**DSGN-E 版本号和决定之间的依赖。** 规则归 SDD（document-standard 的 [DSGN-E](../../../../spec-driven-development/features/document-standard/design/document-standard-design.md#dsgn-e--格式)、[DSGN-J](../../../../spec-driven-development/features/document-standard/design/document-standard-design.md#dsgn-j--decision-history-怎么写)；它的 [ARD-DN](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-dn)、[ARD-DO](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-do)）。格式由脚本写（DSGN-D），这个 skill 判断或者去问的有四件事：这次改动算哪一种，版本号由 `spec.py log` 算；新决定靠哪几条决定成立；推翻或改了一条决定以后，`spec.py decide` 点名的每一条都拿去问人，保留、改还是作废，再用 `spec.py mark` 记进那一条的附录；spec-review 复议过的决定（SDD 的 ARD-EC），人答保留就用 `spec.py mark` 记一行 `Challenged`，没有 ARD 的先补一条，人答改就写新决定。不替人选，人没有给过的原因不写。

**DSGN-F 措辞检查。** 第 13 步的最后一项（PRD-G）。中文句子用 `humanizer-zh`，英文句子用 `humanizer`；这两个 skill 都是从别人的仓库导入的，专门去掉文字里的 AI 味。

- 只管这次写的或改的正文，同一篇里别的旧文字不动。标题、编号、链接、表头、固定取值、代码、流程图、引文和作者原话都不动。
- 不加事实、数字和例子，`humanizer` 自己允许补充时也不加；理由、出处、`UNKNOWN`、条件和术语的解释不删。
- 和三份标准文件冲突时，听标准文件的。
- 改完逐句对照原文，意思变了的退回。
- 没装对应的 skill 就跳过，并告诉用户。

**DSGN-G 起点。** 做 spec 的事从这个 skill 开始，用户不用先知道别的 SDD skill（PRD-H，[SDD 的 ARD-EI](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-ei)）。第 0 步先弄清现在在哪一步，看三处：检出的 `AGENTS.local.md`（旧名字见 skill-factory 的 [DSGN-BV](../../../design/skill-factory-design.md)）里有没有 feature；`docs/features/<f>/` 下有哪些文档；用户这次带来了什么。然后用最多三行告诉用户：现在在哪一步，这次做什么，做完以后是什么。说完接着往下做，不等用户回话；这三处看得出来的事不问用户。

下表用到四个词。检出是仓库的主目录，或者它的一个 worktree。hook 是 walter-worker 装的脚本，Claude Code 改文件之前自动运行它，检出没有 feature 时它拒绝修改。Skill 工具是 agent 用来加载另一个 skill 的工具。分拣表是 spec-ingest 把材料拆成一条一条、标好各归哪种文档的表。

| 现在的情况 | 怎么走 |
|---|---|
| 还没有 feature：检出的 `AGENTS.local.md` 里没有 feature，或者 feature 还没有目录 | 和用户定下这件事归哪个 feature；装了 walter-worker 时，用 `ww feature activate` 把它设进这个检出，hook 拒绝修改时给出的也是这条命令（SDD pipeline 的 [PIPE-H-J](../../../../spec-driven-development/features/pipeline/design/pipeline-design-feature-context.md#pipe-h-j--没有-feature-时怎么补)）。先设好再用脚本写文件，因为 hook 不一定认得出脚本写的文件。然后从第 1 步做起。目录等人确认名字和拆分以后才建（第 3 步） |
| 手里有材料、还没有文档：结论已经在对话里，或者在本地的 md、pdf、txt 文件里，spec-ingest 还没有分拣过 | 用 Skill 工具调用 spec-ingest；它把分拣表交回来，再从第 1 步做起。带着分拣表回来时不再调用它 |
| 有草稿要写完 | 从第 1 步做起 |
| 要改已有的文档 | 从第 1 步做起 |
| 写完了等审查 | 从第 14 步做起 |

做完以后是什么：前四种情况是审查（第 14 步），审查以后是提交。impl-plan 审查并提交以后是 spec-ticket 开工单；这一步只告诉用户，不自己运行。

审查这一步（第 14 步）：提交前先问要不要跑 spec-review；哪种提交不用问、用户说不跑怎么记，见 SDD pipeline 的 [PIPE-A-D](../../../../spec-driven-development/features/pipeline/design/pipeline-design.md#pipe-a--流程必须做到的事)。用户说要，就用 Skill 工具调用 spec-review，在同一个会话里；报告写完以后回到第 14 步。用户在别的时候要求审查，直接调用，不再问。spec-review 仍然可以单独叫。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

图按 `skills/spec-write/SKILL.md` 画成。标准文件里写着、`SKILL.md` 只指过去的分支也画在这里。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

### 起点：第 0 步

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：skill 被调用"])
  s0["0. 看三处，弄清现在在哪一步：AGENTS.local.md 里<br/>有没有 feature；docs/features 下有哪些文档；<br/>用户这次带来了什么"]
  tell["用最多三行告诉用户：现在在哪一步、<br/>这次做什么、做完以后是什么；<br/>说完接着做，不等回话"]
  where{"是哪一种情况？"}
  nofeat["还没有 feature：和用户定下这件事归哪个 feature；<br/>装了 walter-worker 时，先用 ww feature activate 设好；<br/>目录等人确认名字和拆分以后才建（第 3 步）"]
  ingest[["手里有材料、还没有文档，spec-ingest 还没有<br/>分拣过：用 Skill 工具调用 spec-ingest，<br/>它把分拣表交回来"]]
  toP(["转到：Process：第 1 到 5 步"])
  toRev(["转到：提交之前"])
  start --> s0
  s0 --> tell
  tell --> where
  where -->|"还没有 feature"| nofeat
  where -->|"有材料，还没有文档"| ingest
  where -->|"有草稿要写完，要改已有的文档，<br/>或者带着分拣表回来"| toP
  where -->|"写完了等审查，<br/>或者用户要求审查"| toRev
  nofeat --> toP
  ingest --> toP
```

### Process：第 1 到 5 步

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：从「起点：第 0 步」转来"])
  s1[["1. 运行 sdd_tracker.py resume：打印上一次的交接、<br/>文档、阻塞的问题和 Tracker 那一行；这个会话要做<br/>这件工作时加 --goal，登记这个分支"]]
  can{"脚本能用这个 tracker 吗？"}
  tkres[["脚本说是 Jira，或者拒绝了：<br/>加载 spec-ticket，照它的 resume 做；<br/>设了 offline 而 tracker 在 GitHub 上：<br/>不联网，告诉用户"]]
  hand["照交接往下做；<br/>别的会话占着的工单不拿"]
  kind{"有还没定的决定（要在这次对话之外<br/>访谈、调研或做原型才定得下来），<br/>还是明确的小工作？"}
  wf[["wayfinder 在 tracker 里新建或读取<br/>这个 feature 的 map issue"]]
  tk[["spec-ticket 开一张 ticket；剩下的几个问题<br/>写之前用 research 的访谈方法<br/>一次问一个"]]
  trkline["第一次 resume 说还没有记录：<br/>开好以后，Tracker 那一行由<br/>claim 或再跑一次 resume 打印"]
  s2["2. 读 SPEC-PRESENTATION.md、SPEC-HTML-STANDARD.md<br/>的 Site 一节，和 SPEC-STANDARD.md 里<br/>这次的工作要读的几节"]
  sure{"拿得准要读哪几节吗？"}
  sall["读整份 SPEC-STANDARD.md"]
  res{"3. 这个题目是研究吗？（它交付的是知识和<br/>判断，不是做出来的系统；由人在确认<br/>feature 名字时一起确认）"}
  rtypes["用 SPEC-STANDARD.md 的 Research topics<br/>一节里的研究类文档类型"]
  stypes["用软件类的文档类型"]
  newOrEdit{"新建一篇文档，<br/>还是修改已有的文档？"}
  dir{"需要新建 feature 目录吗？"}
  conf{"人已经在 Map 阶段确认了<br/>它的名字和拆分吗？"}
  mkdir["新建 feature 目录：照 spec.py new<br/>拒绝时说的做"]
  hold(["停止：还不建 feature 目录；暂用名、<br/>粗略的 PRD 和进度留在 wayfinder 的<br/>map issue 里，用暂用名做标签"])
  newdoc[["3. spec.py new 按模板建文件，<br/>并更新 INDEX"]]
  clash{"名字和已有的太像吗？脚本会拒绝；<br/>缩写（auth 和 authentication）脚本<br/>看不出来，要自己看"}
  which[/"问用户：合并，还是改名<br/>（怎么选见 NAMING.md）；<br/>改名记进 decision-history"/]
  s4q{"4. 是修改吗？"}
  s4["列出写了同一个事实的每一篇文档；<br/>改权威的那一篇；<br/>其余各处换成 spec.py cite 打印的链接；<br/>spec 和 skill 之间不引用，各写一遍"]
  s4c["4（续）. 两份输入对同一件事说得不一样时，写下谁在什么时候<br/>说了什么；有先后就用较晚的，记成 ARD；看不出先后、<br/>或者几个人仍不一致，就开一条 blocking 的 QUES 问用户；<br/>某个人「已确认」只是这个人的意见，不等于用户已经决定"]
  s4n["4（续）. 新文档也一样：别处已经写了的规则不再抄，<br/>再短也不抄；贴 spec.py cite 打印的链接；那段话没有编号时，<br/>它先在原处加一个 REF 编号，那一篇的<br/>Change Log 也要加一行"]
  s5["5. 把每处修改归为 prose、format、style、<br/>table 或 icon，再按 SPEC-PRESENTATION 处理"]
  next(["转到：Process：第 6 到 9 步"])
  start --> s1
  s1 --> can
  can -->|"能"| hand
  can -->|"不能"| tkres
  hand --> kind
  tkres --> kind
  kind -->|"有还没定的决定"| wf
  kind -->|"明确的小工作"| tk
  wf --> trkline
  tk --> trkline
  trkline --> s2
  s2 --> sure
  sure -->|"拿得准"| res
  sure -->|"拿不准"| sall
  sall --> res
  res -->|"是"| rtypes
  res -->|"否"| stypes
  rtypes --> newOrEdit
  stypes --> newOrEdit
  newOrEdit -->|"新文档"| dir
  newOrEdit -->|"修改已有的"| s4q
  dir -->|"是"| conf
  dir -->|"否"| newdoc
  conf -->|"是"| mkdir
  conf -->|"否"| hold
  mkdir --> newdoc
  newdoc --> clash
  clash -->|"是"| which
  clash -->|"否"| s4q
  which --> newdoc
  s4q -->|"是"| s4
  s4q -->|"否"| s4n
  s4 --> s4c
  s4n --> s4c
  s4c --> s5
  s5 --> next
```

### Process：第 6 到 9 步

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Process：第 6 到 9 步"])
  s6{"6. 这处修改是在 docs 下已有的文件里，<br/>还是一个新文件（包括这次用<br/>spec.py new 建的文件）？"}
  moved{"内容是从已有文件里<br/>搬出来的吗？"}
  onego["新文件可以一次写完"]
  fits{"这处修改不超过 10 行，也不超过<br/>200 个字符吗（两条都要满足）？"}
  doEdit["做这处修改"]
  how{"AI 认为需要一次改完吗？<br/>（例如拆开反而看不清）"}
  split["拆成几处修改，每一处<br/>都在两条上限之内"]
  askR[/"申请例外：说明改哪里、大约多少行、<br/>为什么不拆"/]
  auth{"得到授权了吗？"}
  recARD["一次改完；第 9 步的 spec.py log<br/>加上 --exception，写明是例外"]
  s7[["7. 新编号用 spec.py id 取：PRD-A、DSGN-B、<br/>ARD-C、IMPL-A、TST-A、QUES-A；别的分支可能<br/>用过编号时先 git fetch；旧编号不改、不重用"]]
  rs{"是研究类 feature 吗？"}
  rids["用 RQ-A、SYN-A、KJ-A、<br/>MON-A、VER-A、EV-A"]
  oq["Open Questions 的条目写成 QUES-A，不写<br/>OQ-1 或 QUES-1，并带上问题、目前的答案、<br/>负责人、是否 blocking（yes 或 no）"]
  s8{"8. 移动、改名或删除过文档，或者仓库里<br/>还没有 docs/INDEX.md 吗？<br/>（新建的由 spec.py new 加进 INDEX）"}
  idx[["spec.py index 更新 INDEX"]]
  s9[["9. run_spec_checks.py 检查这个 feature"]]
  fnd{"有问题吗？（nice 开头的只是提醒）"}
  rep["这次工作的文档：逐条修好；别的 feature 的<br/>文档：告诉用户，除非是这次改动引起的。<br/>还没写到的后面几篇文档缺着，不算错"]
  real["自己判断：点了 PRD 编号的那一条，是不是<br/>真的做到了这条需求；每个 TST 用例写明<br/>它覆盖的需求"]
  ver{"第 13 步以后，每篇改过的文档记一次（这次新建的<br/>已经有第一行）：这次改动算哪一种？<br/>有几种就取最高的"}
  vmaj[["spec.py log --major：需求变了或删了，<br/>或者有决定被取代"]]
  vmin[["spec.py log --minor：只是新增"]]
  vpat[["spec.py log --patch：意思没变"]]
  next(["转到：Process：第 10 到 13 步"])
  start --> s6
  s6 -->|"新文件"| moved
  s6 -->|"已有文件"| fits
  moved -->|"是：它算作<br/>一处修改"| fits
  moved -->|"否"| onego
  fits -->|"是"| doEdit
  fits -->|"否"| how
  how -->|"否"| split
  how -->|"是"| askR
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
  s9 --> fnd
  fnd -->|"有"| rep
  fnd -->|"没有"| real
  rep --> s9
  real --> ver
  ver -->|"要求变了"| vmaj
  ver -->|"只是新增"| vmin
  ver -->|"意思没变"| vpat
  vmaj --> next
  vmin --> next
  vpat --> next
```

### Process：第 10 到 13 步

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
  s13["13. 可读性检查：把每个改过的章节重读一遍，<br/>把自己当成手上只有这篇文档和术语表的<br/>本科程序员；自己起的名字<br/>和照搬的行话，在每篇第一次出现的地方<br/>写出意思"]
  kw{"有关键词罗列或箭头串吗？"}
  sent["改写成句子"]
  term["每个术语第一次出现时解释或加链接"]
  miss{"有术语不在术语表里吗？"}
  addg["把它加进术语表；<br/>没有 parent 的 feature 就地解释"]
  cut["13. 精简检查：重复的改成引用，<br/>不影响维护者做法的句子删掉；流程图照样画全；<br/>想一遍空输入、全部失败和中途停下；<br/>告诉用户省了哪几个可省的章节"]
  lang{"13. 措辞检查：新写的句子是哪种语言？"}
  hzh[["humanizer-zh"]]
  hen[["humanizer"]]
  inst{"对应的 skill 装了吗？"}
  nohum["跳过，并告诉用户"]
  same{"逐句对照原文：<br/>意思变了吗？"}
  undo["把意思变了的句子退回"]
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
  miss -->|"否"| cut
  addg --> cut
  cut --> inst
  inst -->|"没装"| nohum
  inst -->|"装了"| lang
  nohum --> next
  lang -->|"中文"| hzh
  lang -->|"英文"| hen
  hzh --> same
  hen --> same
  same -->|"变了"| undo
  same -->|"没变"| next
  undo --> next
```

### Process：第 14 到 16 步

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Process：第 14 到 16 步"])
  s14["14. 要不要审查、提交说明带哪两行，<br/>见「提交之前」一节"]
  s15[["15. 改了 markdown 之后，运行<br/>build_sdd_site.py --check"]]
  stale{"它点了过期的页面吗？"}
  tellS["告诉用户是哪些页面"]
  askB[/"问要不要现在用<br/>build_sdd_site.py 重建"/]
  now{"现在重建吗？"}
  build[["运行 build_sdd_site.py（DSGN-D）<br/>（它重建站点；SDD 自己还有 reader）"]]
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
  s15 --> stale
  stale -->|"点了"| tellS
  stale -->|"没有"| hand
  tellS --> askB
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

### 提交之前

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：提交之前（第 1、14、15 步）"])
  asked(["开始：用户在别的时候要求审查"])
  revNow[["14. 不再问，直接用 Skill 工具<br/>调用 spec-review"]]
  back(["结束：回到原来做到的那一步"])
  only{"14. 这次提交只改了任务状态<br/>和测试结果吗？"}
  skipQ["既不用问那个问题，<br/>也不用写 Spec-Review 行"]
  ask[/"14. 问要不要运行 spec-review"/]
  ans{"用户怎么回答？"}
  rev[["用 Skill 工具调用 spec-review，在同一个会话里；<br/>报告写完后回到这里"]]
  path["commit message 里的 Spec-Review 行：<br/>审查报告的路径"]
  skipped["commit message 里的 Spec-Review 行：<br/>skipped by user（用户没有这样说，<br/>就绝不这样写）"]
  trk["再加一行 Tracker：写明第 1 步的<br/>map issue 或 ticket；第 15、16 步做完才提交"]
  reb[["15. build_sdd_site.py --check 点了页面就<br/>重建，让提交的 HTML 和 markdown 一致；<br/>只提交自己改过的 feature 的页面"]]
  hooks{"这个 repo 装了 SDD 的 git hook 吗？"}
  both{"这次 spec 提交带齐了该有的行吗<br/>（Spec-Review、Tracker）？"}
  byp{"用户说了要绕过吗？"}
  nov["用 --no-verify 提交"]
  stopped{"hook 拦下了这次提交：<br/>缺的是哪一行？"}
  done(["结束：提交继续进行"])
  start --> only
  asked --> revNow
  revNow --> back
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

### By type（按类型）：prd、design 和 decision-history

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：要写某一种类型的文档"])
  type{"哪一种类型？"}
  prd["prd：问题、目标、<br/>带 PRD id 的需求"]
  defer{"有内容被推迟吗？"}
  ard["把这次推迟记成 decision-history<br/>里的一条 ARD"]
  five["进入 Downstream 之前：Resources Needed<br/>写明五项：限制、偏好、时间、<br/>资源、工具；输入没给的预算、期限<br/>和别的限制写 UNKNOWN，再加一行 QUES<br/>问知道的人"]
  appl{"五项里有不适用的吗？"}
  na["那一项写 not apply，不能留空"]
  design["design：行为、契约、边界；接口、数据模型<br/>和 schema、接口上的方法名、错误码、<br/>API 约定，不写更深的代码细节；归属表或指向<br/>question tracker 的链接、证据或 UNKNOWN；<br/>每个 feature 只有一个 Open Questions tracker"]
  eff{"decision-history：这个方向<br/>已经生效了吗？（MUST 门槛）"}
  noard["不加 ARD"]
  askh[/"问人"/]
  told(["结束：按人说的继续"])
  row["准备好标题、理由、被否决的选项和靠哪几条<br/>决定成立；人没有给过的理由不写，去问；<br/>没人知道的写 UNKNOWN"]
  rel{"新的 ARD 改动了旧的某一条吗？"}
  plain[["spec.py decide 写 Log 最上面的一行<br/>和 Evidence Appendix 的一条"]]
  strike[["spec.py decide --supersedes：划掉旧的那一行，<br/>链接到新的（划线只用在这里，以及研究类的<br/>judgment-log 和 evidence 文件里）"]]
  sent[["spec.py decide --changes：不划掉，旧的<br/>appendix 条目加一行「后来的修改」；<br/>再补上新的 ARD 改的是哪一句"]]
  dep{"脚本点名了依赖旧决定的决定吗？"}
  askd[/"逐条问人：保留、改还是作废"/]
  recd[["spec.py mark keep、change 或 drop：在那一条的<br/>附录里记一行 Dependency review；<br/>改和作废的，再写一条新决定"]]
  chk[["spec.py mark challenged：附录加一行 Challenged，<br/>写明 AI 的理由和人保留的理由；<br/>没有 ARD 的先补一条"]]
  other(["转到：By type：impl-plan、test-plan 和 any"])
  done(["结束"])
  start --> type
  type -->|"prd"| prd
  type -->|"design"| design
  type -->|"decision-history"| eff
  type -->|"spec-review 复议过的决定，<br/>人答保留"| chk
  type -->|"spec-review 复议过的决定，<br/>人答改"| row
  chk --> done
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
  rel -->|"否"| plain
  plain --> done
  strike --> dep
  sent --> dep
  dep -->|"是"| askd
  dep -->|"否"| done
  askd --> recd
  recd --> done
```

### By type（按类型）：impl-plan、test-plan 和 any

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：By type：impl-plan、test-plan 和 any"])
  type{"哪一种类型？"}
  rdy[["写第一篇 impl-plan 或 test-plan 之前：<br/>run_spec_checks.py --ready"]]
  rdq{"有 ready 开头的行吗？"}
  settle[/"每一行都解决掉；缺的内容问用户，<br/>不替他填"/]
  enough{"自己判断：design 写的接口和边界<br/>够开始做吗？"}
  more(["停止：先补 design"])
  kind2{"写的是哪一篇？"}
  impl["impl-plan：每个 IMPL 有一行 Depends on、<br/>一行 Blocks 和一行 Verify；<br/>A 挡住 B，B 就依赖 A"]
  nonedep{"它不依赖任何东西，<br/>或者不挡住任何东西吗？"}
  wu["在那一行写 none"]
  order["先做读的一侧，再做写的一侧"]
  live{"有另一个团队或服务负责的接口<br/>还没有上线吗？"}
  mock["用 mock 代替它"]
  built{"这个任务已经做完了吗？"}
  donest[["spec.py mark 写 done，<br/>带上 commit 或 PR"]]
  todo["任务以这一行开头：<br/>Status: todo"]
  test["test-plan：TST 用例；执行顺序；通过门槛；<br/>一张列出每个 PRD id 的 Traceability 表；<br/>它和代码在同一个 PR 里改"]
  auto{"有自动化测试跑这个用例吗？"}
  nameT["用例写明是哪个自动化测试"]
  hand["用例写明是手工做（by hand），并给出步骤"]
  result["它的 Result 一开始写<br/>not run"]
  ran{"这个用例的每个测试都跑过了吗？"}
  setr[["spec.py mark 写 pass 或 fail"]]
  notrun["留着 not run；用例覆盖的行为变了，<br/>也改回 not run"]
  any{"any 类型：已有的一句话里<br/>改的是什么？"}
  typo["错别字可以直接改"]
  rule["写现在的规则，并链接到<br/>改动它的那条 ARD"]
  keep["定了的问题：正文里还说它没定、或者还写着 UNKNOWN<br/>的每一处都改过来。条目留在原处，带着它这一类的标记；<br/>不因为做完了就删掉或搬走；<br/>定了的问题留着这一行，用 spec.py mark 写 decided"]
  strk{"这篇文档在哪里？"}
  ok["可以用划线"]
  nostrike["不用划线"]
  done(["结束"])
  start --> type
  type -->|"impl-plan 或 test-plan"| rdy
  type -->|"any"| any
  rdy --> rdq
  rdq -->|"有"| settle
  rdq -->|"没有"| enough
  settle --> rdy
  enough -->|"不够"| more
  enough -->|"够"| kind2
  kind2 -->|"impl-plan"| impl
  kind2 -->|"test-plan"| test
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
  result --> ran
  ran -->|"都跑过"| setr
  ran -->|"没有"| notrun
  setr --> done
  notrun --> done
  any -->|"错别字"| typo
  any -->|"其他任何改动"| rule
  any -->|"一个条目做完了、定了<br/>或者不做了"| keep
  keep --> done
  typo --> done
  rule --> strk
  strk -->|"decision-history，或研究类的<br/>judgment-log、evidence 文件"| ok
  strk -->|"其他任何地方"| nostrike
  ok --> done
  nostrike --> done
```

### Section headings (MUST)：章节标题

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：写或改一个章节标题"])
  req{"它是标准要求的<br/>必备标题吗？"}
  exact["用标准里一字不差的英文，不加编号；<br/>不翻译、不改名、不删掉，<br/>也不在前面加数字"]
  opt{"它是可省的章节，<br/>而且没有自己的内容吗？"}
  skip["不写，标题也不留"]
  addok["照写；也可以另外加章节"]
  done(["结束"])
  start --> req
  req -->|"是"| exact
  req -->|"否"| opt
  opt -->|"是"| skip
  opt -->|"否"| addok
  skip --> done
  exact --> done
  addok --> done
```

### 篇幅上限（MUST）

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

### 上游文档（MUST）

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：正在写或改一篇文档"])
  std{"要改的是文档标准本身吗（SPEC-STANDARD.md<br/>或 document-standard 的 spec）？"}
  appr{"用户同意了这次改动吗？"}
  no(["停止：先问用户；没有同意就不改"])
  dis{"要写的内容和上游文档<br/>（PRD、decision-history、design）<br/>不一致吗？"}
  ask[/"说明哪里不一致，问人以哪边为准；<br/>不悄悄改上游文档"/]
  go["照常写"]
  told(["结束：按人说的继续"])
  done(["结束"])
  start --> std
  std -->|"是"| appr
  std -->|"否"| dis
  appr -->|"是"| dis
  appr -->|"否"| no
  dis -->|"是"| ask
  dis -->|"否"| go
  ask --> told
  go --> done
```

### 本 skill 和 skill 契约不一致时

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

### Research features（研究类 feature）：按类型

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

### Research features：judgment-log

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

### Research features：继续之前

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

### Research features：审查报告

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

### Research features：收集资料

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：需要收集资料<br/>或质疑结论"])
  note["这不是本 skill 的工作；用哪个工具<br/>看题目是哪一种。不要问用户是哪一种"]
  pers{"用户说过这个题目是个人的吗？或者项目的<br/>AGENTS.local.md 明明白白写了<br/>这个项目是个人的吗？"}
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

## Testing Decisions

- `skills/spec-organize/tests/test_skill_examples.py`：正文有四个例子（SDD 的 TST-S）。
- `skills/spec-organize/tests/test_commit_gates.py`：提交说明缺一行就拦下（SDD 的 TST-AE）。
- `skills/spec-organize/tests/test_skill_examples.py`：第 13 步写明两个 humanizer 和它们不能做的事（PRD-G）。
- 措辞检查的效果由人看：skill-factory 的 TST-AC。
- `skills/spec-organize/tests/test_tst_bo_spec_write_entry.py`：第 0 步、第 14 步的调用和 description 的写法（PRD-H；SDD 的 TST-BO）；第 2 步的表列全了标准的每一节，正文点名的脚本命令都存在（DSGN-B、DSGN-D）。
- 新用户第一次用的效果由人看：skill-factory 的 TST-AG。
- `python3 tools/check_skills.py skills/spec-write`：格式和 `Spec:` 一行。

## Out of Scope

哪些事归别的 skill，见 PRD 的 [REF-UYE](../prd/spec-write-prd.md#ref-uye)。

## Further Notes

流程图 2026-12-25 画成，2026-12-26 从 SDD 的 skill 契约搬来；更早的修改记录在那一篇的 Change Log 里。

## Alternatives Considered

把写和审合成一个 skill：放弃，自己审自己写的东西看不出问题（[SDD 的 ARD-AJ](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-aj)）。现在 spec-write 会调用 spec-review（DSGN-G），两个 skill 仍然分开。

## Drawbacks

改一次行为要同时改本篇和 `SKILL.md`。大的修改要拆成很多次小修改，做得慢。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| `SKILL.md` 和本篇慢慢不一致 | 以本篇为准，先改本篇，再改 `SKILL.md`（skill-factory 的 ARD-J） |
| agent 不守单次修改的上限 | 没有自动检查；审查的人看差异 |
| 写和审在同一个会话里，看不出自己的问题 | spec-review 是单独的 skill，按自己的步骤审；母 spec 和 skill 契约由它派两个互不通气的审查者；它仍然可以单独叫 |

## Open Questions

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|

本 skill 现在没有自己的未决问题。SDD 的 skill 怎么带上标准文件，记在 [SDD design 的 Open Questions](../../../../spec-driven-development/design/spec-driven-development-design.md#open-questions) 的 QUES-A。

## Reversibility

改动都在 git 里，用 `git revert` 撤回本篇和 `SKILL.md`。已安装的副本要更新安装才同步（skill-factory 的 [DSGN-AA](../../../design/skill-factory-design-verify-upgrade.md)）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-12-26 | 初版：契约和流程图从 SDD 的 skill 契约搬来，流程图没有改 |
| — | 2026-12-26 | 新增 DSGN-D：脚本用 plugin 里的那一份，在当前仓库里运行；Flow 里的命令跟着改（SDD 的 ARD-DU） |
| — | 2026-12-26 | 新增 DSGN-E：三段版本号、决定的依赖行和依赖复核（SDD 的 ARD-DN、ARD-DO）；流程图加上这几步 |
| — | 2026-12-26 | 第 4 步写明输入互相冲突时怎么做（SDD 的 PRD-F）；起因是 SDD 的 TST-F 有两种输入没通过 |
| — | 2026-12-26 | 第 4 步补一句：几个人仍不一致时，某个人的确认不等于用户的决定；TST-F 的「家人意见不一」重跑三次都在 ARD 里替用户选了 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-26 | Flow：按类型那张图里的关键字改用英文（SDD 的 ARD-DX） |
| 0.3.0 | 2026-12-26 | Flow：第 13 步加精简检查；章节标题一图加可省的章节（SDD 的 ARD-DY） |
| 0.4.0 | 2026-12-26 | Flow：第 13 步加一句，自己起的名字和照搬的行话，每篇各解释一次（SDD 的 ARD-DZ）；prd：输入没给的限制要列成未决问题（SDD 的 TST-F） |
| 0.5.0 | 2026-12-27 | Flow：超过上限时申请例外，记在 Change Log（SDD 的 ARD-ED）；第 13 步不再分新旧（ARD-EB）；DSGN-E 和 By type 的图加复议（ARD-EC） |
| 0.6.0 | 2026-12-27 | 新增 DSGN-F：第 13 步加措辞检查；Flow 跟着改（ARD-B） |
| 0.7.0 | 2026-12-27 | Flow 第 13 步：流程图照样画全，三个问题每次都问（SDD 的 ARD-EE） |
| 0.8.0 | 2026-12-27 | Flow 第 4 步和第 13 步：重复的改成引用；spec 和 skill 之间不引用（SDD 的 ARD-EF） |
| 0.8.1 | 2026-12-27 | 回退一节：副本怎么同步只留一句，规则引用 skill-factory 的 DSGN-AA（SDD 的 ARD-EF） |
| 0.8.2 | 2026-12-27 | Flow 第 4 步：写新文档时也引用，没有编号的先在原处编号（SDD 的 ARD-EF） |
| 0.8.3 | 2026-12-27 | DSGN-A 的改动上限不再抄数值，引用 SDD 的 PRD-C、DSGN-A 和 ARD-CE；Out of Scope 引用 PRD 的 [REF-UYE](../prd/spec-write-prd.md#ref-uye)；DSGN-C 里 SDD 的 PRD-I，DSGN-E 里 document-standard 的 DSGN-E、DSGN-J 和 SDD 的 ARD-DN、ARD-DO，都带上链接（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.9.0 | 2026-12-27 | Flow 的 design 一格：写上接口、数据模型和 schema、接口上的方法名、错误码、API 约定，不写更深的代码细节（SDD 的 ARD-EG） |
| 0.10.0 | 2026-12-27 | Flow 的 any 一格：做完的条目留在原处，带着它这一类的标记；定了的问题回答以「已定」开头（SDD 的 ARD-EH） |
| 0.11.0 | 2026-12-27 | Flow 加「上游文档」一图：要写的内容和上游文档不一致时问人，不悄悄改（DSGN-A 的最后一项；`SKILL.md` 原来没有写这一条，skill-factory 的 ARD-S）。新加的一图按例外做（ARD-ED；这次改动是用户要求的） |
| 0.12.0 | 2026-12-27 | 新增 DSGN-G：第 0 步说明现在在哪一步；第 14 步由它调用 spec-review；Flow 加「起点：第 0 步」一图，「提交之前」一图跟着改（SDD 的 ARD-EI）。新写的一条和一图按例外做（ARD-ED；这次改动是用户要求的） |
| 0.13.0 | 2026-12-28 | DSGN-D：指出两个新命令，skill 下一步改用。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.14.0 | 2026-12-28 | 固定的步骤改由脚本做，skill 只留判断和要问人的事：DSGN-D 的表、DSGN-E，Flow 的「起点」「第 1 到 5 步」「第 6 到 9 步」「第 14 到 16 步」「提交之前」和两张「By type」（SDD 的 ARD-EM）。DSGN-B：第 2 步按这次的工作读标准的几节，拿不准读整份。撞名的检查从第 14 步移到第 3 步。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.15.0 | 2026-12-28 | Flow 的「上游文档」一图：用户不同意就不改文档标准。这条规则原来写在 spec-pipeline 里，那几个文件删掉以后由本 skill 写。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.16.0 | 2026-12-28 | 试用后修改 DSGN-D 和 Flow：何时开地图，Tracker 一行从哪里来，别的 feature 的问题只告诉用户，版本号在第 13 步以后记一次。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.17.0 | 2026-12-28 | 项目的文件改用新名字 `AGENTS.local.md` 和 `AGENTS.md`（skill-factory 的 DSGN-BV、issue #138） |
