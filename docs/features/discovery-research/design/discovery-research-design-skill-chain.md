---
feature: discovery-research
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-25
---

# Discovery & Research Skills — skill 链（Design 分篇）

本篇是 [discovery-research design](discovery-research-design.md) 的一个分篇（part）。13 个必备章节的标题都在入口文件里；其中 Open Questions 一节，入口文件只留一句链接，表在本篇末尾。
本篇只回答一个问题，单个 skill 的规格都不回答它：规格（spec）还没有写出来、要先把一件事查清楚的时候，哪个 skill 把什么交给哪个 skill，这次交接写在哪个文件里，哪些地方由人决定。

skill 指一个带 `SKILL.md` 文件的文件夹，它告诉 AI agent（读说明并照着做事的 AI 编程助手）怎么做一类事。
SDD 是 spec-driven development 的缩写，指本仓库先写规格、再写代码的那套做法。
feature 指 `docs/features/` 下的一个目录，里面是一件事的全部规格文档。
tracker 指记录待办事项的地方；本仓库用 GitHub 的 issue，也就是一条带编号、可以评论和关闭的记录。
子 agent 指由一个 agent 启动、替它做一部分事的另一个 agent。PR 是 pull request 的缩写，指一次请求合并的改动。

## 证据从哪里来

本篇的事实读自提交 `660a6b1`（2026-12-25）的 skill 文件。
链上这几个 skill 的文件，和 master 的合并提交 `3e291d5` 相比，只多了提交 `bba875c` 加的一行 `Spec:`；同一个提交给每个 skill 的 design 加了 `## Flow` 一节。
引用 skill 文件时写文件名和小节的标题，不写行号。
一个 skill 内部每一步怎么走，本篇不重复。权威是它自己 design 里的 `## Flow` 一节，那里用流程图画出每一步和每个分支（[skill-factory 的 ARD-J](../../skill-factory/decision-history/skill-factory-decision-history.md#ard-j)）。DSGN-C 的表里每一行都链到那一节。
查不到的事写 UNKNOWN，并写明要去问什么。标「推断」的句子是写本篇的 agent 的结论，没有别的出处。

## 这条链在别处写了什么

下面几份文档各写了这条链的一部分。本篇把它们连起来，只补它们没有写的三件事：一次交接交的是什么，结果落在哪里，这次交接写在哪个文件里。

| 文档 | 它写了什么 |
|---|---|
| [wayfinder design](../../skill-factory/features/wayfinder/design/wayfinder-design.md) 的 DSGN-D、DSGN-F、DSGN-G、DSGN-H | brief 的四种类型，四个可以替换的接口，wayfinder 的两种调用方式。brief 是 wayfinder 用来记一个待定问题的 issue，见 DSGN-D |
| [find-unknowns design](../../skill-factory/features/find-unknowns/design/find-unknowns-design.md) 的 DSGN-I、DSGN-K、DSGN-O | research 怎么判断用哪种方法，怎么被别的 skill 调用，没有人在场时怎么做 |
| [skill-factory 的 skill catalog](../../skill-factory/design/skill-factory-design-skill-catalog.md) 的 DSGN-AH | 规划这一侧谁调用谁。2026-12-25 对照 skill 文件核对过，这一条写的调用关系都还成立 |
| [skill-factory 的 namespace 分篇](../../skill-factory/design/skill-factory-design-namespace.md) 的 DSGN-BE、DSGN-BG | skill 分成哪三个包，skill 之间怎么互相称呼 |
| [SDD pipeline design](../../spec-driven-development/features/pipeline/design/pipeline-design.md) 的 PIPE-G | 写规格的四个阶段（Create、Map、Converge、Downstream）各推荐哪个 skill |
| [pipeline design 的 tracker 分篇](../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md) 的 PIPE-H-A 到 PIPE-H-F | tracker 放在哪里，issue 带什么标签，怎么认领，怎么交接 |
| 本 feature 的 [decision-history](../decision-history/discovery-research-decision-history.md) 末尾的表 | 这条链跟着做的决定，各记在哪个 feature 的哪一条 |

## 链上的 skill 和交接

### DSGN-C — 链上有哪些 skill

这条链现在用四个 skill。
[PRD](../prd/discovery-research-prd.md) 点了其中三个的名字；prototype 在链上，PRD 没有提（QUES-B）。

| skill | 源目录 | Claude Code 里的包 | 在链上做什么 | 它自己的 design，步骤看 Flow 一节 |
|---|---|---|---|---|
| research | `skills/research/` | `the-super-lab` | 查清楚一件事的唯一入口。它自己判断用户要什么，再从访谈、比较方案、找根因、查资料、小测验里选一种方法 | [find-unknowns design](../../skill-factory/features/find-unknowns/design/find-unknowns-design.md#flow) |
| wayfinder | `import-skills/wayfinder/` | `mattpocock-skills` | 规划一个会话做不完的大任务。链上只有它把工作分给别的 skill | [wayfinder design](../../skill-factory/features/wayfinder/design/wayfinder-design.md#flow) |
| domain-modeling | `import-skills/domain-modeling/` | `mattpocock-skills` | 访谈时在旁边运行，把定下来的术语写进术语表 `CONTEXT.md` | [domain-modeling design](../../skill-factory/features/domain-modeling/design/domain-modeling-design.md#flow) |
| prototype | `import-skills/prototype/` | `mattpocock-skills` | 写一段用完就丢的代码，回答一个设计问题 | [prototype design](../../skill-factory/features/prototype/design/prototype-design.md#flow) |

research 的规格目录叫 find-unknowns，不叫 research，因为 research 这个名字和本 feature 的名字撞车（[find-unknowns 的 ARD-L](../../skill-factory/features/find-unknowns/decision-history/find-unknowns-decision-history.md#ard-l)）。

grilling 和 grill-with-docs 两个 skill 已经不存在。它们在 2026-12-12 删除（提交 `a202117`），内容并进了 research 的方法文件 `skills/research/INTERVIEW.md`（[grill-with-docs 的 ARD-I](../../skill-factory/features/grill-with-docs/decision-history/grill-with-docs-decision-history.md#ard-i)；[find-unknowns 的 ARD-Q](../../skill-factory/features/find-unknowns/decision-history/find-unknowns-decision-history.md#ard-q)）。
wayfinder 的一种 brief 仍然叫 grilling，这只是类型的名字，不是一个 skill（wayfinder design 的 DSGN-D）。

包（plugin）是 Claude Code 安装 skill 的单位。Claude Code 把包名加在 skill 名字前面，例如 `/the-super-lab:research` 和 `/mattpocock-skills:wayfinder`；不带前缀的名字也能用。
源文件里不写前缀，skill 之间互相提到时也只写不带前缀的名字（`CONVENTIONS.md` 的 Source Repo vs Deployed Copies 一节；[skill-factory 的 ARD-I](../../skill-factory/decision-history/skill-factory-decision-history.md#ard-i)）。
源目录分成 `skills/` 和 `import-skills/`，是 [skill-factory 的 ARD-G](../../skill-factory/decision-history/skill-factory-decision-history.md#ard-g) 定的。
`the-super-lab` 和 `mattpocock-skills` 两个包互相调用，所以一起安装（namespace 分篇的 DSGN-BG）。
一个包里的 skill 不能用路径读另一个包里的文件。所以 wayfinder 提到 SDD 的规则时，写的是那份文件在 the-super-lab 仓库里的位置（`import-skills/wayfinder/SKILL.md` 的 SDD progress record 一节）。

### DSGN-D — 经过 wayfinder 的交接

wayfinder 把规划记在 tracker 上。地图（map）是一个 issue，brief 是地图的子 issue，一个 brief 写一个要定的问题，解决它就得到一个决策。
下表按发生的先后列出每一次交接。第 1 到 4 步在同一个会话里做完，叫画地图（Chart the map）。
之后每个会话只解决一个 brief，research 类的 brief 例外，可以一起解决；第 5 到 7 步就是这样一个会话里的事（`import-skills/wayfinder/SKILL.md` 的 Invocation 一节）。

| 步 | 谁交给谁 | 交的是什么 | 结果落在哪里 | 交接写在哪里 |
|---|---|---|---|---|
| 1 | 用户交给 wayfinder | 对话里的一个模糊想法 | 还没有落到任何地方 | `import-skills/wayfinder/SKILL.md`（下称 wayfinder 的 SKILL.md）的 Chart the map 一节 |
| 2 | wayfinder 交给 research 的访谈方法和 domain-modeling | 先问「这张地图的终点是什么」，再广度优先地问第二轮，找出还没定的决策。wayfinder 调用时点名访谈方法，深度是「直到双方一致」 | 回答留在对话里。domain-modeling 把定下来的术语当场写进 `CONTEXT.md` | wayfinder 的 SKILL.md 的 Chart the map 第 1、2 步和 Pluggable Skill Interfaces 一节；`skills/research/SKILL.md` 的 Step 1；`skills/research/INTERVIEW.md` 的 Until you agree 和 Optional: domain modeling 两节 |
| 3 | wayfinder 写进 tracker | 一个地图 issue，以及每个已经能说精确的问题各一个 brief | 地图带标签 `wayfinder:map`，brief 带标签 `wayfinder:<类型>`，类型是 research、prototype、grilling、task 之一。还说不精确的问题写进地图正文的 Not yet specified 一节 | wayfinder 的 SKILL.md 的 The Map 和 Fog of war 两节 |
| 4 | wayfinder 交给 research 的子 agent，点名查资料方法 | 每个 research 类 brief 的问题 | 一个 markdown 文件，分 Question、Answer、Findings、Unknowns 四节，有答不了的关键问题时加 Blocked 一节，每条说法都带出处。文件写在地图所属 feature 的 `raw/research/` 下，feature 目录还没建时写在 `docs/state/research/` 下，两处都不提交。结论另外写进这个 brief 的解决评论 | wayfinder 的 SKILL.md 的 Chart the map 第 5 步和 Brief Types 一节；`skills/research/LOOKUP.md` 的 Unattended 一节 |
| 5 | wayfinder 按 brief 的类型交出去 | 一个 brief 的问题。grilling 类交给 research 的访谈方法和 domain-modeling，prototype 类交给 prototype，research 类交给 research 的子 agent。task 类是手工活，由 agent 或人来做 | 答案写成这个 brief 下的一条评论，brief 关闭，地图正文的 Decisions so far 一节追加一行要点。原型提交到一个用完就丢的分支，issue 上留一个指向它的链接 | wayfinder 的 SKILL.md 的 Brief Types 和 Work through the map 两节；`import-skills/prototype/SKILL.md` 的 Rules that apply to both 第 6 条 |
| 6 | wayfinder 交给审查 | task 类 brief 产出的文件。`docs/features/` 下的规格文档交给 spec-review，代码交给 matt-code-review；别的 markdown 文件，以及这两个 skill 用不了的时候，用 Claude 默认的审查 | 审查通过以后，这个 brief 才能关闭 | wayfinder 的 SKILL.md 的 Work through the map 第 4a 步 |
| 7 | wayfinder 交给 spec-write | 一个已经有方向的决策 | feature 的 decision-history、PRD 或 design。地图只链接它，不存它 | wayfinder 的 SKILL.md 的 SDD progress record 一节里 Decisions leave the map 一条 |
| 8 | wayfinder 交给 spec-ingest | 全部 brief 的结论。条件是每个 brief 都已经解决，或者划到了范围外 | 本 feature 的链到这里结束，后面接 [downstream-delivery 的 skill 链](../../downstream-delivery/design/downstream-delivery-design-skill-chain.md) | wayfinder 的 SKILL.md 的 Spec Creation & Spec-Review Checkpoint 一节 |

第 2 步里，domain-modeling 只在三个条件都成立时才提议写 ADR（架构决策记录），写的位置是 `docs/adr/`（`import-skills/domain-modeling/SKILL.md` 的 Offer ADRs sparingly 一节）。SDD 把决策放在 feature 的 decision-history 里，两处不一致。这件事已经记在 [domain-modeling design 的 QUES-A](../../skill-factory/features/domain-modeling/design/domain-modeling-design.md#open-questions)，本篇不另记。
第 4 步的文件在被 git 忽略的目录里，别的工作目录（worktree，同一个仓库的另一份检出）看不到它，所以结论必须写进 brief 的评论（wayfinder design 的 DSGN-G）。
第 6 步的 matt-code-review 的源文件不在本仓库（skill catalog 的 DSGN-AH）。

### DSGN-E — 不经 wayfinder，直接用 research

用户也可以直接叫 research。它先判断用户想得到什么，再读一份方法文件，用户不用自己选方法（`skills/research/SKILL.md` 的 Step 1 和 Step 2）。
下表列出每种方法做完以后把什么交给谁。「没有写」表示方法文件没有说。

| 方法 | 方法文件 | 做完以后交什么，交给谁 | 结果落在哪里 |
|---|---|---|---|
| 访谈 | `INTERVIEW.md` | 汇总所有决定，标出还没解决的问题，再问用户要不要接着写设计或开始实现。接着交给哪个 skill，没有写（QUES-E）。用户或调用方要求时，访谈和 domain-modeling 一起运行 | 对话里。用了 domain-modeling 时还有 `CONTEXT.md` |
| 比较方案 | `COMPARE.md` | 默认只在回复里给出推荐和取舍，不交给谁。用户要设计文档时，在 SDD 仓库里把逐节确认过的设计交给 spec-write 来写；用户批准文档以后还想要实现计划的，也交给 spec-write | 回复里。要文档时是 `docs/features/` 下那个 feature 的 design；不是 SDD 仓库时由 research 自己写这份文件 |
| 找根因 | `DEBUG.md` | 快速调试修好以后，发现的规律有普遍性时，建议用户运行 `/bug` 的 Heal 分支。深入调查只出一份报告；用户要求提 issue 时，用 `/bug` 的 Report 分支 | 报告存在所属 feature 的 `report/` 目录下，默认只留在本地 |
| 查资料 | `LOOKUP.md` | 有人在场时直接在回复里回答，每条说法带出处，不交给谁。用户要文件，或者内容很长时，写成文件 | 回复里，或者所属 feature 的 `raw/research/` 下的一个文件 |
| 小测验 | `QUIZ.md` | 不交给别的 skill | 一份 HTML 报告。报告存在哪里，没有写 |

各种方法在查事实之前都先读 `skills/research/SOURCES.md`。它定了三件和交接有关的事。
第一，先判断这次查找是探索型还是定向型：自己这边没有材料就先去公开网络，有材料就先读自己的材料。
第二，发到外面的查询不带内部信息。「外面」指公开网络和第三方的服务，例如网页搜索和 `last30days` 这个 skill；内部信息指内部的编号、主机名、客户数据和代码。
第三，课题分个人课题和工作课题。`academic-research-skills` 这个 plugin 只在个人课题里用，而且要已经安装；工作课题一律不用。
用户在请求里说了这是个人课题，或者项目的 `CLAUDE.local.md` 明文写着这个项目是个人项目，才算个人课题；文件标题里有 Personal Working Context 这样的字样不算。其余都按工作课题处理，research 不为这件事问用户（`skills/research/SOURCES.md` 的 The academic-research-skills plugin 一节；[SDD 的 ARD-CV](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-cv)）。

domain-modeling 和 prototype 也可以由用户直接叫名字来用，做的事和 DSGN-D 的第 2 步、第 5 步一样。
SDD pipeline design 的 PIPE-G 把 research 列为 Create 阶段补充背景的可选工具，把 research 的访谈方法列为 Map 阶段可以替换的访谈辅助工具的例子。

### DSGN-F — 人在哪里做决定

| 要定的事 | 谁定 | skill 怎么做 | 写在哪里 |
|---|---|---|---|
| 地图的终点，以及访谈里的每一个问题 | 人 | agent 一次问一个问题，带上自己推荐的答案，然后等回答。它不替人回答自己提的问题 | wayfinder 的 SKILL.md 的 Brief Types 一节；`INTERVIEW.md` 的 Until you agree 一节 |
| 第二轮提问没有找出待定的决策时怎么办 | 人 | wayfinder 停下来问用户。SDD 仓库里不建地图，由 spec-ticket 为这件事开一张工单 | wayfinder 的 SKILL.md 的 Chart the map 第 2 步 |
| research 用哪种方法 | research 自己判断，人可以纠正 | 目的不清楚时最多问两道选择题。开始之前用一行话说明用了哪种方法和为什么，用户可以马上纠正。没有人在场时什么都不问 | `skills/research/SKILL.md` 的 Step 1 和 Step 3 |
| 要不要写设计文档，以及设计是否通过 | 人 | 比较方案默认停在推荐和取舍。用户要文档时才逐节展示设计，每一节都等用户确认 | `COMPARE.md` 的 Light first 一节和 Phase B4、B7 |
| 要不要记术语和 ADR | 人 | 没有人要求、而术语明显在定下来时，research 只提议这一步并等回答，不自己动手写文件。domain-modeling 也只是提议写 ADR | `INTERVIEW.md` 的 Optional: domain modeling 一节；`import-skills/domain-modeling/SKILL.md` 的 Offer ADRs sparingly 一节 |
| 没有人在场时遇到的关键问题 | 人 | research 的子 agent 不替人选答案。它把问题写进文件的 Blocked 一节，其余部分照常做完，由调用方交给人 | `LOOKUP.md` 的 Unattended 一节 |
| 线上问题查到原因以后怎么处理 | 人 | 深入调查不改线上的任何东西，修法只作为建议写进报告 | `DEBUG.md` 的 Report only 一节 |
| 新 feature 的名字和怎么拆分 | 人 | 人确认以后才建 feature 目录。确认之前，暂用名和粗略需求写在地图 issue 的 Rough PRD and background 一节 | wayfinder 的 SKILL.md 的 SDD progress record 一节 |
| 提交规格文档之前要不要先跑 spec-review | 人 | wayfinder 先问，回答写进提交说明的 `Spec-Review:` 一行。只改任务状态和测试结果的提交不用问 | wayfinder 的 SKILL.md 的 SDD progress record 一节里 Review gate before commit 一条 |

其余的事都由 agent 自己做：建 issue 和连接它们，启动 research 的子 agent，用户没有点名时挑下一个 brief（wayfinder 的 SKILL.md 的 Work through the map 第 2 步）。

### DSGN-G — SDD 仓库里多出来的规则

SDD 仓库指有 `docs/features/spec-driven-development/` 这个目录的仓库。在这样的仓库里，wayfinder 多守下面几条。
规则的权威是 [pipeline design 的 tracker 分篇](../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md)，这里只写它们怎么改变这条链上的交接。

- tracker 是哪一个，先问 walter-worker 的命令 `coworker tracker resolve`，它输出一个 JSON 对象。这条命令用不了时，才去读 `tracker:` 一行：先读项目的 `CLAUDE.local.md`，再读 `~/.claude/CLAUDE.md`。SDD 用的是私有仓库 `cicidi/agent-job-tracker`，所有项目共用。
- wayfinder 建的每个地图和 brief 都带 `feature:<f>` 标签和本机的 host 标签 `host:<机器名>`。每次查询先按 `feature:<f>` 过滤，再从结果里留下两种 issue：带本机 host 标签的，和完全没有 `host:` 标签的。后一种是有 host 标签以前建的。所以每台机器各有自己的地图。
- 只有工作里还有待定的决策时才建地图。事情清楚的小改动不建地图，由 spec-ticket 开一张工单。一个 feature 从头到尾只有一个总 issue：它已经有母工单（标题为 `[<f>] feature` 的总工单）时，wayfinder 把那个 issue 改成地图，不另开一个。
- 认领一个 brief 用 spec-ticket 的 `claim` 操作。会话停下之前和 PR 合并以后，用 spec-ticket 的 `handoff` 在地图 issue 下写交接。新的分支或工作目录接手时，先用 spec-ticket 的 `resume`。spec-ticket 属于 downstream-delivery 那一组。
- 离线和测试时用本地 tracker：地图是 `map.md`，每个 brief 一个文件，放在仓库外的 `~/.coworker/tracker/<f>/` 下，不再放在仓库的 `.scratch/` 里，也不提交。

出处是 wayfinder 的 SKILL.md 的 SDD progress record 一节。第 1、2、5 条来自提交 `49686d9`（2026-12-16），第 3、4 条来自提交 `4d23576`（2026-12-07）和 `024e8b6`（2026-12-14）；对应的决定是 [SDD 的 ARD-CT](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-ct) 和 [ARD-DC](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-dc)；提交 `49686d9` 的那三条来自 walter-worker 的 install-and-uninstall 的 ARD-G，它不在本仓库，SDD 的 ARD-CT 末尾的「后来的修改」记了它改的地方。
这些规则有静态测试：`skills/spec-organize/tests/test_tst_aa_wayfinder.py` 和 `skills/spec-organize/tests/test_tst_af_tracker.py` 检查 wayfinder、spec-ticket、implement 三个 `SKILL.md` 里写着这些话。2026-12-25 在提交 `660a6b1` 上运行，前者 6 个、后者 4 个测试全部通过。

## 需求对照

下表把 [PRD](../prd/discovery-research-prd.md) 的每一条需求和 skill 现在做的事对上。skill 没有做到的需求，需求先留着，差距记成未决问题。
[test plan](../test-plan/discovery-research-test-plan.md) 的用例没有写它覆盖哪条需求（[impl-plan](../impl-plan/discovery-research-impl-plan.md) 的 IMPL-F）；「测试用例」一列是按用例的文字得出的推断。

| 需求 | skill 现在做到了什么 | 测试用例 |
|---|---|---|
| PRD-A：每个 skill 有带触发词和流程的 `SKILL.md` | 做到。PRD 点名的 wayfinder、research、domain-modeling 的 `SKILL.md` 开头都有 `metadata.triggers`。2026-12-25 运行 `python3 tools/check_skills.py`，查了 27 个 skill，0 处问题 | TST-A、TST-C |
| PRD-B：产出进入 SDD 流程 | wayfinder 做到（DSGN-D 第 7、8 步），research 的比较方案做到（DSGN-E）。research 的访谈没有写交给谁（QUES-E）。domain-modeling 写到 `docs/adr/` 的 ADR 不符合，见 DSGN-D 表后的说明 | 没有 |
| PRD-F1：wayfinder 读入材料，把对话对应到文档 | 没有照字面做到。wayfinder 不读输入文件，也不写文档：它把要定的问题记成 tracker 上的 issue，有方向的决策交给 spec-write 去写（QUES-A） | 没有 |
| PRD-F2：research 做有结构的外部查找 | 做到：查资料方法（`LOOKUP.md`）加上来源规则（`SOURCES.md`） | 没有 |
| PRD-F3：research 的访谈方法对照 CONTEXT 来访谈 | 有条件地做到。访谈只在用户或调用方要求时才和 domain-modeling 一起运行，这时才对照 `CONTEXT.md` 质疑用词；wayfinder 调用访谈时总是带上 domain-modeling | TST-B |
| PRD-F4：domain-modeling 维护术语表 `CONTEXT.md` | 做到（`import-skills/domain-modeling/SKILL.md` 的 Update CONTEXT.md inline 一节） | 没有 |
| PRD-N1：skill 能干净地复制到别的项目 | 安装方式已经变了：Claude Code 里装成 plugin，OpenCode 和 Cursor 里是指向克隆的链接（`CONVENTIONS.md` 的 Source Repo vs Deployed Copies 一节）。这条需求现在指什么是 UNKNOWN（QUES-C） | 本 feature 没有。安装由 [skill-factory test plan](../../skill-factory/test-plan/skill-factory-test-plan.md) 的 TST-H、TST-I、TST-S 检查 |

## Open Questions

这张表是 discovery-research 这个 feature 唯一的未决问题清单。Blocking 一列写 yes，表示这个问题不解决，就不能为本 feature 写实现计划、测试计划和开工单。
spec-ticket 开工单之前只读入口文件的表，读不到这一张；这件事记在 [downstream-delivery 的 QUES-F](../../downstream-delivery/design/downstream-delivery-design-skill-chain.md#open-questions)。

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | PRD-F1 和第一条用户故事要 wayfinder「读入杂乱的材料、把对话对应到文档」，wayfinder 两样都不做。这条需求是保留、改写，还是移到 spec-ingest？ | wayfinder 把待定的问题记成 tracker 上的 issue。把对话或本地文件分拣成规格条目是 spec-ingest 做的事，它属于 downstream-delivery。要问用户选哪一种 | cicidi | no |
| QUES-B | PRD 的 Overview 说这些 skill 都在 `skills/` 下，并且没有提 prototype。现在 wayfinder 和 domain-modeling 在 `import-skills/` 下，链上还用到 prototype（DSGN-C）。PRD 要不要跟着改？ | 目录是 2026-12-14 分开的（[skill-factory 的 ARD-G](../../skill-factory/decision-history/skill-factory-decision-history.md#ard-g)）。prototype 从导入起就是 wayfinder 的 prototype 接口的默认实现（prototype 的 decision-history 的 ARD-D）。要用户决定 PRD 改不改 | cicidi | no |
| QUES-C | PRD-N1 要求 skill「能干净地复制到别的项目」。现在 skill 由 walter-worker 安装，不再由人复制。这条需求是改成「能作为 plugin 安装」，还是仍然要求手工复制也能用？ | UNKNOWN。本仓库有静态检查：`tools/check_skills.py` 查 skill 引用的路径在包里存在，并且不跨包。把这几个 skill 手工复制进另一个项目再运行，没有找到这样的测试或记录。要问用户这条需求现在的意思 | cicidi | no |
| QUES-D | discovery-research 还要不要作为一个独立的 feature 留着？ | 没有定。每一次交接都已经写在 skill 文件里，调用关系也在 skill catalog 的 DSGN-AH 里；本篇只是把它们连起来。相邻的 downstream-delivery 在 2026-11-24 定过「原地改写，不删除」（spec-ingest 的 decision-history 的 ARD-N），那次没有说到本 feature 的去留。要问用户 | cicidi | no |
| QUES-E | 用户不经 wayfinder、直接用 research 的访谈方法时，访谈得出的结论下一步交给哪个 skill？ | `INTERVIEW.md` 的 Phase A3 只说问用户要不要接着写设计或开始实现，没有点名任何 skill。spec-ingest 的 `SKILL.md` 说它接收「已经有结论的对话」，所以它可以接；这是推断，两个文件都没有写这次交接。要问用户：要不要在 `INTERVIEW.md` 里写明交给 spec-ingest | cicidi | no |

## Change Log

| Date | Change |
|------|--------|
| 2026-12-12 | 初版草稿（没有提交）：按提交 `6fd1f3c` 的 skill 文件写出 |
| 2026-12-25 | 按提交 `660a6b1` 逐条核对后改写：grilling 和 grill-with-docs 已并入 research；加上目录、包、tracker 的新规则和「交接写在哪里」一列；每个 skill 的步骤改为链到它 design 的 Flow 一节；别的 feature 定的决定，直接引它所在的那一条 |
