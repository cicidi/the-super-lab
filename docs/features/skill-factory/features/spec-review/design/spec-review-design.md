---
feature: spec-review
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-28
---

# spec-review — 审查 spec，验收做完的工作

本篇是 `spec-review` 这个 skill 的权威 spec。源文件是 `skills/spec-review/SKILL.md`、`skills/spec-review/ACCEPTANCE.md`（完成审查的做法）和 `skills/spec-review/tests/`；两边不一致时以本篇为准，先改本篇，再改 `SKILL.md`。
需求见 [PRD](../prd/spec-review-prd.md)，决策见 [decision-history](../decision-history/spec-review-decision-history.md)。
它和别的 SDD skill 怎么分工，见 [SDD 的 skill 契约](../../../../spec-driven-development/design/spec-driven-development-design-skill-contracts.md)；它在整条链上的位置，见 [从 spec 到代码的 skill 链](../../../design/skill-factory-design-chain-delivery.md)。

## Problem Statement

写 spec 的人看不出自己漏了什么。做完的工作没有人对照验收标准逐条核对时，「做完了」只是一句话。

## Solution

一个只看不改的 skill，分两条路：设计审查在动手之前挑出 spec 的问题，完成审查对照验收标准检查做完的工作。

## User Stories

见 [PRD](../prd/spec-review-prd.md) 的 `## User Stories` 一节。

## Implementation Decisions

行为写在 `SKILL.md` 里，规则写在标准文件里，决定写在 SDD 的 decision-history 里。[decision-history](../decision-history/spec-review-decision-history.md#别处定下的决定) 有一张表，写明每件事记在哪一条。

## Design

**DSGN-A 契约。** 从 spec-write 进入时，按 skill-factory 的 DSGN-BG 接收变更文档，完成后把报告路径交回原步骤。下表原来是 SDD 的 skill 契约里的一行，规定这个 skill 的边界（PRD-A 到 PRD-F）。

| 项 | 内容 |
|---|---|
| 什么时候用 | 提交前；或者有人要求审查设计 |
| 输入 | 要审的文档目录或改动；三份标准文件，加三份审查参考（[SDD 的 ARD-CI](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-ci)） |
| 产出 | 一张问题表，每个问题有严重度和修改建议，写成 `raw/review/` 下的一份报告（文档通过时也写）；一次只问用户一个问题 |
| 不能做的事 | 直接改文档；改写别人的结论；讨论严重度 1 或 2 的小问题 |

**DSGN-B 审查时读什么。** 三份标准文件里，`SPEC-STANDARD.md` 和 `SPEC-PRESENTATION.md` 整份读，`SPEC-HTML-STANDARD.md` 只在审网页时读。除此以外，还读 `CONTENT-PRIORITY.md`、`AUTHORITY-BY-CONCERN.md` 和 `SPEC-SCOPE.md`（[SDD 的 ARD-CI](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-ci)）。脚本能查的规则先跑 `run_spec_checks.py`（PRD-A、PRD-B），用 plugin 目录 `tools/` 下的那一份，在被审查的仓库里运行；那个仓库自己没有 `tools/` 时也用这一份（[SDD 的 ARD-DU](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-du)）。被审查的文档说到另一份文档的规则、数值或日程时，不管有没有链接，都打开那一份，逐个数值和条件对一遍；找不到那条规则也是问题。

**DSGN-C 谁来检查。** 四个例子由 `test_skill_examples.py` 查（PRD-E）。`skills/spec-review/tests/run_case_checks.py` 只查审查案例里脚本能查的那一半；要读懂内容的那一半由人启动 `run_semantic_cases.py`，它跑本 skill 再判报告（SDD 的 IMPL-Y）。PRD-B、PRD-D 和 PRD-F 里案例没有覆盖的部分靠人看。提交说明里有没有审查一行由 git 钩子查（PRD-C）。
设计审查的报告由脚本核对（DSGN-G）。验收报告不经过这个脚本。

**DSGN-D 版本号和决定之间的依赖。** 规则归 SDD（它的 [ARD-DN](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-dn)、[ARD-DO](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-do)）。脚本查得出的（号的写法、有没有升高、哪些决定被点名）先由脚本查；审查的人再看两件事：升的那一段和改动的性质对不对得上；被点名的决定有没有人定过保留、改还是作废。两件都记为严重度 3。只是漏写一行「依赖」，算 NICE，严重度 2。严重度是 agent 定的。

**DSGN-E 严重度 3 的门槛。** 一个问题至少要满足一条才算 3 级：违反 MUST 规则；两处说法不同；照着文档做的人会做错或做不下去。文档已经写明决定和理由，或已列为未决问题的，不再当作问题报；但审查的人有证据认为这条决定定错了，就按复议报 3 级，改法是请人答保留还是改，答过的同一个理由不再报；人答保留时，附加题问为什么保留，答案写进报告（SDD 的 ARD-EC）；只是希望多写理由或细节的，算 2 级。精简和可读性的规则不分新旧，旧文字照样查（SDD 的 ARD-EB）。建议该多大就写多大，不按改动上限缩小；超过上限的，写明超过了，由 spec-write 拆开或申请例外（SDD 的 ARD-ED）。关键字用中文还是英文都不算问题（SDD 的 ARD-EA）。把 1、2 级的小问题挡在讨论之外，是用户的要求，原话是「不要钻牛角尖」。报 3 级以上的问题之前，先在这组文档里找最接近答案的那一句：它已经回答了，就不报。文档说明自己是什么，例如示例、草稿、用模拟的数据，就照它说的读，不再问它到底是哪一种。说某个文件、章节或编号不存在之前，先按文档写的路径，在被审查的仓库里打开一次。

**DSGN-F 精简。** 规则归 SDD（document-standard 的 [DSGN-E](../../../../spec-driven-development/features/document-standard/design/document-standard-design.md#dsgn-e--格式)「精简」，它的 [ARD-DY](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-dy)）。哪些不能省看那一节，哪些重复可以留看同一条的「引用」；新旧文字都查（SDD 的 ARD-EB）。同一个事实的几处重复，或者一篇里同一类的重复，合成一行，列出各处。该删的重复或空章节报严重度 3，为了省字漏掉不能省的内容报严重度 4；Flow 一节不查重复。不要求补写可省的章节。改法是引用出处，写法见 document-standard 的 [DSGN-E](../../../../spec-driven-development/features/document-standard/design/document-standard-design.md#dsgn-e--格式)「引用」（SDD 的 [ARD-EF](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-ef)）；spec 和 skill 都要用的规则，两边各写一遍的不报；这一篇用到一条本 feature 或本篇特有的规则，自己没写也没引用的，报严重度 3。做完的条目（做完的任务、有结果的用例、定了的问题、被推翻的决定）带着标记时，不算重复，也不算该删的句子：不报，也不建议删掉或搬走；问题已经回答、回答却不以「已定」开头的，报严重度 3，改法是补上标记；已有的以「已解决」开头的回答照旧算已定，不报（document-standard 的 [DSGN-E](../../../../spec-driven-development/features/document-standard/design/document-standard-design.md#dsgn-e--格式)「做完的留在正文」，SDD 的 [ARD-EH](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-eh)）。

**DSGN-G 交给脚本的步骤。** 每次做法都一样的步骤由脚本做（SDD 的 [ARD-EM](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-em)），`SKILL.md` 只写什么时候运行、结果怎么处理。审查的人不再用眼睛查脚本已经查过的格式。

| 什么时候 | 运行什么 | 仍由审查的人定 |
|---|---|---|
| 开始设计审查 | `tools/spec.py new <feature> review --topic <名字>`：建好报告文件和表格，并说出用哪一种审查方式。parent spec 和 skill 契约用 Full Adversarial Review，其余用 Quick Scan | 用户要的是对抗审查或签字确认时，加 `--full` |
| 读目标文档时 | `tools/run_spec_checks.py docs/features/<f>/`：每一行是一个 3 级或以上的问题，`nice` 开头的一行是 2 级 | 脚本看不出的规则。五种 `nice` 仍算 3 级：回答了却没有标记的问题，被点名却没有处理结果的决定，过了到期日却没有核对的预测，引用了哪里都没有定义的编号，Open Questions 没有表格。脚本看不到的四件事也由审查的人看：how-to 的标题，不是 SDD 写法的编号，没有状态的任务和没有结果的用例，只差一个缩写的名字。研究类里，没写到期日和判错条件的预测，脚本当成普通判断，也由审查的人看 |
| 报告写完 | `tools/compare_review_report.py --finish <报告>`（spec-checks 的 [DSGN-Y](../../../../spec-driven-development/features/spec-checks/design/spec-checks-design-evaluation.md#dsgn-y--要靠模型判的三个用例以及审查报告的对比)）：指出漏掉的问题、对不上的条数和结论，全部对了才给出提交说明要用的 `Spec-Review:` 一行 | 每个问题的严重度；Full 的结论：要等用户回答问题、或者等缺的东西到了才能往下做，是 BLOCKED，其余是 NEEDS REVISION（agent 2026-12-28 定的）。不为了让条数对得上而改严重度 |

脚本不能用时不停下审查，因为审查本身不靠它们：
- 建不了报告（目标不是 `docs/features/` 下的 feature，或者脚本缺了）：自己按上面的条件选审查方式，照同样的格式手写报告。目标不属于任何 feature 时，不为它建 feature，报告写在一个不提交的文件里，把路径告诉用户，条数和结论自己核对。
- 脚本点到别的 feature 的文档时，不算这次审查的问题。
- 检查脚本不能运行：照标准用眼睛查 MUST 规则，在报告的 Summary 里写明脚本没有跑。
- 核对脚本不能运行：自己对着表格数条数、定结论，也写明。

Full Adversarial Review 要两个互不相见的 reviewer。启动不了子 agent 时，由主持审查的 agent 自己先后审两遍，并在 Summary 里写明，不写成「两个独立的 reviewer」。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

图按 `skills/spec-review/SKILL.md` 和 `ACCEPTANCE.md` 画成（2026-12-28 改用脚本的那一版）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

### spec-review：分流

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：独立调用或接收 spec-write 的变更文档"])
  which{"要做哪一种审查？"}
  s0["审查之前的准备<br/>（图在「审查之前」一节）"]
  toA(["转到：设计审查"])
  toB(["转到：工作完成审查<br/>（按 ACCEPTANCE.md 做）"])
  start --> which
  which -->|"在实现之前，对 spec、设计文档<br/>或提案做压力测试"| s0
  s0 --> toA
  which -->|"对照验收标准<br/>核实已完成的工作"| toB
```

### 审查之前

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：审查之前"])
  z1["1. 读 SPEC-STANDARD.md 和 SPEC-PRESENTATION.md，<br/>加上三份审查参考（DSGN-B）"]
  html{"审查的是 HTML 吗？"}
  addHtml["加读 SPEC-HTML-STANDARD.md"]
  z2["2. 判断这次工作是<br/>新文档还是修改"]
  kind{"新文档还是修改？"}
  same["列出写了同一个事实的<br/>每一篇文档"]
  named{"3. 用户点名了要审查的文档吗？"}
  z5[/"先问第一个选择：<br/>审查哪一棵文档树"/]
  done(["转到：做审查"])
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
  named -->|"是"| done
  z5 --> done
```

### 审查之后：一次只问一个选择

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：设计审查的报告已经收尾，<br/>有严重度 3 及以上的问题"])
  z3["把严重度 3 及以上的问题写进表里<br/>（编号、问题、严重度、选项 A、选项 B、<br/>建议、附加题）；不改 spec"]
  z4[/"只问第 1 行"/]
  extra{"这一行的附加题一格<br/>有内容吗？"}
  askExtra[/"用户回答后，问这一行的<br/>附加题（可选的追问）"/]
  more{"还有下一行吗？"}
  next[/"问下一行"/]
  done(["结束：每一行都问过了"])
  start --> z3
  z3 --> z4
  z4 --> extra
  extra -->|"是"| askExtra
  extra -->|"否"| more
  askExtra --> more
  more -->|"是"| next
  more -->|"否"| done
  next --> extra
```

### 哪些情况记为问题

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
  conc["重复、空章节、用到的规则没引用是严重度 3；<br/>漏了该写的是严重度 4"]
  read["严重度 3：引用原句，<br/>给出直白的改写"]
  mech{"这一行以 nice 开头吗？"}
  mechNice{"是 DSGN-G 列出的<br/>五种之一吗？"}
  mechMust["严重度 3 或以上：同一行里写上<br/>检查 id 和完整的文件名"]
  l1["记为一个问题"]
  deps["严重度 3：请人定<br/>保留、改还是作废"]
  chal["复议，严重度 3：请人答保留还是改；<br/>答过的同一个理由不再报"]
  done(["结束：只提修改建议；不悄悄改写 spec<br/>或代码；不动手改"])
  start --> research
  research -->|"是"| rNote
  research -->|"否"| what
  rNote --> what
  what -->|"违反了 SPEC-STANDARD 的一条 MUST 规则<br/>（reader HTML：没有划线开关，或者章、<br/>小节、条款用同一个字号）"| sevMust
  what -->|"违反了一条 NICE 规则"| nice
  what -->|"可读性：一个术语没有解释、术语表里<br/>也没有，或者有一节本科程序员读不懂"| read
  what -->|"自洽：spec 违反了它自己的一条规则，<br/>包括版本号升错了段"| sevSelf
  what -->|"精简：内容有重复或空章节，不分新旧；<br/>用到的规则没在这一篇引用；<br/>或者为了省字漏了该写的"| conc
  what -->|"parent initiative 的根目录缺 prd、design、<br/>decision-history、impl-plan、test-plan<br/>中的任何一篇（由检查脚本报出）"| sevParent
  what -->|"研究类 feature 违反了格式、<br/>一致性或证据的规则（格式由检查脚本报出，<br/>其余由审查的人看）"| sevRes
  what -->|"缺 L1 内容，代码细节比不读代码<br/>也能看懂设计所需要的更深<br/>（类结构、私有方法、算法的正文、<br/>整段代码），或者关于当前实现的说法<br/>在代码里找不到依据"| l1
  what -->|"检查脚本输出的一行"| mech
  mech -->|"否"| mechMust
  mech -->|"是"| mechNice
  mechNice -->|"是"| mechMust
  mechNice -->|"否"| nice
  what -->|"decision_deps 点名的一条决定，<br/>还没有记处理结果"| deps
  what -->|"一条带理由的决定，有证据<br/>说明它定错了"| chal
  sevMust --> done
  sevSelf --> done
  sevParent --> done
  sevRes --> done
  nice --> done
  read --> done
  conc --> done
  chal --> done
  mechMust --> done
  l1 --> done
  deps --> done
```

### 设计审查

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：设计审查"])
  want{"用户要的是对抗审查<br/>或签字确认吗？"}
  newFull[["1. spec.py new F review --topic 名字 --full"]]
  newRep[["1. spec.py new F review --topic 名字"]]
  made{"脚本建好报告了吗？"}
  hand["自己选模式（parent spec、skill 契约，或者用户要的是<br/>对抗审查或签字确认，用 Full；其余用 Quick Scan），<br/>照同样的格式手写报告"]
  mode{"是哪一种模式？<br/>（不问用户）"}
  mech[["2. 运行 run_spec_checks.py（DSGN-B）；<br/>不能运行时，用眼睛查 MUST 规则，<br/>并在 Summary 里写明"]]
  web["3. 第一次上网之前，先查离线开关"]
  toFull(["4. 转到：Full Adversarial Review：Phase 1"])
  toQuick(["4. 转到：Quick Scan：快速扫描"])
  start --> want
  want -->|"是"| newFull
  want -->|"否"| newRep
  newFull --> made
  newRep --> made
  made -->|"是"| mech
  made -->|"否，拒绝了<br/>或脚本缺了"| hand
  hand --> mech
  mech --> web
  web --> mode
  mode -->|"Full Adversarial Review"| toFull
  mode -->|"Quick Scan"| toQuick
```

### 严重度门槛和提问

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
  write[["仍然把报告收尾（图在「报告收尾」一节）；<br/>commit 的 Spec-Review: 行引用它"]]
  stop(["停止"])
  fin[["把报告收尾（图在「报告收尾」一节）"]]
  ask["提问只有一种方式：一次问表里的一行；<br/>不另加一个菜单，把所有问题一起<br/>归到 quick scan 或 full review"]
  toS0(["转到：审查之后：一次只问一个选择"])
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
  allLow -->|"否"| fin
  fin --> ask
  pass --> write
  write --> stop
  ask --> toS0
```

### Quick Scan：快速扫描

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Quick Scan：快速扫描"])
  q1["1. 读目标文档；它说到别的文档的规则时，<br/>打开那一份，逐个数值对一遍（DSGN-B）"]
  q2["2. 质疑每一个说法：假设成立吗？<br/>边界情况有没有覆盖？有没有忽略业界的<br/>其他做法？spec 守不守自己的规则？<br/>本科生能读懂每一节吗？"]
  q3["3. （离线开关打开时跳过，改查仓库，<br/>并在报告里写明）上网找相反的证据或更好的做法<br/>（每个主要说法至少搜一次）"]
  q4["4. 按严重度标度给每个问题评 1 到 5 级<br/>（见「严重度门槛和提问」一节）"]
  q5["5. 把问题填进缺口报告（Gap Report），<br/>结论是 PASS 或 NEEDS WORK<br/>（不要提交 raw/）"]
  done(["转到：报告收尾"])
  start --> q1
  q1 --> q2
  q2 --> q3
  q3 --> q4
  q4 --> q5
  q5 --> done
```

### Full Adversarial Review：Phase 1（独立评审）

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Full Adversarial Review，<br/>Phase 1：独立评审"])
  can{"能启动子 agent 吗？"}
  launch["同时启动两个 reviewer；把被审的文档和<br/>本 skill 的问题清单、严重度标度都给他们"]
  alone["自己先后审两遍（先 A 后 B），<br/>在 Summary 里写明"]
  a1["Reviewer A，1. 读目标文档"]
  a2["Reviewer A，2. 对每一节提出质疑：<br/>假设、可行性、风险、边界情况"]
  a3["Reviewer A，3. （离线开关打开时跳过，<br/>改查仓库，并在报告里写明）为每个主要说法或决定上网查；<br/>找业界做法、相反的证据或更好的方案；<br/>写出 URL"]
  a4["Reviewer A，4. 输出有结构的问题：<br/>章节、疑点、带 URL 的证据、<br/>严重度 1 到 5、建议的改法"]
  b1["Reviewer B，1. 独立读目标文档<br/>（不看 Reviewer A 的输出）"]
  b2["Reviewer B，2. 从正确、完整、清楚、<br/>一致四个方面评审"]
  b3["Reviewer B，3. 核对每一条声称的约束：<br/>是真的，还是假设的？来自别的文档的，<br/>打开那一份对一遍（DSGN-B）"]
  b4["Reviewer B，4. 输出有结构的问题：<br/>章节、疑点、证据（文档行号或代码引用）、<br/>严重度 1 到 5、建议的改法"]
  to2(["转到：Full Adversarial Review：<br/>Phase 2 和 Phase 3"])
  start --> can
  can -->|"能"| launch
  can -->|"不能"| alone
  launch --> a1
  launch --> b1
  alone --> a1
  alone --> b1
  a1 --> a2
  a2 --> a3
  a3 --> a4
  b1 --> b2
  b2 --> b3
  b3 --> b4
  a4 --> to2
  b4 --> to2
```

### Full Adversarial Review：Phase 2 和 Phase 3（裁决和报告）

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
  rep["Phase 3：把接受的和暂缓的问题填进审查报告，<br/>结论是 APPROVED、NEEDS REVISION 或 BLOCKED<br/>（不要提交 raw/）"]
  done(["转到：报告收尾"])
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

### 报告收尾

只用于设计审查的两种报告。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：设计审查的报告填好了"])
  fin[["compare_review_report.py --finish 报告"]]
  ran{"脚本能运行吗？"}
  byHand["自己对着表格数条数、定结论，<br/>在 Summary 里写明"]
  ok{"它还点名要改的地方吗？"}
  fix["照它说的改报告；不为了让条数<br/>对得上而改严重度"]
  line["把它给出的 Spec-Review: 一行<br/>写进提交说明"]
  done(["结束"])
  start --> fin
  fin --> ran
  ran -->|"否"| byHand
  ran -->|"是"| ok
  ok -->|"是"| fix
  fix --> fin
  ok -->|"否"| line
  byHand --> done
  line --> done
```

### 工作完成审查

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：工作完成审查"])
  c0{"用户说了要验收什么、<br/>对照哪些文档吗？"}
  c00[/"先问要验收什么、对照哪些文档"/]
  c1["Phase 1 Collector（收集），1. 读用户给的<br/>PRD、设计文档、spec 和实现计划"]
  c2["2. 搜相关的 GitHub issue<br/>（按主题关键词过滤；离线开关打开时跳过）"]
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
  start --> c0
  c0 -->|"说了"| c1
  c0 -->|"没有"| c00
  c00 --> c1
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

### 附带规则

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

### When NOT to Use：什么时候不用

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：来了一个请求"])
  what{"是什么情况？"}
  endPr(["结束：不用这个 skill"])
  endTrivial(["结束：不用这个 skill"])
  endNoDoc(["结束：不用这个 skill"])
  endTalk(["结束：不用这个 skill"])
  endDevil(["结束：改用 devil-advocate"])
  start --> what
  what -->|"代码层面的 PR review<br/>（逐行看 diff）"| endPr
  what -->|"很小的一行改动，<br/>不影响架构"| endTrivial
  what -->|"要唱反调、杠精，<br/>或要反驳一个结论"| endDevil
  what -->|"没有具体的文档或验收标准<br/>可以对照"| endNoDoc
  what -->|"纯聊天式的头脑风暴，<br/>不需要正式产出"| endTalk
```

## Testing Decisions

- `skills/spec-organize/tests/test_skill_examples.py`：正文有四个例子，并引用 skill 契约（SDD 的 TST-S）。
- `python3 skills/spec-review/tests/run_case_checks.py`：审查案例里机械的那一半（SDD 的 TST-H）。
- `python3 skills/spec-review/tests/run_semantic_cases.py`：语义案例，要调用模型，由人启动（SDD 的 TST-H、TST-I）。加 `--clean` 时把干净的范例审三轮（SDD 的 TST-BI）。
- `tests/test_semantic_cases.py`：语义案例的执行器，包括审查时能不能用 DSGN-G 的三条命令。
- `python3 tools/check_skills.py skills/spec-review`：格式和 `Spec:` 一行。

## Out of Scope

改文档是 spec-write 的事。代码审查用 matt-code-review。唱反调、挑战一个结论用 devil-advocate（skill-factory 的 ARD-N）。研究类文档只查格式、一致和依据，不判断结论对不对。

## Further Notes

流程图 2026-12-25 画成，2026-12-26 从 SDD 的 skill 契约原样搬来；更早的修改记录在那一篇的 Change Log 里。

这个 skill 的做法有三个来源，都是本仓库更早的 skill：devil-advocate 的正反两方加裁判的辩论；contrarian-review 的两种模式和必须上网查；work-review 的收集和审查两步验收。

## Alternatives Considered

把写和审合成一个 skill：放弃（[SDD 的 ARD-AJ](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-aj)）。任何一条标准不过就拒收：放弃（[SDD 的 ARD-DK](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-dk)）。

## Drawbacks

SHOULD 级的标准没有东西强制，可能一直不做。改一次行为要同时改本篇和 `SKILL.md`。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| `SKILL.md` 和本篇慢慢不一致 | 以本篇为准，先改本篇，再改 `SKILL.md`（skill-factory 的 ARD-J） |
| 用户跳过审查 | 提交说明里写明 `skipped by user`，看得出来 |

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
| — | 2026-12-26 | 唱反调和挑战结论转给 devil-advocate，触发词跟着去掉（skill-factory 的 ARD-N） |
| — | 2026-12-26 | DSGN-B：检查脚本用 plugin 里的那一份，在被审查的仓库里运行（SDD 的 ARD-DU） |
| — | 2026-12-26 | 新增 DSGN-D：审查版本号升得对不对、被点名的决定有没有处理结果（SDD 的 ARD-DN、ARD-DO）；流程图加上这两种情况 |
| — | 2026-12-26 | DSGN-B 写明被审查的仓库没有 `tools/` 时也用 plugin 里的那一份；DSGN-C 加上语义案例的执行器（SDD 的 IMPL-Y） |
| — | 2026-12-26 | 新增 DSGN-E：严重度 3 的门槛；干净的范例上曾把已经写明的决定报成 3 级（SDD 的 TST-H） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-26 | DSGN-E：报 3 级以上之前先找文档里的答案；文档说明自己是示例时照它说的读；说某样东西不存在之前先按路径打开一次。干净的范例上报过这两种误报（SDD 的 TST-H） |
| 0.3.0 | 2026-12-26 | 新增 DSGN-F：检查新写的内容够不够精简；流程图加这一支（SDD 的 ARD-DY） |
| 0.4.0 | 2026-12-26 | DSGN-E：只管新内容的规则不拿来查旧文档；Testing Decisions：语义案例的执行器加了 `--clean`（SDD 的 IMPL-BE） |
| 0.5.0 | 2026-12-27 | DSGN-E：不因为关键字用了中文或英文报问题（SDD 的 ARD-EA） |
| 0.6.0 | 2026-12-27 | DSGN-E：定错的决定按复议报（SDD 的 ARD-EC）；精简不分新旧（ARD-EB）；建议不按改动上限缩小（ARD-ED）；Flow 加复议一支 |
| 0.7.0 | 2026-12-27 | DSGN-F：重复的改法是引用；spec 和 skill 各写一遍的不报；引用不在用到它的文档里要报；Flow 的精简一支跟着改（SDD 的 ARD-EF） |
| 0.7.1 | 2026-12-27 | 回退一节：副本怎么同步只留一句，规则引用 skill-factory 的 DSGN-AA（SDD 的 ARD-EF） |
| 0.7.2 | 2026-12-27 | DSGN-D 里 SDD 的 ARD-DN、ARD-DO，DSGN-F 开头 document-standard 的 DSGN-E 和 SDD 的 ARD-DY，都带上链接（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.8.0 | 2026-12-27 | DSGN-B 和 Flow：说到别的文档的规则时，打开那一份对数值。同一份有矛盾的 spec 真审两次，只有打开了另一份文档的那次发现 |
| 0.9.0 | 2026-12-27 | 订正 DSGN-F：说法和出处、现在的实现对齐 |
| 0.10.0 | 2026-12-27 | Flow：「不该出现的实现细节」改成「代码细节比不读代码也能看懂设计所需要的更深」；接口、数据模型、接口上的方法名、错误码、API 约定不算（SDD 的 ARD-EG） |
| 0.11.0 | 2026-12-27 | DSGN-F：做完的条目带着标记时不报，也不建议删；回答了却不以「已定」开头的问题报 3 级，改法是补标记，已有的「已解决」不报（SDD 的 ARD-EH） |
| 0.12.0 | 2026-12-27 | 图：离线开关打开时不上网查（skill-factory DSGN-BU、ARD-T） |
| 0.13.0 | 2026-12-28 | DSGN-C：指出核对报告的命令，skill 下一步改用。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.14.0 | 2026-12-28 | 新增 DSGN-G：建报告、选审查方式、查格式、核对报告都改用脚本，写明脚本不能用时怎么办；DSGN-B 写明整份读标准；Flow 跟着改，新增「报告收尾」，Step 0 拆成审查之前和之后两张图；完成审查的做法搬到 `ACCEPTANCE.md`；来源从 `SKILL.md` 搬到 Further Notes（SDD 的 ARD-EM）。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.15.0 | 2026-12-28 | 试用后修改 DSGN-G：五种 nice 算 3 级，脚本看不到的四件事，BLOCKED 的条件，不属于 feature 的文档。按例外做（ARD-ED；这次改动是用户要求的） |
