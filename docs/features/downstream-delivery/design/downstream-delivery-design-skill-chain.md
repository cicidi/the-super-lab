---
feature: downstream-delivery
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-25
---

# Downstream Delivery Skills — skill 链（Design 分篇）

本篇是 [downstream-delivery design](downstream-delivery-design.md) 的一个分篇（part）。13 个必备章节的标题都在入口文件里；其中 Open Questions 一节，入口文件只留一句链接，表在本篇末尾。
本篇只回答一个问题，单个 skill 的规格都不回答它：决定已经做完、要把它们变成规格和代码的时候，哪个 skill 把什么交给哪个 skill，这次交接写在哪个文件里，哪些地方由人决定。

skill 指一个带 `SKILL.md` 文件的文件夹，它告诉 AI agent（读说明并照着做事的 AI 编程助手）怎么做一类事。
SDD 是 spec-driven development 的缩写，指本仓库先写规格（spec）、再写代码的那套做法。
tracker 指记录待办事项的地方；本仓库用 GitHub 的 issue，也就是一条带编号、可以评论和关闭的记录。工单（ticket）是代表一项实现任务的 issue。
feature 指 `docs/features/` 下的一个目录，里面是一件事的全部规格文档。
impl-plan 是规格里的实现计划，它的每个任务有一个 `IMPL-` 开头的编号。
地图（map）是 wayfinder 这个 skill 在 tracker 上记规划的那个 issue；一个 feature 有地图时，它的工单都挂在地图下。

## 证据从哪里来

本篇的事实读自提交 `660a6b1`（2026-12-25）的 skill 文件。
链上这几个 skill 的文件，和 master 的合并提交 `3e291d5` 相比，只有提交 `bba875c` 的改动：每个 `SKILL.md` 加上或改写了 `Spec:` 一行，spec-write 和 spec-review 另各改了一句关于 Flow 一节的话。同一个提交给每个 skill 的 design 加了 `## Flow` 一节。
引用 skill 文件时写文件名和小节的标题，不写行号。
一个 skill 内部每一步怎么走，本篇不重复。权威是它自己 design 里的 `## Flow` 一节，那里用流程图画出每一步和每个分支（[skill-factory 的 ARD-J](../../skill-factory/decision-history/skill-factory-decision-history.md#ard-j)）。DSGN-C 的表里每一行都链到那一节。
查不到的事写 UNKNOWN，并写明要去问什么。标「推断」的句子是写本篇的 agent 的结论，没有别的出处。

## 这条链在别处写了什么

下面几份文档各写了这条链的一部分。本篇把它们连起来，只补它们没有写的三件事：一次交接交的是什么，结果落在哪里，这次交接写在哪个文件里。

| 文档 | 它写了什么 |
|---|---|
| [skill-factory 的 skill catalog](../../skill-factory/design/skill-factory-design-skill-catalog.md) 的 DSGN-AI、DSGN-AK | 交付这一侧谁调用谁，以及从想法到代码的整条流水线。2026-12-25 对照 skill 文件核对过，这两条写的调用关系都还成立 |
| [implement design](../../skill-factory/features/implement/design/implement-design.md) 的 DSGN-H、DSGN-J、DSGN-K，以及它的分篇 [ticket 状态](../../skill-factory/features/implement/design/implement-design-ticket-status.md) | implement 和 auto-tdd 的关系；工单的状态和规格里的进度标记各管什么 |
| [spec-ticket design](../../skill-factory/features/spec-ticket/design/spec-ticket-design.md) 的 DSGN-B、DSGN-C、DSGN-N、DSGN-O | 开工单之前的检查，tracker 怎么找，母工单，认领和交接 |
| [SDD pipeline design](../../spec-driven-development/features/pipeline/design/pipeline-design.md) 的 PIPE-E-A、PIPE-E-B、PIPE-E-C、PIPE-G | 进入 Downstream 阶段之前的三项检查，每个阶段推荐哪个 skill。Downstream 指决定做完以后写实现计划、测试计划和开工单的阶段 |
| [pipeline design 的 tracker 分篇](../../spec-driven-development/features/pipeline/design/pipeline-design-tracker.md) 的 PIPE-H-A 到 PIPE-H-F | tracker 放在哪里，issue 带什么标签，怎么认领，怎么交接 |
| 本 feature 的 [decision-history](../decision-history/downstream-delivery-decision-history.md) 末尾的表 | 这条链跟着做的决定，各记在哪个 feature 的哪一条 |
| [skill-factory 的 namespace 分篇](../../skill-factory/design/skill-factory-design-namespace.md) 的 DSGN-BE、DSGN-BG | skill 分成哪三个包，skill 之间怎么互相称呼 |

## 链上的 skill 和交接

### DSGN-C — 链上有哪些 skill

这条链现在用七个 skill。
[PRD](../prd/downstream-delivery-prd.md) 的 Overview 只点了 spec-ingest、spec-ticket、implement 三个的名字（QUES-C）。

| skill | 源目录 | Claude Code 里的包 | 在链上做什么 | 它自己的 design，步骤看 Flow 一节 |
|---|---|---|---|---|
| spec-ingest | `skills/spec-ingest/` | `the-super-lab` | 读当前对话或本地文件，把里面已有的话拆成条目，分到各类规格文档。它只读和分拣，不写提交的文档 | [spec-ingest design](../../skill-factory/features/spec-ingest/design/spec-ingest-design.md#flow) |
| spec-write | `skills/spec-write/` | `the-super-lab` | 唯一写提交的规格文档的 skill | [SDD 的 skill contracts 分篇](../../spec-driven-development/design/spec-driven-development-design-skill-contracts.md#flow)的 spec-write 小节 |
| spec-review | `skills/spec-review/` | `the-super-lab` | 审查规格，也可以对照验收标准验收做完的工作 | 同一篇的 spec-review 小节 |
| spec-ticket | `skills/spec-ticket/` | `the-super-lab` | 把 impl-plan 的每个任务变成一张工单，并负责 tracker 上的认领、完成和交接 | [spec-ticket design](../../skill-factory/features/spec-ticket/design/spec-ticket-design.md#flow) |
| implement | `import-skills/implement/` | `mattpocock-skills` | 照工单干活：挑工单、认领、写代码、审查、提交、标完成 | [implement design](../../skill-factory/features/implement/design/implement-design.md#flow) |
| auto-tdd | `skills/auto-tdd/` | `the-super-lab` | 用测试驱动的方式写代码，也就是先写一个会失败的测试，再写刚好让它通过的代码 | [auto-tdd design](../../skill-factory/features/auto-tdd/design/auto-tdd-design.md#flow) |
| spec-publish | `skills/spec-publish/` | `the-super-lab` | PR 合并以后，把规格的 HTML 站点更新到本机的网站上。PR 指 pull request，一次请求合并的改动 | [spec-publish design](../../skill-factory/features/spec-publish/design/spec-publish-design.md#flow) |

to-spec 和 to-tickets 两个 skill 已经不存在，它们在 2026-11-24 被 spec-ingest 和 spec-ticket 取代（[spec-ingest 的 ARD-E](../../skill-factory/features/spec-ingest/decision-history/spec-ingest-decision-history.md#ard-e)；[spec-ticket 的 ARD-H](../../skill-factory/features/spec-ticket/decision-history/spec-ticket-decision-history.md#ard-h)）。
这条链的上游是 wayfinder，它属于 [discovery-research 的 skill 链](../../discovery-research/design/discovery-research-design-skill-chain.md)。链上的审查用到 matt-code-review，它的源文件不在本仓库（skill catalog 的 DSGN-AH）。

包（plugin）是 Claude Code 安装 skill 的单位。Claude Code 把包名加在 skill 名字前面，例如 `/the-super-lab:spec-ticket` 和 `/mattpocock-skills:implement`；不带前缀的名字也能用。
源文件里不写前缀，skill 之间互相提到时也只写不带前缀的名字（`CONVENTIONS.md` 的 Source Repo vs Deployed Copies 一节；[skill-factory 的 ARD-I](../../skill-factory/decision-history/skill-factory-decision-history.md#ard-i)）。
源目录分成 `skills/` 和 `import-skills/`，是 [skill-factory 的 ARD-G](../../skill-factory/decision-history/skill-factory-decision-history.md#ard-g) 定的。
implement 和它调用的 spec-ticket、auto-tdd、spec-write 不在同一个包里。一个包里的 skill 不能用路径读另一个包里的文件，所以 implement 提到 spec-organize 的文件时只写 skill 名和文件名（`import-skills/implement/SKILL.md` 的 Skill Dependencies 一节）。两个包一起安装（namespace 分篇的 DSGN-BG）。

### DSGN-D — 每一次交接

下表按发生的先后列出每一次交接。

| 步 | 谁交给谁 | 交的是什么 | 结果落在哪里 | 交接写在哪里 |
|---|---|---|---|---|
| 1 | wayfinder 或用户交给 spec-ingest | 已经有结论的材料：当前对话，或者本地的 `.md`、`.pdf`、`.txt` 文件。别的输入第一版不收 | 还没有落到任何地方 | `import-skills/wayfinder/SKILL.md`（下称 wayfinder 的 SKILL.md）的 Spec Creation & Spec-Review Checkpoint 一节；`skills/spec-ingest/SKILL.md` 的第 1 节 |
| 2 | spec-ingest 交给 spec-write | 用户确认过的分拣表：每个条目一行，写着原话、出处、文档类型和目标 feature。另外交出输入清单和出处是 UNKNOWN 的条目清单 | 分拣表在 `docs/features/<f>/raw/state/spec-ingest/<日期>-sort.md`；feature 还没确认时在 `docs/state/spec-ingest-<暂用名>/` 下。两处都不提交 | `skills/spec-ingest/SKILL.md` 的第 5、7 节 |
| 3 | spec-write 写进仓库 | 规格文档。写进哪个文件、新建还是修改、用什么编号，都由 spec-write 决定 | `docs/features/<f>/` 下的 PRD、design、decision-history、impl-plan、test-plan，随后提交 | `skills/spec-ingest/SKILL.md` 的第 4、7 节；`skills/spec-write/SKILL.md` 的 Process 一节 |
| 4 | spec-write 或 wayfinder 交给 spec-review | 要提交的规格文档。提交之前先问用户要不要审查 | 审查报告在 `docs/features/<f>/raw/review/` 下，不提交。提交说明里写一行 `Spec-Review:`，值是报告的路径，用户不要审查时是 `skipped by user` | `skills/spec-write/SKILL.md` 的 Process 第 14 步；wayfinder 的 SKILL.md 的 SDD progress record 一节里 Review gate before commit 一条；`skills/spec-review/SKILL.md` 的 Branch A |
| 5 | impl-plan 交给 spec-ticket | impl-plan 里每个还没完成的 `IMPL-*` 任务，以及任务之间的依赖 | 每个任务一张子工单，挂在这个 feature 的总 issue 下：有地图时是地图，没有时是标题为 `[<f>] feature` 的母工单。工单带 `feature:<f>`、本机的 host 标签、`project:<代码仓库>` 和 `ready-for-agent` 四个标签。状态是已完成或不做的任务不开工单 | `skills/spec-ticket/SKILL.md` 的 Process 第 1 到 8 步和 Ticket content 一节 |
| 6 | tracker 交给 implement | 这个 feature 上一次的交接，以及还开着的工单 | implement 先运行 spec-ticket 的 `resume` 读交接，再挑一张挡住它的工单都已完成的工单，用 spec-ticket 的 `claim` 认领。认领是工单上的 `claimed` 标签加一条 `claimed-by:` 评论 | `import-skills/implement/SKILL.md` 的 Ticket status 一节；`skills/spec-ticket/SKILL.md` 的 resume 和 claim 两小节 |
| 7 | implement 交给 auto-tdd | 写代码这一步，在事先商量好的测试接入点上做 | 代码和测试。auto-tdd 每通过一步提交一次，并把它跑过的测试用例的结果写进 test-plan | `import-skills/implement/SKILL.md` 的开头一段；`skills/auto-tdd/SKILL.md` 的 Incremental Commits 和 The test-plan 两小节 |
| 8 | implement 交给审查 | 做完的全部改动。先用 matt-code-review，没有装时用通用的 `/code-review` | 审查通过以后提交到当前分支 | `import-skills/implement/SKILL.md` 的开头一段 |
| 9 | implement 交给 spec-write | 这次工作改了外部看得到的行为、一个决定、一个任务或一个测试时，要跟着改的规格 | 同一个 PR 里的 design、impl-plan、test-plan。只改实现的重构、改名、内部优化不用改规格 | `import-skills/implement/SKILL.md` 的 The spec is part of the delivery 和 Skill Dependencies 两节 |
| 10 | implement 直接写进规格 | 两种进度标记：任务的状态一行，和测试用例的结果 | impl-plan 里 `IMPL-*` 的状态改成 `进行中`，做完后改成 `已完成` 加日期和提交；test-plan 里跑过的 `TST-*` 写上结果。这是唯一不经 spec-write 的规格修改，标记在它们指的那次工作提交之后一起提交 | `import-skills/implement/SKILL.md` 的 Progress marks 一节 |
| 11 | implement 交给 spec-ticket | 一张做完的工单：测试通过，审查结束 | spec-ticket 的 `done` 关闭这张工单，评论里写 `done: <代码仓库>@<提交>`，并去掉 `claimed` 标签 | `import-skills/implement/SKILL.md` 的 Ticket status 一节；`skills/spec-ticket/SKILL.md` 的 done 小节 |
| 12 | implement 交给下一个会话 | 提前停下、PR 合并以后、会话快结束时，还剩什么没做 | spec-ticket 的 `handoff` 在这个 feature 的总 issue 下写一条交接评论 | `import-skills/implement/SKILL.md` 的 Ticket status 一节；`skills/spec-ticket/SKILL.md` 的 handoff 小节 |
| 13 | PR 合并以后交给 spec-publish | 合并进主干的规格和它的 HTML 页面 | 本机网站 `http://localhost:8099/specs/` 上这个项目的站点 | wayfinder 的 SKILL.md 的 Spec site 一节；`skills/spec-publish/SKILL.md` 的 Process 一节。详见 DSGN-H |

第 5 步的 tracker 是哪一个，spec-ticket 先问 walter-worker 的命令 `coworker tracker resolve`。这条命令用不了时才读 `tracker:` 一行，先读项目的 `CLAUDE.local.md`，再读 `~/.claude/CLAUDE.md`；两处都没有时用本地 tracker。wayfinder 和 implement 用同一个办法（`skills/spec-ticket/SKILL.md` 的 Process 第 3 步；提交 `49686d9`，2026-12-16）。
SDD 用的是私有仓库 `cicidi/agent-job-tracker`，所有项目共用（[SDD 的 ARD-CT](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-ct)）。
本地 tracker 用于离线和测试，工单是仓库外 `~/.coworker/tracker/<f>/issues/` 下的 markdown 文件，不再放在 feature 的 `raw/state/` 目录里（`skills/spec-ticket/SKILL.md` 的 Adapters 一节里 local 小节）。
第 6、11、12 步里，implement 自己不碰 tracker，每一次改动都通过 spec-ticket 的操作来做（`import-skills/implement/SKILL.md` 的 Ticket status 一节）。在 Jira 上这些操作没有实现，要手工移动 issue 和写交接。
tracker 从不反过来写规格文档；第 10 步的标记是 implement 写的（同一节的末尾）。

### DSGN-E — 步骤之间的检查

下表列出一步做完、下一步开始之前要过的检查。「谁把关」一列写的是 skill 的说明，还是一段程序；只写在说明里的规则，靠 agent 照着做。

| 在哪一步之前 | 检查什么 | 没过会怎样 | 谁把关，写在哪里 |
|---|---|---|---|
| spec-ingest 交给 spec-write | 用户确认分拣表分得对 | 不写任何规格文档，分拣表留作本地草稿 | 说明：`skills/spec-ingest/SKILL.md` 的第 6 节 |
| spec-write 建新的 feature 目录 | 人确认了 feature 的名字 | 不建目录 | 说明：`skills/spec-ingest/SKILL.md` 的第 4 节 |
| 第一次编辑文件 | 这个工作目录的 `CLAUDE.local.md` 写着当前的 feature | 编辑被拒绝，agent 要先问用户这是什么工作，再激活 feature | 程序：walter-worker 装的 hook，也就是每次编辑之前自动运行的一段检查（[SDD 的 ARD-DB](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-db)）；说明：`import-skills/implement/SKILL.md` 的 Ticket status 一节 |
| 提交规格文档 | 提交说明里有 `Tracker:` 一行和 `Spec-Review:` 一行。只改进度标记的提交不用 `Spec-Review:` 一行 | 提交被拒绝 | 程序：`tools/git-hooks/commit-msg` 调用 `tools/check_commit_gates.py`（[SDD 的 ARD-CQ](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-cq)、[ARD-DE](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-de)）。它查这两行在不在，不查审查的质量 |
| 提交规格文档 | HTML 站点已经用 `python3 tools/build_sdd_site.py` 重建，和 markdown 一致 | 提交的页面是旧的 | 说明：`skills/spec-write/SKILL.md` 的 Process 第 15 步（[SDD 的 ARD-CF](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-cf)） |
| 进入 Downstream 阶段 | 没有阻塞的未决问题；PRD 写清了限制、偏好、时间、资源、工具五项；design 写清了接口和边界 | 不开始写 impl-plan、test-plan，也不开工单 | 说明：wayfinder 的 SKILL.md 的 SDD progress record 一节（pipeline design 的 PIPE-E-A、PIPE-E-B、PIPE-E-C） |
| spec-ticket 开工单 | impl-plan 存在，并且有 `## IMPL-X — <标题>` 这样的小节 | 停下，提示先用 spec-write 写 impl-plan | 说明：`skills/spec-ticket/SKILL.md` 的 Process 第 1 步 |
| spec-ticket 开工单 | design 的 Open Questions 表里没有 Blocking 写 `yes` 或 `是` 的行 | 停下并列出这些行，一张工单都不开 | 说明：同一文件的 Process 第 2 步。它只读入口文件 `<feature 目录>/design/<f>-design.md`（QUES-F） |
| spec-ticket 开工单 | 任务之间的依赖没有成环 | 停下并报出环上的任务，一张工单都不开 | 说明：同一文件的 Process 第 5 步 |
| spec-ticket 在 GitHub 或 Jira 上开工单 | 用户看过要建的工单清单并同意 | 不建。本地 tracker 不问 | 说明：同一文件的 Process 第 6 步 |
| implement 开始做一张工单 | 挡住它的工单都已完成；没有别的会话正认领着它 | 不开始。`claim` 发现 24 小时内有别人的认领、之后又没有交接时会停下 | 说明：`import-skills/implement/SKILL.md` 的 Ticket status 一节；`skills/spec-ticket/SKILL.md` 的 claim 小节 |
| implement 把工单标成完成 | 测试通过，审查结束 | 工单留着不关 | 说明：同上两处 |

这些规则里哪些有程序检查，implement design 的分篇 [ticket 状态](../../skill-factory/features/implement/design/implement-design-ticket-status.md) 的 DSGN-J-C 有一张更细的表。
spec-ticket 的几项检查有夹具测试：`skills/spec-ticket/tests/fixtures/` 下有六个夹具目录，其中 `blocking-ques` 和 `cycle` 两个是该停下的反例；本地运行的结果用 `tools/check_spec_ticket_fixture.py` 对照期望清单。
三个 `SKILL.md` 里写没写这些 tracker 规则，有静态测试：`skills/spec-organize/tests/test_tst_af_tracker.py`，2026-12-25 在提交 `660a6b1` 上运行，4 个测试全部通过。

### DSGN-F — 人在哪里做决定

| 要定的事 | skill 怎么做 | 写在哪里 |
|---|---|---|
| 分拣表分得对不对 | spec-ingest 只问这一个问题。用户可以改一行的类型或 feature、删行、定下标着待定的行。它不向用户要新的事实 | `skills/spec-ingest/SKILL.md` 的第 6 节 |
| 新 feature 的名字，以及这个仓库要不要放规格文档 | spec-ingest 提一个暂用名，等人确认。人不想在这个仓库放规格文档时就停下，不改成把规格发成 issue | `skills/spec-ingest/SKILL.md` 的第 4 节 |
| 提交规格之前要不要先跑 spec-review | 先问用户，回答写进提交说明。用户没有明说不要时，不能写 `skipped by user` | `skills/spec-write/SKILL.md` 的 Process 第 14 步 |
| 要不要在 GitHub 或 Jira 上真的建工单 | spec-ticket 列出要建的工单和要加的依赖，问一次 | `skills/spec-ticket/SKILL.md` 的 Process 第 6 步 |
| 写代码用基本模式还是自动模式 | auto-tdd 开头只问这一个问题 | `skills/auto-tdd/SKILL.md` 的 Step 0 |
| 要不要跑会花钱的第二层测试，也就是让一个真实的大语言模型扮演用户 | auto-tdd 在第一次跑之前问一次。用户不同意就跳过，并在报告里写明 | `skills/auto-tdd/SKILL.md` 的 Agent B 小节 |
| 代码和规格说法不一致时以哪边为准 | implement 两边都不悄悄改。它列出两边的证据，问用户 | `import-skills/implement/SKILL.md` 的 Skill Dependencies 一节的最后一段 |
| 发布站点之前要不要先重建页面 | spec-publish 发现 markdown 比页面新时先问 | `skills/spec-publish/SKILL.md` 的 Process 第 2 步 |

其余的事都由 agent 自己做：拆条目和分类，定写进哪个文件，建工单和连依赖，挑下一张工单，认领，标完成，写交接。

### DSGN-G — 最后一步有两种写法

写代码这最后一步，两处文件写的不一样。

- wayfinder 的 SKILL.md 的 Pipeline 一行写的是：wayfinder、spec-ingest、spec-write、spec-review、spec-ticket、auto-tdd。wayfinder design 的 DSGN-L 和 skill catalog 的 DSGN-AI 也这样写。
- `import-skills/implement/SKILL.md` 说工单由 implement 来做，写代码这一步转给 auto-tdd。`skills/SDD-DELIVERABLES.md` 的表里也写 implement「照工单构建，并让工单的状态跟上」。

两种写法在「谁写代码」上不矛盾：都是 auto-tdd 写（implement design 的 DSGN-H；[implement 的 ARD-F](../../skill-factory/features/implement/decision-history/implement-decision-history.md#ard-f)）。
差别在工单和进度标记。认领工单、标完成、写交接、改 impl-plan 的任务状态，这几步只写在 implement 里；`skills/auto-tdd/SKILL.md` 里没有工单、认领、tracker 这些内容，它只写自己跑过的测试用例的结果。
所以照第一种写法、从 spec-ticket 直接进 auto-tdd 时，工单没有人认领，做完也没有人关，impl-plan 的任务状态也没有人改。这是推断，依据是上面两个文件各写了什么；有没有实际发生过是 UNKNOWN。
哪一种写法算数，记成 QUES-A。

### DSGN-H — 合并以后：spec-publish

规格的 HTML 页面由 `python3 tools/build_sdd_site.py` 生成，生成的页面和 markdown 一起提交（DSGN-E）。
PR 合并以后，站点要更新到本机网站 `http://localhost:8099/specs/` 上，这一步用 spec-publish（[SDD 的 ARD-DA](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-da)）。
这个网站显示的是每个仓库的主检出，所以 spec-publish 先在主检出里运行 `git pull --ff-only`，必要时问用户要不要重建页面，再运行 walter-worker 的链接脚本，最后检查页面打得开（`skills/spec-publish/SKILL.md` 的 Process 一节）。
它不搬动、不复制、也不修改项目的规格文件。

链上的 skill 里，只有 wayfinder 的 SKILL.md 点了 spec-publish 的名字，在 Spec site 一节里。implement 和 spec-write 的 `SKILL.md` 都没有提它；`skills/SDD-DELIVERABLES.md` 只在 skill 清单里列了它。
所以不经 wayfinder 的交付（例如一张没有地图的工单由 implement 做完并合并），合并以后由谁来发布，没有文件写明（QUES-G）。

## 需求对照

下表把 [PRD](../prd/downstream-delivery-prd.md) 的每一条需求和 skill 现在做的事对上。skill 没有做到的需求，需求先留着，差距记成未决问题。
[test plan](../test-plan/downstream-delivery-test-plan.md) 的用例没有写它覆盖哪条需求（[impl-plan](../impl-plan/downstream-delivery-impl-plan.md) 的 IMPL-G）；「测试用例」一列是按用例的文字得出的推断。

| 需求 | skill 现在做到了什么 | 测试用例 |
|---|---|---|
| PRD-A：spec-ingest 分拣输入，spec-write 按标准写出文档 | 做到（DSGN-D 第 1 到 3 步） | TST-A |
| PRD-B：implement 遵守 impl-plan 的任务 | 做到。implement 按工单干活，一张工单对应一个 `IMPL-*` 任务；它还把任务的状态写回 impl-plan（DSGN-D 第 6、10 步） | 没有 |
| PRD-F1：spec-ingest 把对话或文件分到文档类型，spec-write 写规格 | 做到（DSGN-D 第 1 到 3 步） | TST-A |
| PRD-F2：spec-ticket 为每个 IMPL 开一张工单 | 做到，但状态是已完成或不做的任务不开工单（DSGN-D 第 5 步） | TST-C |
| PRD-F3：implement 用 verification skill 执行任务 | 没有照字面做到。implement 的 `SKILL.md` 没有提任何叫 verification 的 skill；它做的验证是最后跑一次全部测试，再做代码审查（QUES-B） | TST-B，按现在的文件它会不通过 |
| PRD-N1：用 spec-write 和 spec-organize，不用随意的路径 | 做到。spec-ingest 不写提交的文档，路径和文件名由 spec-write 按 spec-organize 的 `SPEC-STANDARD.md` 定（`skills/spec-ingest/SKILL.md` 的 Hard rules 一节） | 没有 |

## Open Questions

这张表是 downstream-delivery 这个 feature 唯一的未决问题清单。Blocking 一列写 yes，表示这个问题不解决，就不能为本 feature 写实现计划、测试计划和开工单。

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 写代码这最后一步，是从 spec-ticket 进 implement，还是直接进 auto-tdd？ | 两种写法都在文件里（DSGN-G）。只有 implement 写了认领工单、标完成和改任务状态这几步，所以推断：要让工单和进度标记跟上工作，就得走 implement。要问用户：是把 wayfinder 的 Pipeline 一行改成以 implement 结尾，还是把这几步也写进 auto-tdd | cicidi | no |
| QUES-B | PRD-F3 说的 verification skill 指什么？入口 design 的 Solution 和 test plan 的 TST-B 点名 verification-before-completion，implement 的 `SKILL.md` 里没有这个词 | 本仓库里只有 `skills/multi-model-team/SKILL.md` 提到 verification-before-completion（2026-12-25 用 `git grep` 查过）。implement 现在的验证是全部测试加代码审查。要问用户：这条需求是改成现在的做法，还是让 implement 真的调用那个 skill | cicidi | no |
| QUES-C | PRD 的 Overview 只点了三个 skill 的名字，链上现在用七个（DSGN-C）。spec-write、spec-review、auto-tdd、spec-publish 算不算这个 feature 的范围？ | spec-write 和 spec-review 的规格在 SDD，auto-tdd 和 spec-publish 的规格在 skill-factory 的子 feature 里。把它们算进来只是在 PRD 里点名，不搬规格。要用户决定 PRD 改不改 | cicidi | no |
| QUES-D | 入口 design 的 DSGN-B 指向 `skills/spec-pipeline/INTEGRATIONS.md` 找步骤之间的检查。这份文件里没有检查，也没有提 spec-ingest、spec-ticket、implement、auto-tdd 中的任何一个。它是更新、删掉，还是留着不管？ | 它是一张把 skill 对应到 pipeline 阶段的表，里面的编号还是旧的 PIPE-A4、PIPE-A5，进度状态还写在 `CLAUDE.local.md` 里。spec-pipeline 已经不是入口 skill（SDD 的 ARD-AJ）。入口 design 的 DSGN-B 这一句没有改，只在后面加了一句指向本篇的 DSGN-E。要问用户怎么处理这份文件 | cicidi | no |
| QUES-E | downstream-delivery 还要不要作为一个独立的 feature 留着？ | 2026-11-24 定的是原地改写，不删除（[spec-ingest 的 ARD-N](../../skill-factory/features/spec-ingest/decision-history/spec-ingest-decision-history.md#ard-n)）。那以后每一次交接都已经写在 skill 文件里，调用关系在 skill catalog 的 DSGN-AI 里；本篇只是把它们连起来。要问用户这个决定现在还算不算数 | cicidi | no |
| QUES-F | spec-ticket 开工单之前只读入口文件 `<f>-design.md` 的 Open Questions 表。未决问题清单放在 design 的分篇里时，那里的阻塞问题它看不到。要不要让它跟着入口文件的链接去读，或者规定清单必须放在入口文件里？ | 依据是 `skills/spec-ticket/SKILL.md` 的 Inputs 一节和 Process 第 2 步。本 feature 和 discovery-research 的清单都在 skill 链分篇里，入口文件只有一句链接；现在两张表里没有 Blocking 写 yes 的行，所以还没有问题被漏掉。看不到是推断，没有实际运行验证。要问用户选哪种改法 | cicidi | no |
| QUES-G | 不经 wayfinder 的交付，PR 合并以后由谁运行 spec-publish？ | 没有文件写明（DSGN-H）。要问用户：是写进 implement 的收尾步骤，写进 spec-write，还是继续由用户自己叫 | cicidi | no |
| QUES-H | 入口 design 和 PRD 的标题是 Delivery Pipeline Skills，feature 的目录叫 downstream-delivery，test plan 的标题又是 Downstream Delivery。标题要不要改成和目录一致？ | 推断：这个 feature 原来叫 delivery-pipeline，在第一次提交（`65c2634`，2026-11-06）之前，因为和 SDD 的子 feature pipeline 名字太像而改了名。依据有两条。git 历史里没有叫 `docs/features/delivery-pipeline` 的目录。`tools/run_spec_checks.py` 里名字撞车检查的例外清单 `COLLISION_ALLOW` 仍然列着 `delivery-pipeline` 和 `pipeline` 这一对（提交 `660a6b1` 的第 34 行；这张清单是提交 `d9e2c04` 加的，2026-11-04）。改名是谁在哪一天定的，是 UNKNOWN。要问用户：标题改不改，那一对例外还要不要留 | cicidi | no |
| QUES-I | 入口 design 的 DSGN-A 说这个顺序是「spec-pipeline 的 Downstream 阶段」跑的。这个说法还对不对？ | SDD pipeline design 把写规格分成四个阶段。其中 Downstream 只指从 design 写出 test-plan 和 impl-plan；打磨 PRD 和 design 属于前一个阶段 Converge，写代码不在这四个阶段里。spec-pipeline 也已经不是入口 skill（SDD 的 ARD-AJ）。本篇的 DSGN-D 按 skill 文件列出 13 步，没有用阶段的名字。要问用户：DSGN-A 这一句是改成不提阶段，还是保留 | cicidi | no |

## Change Log

| Date | Change |
|------|--------|
| 2026-12-12 | 初版草稿（没有提交）：按提交 `6fd1f3c` 的 skill 文件写出 |
| 2026-12-25 | 按提交 `660a6b1` 逐条核对后改写：加上目录、包、tracker 的新规则，implement 的进度标记和「规格随代码交付」，「交接写在哪里」一列；spec-publish 从「链外」改为合并以后的一步；每个 skill 的步骤改为链到它 design 的 Flow 一节；别的 feature 定的决定，直接引它所在的那一条；加 QUES-H（标题和目录的名字）和 QUES-I（DSGN-A 里阶段的说法） |
