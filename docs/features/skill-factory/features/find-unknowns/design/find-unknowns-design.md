---
feature: find-unknowns
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-12
---

# research — 动手前找出未知

本篇说明 `research` 这个 skill 现在怎么工作。
源文件：`skills/research/SKILL.md`（commit 6086424 新建，c127ef7 改输出路径，2026-11-24 加 Branch C 和 Branch D，见 ARD-M；2026-12-12 的修改见 ARD-N）。

## Problem Statement

任务越复杂，用户没说出口的决定就越多；agent 碰到这些空白会自己猜（find-my-unknown 版的开篇，commit 9e4fb21）。
猜错的地方常在写完代码后才暴露，这时改起来代价高（PRD-F）。
另外，用户手上有 find-my-unknown 和 brainstorming 两个相近的 skill，不好管理（PRD-A）。
wayfinder 还需要一个不用人参与的调研能力，旧版每条路都要先问用户（PRD-M）。

## Solution

一个入口，六份方法文件（PRD-V、DSGN-O、DSGN-P）。下面四句讲的是合并前的四条分支，它们的内容分别进了访谈、比较方案、查资料和小测验四份文件。
原来是一个 skill，四条分支（PRD-A）。发现未知分支：先默默做功课，再一次一个问题地访谈。
写设计文档分支：一问一答澄清想法，比较几个方案，写成设计文档，再交给 spec-write 写实现计划。
无人值守调研分支：不问用户，查资料后交回一份每条都带出处的 markdown 文件（PRD-M）。
小测验分支：生成一份 HTML 报告，用几道题检查用户是否真懂了（PRD-N）。

## User Stories

- 作为开发者，我说"我不确定该怎么做"时，research 用访谈方法帮我理清。
- 作为开发者，我想从一个想法走到一份设计文档时，research 用比较方案方法，并接着写文档。
- 作为 wayfinder，我派 `/research` 子 agent 处理一条调研 brief，它直接走无人值守调研分支。
- 作为开发者，我说"考考我"时，走小测验分支。
- 作为开发者，线上出了问题或测试挂了，我想让 agent 找出根因。
- 作为开发者，我有一个事实问题，想让 agent 查清楚并给出出处。

2026-12-12 起，用户不用自己选分支，由入口判断目的（DSGN-O、ARD-R）。

## Implementation Decisions

本 skill 没有脚本，全靠 agent 读文字执行。合并实现之前只有一个 SKILL.md，之后是一个 SKILL.md 加六份方法文件（DSGN-P）。
发现未知分支的规则来自 find-my-unknown（ARD-H、ARD-I）。
写设计文档分支沿用 superpowers:brainstorming 的清单，去掉了"视觉辅助"和"提交"两步（清单原文见 opencode 会话 ses_14bdec5d，2026-06-10）。
小测验分支照搬 find-my-unknown 的 Quiz 一节，只加了"没有代码改动时考刚讨论的话题"（ARD-M）。

## Design

**DSGN-A 选分支。** Step 0 先看是否有人在场（PRD-A、PRD-M）。
如果是子 agent、拿到了 wayfinder 的调研 brief，或者会话不能交互，就全程不问任何问题。
2026-12-12 起它不再直接进 Branch C：无人在场是运行条件，先判断目的，再按各方法无人在场的规则做（DSGN-O、ARD-W）。
用户说"考考我"或"quiz me"时，直接进 Branch D（PRD-N）。
其他情况按 DSGN-O 判断目的，不再固定只问“你想做什么”这一句（ARD-R）。
合并后各方法共用 DSGN-N 的三条规则，访谈类的规则合成一套（PRD-B、DSGN-R、ARD-Q）。

**DSGN-B 默默扫描（A1）。** 提问前，先读相关代码和项目规则文件（CLAUDE.md、CONVENTIONS.md）。
弄清已有什么、有哪些约束、哪些决定还没做；这一步不问用户（PRD-E）。

**DSGN-C 访谈（A2）。** 一次只问一个问题，等用户回答后再问下一个（PRD-C、PRD-D）。
提问顺序：先问会改变架构的（数据模型、API 形状、权限），再问范围，再问沿用哪种约定，最后问优化选择（PRD-E）。

**DSGN-D 深度控制。** 判断标准是"这里错了，改起来多贵"：贵就深问 2 到 3 轮，便宜就问一轮（PRD-F）。
每个话题最多 2 到 3 轮，然后总结并换话题。用户答"不知道"时，agent 解释选项、选一个默认值，或去查资料。
停止条件：用户连续两次以上说"你看着办"（ARD-I，见 QUES-E）。

**DSGN-E 辅助工具。** 三个工具服务于访谈，不替代访谈（PRD-G）。
盲区扫描：用户似乎不了解代码库的约束时，agent 先自己查，再把发现变成一个问题。
原型：用户说"看到才知道"时，生成 2 到 3 个 HTML 原型让用户挑。
参考：用户说"做成像 X 那样"时，agent 读 X 并提取要点。

**DSGN-F 总结（A3）。** 访谈结束后汇总所有决定，标出还没解决的问题（PRD-C）。
再问用户：接着写设计文档，还是直接开始实现。

**DSGN-G 写设计文档分支的前四步（PRD-H）。** B1 看文件、文档和最近的提交，了解项目现状。
B2 一次一个问题澄清目的、约束和成功标准，能出选择题就出选择题（PRD-D）。
B3 给出 2 到 3 个方案和取舍，推荐的放第一个；按 YAGNI（现在用不上的功能就不做）删掉多余功能。
B4 按复杂度分节展示设计，涵盖架构、组件、数据流、错误处理和测试，每节都请用户确认。

**DSGN-H 写设计文档分支的后三步（PRD-H、PRD-I、PRD-O）。** B5 写设计文档。
仓库里有 `docs/features/spec-driven-development/` 时，把 B4 批准的设计交给 spec-write 写，格式由它负责（ARD-M）。
其他仓库照旧写到 `docs/features/<feature>/design/<topic>-design.md`（ARD-A）。
B6 自查：有没有 TBD/TODO 占位、前后矛盾、范围膨胀、说法含糊。
B7 用户批准文档后，交给 spec-write 写实现计划（PRD-U、ARD-N）。

**DSGN-I 给别的 skill 调用（PRD-J、PRD-K）。** wayfinder 的接口表把 research 列为调研接口的默认实现。
wayfinder 的调研 brief 以子 agent 调用，走查资料（DSGN-K）；它的访谈类 brief 点名访谈方法（wayfinder 的 ARD-M）。SDD 把它列为发现盲区的工具之一，走 Branch A。

**DSGN-J 名字和位置（PRD-L）。** skill 在本仓库 `skills/research/`，名字不带前缀。
正文写明方法来自 Thariq Shihipar 的 "Finding Your Unknowns"；`source` 出处字段在合并时被删（ARD-F），见 QUES-D。
规格所在的子 feature 名是 find-unknowns，不是 research，避免和 `docs/features/discovery-research` 撞车（ARD-L）。
investigate 一词只表示查 bug，在本 skill 里指向查 bug 的方法，不再是调研分支的名字（PRD-Q、ARD-P）。

**DSGN-K 无人值守调研（Branch C）。** 全程不问用户（PRD-M、ARD-M）。合并后它是 `LOOKUP.md` 里的一节（DSGN-P）。
第一步从 brief 或调用方的提示里读出问题；问题不清楚时，在文件开头写下自己的理解，然后继续。
但遇到关键的是或否，或会明显影响后面决策的问题时，不自己选答案（PRD-R、ARD-N）。
把它写进“阻塞”一节，写明已经查过什么，其余部分照常做完。
第二步读文档、第三方 API 和本地资料（代码、文档、git 历史、知识库），优先用一手资料。
第三步写一个 markdown 文件，分四节：问题、简短答案、发现、未知；有阻塞问题时加第五节“阻塞”。
每条说法都带出处：URL、`文件:行号` 或 commit 哈希；查不到的标 `UNKNOWN`，并写明试过什么。
文件写在调用方指定的位置，wayfinder 指定的是地图所属 feature 的 `raw/research/`（wayfinder 的 ARD-M）；没指定就写到所属 feature 或子 feature 的 `raw/research/<name>.md`，不在工作目录另建 research 目录（PRD-T、ARD-N）。
找不到所属 feature 时写到 `docs/state/research/<name>.md`，并在交回时说明（ARD-T）。
写之前先用 `git check-ignore` 确认路径被 git 忽略；没被忽略时，先把它加进 `git rev-parse --git-path info/exclude` 打印出的那个文件（在 git worktree 里 `.git` 是一个文件，不能直接写 `.git/info/exclude`），再查一遍，并在交回时说明（ARD-W）。
最后交回文件路径和一句话答案。

**DSGN-L 小测验（Branch D）。** 生成一份 HTML 报告，内容照 find-my-unknown 的原文（PRD-N、ARD-M）。
四部分：背景（为什么改、解决什么问题）、思路（为什么选这个做法）、改动（逐个文件讲理由）、3 到 5 道考理解而不是考记忆的题。
考的对象是刚做的改动；没有代码改动时，考刚讨论的话题，"改动"一节改为讲这个话题的要点。
是代码改动时，用户应先答对再合并。

**DSGN-M 两种调研（PRD-P）。** 查资料前先判断属于哪一种。
自己这边没有相关材料时，是探索型：去公开网络广泛搜，先把范围摸清。
自己这边有相关材料时，是定向型：先读仓库里的文档和代码、以前的会话和报告，再只查具体的小问题。
判断之前先看一眼仓库、搜一次以前的会话，才知道有没有材料。判断的表写在 `SOURCES.md`，各方法查资料前都先做这个判断；用户明说要广泛搜时以用户为准（ARD-R）。

**DSGN-N 查资料的三条规则（PRD-R、PRD-S）。** 第一，先查后问：先自己把问题的范围缩小。
第二，只有关键的是或否，或会明显影响后面决策的地方，才停下来问；无人在场时改为交回阻塞项（DSGN-K）。
第三，猜测只用来决定下一步查什么，或给人一个提示；猜测要标明是假设，不能写成结论。
这三条只管查事实。Branch A 和 Branch B 里关于用户自己决定的访谈提问，按访谈方法的规则（DSGN-R）。

**DSGN-O 入口（PRD-V、PRD-W）。** 入口只判断用户想得到什么。调用方或用户点名了方法时，直接用那个方法，不再判断。用户说“考考我”时走小测验。
其余按目的分：理清想法走访谈，选做法走比较方案，找根因走查 bug，回答事实问题走查资料。
无人在场是运行条件，不是一类目的：先照常判断目的，再按无人在场的规则做（ARD-W）。
无人在场时，查资料按 DSGN-K；查 bug：快速调试可以在本地修好再交回结果；深入调查查到根因就交回报告，到了 PRD-AC 的量还没查到，就交回查过的内容和阻塞项；访谈和小测验交回“需要有人在场”；比较方案只交回推荐和取舍。
目的看不出来时先看现有上下文，再最多问两道选择题：第一题问目的，第二题只在还缺一个关键信息时问（PRD-X）。
选定后用一行说明方法、依据和要查的来源，然后直接开始（PRD-Y）。有多个目的时按顺序做（PRD-Z）。判断的先后顺序见 QUES-N。

**DSGN-P 方法文件（ARD-O）。** 方法文件放在 `skills/research/` 顶层，文件名大写，共六份。
`INTERVIEW.md` 是访谈，`COMPARE.md` 是比较方案，`DEBUG.md` 是查 bug，`LOOKUP.md` 是查资料，`QUIZ.md` 是小测验，`SOURCES.md` 讲各个来源怎么用。
根 `SKILL.md` 只留入口：触发词、何时用、DSGN-O 的判断、DSGN-N 的三条规则，和一张“什么情况读哪份文件”的表。
每次只读选中的那一份；要查事实时再读 `SOURCES.md`。方法文件不写 frontmatter。
根 `SKILL.md` 的 `description` 开头写关键触发词，因为 agent 选 skill 时只看得到名字和描述（PRD-AG、ARD-V）。
`tools/check_skills.py` 只检查 `SKILL.md`（第 119 行），方法文件里的引用它不查，改动时要人工核对。

**DSGN-Q 查 bug（PRD-AA、ARD-P）。** 线上的问题一律用深入调查。开发中的 bug 默认用快速调试：收集、推理、验证假设、修复、记录。
涉及多处代码、或两轮假设都被排除时，转深入调查：收集、推理、追查、出报告。开发中的 bug 转入深入调查后可以在本地修，仍要出报告（agent 定，ARD-W）。两种模式的步骤来自 `bug` skill 原来的 Hunt 分支。
深入调查先用 ID 和时间窗把范围缩小。时间窗先从消息的发送时间或记录的时间戳推出来，推不出来再问。几个来源并行查。
假设表的每一行标已确认、已排除或未验证。证据分“查到的”和“推断的”；读代码得出的结论分“必然如此”和“允许如此”。
“没能确定”是合法的结果，这时要列出查过哪些来源。
深入调查只出报告，不改线上的东西，也不自动提 issue（PRD-AB）；停止标准见 PRD-AC。
它不做分流和找先例，但接受“待验证的假设”作为输入。报告按 `report` 文档类型的八节来写（spec-driven-development 下 document-standard 的 DSGN-O）。
报告存到所属 feature 的 `report/` 目录，一件事一个文件，默认只留本地，用户明说要提交的那一份才提交。
写报告之前和 DSGN-K 一样，先检查目标目录是否被 git 忽略，因为报告里有线上的 ID 和日志。找不到所属 feature 时存到 `docs/state/research/` 并说明（PRD-T）。
线上的问题不改代码、不提交，本地也不改。请求没说是线上还是开发、也看不出来时：有人在场就问这一个问题，无人在场按线上处理。快速调试只在用户或调用方要求时才提交（agent 定，ARD-W）。用户要求提 issue 时，issue 里不带线上的 ID、日志和客户数据，除非用户说要带（agent 定，ARD-W）。

**DSGN-R 访谈（ARD-Q）。** `INTERVIEW.md` 合并了三处内容：本 skill 的发现未知分支（DSGN-B 到 DSGN-F）、grilling 和 grill-with-docs。
规则是：事实自己查，决定才问用户；一次一题，每题带推荐答案。
问多深有两档：默认按改错的代价定；用户说 grill，或 wayfinder 的 grilling brief 调用时，追问到双方理解一致为止（ARD-W）。
领域建模是可选步骤，调用独立的 `domain-modeling` skill。
出处写在 `INTERVIEW.md` 第一行的注释里：mattpocock/skills 的 grilling 和 grill-with-docs（MIT 许可），以及 Thariq Shihipar 的文章。`INTERVIEW.md` 还要带上游的版权行和许可声明，根 `SKILL.md` 的 metadata 加上 `source` 和 `source_url` 两个出处字段，它们在 ARD-F 合并时被删过（QUES-O、QUES-D）。

**DSGN-S 来源（PRD-AD、PRD-AE、ARD-S）。** `SOURCES.md` 讲三种来源：以前的会话、仓库里的文档和代码、公开网络。
以前的会话用 `coworker memory search` 和 `coworker memory query` 两条命令查；机器上没有 `coworker` 时跳过这个来源并说明。
公开网络：探索型的搜索用 last30days，没装时改用普通的网页搜索并说明；稳定的事实查官方文档和普通的网页搜索；发出去的查询不带内部信息（PRD-AF）。academic-research-skills 只在个人课题里用；没有标明是个人课题时一律按工作课题处理，不为此追问。

**DSGN-T 比较方案（ARD-O、ARD-U）。** `COMPARE.md` 来自原来的写设计文档分支（DSGN-G、DSGN-H）：澄清想法，给出两三个方案和取舍，逐节确认，写文档交给 spec-write。
先轻后重：默认做到给出推荐和取舍为止，直接回复；用户要设计文档时，才接着逐节确认，并交给 spec-write 写文档（ARD-U）。

**DSGN-U 有人在场时查资料（PRD-W）。** 先按 DSGN-M 定先看哪里，再按 DSGN-N 的三条规则查；各个来源怎么用见 DSGN-S。
答案直接回复，每条说法带出处，查不到的标 `UNKNOWN`。用户要文件，或内容很长时，按 DSGN-K 的格式和路径写成文件。
这一条是 spec-review 指出缺口后 agent 写的，用户没有逐条确认（ARD-W）。

## Testing Decisions

本 skill 没有自动测试或评测集，`skills/research/` 下只有 SKILL.md 一个文件。
2026-07-18 用户让 agent 在空目录 `~/project/ideas` 里试跑 find-my-unknown 的流程（ca8d23f7）。
合并前的真实使用有：评审文档（30bed348，2026-07-18）、讨论 PRD（71979623，2026-07-24）、设计复杂流程（d6def41e，2026-08-01）。
合并后只找到一次使用："/research 你来考考我"（d8d2da7f，2026-08-02），它要的就是 Branch D 的小测验。
Branch C 还没有被 wayfinder 实际调用过的记录。

## Out of Scope

小任务、需求已完全清楚、用户说已经规划好，都不用本 skill；已在实现阶段遇到 bug 时，走查 bug 的方法（DSGN-Q）；合并实现之前，SKILL.md 的 When NOT to Use 一节还写着改用 `/bug`。

## Further Notes

需求见 [PRD](../prd/find-unknowns-prd.md)，决策见 [decision-history](../decision-history/find-unknowns-decision-history.md)。
合并的做法和验收见 [impl-plan](../impl-plan/find-unknowns-impl-plan.md) 和 [test-plan](../test-plan/find-unknowns-test-plan.md)。
2026-08-02 的合并表见 [skill-factory 的 ARD-A](../../../decision-history/skill-factory-decision-history.md#ard-a)。
find-my-unknown 完整版（264 行）可用 `git show 9e4fb21:ai-coworker-skills/find-my-unknown/SKILL.md` 查看。

## Alternatives Considered

五种技巧按情况五选一：被否决，改为访谈做主线、三种技巧做辅助（ARD-H）。
find-my-unknown 和 brainstorming 各自独立：被否决，2026-08-02 合成一个 skill（ARD-E）。
所有问题同样深度：被否决，改为按改错代价决定（ARD-I）。为 SDD 新建盲区 skill：被否决（ARD-B）。
给 wayfinder 另造一个调研 skill：被否决，改为在本 skill 里加 Branch C（ARD-M）。
查 bug 另用一个独立的 skill：同一天里先定后改，最后并进本 skill 成为一个方法（ARD-P）。
research 只当分流器而各 skill 保留、或全部写进一个文件：都被否决（ARD-O）。方法文件放进 `methods/` 子目录：被否决，安装脚本只复制顶层文件（ARD-O）。
七种方法平级选一个、或按关键词触发：被否决，改为先判断目的（ARD-R）。

## Drawbacks

深度控制和轮数上限只写在发现未知分支；写设计文档分支的提问没有上限（DSGN-D、DSGN-G）。
B7 依赖 spec-write，没装 spec-write 的环境里最后一步无法执行（ARD-N）。
触发词里有 prototype，和独立的 prototype skill 重叠，见 QUES-H。
Branch C 靠 agent 自己判断"是否有人在场"，判断错了会在有人时不问，或在无人时卡住（DSGN-A）。
方法文件不受 `tools/check_skills.py` 检查（DSGN-P）。`coworker memory` 的两条命令在 walter-worker 的 memory skill 和 `SOURCES.md` 里各写一遍（ARD-S）。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| wayfinder 用无人值守的子 agent 调用 research，子 agent 卡在提问上或替用户作答 | 入口先看是否无人在场；是就全程不提问，照常判断目的，按各方法无人在场的规则做（DSGN-O、ARD-W） |
| 请求没进到 research，被别的带描述的 skill 接走 | 描述开头写触发词，设置里显示描述；测试里有不带 `/research` 的场景（PRD-AG） |
| 入口分错了方法 | 开头用一行说明选了什么方法，用户可以马上纠正（PRD-Y） |
| 内部信息被带进公开查询 | `SOURCES.md` 写明公开查询不带内部信息（PRD-AF） |
| B5 直接写 `docs/features/` 下的设计文档，格式不符合 SPEC-STANDARD.md | SDD 仓库里 B5 交给 spec-write（ARD-M） |
| Branch C 的结论没有出处，或把猜测写成事实 | 每条说法必须带出处，查不到的标 UNKNOWN（DSGN-K）；猜测只能标为假设（DSGN-N） |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 要不要加一条无人值守的"查资料"分支，产出带出处的 markdown，供 wayfinder 调用（PRD-J）？ | 已加 Branch C（ARD-M） | cicidi | no |
| QUES-B | 要不要恢复实现后的小测验？ | 已照原样恢复为 Branch D，也可考刚讨论的话题（ARD-M） | cicidi | no |
| QUES-C | 要不要恢复"实现中遇到偏差时再访谈"这一阶段（PRD-C 说每个阶段都访谈）？ | 合并时删除（ARD-F） | cicidi | no |
| QUES-D | 要不要恢复 `source` 和 `source_url` 出处字段？ | 2026-12-12 已定：加回这两个字段，并带上游的版权行和许可声明（QUES-O、DSGN-R） | cicidi | no |
| QUES-E | 停止条件"连续两次你看着办"要不要保留？ | agent 写入，用户没有确认（ARD-I） | cicidi | no |
| QUES-F | B5 要不要改为交给 spec-write 写？ | SDD 仓库里交给 spec-write，其他仓库照旧（ARD-M） | cicidi | no |
| QUES-G | B7 要不要先写 test plan 再写 impl plan？ | 用户要求"先写test plan 在写impl plan"（d8d2da7f）；B7 现在交给 spec-write 写实现计划，先后顺序没有写（ARD-N） | cicidi | no |
| QUES-H | 触发词 prototype 和 prototype skill 重叠，归谁？ | prototype 仍是独立的 skill（ARD-O）；research 的触发词里要不要去掉这个词，还没有定 | cicidi | no |
| QUES-I | 各分支要不要共用一套访谈规则（PRD-B）？ | 已定：访谈合成一个方法，写在 `INTERVIEW.md`（ARD-Q） | cicidi | no |
| QUES-J | wayfinder 的接口表里还有一个叫 investigate 的接口，要不要改名（PRD-Q）？ | 已定：改名为 lookup，由 wayfinder 的规格记录 | cicidi | no |
| QUES-K | 仓库里找不到所属 feature 时，Branch C 的结果写到哪里（PRD-T）？ | 已定：写到 `docs/state/research/<name>.md`，交回时说明（ARD-T） | cicidi | no |
| QUES-L | 用“有没有设计文档”来区分两种调研，这个标准对不对（DSGN-M）？ | 已定：改为看自己这边有没有相关材料（DSGN-M、ARD-R） | cicidi | no |
| QUES-M | wayfinder 让子 agent 把结果放在一次性的 `research/<name>` 分支，和 PRD-T 是否冲突？ | 已定：调用方指定的优先；wayfinder 的默认改为 feature 的 `raw/research/`，由 wayfinder 的规格记录 | cicidi | no |
| QUES-N | 入口判断的先后顺序是：点名的方法、小测验、找根因、比较方案、查资料，都不像时按 PRD-X 追问，问完仍不清楚就按最可能的理解开始。这个顺序对不对（DSGN-O）？ | agent 提出，用户还没确认 | cicidi | no |
| QUES-O | 上游 mattpocock/skills 是 MIT 许可。合并改写后，要不要附上游的版权声明原文（DSGN-R）？ | 按较严的做法：带上游的版权行和许可声明全文（上游 LICENSE 要求副本里带这两样）；agent 定，用户没有确认 | cicidi | no |

## Reversibility

合并之前的改动都在 `skills/research/SKILL.md`。合并还会删两个 skill 目录，改 bug、wayfinder 和 `tools/check_skills.py`；这些都能用 `git revert` 撤回。
撤不回的有两样：`~/.claude/settings.json` 里改过的配置，和已经更新掉的已安装副本。前者手工改回；后者在撤回提交合并后再更新一次安装。
被删的 find-my-unknown 完整版可从 commit 9e4fb21 取回。已安装的副本要等改动合并进 master、再更新安装才同步。

## Change Log

| Date | Change |
|------|--------|
| 2026-11-24 | 初版：按 SKILL.md 写出 research 的 design，引用 PRD-A 到 PRD-L |
| 2026-11-24 | 加 DSGN-K（Branch C）、DSGN-L（Branch D），改 DSGN-A、DSGN-H、DSGN-I；QUES-A、QUES-B、QUES-F 已解决（ARD-M） |
| 2026-12-12 | 加 DSGN-M（两种调研）、DSGN-N（查资料的三条规则），改 DSGN-H、DSGN-J、DSGN-K；加 QUES-J 到 QUES-M（ARD-N） |
| 2026-12-12 | 加 DSGN-O 到 DSGN-T：入口、方法文件、查 bug、访谈、来源、比较方案；改 DSGN-A、DSGN-J、DSGN-K、DSGN-M；QUES-I 到 QUES-M 已解决，加 QUES-N、QUES-O（ARD-O 到 ARD-T） |
| 2026-12-12 | spec-review 后：改 DSGN-A、DSGN-K、DSGN-O 到 DSGN-T，加 DSGN-U；补用户故事、风险、Reversibility；QUES-H、QUES-N、QUES-O 更新（ARD-U、ARD-V、ARD-W） |
| 2026-12-12 | 复审后：DSGN-A、DSGN-I、DSGN-N、Risks 去掉“无人在场直接进 Branch C”；DSGN-Q 改模式划分、报告加忽略检查和兜底路径；QUES-D 关闭，QUES-N 改写 |
| 2026-12-12 | IMPL-A 的审查后：DSGN-K 改正忽略文件的路径；DSGN-Q 补线上不改代码、issue 不带线上数据；DSGN-M 写明判断表在 `SOURCES.md` |
| 2026-12-12 | 三次只读试跑后：DSGN-Q 补“分不清线上还是开发”和“快速调试只在被要求时提交” |
| 2026-12-13 | 合并表移到 skill-factory 的 ARD-A，这里的指向跟着改 |
| 2026-12-14 | DSGN-Q：报告存到 `report/`（IMPL-H） |
| 2026-12-25 | 回退一节：副本靠更新安装同步，不再是重跑 `install.sh`（walter-worker 的 install-and-uninstall） |
