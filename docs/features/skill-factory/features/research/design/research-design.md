---
feature: research
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-12
---

# research — 动手前找出未知

本篇说明 `research` 这个 skill 现在怎么工作。
源文件：`skills/research/SKILL.md`（commit 6086424 新建，c127ef7 改输出路径，2026-11-24 加 Branch C 和 Branch D，见 [ARD-M](../decision-history/research-decision-history.md#ard-m)；2026-12-12 的修改见 [ARD-N](../decision-history/research-decision-history.md#ard-n)）。

## Problem Statement

任务越复杂，用户没说出口的决定就越多，agent 碰到这些空白会自己猜（find-my-unknown 版的开篇，commit 9e4fb21）。
猜错的地方常在写完代码后才暴露，这时改起来代价高（PRD-F）。
另外，用户手上有 find-my-unknown 和 brainstorming 两个相近的 skill，不好管理（PRD-A）。
wayfinder 还需要一个不用人参与的调研能力，而旧版的每条分支都要先问用户（PRD-M）。

## Solution

现在是一个入口，六份方法文件（PRD-V、DSGN-O、DSGN-P）。下面四句讲的是合并前的四条分支，它们的内容分别进了访谈、比较方案、查资料和小测验四份文件。
原来是一个 skill，里面有四条分支（PRD-A）。发现未知分支：先默默做功课，再一次一个问题地访谈。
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

**DSGN-B 默默扫描（A1）。** 提问前，先读相关代码和项目规则文件（`AGENTS.md`、`CONVENTIONS.md`；旧名字见 skill-factory 的 [DSGN-BV](../../../design/skill-factory-design.md)）。
弄清已有什么、有哪些约束、哪些决定还没做；这一步不问用户（PRD-E）。

**DSGN-C 访谈（A2）。** 一次只问一个问题，等用户回答后再问下一个（PRD-C、PRD-D）。
提问顺序：先问会改变架构的（数据模型、API 形状、权限），再问范围，再问沿用哪种约定，最后问优化选择（PRD-E）。

**DSGN-D 深度控制。** 判断标准是"这里错了，改起来多贵"：改起来贵就深问 2 到 3 轮，便宜就问一轮（PRD-F）。
每个话题最多 2 到 3 轮，然后总结并换话题。用户答"不知道"时，agent 解释选项、选一个默认值，或去查资料。
停止条件：用户连续两次以上说"你看着办"（ARD-I，见 QUES-E）。

**DSGN-E 辅助工具。** 三个工具服务于访谈，不替代访谈（PRD-G）。
盲区扫描：用户似乎不了解代码库的约束时，agent 先自己查，再把发现变成一个问题。
原型：用户说"看到才知道"时，生成 2 到 3 个 HTML 原型让用户挑。
参考：用户说"做成像 X 那样"时，agent 读 X 并提取要点。

**DSGN-F 总结（A3）。** 访谈结束后汇总所有决定，标出还没解决的问题（PRD-C）。
再问用户：接着写设计文档，还是直接开始实现。

**DSGN-G 写设计文档分支的前四步（PRD-H）。** B1 看文件、文档和最近的提交，了解项目现状。
B2 一次问一个问题，澄清目的、约束和成功标准，能出选择题就出选择题（PRD-D）。
B3 给出 2 到 3 个方案，说明各自的取舍，推荐的放第一个；按 YAGNI（现在用不上的功能就不做）删掉多余功能。
B4 按复杂度分节展示设计，涵盖架构、组件、数据流、错误处理和测试，每节都请用户确认。

**DSGN-H 写设计文档分支的后三步（PRD-H、PRD-I、PRD-O）。** B5 写设计文档。
仓库里有 `docs/features/spec-driven-development/` 时，把 B4 批准的设计交给 spec-write 写，格式由它负责（ARD-M）。
其他仓库照旧写到 `docs/features/<feature>/design/<topic>-design.md`（ARD-A）。
B6 自查：有没有 TBD/TODO 占位、前后矛盾、范围膨胀、说法含糊。
B7 用户批准文档后，交给 spec-write，先写 test-plan 再写实现计划（PRD-U、ARD-N、QUES-G）。
B4 有一节没批准时，按意见改好再讲一遍；B7 没批准时，改好并重做 B6 再问。批准之前不往下走。

**DSGN-I 给别的 skill 调用（PRD-J、PRD-K）。** wayfinder 的接口表把 research 列为调研接口的默认实现。
wayfinder 的调研 brief 以子 agent 的方式调用 research，走查资料（DSGN-K）；访谈类 brief 会点名访谈方法（wayfinder 的 ARD-M）。SDD 把它列为发现盲区的工具之一，走 Branch A。

**DSGN-J 名字和位置（PRD-L）。** skill 在本仓库 `skills/research/`，名字不带前缀。
正文写明方法来自 Thariq Shihipar 的 "Finding Your Unknowns"；`source` 出处字段在合并时被删（ARD-F），见 QUES-D。
spec 所在的子 feature 和 skill 同名；2026-12-26 以前叫 find-unknowns（ARD-X）。
investigate 一词只表示查 bug，在本 skill 里指向查 bug 的方法，不再是调研分支的名字（PRD-Q、ARD-P）。

**DSGN-K 无人值守调研（Branch C）。** 全程不问用户（PRD-M、ARD-M）。合并后它是 `LOOKUP.md` 里的一节（DSGN-P）。
第一步从 brief 或调用方的提示里读出问题；问题不清楚时，在文件开头写下自己的理解，然后继续。
但遇到关键的是或否问题，或会明显影响后面决策的问题时，不自己选答案（PRD-R、ARD-N）。
这时把问题写进“阻塞”一节，写明已经查过什么，其余部分照常做完。
第二步读文档、第三方 API 和本地资料（代码、文档、git 历史、知识库），优先用一手资料。
第三步写一个 markdown 文件，分四节：问题、简短答案、发现、未知；有阻塞问题时加第五节“阻塞”。
每条说法都带出处：URL、`文件:行号` 或 commit 哈希；查不到的标 `UNKNOWN`，并写明试过什么。
文件写在调用方指定的位置，wayfinder 指定的是地图所属 feature 的 `raw/research/`（wayfinder 的 ARD-M）；没指定就写到所属 feature 或子 feature 的 `raw/research/<name>.md`，不在工作目录另建 research 目录（PRD-T、ARD-N）。
找不到所属 feature 时写到 `docs/state/research/<name>.md`，并在交回时说明（ARD-T）。
写之前先用 `git check-ignore` 确认路径被 git 忽略；没被忽略时，先把它加进 `git rev-parse --git-path info/exclude` 打印出的那个文件（在 git worktree 里 `.git` 是一个文件，不能直接写 `.git/info/exclude`），再查一遍，并在交回时说明（ARD-W）。
最后交回文件路径和一句话答案。

**DSGN-L 小测验（Branch D）。** 生成一份 HTML 报告，内容照 find-my-unknown 的原文（PRD-N、ARD-M）。
四部分：背景（为什么改、解决什么问题）、思路（为什么选这个做法）、改动（逐个文件讲理由）、3 到 5 道考理解而不是考记忆的题。
考的对象是刚做的代码改动；没有代码改动时，考刚讨论的话题，"改动"一节改为讲这个话题的要点。
如果考的是代码改动，用户应先答对再合并。
报告存到 `docs/state/quiz/<日期>-<短名>.html`，写之前照 DSGN-K 确认被 git 忽略；答案折叠起来。题目也写在回复里，用户答完逐题判对错并讲理由，答错的换个问法再考一次（ARD-AB）。

**DSGN-M 两种调研（PRD-P）。** 查资料前先判断属于哪一种。
自己这边没有相关材料时，是探索型：去公开网络广泛搜，先把范围摸清。
自己这边有相关材料时，是定向型：先读仓库里的文档和代码、以前的会话和报告，再只查具体的小问题。
判断之前先看一眼仓库、搜一次以前的会话，才知道有没有材料。判断的表写在 `SOURCES.md`，各方法查资料前都先做这个判断；用户明说要广泛搜时以用户为准（ARD-R）。

**DSGN-N 查资料的三条规则（PRD-R、PRD-S）。** 第一，先查后问：先自己把问题的范围缩小。
第二，只有关键的是或否，或会明显影响后面决策的地方，才停下来问；无人在场时改为交回阻塞项（DSGN-K）。
第三，猜测只用来决定下一步查什么，或给人一个提示；猜测要标明是假设，不能写成结论。
这三条只管查事实。Branch A 和 Branch B 里关于用户自己决定的访谈提问，按访谈方法的规则（DSGN-R）。

**DSGN-O 入口（PRD-V、PRD-W）。** 入口只判断用户想得到什么。一个请求可以有几个目的：先找出每个目的和它的对象，不再停在第一条符合的（ARD-Y）。
调用方或用户点名了方法时，被点名的那个目的直接用那个方法，不再判断；请求里别的目的照常判断。wayfinder 的 brief 除外，它只有点名的那一个目的（ARD-Y）。用户说“考考我”时走小测验。
其余按目的分：理清想法走访谈，选做法走比较方案，找根因走查 bug，回答事实问题走查资料。
访谈和比较方案这样分：用户手上已经有两个以上候选做法，或要的是一个推荐，走比较方案；用户还没想清楚自己要什么，走访谈；要设计文档时仍走比较方案（ARD-U、ARD-Y）。
无人在场是运行条件，不是一类目的：先照常判断目的，再按无人在场的规则做（ARD-W）。
无人在场时，查资料按 DSGN-K。查 bug 时，快速调试可以在本地修好再交回结果；深入调查查到根因就交回报告，到了 [PRD-AC](../prd/research-prd.md) 的量还没查到，就交回查过的内容和阻塞项。访谈和小测验交回“需要有人在场”。比较方案只交回推荐和取舍。
无人在场时，和别的目的一起出现的选择不走比较方案：做完别的目的，把选择和相关事实作为阻塞项交回，不给推荐。选择是修还是重写时，停在根因，不改代码，报告的 Fix 一节只写最小的修法。请求只有一个选择，或调用方点名了 compare，仍走比较方案（ARD-AA）。
目的或对象看不出来时先自己找，再问，总共最多两题；两样都缺时先问对象，因为知道了对象，目的常常就清楚了（PRD-X、ARD-Y）。
问完以后，如果目的仍不清楚，就按最可能的理解开始，并说明假设。如果对象仍然缺，就说明缺什么、找过哪里，不替用户挑；这个目的和依赖它的目的都不做，其余照做（ARD-Y）。
目的清楚、对象不清楚，又无人在场时，不替用户挑一个，交回「缺少对象」和找过哪些地方。
选定后直接开始；方法确定之后的第一条回复，开头用一行说明方法、依据和先查了哪里（PRD-Y、ARD-Z）。有多个目的时按依赖排顺序做（PRD-Z）。原来的先后顺序见 QUES-N，2026-12-26 起不再用（ARD-Y）。

**DSGN-P 方法文件（ARD-O）。** 方法文件放在 `skills/research/` 顶层，文件名大写，共六份。
`INTERVIEW.md` 是访谈，`COMPARE.md` 是比较方案，`DEBUG.md` 是查 bug，`LOOKUP.md` 是查资料，`QUIZ.md` 是小测验，`SOURCES.md` 讲各个来源怎么用。
根 `SKILL.md` 只留入口：触发词、何时用、DSGN-O 的判断、DSGN-N 的三条规则，和一张“什么情况读哪份文件”的表。
每次只读选中的那一份；要查事实时再读 `SOURCES.md`。方法文件不写 frontmatter。
根 `SKILL.md` 的 `description` 开头两句写什么时候用它、要先加载它，看着简单的问题也算；接着才是关键触发词。agent 选 skill 时只看得到名字和描述（PRD-AG、ARD-AC）。
`tools/check_skills.py` 查不查方法文件，见 skill-builder 的 [ARD-M](../../skill-builder/decision-history/skill-builder-decision-history.md#ard-m)。

**DSGN-Q 查 bug（PRD-AA、ARD-P）。** 线上的问题一律用深入调查。开发中的 bug 默认用快速调试：收集、推理、验证假设、修复、记录。
涉及多处代码、或两轮假设都被排除时，转深入调查：收集、推理、追查、出报告。开发中的 bug 转入深入调查后可以在本地修，但仍要出报告（agent 定，ARD-W）。这是“只出报告”的两个例外之一（来自 ARD-W），另一个是用户同意后的线上问题（ARD-AA）。修放在追查确认根因之后、出报告之前：这个位置是 agent 2026-12-25 定的（推断），因为 skill 原来没有给它写步骤（`skills/research/DEBUG.md` 的 Deep investigation 一节）。两种模式的步骤来自 `bug` skill 原来的 Hunt 分支。
深入调查先用 ID 和时间窗把范围缩小。时间窗先根据消息的发送时间或记录的时间戳推算，推不出来再问。几个来源同时查。
假设表的每一行标已确认、已排除或未验证。证据分“查到的”和“推断的”；读代码得出的结论分“必然如此”和“允许如此”。
“没能确定”是合法的结果，这时要列出查过哪些来源。
深入调查只出报告，不改线上的东西，也不自动提 issue（PRD-AB）；停止标准见 [PRD-AC](../prd/research-prd.md)。
它不做分流和找先例，但接受“待验证的假设”作为输入。报告按 `report` 文档类型的八节来写（spec-driven-development 下 document-standard 的 DSGN-O）。
报告存到所属 feature 的 `report/` 目录；一件事几个文件、提不提交，按 SDD document-standard 的 [DSGN-O](../../../../spec-driven-development/features/document-standard/design/document-standard-design.md#dsgn-o--report-怎么写)。
第一轮假设全被否定时，带着测试结果提第二轮假设。「先列证据、再提假设」这几条没满足时，先补齐，不验证也不修。
无人在场又推不出时间窗时，只按 ID 查，并把缺的时间窗写进 Unknowns；如果连 ID 也没有，就写「没能确定」的报告，并列为阻塞项。
到了上限、停下来问以后，如果用户说继续或给了新线索，就从头计上限；如果用户说停，就写「没能确定」的报告。
报告缺证据或时间线时先补，查不到的写 UNKNOWN 和试过什么。
写报告之前和 DSGN-K 一样，先检查目标目录是否被 git 忽略，因为报告里有线上的 ID 和日志。找不到所属 feature 时存到 `docs/state/research/` 并说明（PRD-T）。
线上的问题，在用户看过根因并同意之前不改代码，本地也不改。用户同意以后，按推荐的做法只改本地、跑测试，用户要求时才提交；推荐的是重写时，先说明范围再问一次。线上的数据、配置和部署都不碰。没查出根因或无人在场时不改（ARD-AA）。请求没说是线上还是开发、也看不出来时，有人在场就问这一个问题，无人在场就按线上处理。快速调试只在用户或调用方要求时才提交（agent 定，ARD-W）。用户要求提 issue 时，issue 里不带线上的 ID、日志和客户数据，除非用户说要带（agent 定，ARD-W）。

**DSGN-R 访谈（ARD-Q）。** `INTERVIEW.md` 合并了三处内容：本 skill 的发现未知分支（DSGN-B 到 DSGN-F）、grilling 和 grill-with-docs。
规则是：事实自己查，决定才问用户；一次一题，每题带推荐答案。
问多深有两档：默认按改错的代价定；用户说 grill，或 wayfinder 的 grilling brief 调用时，追问到双方理解一致为止（ARD-W）。
领域建模是可选步骤，调用独立的 `domain-modeling` skill。
总结得到确认后，做用户选的那一样（写设计或开始实现）；用户两样都不要就停。这里不点名下一个 skill。
实现中碰到和约定不一样的地方：现有代码能回答的，自己定并告诉用户；会改架构、API 或数据模型的，问一个问题（PRD-C、QUES-C）。
出处写在 `INTERVIEW.md` 第一行的注释里：mattpocock/skills 的 grilling 和 grill-with-docs（MIT 许可），以及 Thariq Shihipar 的文章。`INTERVIEW.md` 还要带上游的版权行和许可声明，根 `SKILL.md` 的 metadata 加上 `source` 和 `source_url` 两个出处字段，它们在 ARD-F 合并时被删过（QUES-O、QUES-D）。

**DSGN-S 来源（PRD-AD、PRD-AE、ARD-S）。** `SOURCES.md` 讲三种来源：以前的会话、仓库里的文档和代码、公开网络。
以前的会话用 `ww memory search` 和 `ww memory query` 两条命令查；机器上没有 `ww` 时跳过这个来源并说明。
项目名是主检出的文件夹名，在 worktree 里也一样；命令说这个名字下没有笔记时，换成它列出的名字再搜（ARD-AB）。
公开网络：探索型的搜索用 last30days，没装时改用普通的网页搜索并说明；稳定的事实查官方文档和普通的网页搜索；发出去的查询不带内部信息（PRD-AF）。academic-research-skills 只在个人课题里用；没有标明是个人课题时一律按工作课题处理，不为此追问。
离线开关打开时，公开网络和这个插件都不用，其余来源照查，并说明这一点（skill-factory 的 [DSGN-BU](../../../design/skill-factory-design.md)）。

**DSGN-T 比较方案（ARD-O、ARD-U）。** `COMPARE.md` 来自原来的写设计文档分支（DSGN-G、DSGN-H）：澄清想法，给出两三个方案和取舍，逐节确认，再交给 spec-write 写文档。
先轻后重：默认做到给出推荐和取舍为止，直接回复；用户要设计文档时，才接着逐节确认，并交给 spec-write 写文档（ARD-U）。

**DSGN-U 有人在场时查资料（PRD-W）。** 先按 DSGN-M 定先看哪里（只定一次，步骤里不再定），再按 DSGN-N 的三条规则查；各个来源怎么用见 DSGN-S。
答案直接回复，每条说法带出处，查不到的标 `UNKNOWN`。用户要文件，或内容很长时，按 DSGN-K 的格式和路径写成文件。
这一条是 spec-review 指出缺口后 agent 写的，用户没有逐条确认（ARD-W）。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 `skills/research/SKILL.md` 和它旁边的方法文件画成（commit 98ae80f）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

### 分流

分流只做一件事：给请求里的每个目的选一个方法。下面是主图；目的或对象看不出来时，转到第二张图「分流：信息不够」。
这两张图 2026-12-26 重画，原来是五张（ARD-Y）。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：skill 被调用"])
  s1["Step 1：弄清用户想要什么；看目的，<br/>不看字面；找出请求里的每个目的<br/>和每个目的的对象"]
  clear{"每个目的和它的对象<br/>都清楚吗？"}
  toFill(["转到：分流：信息不够"])
  order["有几个目的时按依赖排顺序：<br/>后面的目的需要的东西先做；无人值守时，<br/>夹在别的目的里的选择不比较，作为 blocker<br/>交回；只有一个选择，或点名了 compare，仍比较"]
  pick{"这个目的要什么？<br/>点名了方法，就用点名的"}
  mDebug["找根因<br/>方法 debug：DEBUG.md"]
  mCompare["比较方案<br/>方法 compare：COMPARE.md"]
  mLookup["查资料<br/>方法 lookup：LOOKUP.md"]
  mInterview["访谈：找出未知<br/>方法 interview：INTERVIEW.md"]
  mQuiz["小测验<br/>方法 quiz：QUIZ.md"]
  s2["Step 2：只读这个方法的文件，别的方法文件不读；<br/>这个方法要去查资料时，再读 SOURCES.md<br/>（它讲去哪里查、怎么查）"]
  s3["Step 3：不等确认就开始；方法确定后的第一条回复，<br/>开头用一行说明方法（和模式）、为什么、先查了哪里"]
  work["按方法文件做完这个目的：见下面这个方法的图<br/>（后面跟着一次比较的根因：停在根因，<br/>比较做出之前什么都不修；无人值守时<br/>修还是重写要交回，也不修）"]
  more{"还有别的目的吗？"}
  done(["结束"])
  start --> s1
  s1 --> clear
  clear -->|"否"| toFill
  toFill -.->|"补齐后回来"| order
  clear -->|"是"| order
  order --> pick
  pick -->|"哪里坏了，<br/>为什么坏"| mDebug
  pick -->|"选哪个做法，要一个推荐；<br/>或要一份设计文档"| mCompare
  pick -->|"一个事实问题"| mLookup
  pick -->|"还没想清楚<br/>自己要什么"| mInterview
  pick -->|"考考我"| mQuiz
  mDebug --> s2
  mCompare --> s2
  mLookup --> s2
  mInterview --> s2
  mQuiz --> s2
  s2 --> s3
  s3 --> work
  work --> more
  more -->|"是：接着做下一个，<br/>不等回答"| pick
  more -->|"否"| done
```

「这个目的要什么」按下表判断。点名一个方法，只决定它点名的那个目的用什么方法；请求里别的目的照常判断。单独一个 research 不算点名任何方法。

| 用户想要什么 | 常见的说法 | 点名的说法 | 方法文件 |
|---|---|---|---|
| 找根因 | 失败的测试、报错、stack trace、线上问题、why is this failing、investigate | debug | `DEBUG.md` |
| 在几个做法里选一个，或要一份设计文档 | A or B、which approach、fix or rewrite、write a design doc | compare | `COMPARE.md` |
| 让一个事实问题得到回答 | what is the limit of X、how does Y work、find out about Z | lookup，或 wayfinder 的 research brief | `LOOKUP.md` |
| 把想法理清楚，找出自己还不知道什么 | I'm not sure how to、what am I missing、brainstorm、grill me、interview me、stress-test this plan | interview，或 wayfinder 的 grilling brief | `INTERVIEW.md` |
| 被考一考 | quiz me、考考我 | quiz | `QUIZ.md` |

访谈和比较方案这样分：手上已经有两个以上候选做法，走比较方案。还没有候选时，看用户要什么：要一个推荐（“该用哪种做法”），走比较方案，这个方法自己会提出两三个做法；还没想清楚自己要什么（“brainstorm 一下”），走访谈。要求考一考时走小测验，不管考什么。只问一个做法要不要做（“要不要重写”），是在做和不做之间选，走比较方案。要求追问或压力测试一个计划，走访谈。要设计文档时走比较方案（ARD-U）。

wayfinder 的 research brief 只有查资料这一个目的，里面夹带的决定作为阻塞项交回。方法自己要查的事实不算另一个目的。几个目的互不依赖时，按用户说的先后做。最多两题的上限按整个请求算，一题一题问；方法文件里的提问不算在内。

Step 3 的那一行写在哪里：方法确定之后的第一条回复，放在标题、结论和提问的上面，用用户的语言写。有几个目的时，等每个方法都定了再写，按顺序写出每个方法，结果也按这个顺序给。
模式还没定就写未定；还没查就写打算先查哪里，不需要查就写不需要。无人值守时，写在最后一条消息的第一行，假设紧跟其后；文件仍按方法文件的格式写。
查资料途中也说一遍可以，但不能代替回复里的这一行（ARD-Z）。

### 分流：信息不够

目的或对象看不出来时走这张图。无人值守指：作为 subagent 运行、拿到的是 wayfinder 的 research brief，或会话是非交互的。它是运行条件，不是一类目的。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：分流：信息不够"])
  look["先自己找：对话、未提交的改动、<br/>一次测试运行、当前 feature"]
  ok{"现在清楚了吗？"}
  unatt{"你是无人值守吗？"}
  ask[/"读方法文件之前先问，总共最多两题：<br/>对象用一个直白的问题，目的用选择题；<br/>两样都缺时先问对象"/]
  ok2{"问完清楚了吗？"}
  what{"还缺的是什么？"}
  likely["取最可能的理解，并说明你做了哪个假设<br/>（无人值守时写在交回的结果的最上面）"]
  never(["这个目的和依赖它的都不做，不替用户挑，<br/>不读方法文件；说明「缺少对象」和找过哪些<br/>地方；其余目的回到分流继续，没有就结束"])
  back(["回到：分流，从排顺序继续"])
  start --> look
  look --> ok
  ok -->|"是"| back
  ok -->|"否"| unatt
  unatt -->|"否"| ask
  ask --> ok2
  ok2 -->|"是"| back
  ok2 -->|"否"| what
  unatt -->|"是：什么都不问"| what
  what -->|"目的"| likely
  likely --> back
  what -->|"对象"| never
```

### Rules for gathering facts：查事实的规则（所有方法）

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：任何一个方法在工作中<br/>有了一个问题"])
  own{"这是关于用户自己的决定的问题吗？<br/>（访谈的问题、<br/>compare 的 Phase B2）"}
  method(["结束：按方法文件来"])
  r1["1. 先查再问：先自己<br/>把问题缩小"]
  crit{"2. 它是关键的是或否问题，或是会<br/>强烈影响后面决定的一点吗？"}
  unatt{"你是无人值守吗？"}
  ask[/"停下来问"/]
  blocker["你不能问：把问题作为 blocker 交回<br/>（方法文件的 Unattended<br/>一节）"]
  guess{"3. 你手里有猜测或假设吗？"}
  narrow["只用它来决定下一步查什么，或给人<br/>一个提示；标明它是假设；<br/>绝不把它写成结论"]
  done(["结束"])
  start --> own
  own -->|"是"| method
  own -->|"否"| r1
  r1 --> crit
  crit -->|"是"| unatt
  crit -->|"否：不停下来问"| guess
  unatt -->|"否"| ask
  unatt -->|"是"| blocker
  ask --> guess
  blocker --> guess
  guess -->|"是"| narrow
  guess -->|"否"| done
  narrow --> done
```

### Interview：访谈

按 `INTERVIEW.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Interview（访谈）"])
  unatt{"Unattended（无人值守）：没有人在场吗？"}
  hb(["结束：不访谈，也不自己回答这些问题；<br/>交回 needs a human present，并按优先级<br/>列出你的问题，每个附上<br/>你推荐的答案"])
  a1a["Phase A1: Scan and Prepare（静默准备）<br/>1. 读相关的代码和项目的规则文件<br/>（AGENTS.md 或旧的 CLAUDE.md、<br/>CONVENTIONS.md）"]
  a1b["2. 摸清现状：已经有什么，<br/>有哪些约束在起作用"]
  a1c["3. 找出缺口：哪些决定还没有做"]
  unf{"4. 对这块地方不熟悉吗？"}
  bss["用 Blind Spot Scan（盲区扫描）"]
  depth{"提第一个问题之前先选深度：用户说了 grill、<br/>grill me、stress-test this plan 或<br/>interview me，或者 wayfinder 的<br/>grilling brief 调用了这个方法吗？"}
  toAgree(["转到：Interview：Until you agree<br/>（直到双方一致）"])
  toCost(["转到：Interview：By cost of error<br/>（按改错的代价）"])
  start --> unatt
  unatt -->|"是"| hb
  unatt -->|"否"| a1a
  a1a --> a1b
  a1b --> a1c
  a1c --> unf
  unf -->|"是"| bss
  unf -->|"否"| depth
  bss --> depth
  depth -->|"是"| toAgree
  depth -->|"否：其他情况都走这里（默认）"| toCost
```

### Interview：By cost of error（按改错的代价）

按 `INTERVIEW.md` 的 Phase A2 和 Phase A3 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Interview：By cost of error<br/>（按改错的代价）"])
  pick["Phase A2：按优先级取下一个没定的点：<br/>1 改变架构的，2 范围，3 惯例，<br/>4 优化，5 访谈中<br/>冒出来的未知"]
  factq{"能靠查代码库或别的来源找到吗？<br/>（是事实，不是决定）"}
  look["去查（见 SOURCES.md）"]
  cost{"Litmus（试金石）：如果这一点弄错了，<br/>改起来贵吗？"}
  deep["Go DEEP（深问），2-3 轮（后端架构、<br/>API 设计、数据模型、auth）"]
  shallow["Go SHALLOW（浅问），1 轮（选库、<br/>LLM provider、有默认值的配置、<br/>UI 样式）"]
  ask[/"只问一个问题，带上你推荐的答案；<br/>等用户回答"/]
  ans{"用户怎么回答？"}
  idk[/"提出可以解释各个选项、选一个默认值，<br/>或者去查"/]
  proto["做 2-3 个 HTML 原型<br/>让用户看了再说"]
  ref["读 X，提取它的语义"]
  best{"连续 2 个以上的问题都这样说吗？<br/>（停止条件）"}
  unaware{"用户好像不知道<br/>代码库里的约束吗？"}
  bss["Blind Spot Scan（盲区扫描）：先不出声地查，<br/>再作为一个问题提出来"]
  rounds{"这个话题的轮数用完了吗？<br/>（每个话题最多 2-3 轮）"}
  pivot["小结，换下一个话题"]
  more{"还有没定的点吗？"}
  a3["Phase A3：总结所有决定，标出<br/>还没解决的问题"]
  offer[/"提出可以接着做 design spec<br/>或实现"/]
  conf{"用户确认你们已经<br/>达成共同的理解了吗？"}
  noAct(["停止：不要按这个计划动手"])
  choice{"用户选哪一样？"}
  goOn(["结束：接着做用户选的那一样；<br/>实现中的偏差见下一张图"])
  neither(["结束：停在总结"])
  start --> pick
  pick --> factq
  factq -->|"是"| look
  factq -->|"否：决定要由用户来做"| cost
  look --> more
  cost -->|"是"| deep
  cost -->|"否"| shallow
  deep --> ask
  shallow --> ask
  ask --> ans
  ans -->|"I don't know"| idk
  ans -->|"I'll know it when I see it"| proto
  ans -->|"make it like X"| ref
  ans -->|"whatever you think is best"| best
  ans -->|"其他回答"| unaware
  idk --> rounds
  proto --> rounds
  ref --> rounds
  best -->|"是"| a3
  best -->|"否"| rounds
  unaware -->|"是"| bss
  unaware -->|"否"| rounds
  bss --> rounds
  rounds -->|"否"| ask
  rounds -->|"是"| pivot
  pivot --> more
  more -->|"是"| pick
  more -->|"否"| a3
  a3 --> offer
  offer --> conf
  conf -->|"否"| noAct
  conf -->|"是"| choice
  choice -->|"design spec 或实现"| goOn
  choice -->|"都不要"| neither
```

### Interview：During implementation（实现中的偏差）

按 `INTERVIEW.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：实现访谈定下的计划时，<br/>碰到和约定不一样的地方"])
  big{"它会改变架构、API 约定<br/>或数据模型吗？"}
  ask[/"只问一个问题，带上你推荐的答案；<br/>等用户回答"/]
  clear{"现有代码的做法<br/>能给出答案吗？"}
  self["自己定，并告诉用户：原来怎么约定、<br/>碰到了什么、定了什么、为什么"]
  done(["结束：继续实现"])
  start --> big
  big -->|"是"| ask
  big -->|"否"| clear
  clear -->|"是"| self
  clear -->|"否"| ask
  self --> done
  ask --> done
```

### Interview：Until you agree（直到双方一致）

按 `INTERVIEW.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Interview：Until you agree<br/>（按 Phase A1 做好准备）"])
  walk["沿着设计树的每个分支往下走，<br/>一个一个地理清各个决定之间<br/>的依赖"]
  factq{"这个事实能靠查代码库<br/>找到吗？"}
  look["去查，不要问"]
  ask[/"把这个决定交给用户：一次一个问题，<br/>带上你推荐的答案；<br/>等用户回答"/]
  agreed{"用户确认达成共同的理解了吗？<br/>（Phase A2 的轮数上限和停止条件<br/>在这里不适用）"}
  a3["用 Phase A3 的总结收尾"]
  done(["结束：在得到这个确认之前<br/>不要执行计划"])
  start --> walk
  walk --> factq
  factq -->|"是"| look
  factq -->|"否：是一个决定"| ask
  look --> agreed
  ask --> agreed
  agreed -->|"否：继续"| walk
  agreed -->|"是"| a3
  a3 --> done
```

### Interview：可选的 domain modeling

按 `INTERVIEW.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：一场访谈正在进行"])
  asked{"用户或调用方要求这样做吗？<br/>（grill with docs、sharpen this plan、<br/>domain interview，或 wayfinder 在调用里<br/>点名 domain-modeling）"}
  run[["和 domain-modeling skill 一起做访谈：<br/>术语定下来时，它当场写术语表<br/>（CONTEXT.md）和决定记录（ADR）"]]
  settle{"访谈过程中术语<br/>明显在定下来吗？"}
  offer[/"提出这一步，等用户回答"/]
  wait(["结束：不要自己动手<br/>写这些文件"])
  none(["结束：不做 domain modeling"])
  done(["结束"])
  start --> asked
  asked -->|"是"| run
  asked -->|"否"| settle
  run --> done
  settle -->|"是"| offer
  settle -->|"否"| none
  offer --> wait
```

### Compare：比较方案

按 `COMPARE.md` 画成：The light part（轻的部分）。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Compare（比较方案）"])
  src["查事实之前：读 SOURCES.md，并遵守<br/>SKILL.md 里查事实的<br/>三条规则"]
  b1["Phase B1: Explore Context（了解现状）：<br/>看文件、文档、最近的提交；<br/>弄清项目现在的状态"]
  unatt{"Unattended（无人值守）：没有人在场吗？"}
  b2[/"Phase B2: Clarify（问清楚）：一次问一个问题，<br/>只问 B1 没有告诉你的（目的、约束、<br/>成功标准）；能用选择题就用，<br/>需要时用开放题"/]
  chg{"不问 B2 的问题：答案会<br/>改变推荐吗？"}
  assume["说明你做的假设"]
  openq["不替用户选：把这个问题作为没解决的问题<br/>交回，并对每种可能的回答<br/>给出推荐"]
  namedOpt{"Phase B3：用户已经<br/>点名了几个选项吗？"}
  cmp["比较这几个"]
  better{"有另一个选项明显比<br/>它们都好吗？"}
  add["把它加进来"]
  gen["提出 2-3 个方案和各自的取舍"]
  b3["先讲推荐的方案；YAGNI：<br/>从每个方案里去掉<br/>不需要的功能"]
  un2{"没有人在场吗？"}
  hb(["结束：交回推荐和取舍；<br/>不写设计文档"])
  doc{"用户要设计文档吗？<br/>（在这次请求里，或看了<br/>推荐之后）"}
  chat(["结束：做完 Phase B3 就停：在对话里<br/>回复推荐的方案和取舍；<br/>不写文档"])
  toHeavy(["转到：Compare：The heavy part（重的部分）"])
  start --> src
  src --> b1
  b1 --> unatt
  unatt -->|"否"| b2
  unatt -->|"是"| chg
  b2 --> namedOpt
  chg -->|"否"| assume
  chg -->|"是"| openq
  assume --> namedOpt
  openq --> namedOpt
  namedOpt -->|"是"| cmp
  namedOpt -->|"否"| gen
  cmp --> better
  better -->|"是"| add
  better -->|"否"| b3
  add --> b3
  gen --> b3
  b3 --> un2
  un2 -->|"是"| hb
  un2 -->|"否"| doc
  doc -->|"否"| chat
  doc -->|"是"| toHeavy
```

### Compare：The heavy part（重的部分）

按 `COMPARE.md` 画成：只在用户要设计文档时才做。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Compare：The heavy part（重的部分）"])
  b4[/"Phase B4: Present Design（讲设计）：讲一节，<br/>详细程度看它有多复杂（架构、组件、<br/>数据流、错误处理、测试），<br/>并请用户批准这一节"/]
  ap{"用户批准这一节吗？"}
  sec{"还有下一节吗？"}
  b5{"Phase B5: Write Spec（写 spec）：仓库里有<br/>docs/features/spec-driven-development/ 吗？"}
  sw[["通过 spec-write skill 写设计；<br/>把 B4 批准的设计交给它"]]
  own["写 docs/features/FEATURE/design/<br/>TOPIC-design.md：目的、设计决定、<br/>架构图、接口定义、<br/>错误处理、测试策略"]
  b6["Phase B6: Spec Self-Review（自查）：检查<br/>占位符（TBD、TODO）、前后是否一致、<br/>范围是否变大、有没有歧义"]
  b7{"Phase B7: Transition（交接）：用户<br/>批准写好的 spec 吗？"}
  offer[/"提出可以接着写 test-plan<br/>和实现计划"/]
  want{"用户想要吗？"}
  plan[["交给 spec-write skill 来写：<br/>先 test-plan，再 impl-plan"]]
  done(["结束"])
  fixSec["按用户的意见改这一节，<br/>再讲一遍"]
  fixSpec["按用户的意见改 spec；<br/>批准之前不写计划"]
  start --> b4
  b4 --> ap
  ap -->|"是"| sec
  ap -->|"否"| fixSec
  fixSec --> b4
  sec -->|"是"| b4
  sec -->|"否"| b5
  b5 -->|"是"| sw
  b5 -->|"否"| own
  sw --> b6
  own --> b6
  b6 --> b7
  b7 -->|"是"| offer
  b7 -->|"否"| fixSpec
  fixSpec --> b6
  offer --> want
  want -->|"是"| plan
  want -->|"否"| done
  plan --> done
```

### Debug：找根因

按 `DEBUG.md` 画成：Choose the mode（选模式）。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Debug（找根因）"])
  src["收集之前：读 SOURCES.md，并遵守<br/>SKILL.md 里查事实的三条规则"]
  kind{"是哪一种？"}
  unatt{"你是无人值守吗？"}
  ask[/"就问这一个问题"/]
  treat["当作线上问题处理，<br/>因为那个模式什么都不改"]
  prod["线上问题：一律 deep investigation，<br/>即使只有一条 stack trace<br/>指向一个地方"]
  places{"开发中的代码里的 bug：它涉及<br/>代码里的好几个地方吗？"}
  toQuick(["转到：Debug：Quick debug<br/>（快速调试，默认）"])
  toDeep(["转到：Debug：Deep investigation<br/>（深入调查）"])
  start --> src
  src --> kind
  kind -->|"失败的测试，或在你自己的<br/>机器或分支上的失败"| places
  kind -->|"已部署的环境里报出来的，<br/>或真实用户报告的失败"| prod
  kind -->|"请求里没说，<br/>上下文里也看不出"| unatt
  unatt -->|"否"| ask
  unatt -->|"是"| treat
  ask --> kind
  treat --> prod
  prod --> toDeep
  places -->|"是"| toDeep
  places -->|"否"| toQuick
```

### Debug：Quick debug（快速调试）

按 `DEBUG.md` 的 Phase 1 到 Phase 5 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Debug：Quick debug（快速调试）"])
  p1["Phase 1: Collect（收集）所有可能相关的信息：<br/>报错和完整的 stack trace、失败的测试或<br/>复现步骤、出错处周围的代码、git log、<br/>日志、配置、用户报告；先不要筛选"]
  p2["Phase 2: Reason（推理）：列出每一条证据；<br/>3-5 个可能的根因，按可能性排序；<br/>每个假设都连到具体的证据"]
  gate{"MUST 的几条都满足吗？先收集并列出证据，<br/>再提假设；每个假设都连到具体的证据；<br/>先有假设，再动手修"}
  fill["回到缺的那一步补齐；<br/>补齐之前不验证，也不修"]
  nextH{"Phase 3: Test Hypotheses（验证假设），<br/>按顺序：还有没验证的假设吗？"}
  t1["1. 定一个只针对这个假设的<br/>最小测试"]
  t2["2. 跑这个测试"]
  t3["3. 记下预期结果和实际结果"]
  res{"CONFIRMED 还是 REJECTED？"}
  two{"两轮假设<br/>都被否定了吗？"}
  round2["带着第一轮的测试结果，<br/>提第二轮假设"]
  toDeep(["转到：Debug：Deep investigation<br/>（深入调查）"])
  skip{"Phase 4：用户只要原因，<br/>或者接下来是 fix or rewrite<br/>（要比较，或无人值守时要交回）吗？"}
  rcEnd(["结束：跳过 Phase 4 和 Phase 5；<br/>交回根因，然后停止"])
  f1["Phase 4: Fix（修）<br/>1. 找到确切的根因（file:line）"]
  f2["2. 做最小的修改：只处理<br/>根因"]
  f3["3. 加一个本来能抓住这个 bug 的<br/>回归测试"]
  f4[["4. 跑完整的测试套件：确认<br/>没有回归"]]
  commit{"Phase 5: Document（记录）：用户或<br/>调用方要求提交了吗？"}
  doCommit["按 conventional 格式提交：<br/>fix: DESC - root cause: CAUSE"]
  noCommit["不提交这个修改，并说明没有提交"]
  gen{"这个模式能推广到别处吗？"}
  heal["建议用户运行 bug skill<br/>的 Heal 分支"]
  un{"你是无人值守吗？"}
  hb(["结束：交回你发现了什么<br/>和改了什么"])
  done(["结束"])
  start --> p1
  p1 --> p2
  p2 --> gate
  gate -->|"是"| nextH
  gate -->|"否"| fill
  fill --> gate
  nextH -->|"是"| t1
  nextH -->|"否"| two
  t1 --> t2
  t2 --> t3
  t3 --> res
  res -->|"CONFIRMED：第一个被确认<br/>就停"| skip
  res -->|"REJECTED"| nextH
  two -->|"是"| toDeep
  two -->|"否"| round2
  round2 --> p2
  skip -->|"是"| rcEnd
  skip -->|"否"| f1
  f1 --> f2
  f2 --> f3
  f3 --> f4
  f4 --> commit
  commit -->|"是"| doCommit
  commit -->|"否"| noCommit
  doCommit --> gen
  noCommit --> gen
  gen -->|"是"| heal
  gen -->|"否"| un
  heal --> un
  un -->|"是"| hb
  un -->|"否"| done
```

### Debug：Deep investigation（深入调查）

按 `DEBUG.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Debug：Deep investigation（深入调查）"])
  n1["先缩小范围：用拿到的 ID 和一个<br/>时间窗口，减少<br/>要搜的东西"]
  tw{"你能自己推出时间窗口吗？<br/>（一条消息发出的时间、<br/>一条记录上的时间戳）"}
  un{"你是无人值守吗？"}
  askTw[/"问时间窗口"/]
  hasId{"手里有 ID 吗？"}
  noWin["不自己挑时间窗口：只按 ID 查，<br/>把缺的时间窗口写进 Unknowns"]
  noId["停下：报告写 not determined，<br/>把缺的时间窗口列为 blocker"]
  n2["并行查各个来源，<br/>不要一个接一个地查"]
  s1["1. Collect（收集）：形成看法之前把所有数据<br/>来源查尽（日志、git log、PR、部署、指标、<br/>告警、消息、配置、环境和基础设施的<br/>改动）；先不要筛选"]
  hyp{"调用方交给你<br/>要验证的假设了吗？"}
  table["先把它们放进假设表"]
  s2["2. Reason（推理）：列出每一条发现，标出<br/>异常，排出事件的时间线，<br/>提出连到证据的假设"]
  s3["3. Investigate（调查）：顺着线索查，<br/>确认根因"]
  rec["记录：每个假设标为 confirmed、rejected 或<br/>not verified；证据标为 found 或 inferred；<br/>读代码得出的结论要说是 must 还是 may"]
  det{"根因能确定吗？"}
  cnd["Could not determine 也是有效的结果：<br/>列出你查过的每一个来源"]
  kind{"是线上问题，还是转成 deep investigation<br/>的开发 bug？"}
  noCh["先不改代码，本地也不改；修法作为建议<br/>写进报告。用户看过根因并同意后，<br/>只改本地，要求时才提交；线上什么都不碰"]
  may["确认了根因的，可以在本地修<br/>（第 3 步之后、第 4 步之前）；<br/>仍然要出报告"]
  issue{"Deep investigation 不会自己提 issue：<br/>用户要求提吗？"}
  bug[["用 github-issue-reporter；线上的 ID、<br/>日志和客户数据不写进去，<br/>除非用户说要写"]]
  s4(["转到：Debug：The report（4. Report）"])
  start --> n1
  n1 --> tw
  tw -->|"是"| n2
  tw -->|"否"| un
  un -->|"否"| askTw
  un -->|"是：什么都不问"| hasId
  hasId -->|"是"| noWin
  hasId -->|"否"| noId
  noWin --> n2
  noId --> s4
  askTw --> n2
  n2 --> s1
  s1 --> hyp
  hyp -->|"是"| table
  hyp -->|"否"| s2
  table --> s2
  s2 --> s3
  s3 --> rec
  rec --> det
  det -->|"是"| kind
  det -->|"否"| cnd
  cnd --> kind
  kind -->|"线上问题"| noCh
  kind -->|"开发 bug"| may
  noCh --> issue
  may --> issue
  issue -->|"是"| bug
  issue -->|"否"| s4
  bug --> s4
```

### Debug：When to stop and ask（什么时候停下来问）

按 `DEBUG.md` 画成：只用于 deep investigation。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：一次 deep investigation 正在进行"])
  keep{"用户说过一直跑下去吗？"}
  noLimit(["结束：没有上限"])
  lim{"到上限了吗？大约 15 到 20 分钟，或大约<br/>十美元的花费（你看不到花费：<br/>大约十轮查询<br/>就算到上限）"}
  cont(["结束：继续"])
  un{"没有人在场吗？"}
  stopHb(["转到：Debug：The report；到上限就停，<br/>并交回（见 Unattended）"])
  info{"这时你手里有什么？"}
  askU[/"停下来问用户；附上<br/>你查过的所有东西"/]
  once["报告一次，然后继续"]
  reply{"用户怎么回答？"}
  again(["结束：继续；上限从头计"])
  giveUp(["转到：Debug：The report；<br/>写 Could not determine"])
  start --> keep
  keep -->|"是"| noLimit
  keep -->|"否"| lim
  lim -->|"否"| cont
  lim -->|"是"| un
  un -->|"是"| stopHb
  un -->|"否"| info
  info -->|"完全没有信息"| askU
  info -->|"有进展但没有结论"| once
  askU --> reply
  reply -->|"继续，或给了新线索"| again
  reply -->|"不用查了"| giveUp
  once --> cont
```

### Debug：The report（报告）

按 `DEBUG.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Debug：The report（报告）"])
  w["一次事故一个文件；八节，按这个顺序：<br/>Summary、Timeline、Hypotheses、<br/>Root Cause、Fix、Prevention、Unknowns、<br/>Evidence Appendix"]
  gate{"MUST gate：报告里有<br/>证据和时间线吗？"}
  addEv["补上缺的；查不到的写 UNKNOWN<br/>和试过什么"]
  where{"调用方指定了位置吗？"}
  there["存到那里"]
  feat{"能看出这个问题<br/>属于哪个 feature 吗？"}
  state["存到 docs/state/research/，<br/>并说明"]
  sub{"它是 sub-feature 吗？"}
  subP["存到 docs/features/PARENT/features/<br/>SUB/report/，用 sub-feature 的名字当 F"]
  featP["存为 docs/features/F/report/<br/>F-report-YYYY-MM-DD-SHORT-NAME.md；<br/>frontmatter：feature F、type report、<br/>state draft"]
  ign[["报告必须只留在本地：写之前<br/>运行 git check-ignore PATH"]]
  ignored{"git 忽略这个路径吗？"}
  app[["把路径追加到 git rev-parse --git-path<br/>info/exclude 打印出的那个文件（绝不直接写<br/>.git/info/exclude）；再运行一次<br/>git check-ignore 确认；并说明"]]
  write["写报告"]
  site{"仓库里有 tools/build_sdd_site.py 吗？"}
  page[["它的选项 --report PATH 会在报告旁边<br/>生成一个把图画出来的页面；<br/>页面也只留在本地"]]
  commitQ{"用户要求提交这一个文件吗？"}
  add[["git add -f PATH"]]
  un{"你是无人值守吗？"}
  tell(["结束：把路径告诉用户"])
  found{"找到根因了吗？"}
  hb1(["结束：交回报告的路径、一句话的<br/>结论，和要交回的选择（有的话）"])
  hb2(["结束：到了停止上限：Summary 写<br/>not determined；交回路径、<br/>查过什么、有哪些 blocker"])
  start --> w
  w --> gate
  gate -->|"是"| where
  gate -->|"否"| addEv
  addEv --> gate
  where -->|"是"| there
  where -->|"否"| feat
  feat -->|"否"| state
  feat -->|"是"| sub
  sub -->|"是"| subP
  sub -->|"否"| featP
  there --> ign
  state --> ign
  subP --> ign
  featP --> ign
  ign --> ignored
  ignored -->|"否"| app
  ignored -->|"是"| write
  app --> write
  write --> site
  site -->|"是"| page
  site -->|"否"| commitQ
  page --> commitQ
  commitQ -->|"是"| add
  commitQ -->|"否：保持不提交"| un
  add --> un
  un -->|"否"| tell
  un -->|"是"| found
  found -->|"是"| hb1
  found -->|"否"| hb2
```

### Debug：规则和质量 gate

按 `DEBUG.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：任何一次 debug"])
  always["始终：不猜；先收集并列出证据，再提假设；<br/>每个假设都连到具体的证据；<br/>先有假设，再动手修"]
  fix{"做了修改吗？（quick debug，或 deep<br/>investigation 里的开发 bug；<br/>或用户同意后在本地修的线上问题）"}
  fixRules["关于修改的规则和 gate 适用：每个修改都有<br/>证据支持；修根因，不修表面现象；不给<br/>看不懂的代码加 workaround；一定加<br/>回归测试；修改要最小"]
  noFix["关于修改和回归测试的规则<br/>不适用；其余的适用"]
  gen{"这个模式能推广到别处吗？"}
  heal["建议用户运行 bug skill<br/>的 Heal 分支"]
  cx{"这次调查复杂吗？"}
  strong["用最强的模型"]
  done(["结束"])
  start --> always
  always --> fix
  fix -->|"是"| fixRules
  fix -->|"否"| noFix
  fixRules --> gen
  noFix --> gen
  gen -->|"是"| heal
  gen -->|"否"| cx
  heal --> cx
  cx -->|"是"| strong
  cx -->|"否"| done
  strong --> done
```

### Lookup：查资料

按 `LOOKUP.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Lookup（查资料）"])
  src["现在就读 SOURCES.md，在查别的东西之前<br/>先定 exploratory 还是 targeted；然后遵守<br/>SKILL.md 里查事实的<br/>三条规则"]
  unatt{"Unattended（无人值守）：没有人参与吗？<br/>（wayfinder 为一个 research brief 把 research<br/>作为 subagent 启动，或某个调用方需要<br/>无人值守地查事实）"}
  h1["1. 沿用上面定下的 exploratory<br/>或 targeted，不再定一次"]
  h2["2. 查。优先用第一手来源"]
  long{"4. 用户要一个文件，<br/>或者答案很长吗？"}
  h3(["结束：3. 在回复里回答：每个说法都带出处；<br/>没能核实的标 UNKNOWN，并写明试过什么；<br/>假设要标明是假设"])
  u1["1. 读问题：从 brief 或调用方的提示里取；<br/>绝不问用户"]
  unclear{"问题不清楚吗？"}
  reading["把你对它的理解写在输出的<br/>最上面，然后继续"]
  crit{"有关键的是或否问题，或会强烈<br/>影响后面决定的问题吗？"}
  blk["不要选一个答案：把它记为 blocker<br/>（第 3 步），并做完所有<br/>不依赖它的事"]
  u2["2. 查：文档、第三方 API、本地来源<br/>（代码、文档、git 历史、知识库）；<br/>优先用第一手来源"]
  toFile(["转到：Lookup：写文件"])
  start --> src
  src --> unatt
  unatt -->|"否：有人在场"| h1
  unatt -->|"是"| u1
  h1 --> h2
  h2 --> long
  long -->|"否"| h3
  long -->|"是：写一个文件，<br/>不写长回复"| toFile
  u1 --> unclear
  unclear -->|"是"| reading
  unclear -->|"否"| crit
  reading --> crit
  crit -->|"是"| blk
  crit -->|"否"| u2
  blk --> u2
  u2 --> toFile
```

### Lookup：写文件

按 `LOOKUP.md` 的 Unattended 第 3 步和第 4 步画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Lookup：写文件"])
  u3["3. 写一个 markdown 文件：Question、Answer<br/>（短）、Findings、Unknowns；每个说法都带<br/>出处；没核实的标 UNKNOWN；假设要标明，<br/>绝不写成发现"]
  blocked{"有 blocker 吗？"}
  addB["加一节 Blocked：每一条写明问题、<br/>它为什么决定方向、<br/>你已经试过什么"]
  where{"调用方说了写到哪里吗？"}
  there["把文件写到那里（wayfinder 会指定<br/>它的 map 所属 feature 的<br/>raw/research 文件夹）"]
  feat{"能看出这个问题<br/>属于哪个 feature 吗？"}
  state["路径 docs/state/research/NAME.md；<br/>在最后一条消息里说明"]
  sub{"它是 sub-feature 吗？"}
  subP["路径 docs/features/PARENT/features/SUB/<br/>raw/research/NAME.md"]
  featP["路径 docs/features/FEATURE/raw/research/<br/>NAME.md；不在工作目录里<br/>另建 research 文件夹"]
  ign[["写之前：运行 git check-ignore PATH"]]
  ignored{"git 忽略这个路径吗？"}
  app[["把路径追加到 git rev-parse --git-path<br/>info/exclude 打印出的那个文件（绝不直接写<br/>.git/info/exclude）；再运行一次 git<br/>check-ignore；在最后一条消息里说明"]]
  write["写文件"]
  un{"你是无人值守吗？"}
  u4(["结束：4. 把文件路径作为最后一条消息<br/>交回，加上一行答案<br/>和所有 blocker"])
  human(["结束：这个文件代替长回复"])
  start --> u3
  u3 --> blocked
  blocked -->|"是"| addB
  blocked -->|"否"| where
  addB --> where
  where -->|"是"| there
  where -->|"否"| feat
  feat -->|"否"| state
  feat -->|"是"| sub
  sub -->|"是"| subP
  sub -->|"否"| featP
  there --> ign
  state --> ign
  subP --> ign
  featP --> ign
  ign --> ignored
  ignored -->|"否"| app
  ignored -->|"是"| write
  app --> write
  write --> un
  un -->|"是"| u4
  un -->|"否"| human
```

### Quiz：小测验

按 `QUIZ.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Quiz（小测验）"])
  unatt{"Unattended（无人值守）：没有人在场吗？"}
  hb(["结束：不生成小测验；交回<br/>needs a human present，并说出小测验<br/>本来要考的改动或话题"])
  subj{"刚做了一处代码改动吗？"}
  sChange["对象是刚做的代码改动"]
  sTopic["对象是刚讨论的话题"]
  gen["生成一份 HTML 报告：Context（为什么做这个<br/>改动，它解决什么问题）、Intuition（为什么<br/>用这个办法而不用别的）、Quiz（3-5 个<br/>考理解的问题）"]
  code{"是代码改动吗？"}
  walk["What changed：逐个文件讲解，<br/>并说明理由"]
  key["改为讲这个话题的要点"]
  save["存到 docs/state/quiz/，确认被 git 忽略；<br/>答案折叠；题目也写在回复里，然后等用户回答"]
  mark["逐题判对错并讲理由"]
  wrong{"有答错的吗？"}
  again["换个问法再考答错的那几题"]
  code2{"考的是代码改动吗？"}
  merge(["结束：告诉用户通过了，<br/>可以合并"])
  done(["结束"])
  start --> unatt
  unatt -->|"是"| hb
  unatt -->|"否"| subj
  subj -->|"是"| sChange
  subj -->|"否"| sTopic
  sChange --> gen
  sTopic --> gen
  gen --> code
  code -->|"是"| walk
  code -->|"否"| key
  walk --> save
  key --> save
  save --> mark
  mark --> wrong
  wrong -->|"有"| again
  again --> mark
  wrong -->|"没有，或用户说不考了"| code2
  code2 -->|"是"| merge
  code2 -->|"否"| done
```

### Sources：资料来源

按 `SOURCES.md` 画成：exploratory 还是 targeted。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：任何方法里<br/>查事实之前"])
  broad{"用户说了要广泛地搜吗？"}
  doBroad["照做，即使你手里有材料"]
  pub{"问题明显是关于公开的东西，而项目里<br/>一点相关材料都没有吗？（第三方 API 的<br/>限制、某个行业的<br/>新闻）"}
  check["决定之前先核对：在仓库里快速看一眼，<br/>再搜一次过去的会话"]
  have{"你已经有关于这个对象的材料吗？<br/>（仓库里的文档或代码、过去的<br/>会话、以前的报告）"}
  expl["Exploratory（探索式）：先去公开网络，<br/>摸清大致情况"]
  targ["Targeted（定向式）：先读这些材料，<br/>然后只查剩下的<br/>具体小问题"]
  toEach(["转到：Sources：每一种来源"])
  start --> broad
  broad -->|"是"| doBroad
  broad -->|"否"| pub
  pub -->|"是：跳过核对"| expl
  pub -->|"否"| check
  check --> have
  have -->|"否"| expl
  have -->|"是"| targ
  doBroad --> toEach
  expl --> toEach
  targ --> toEach
```

### Sources：Nothing internal leaves this machine（内部信息不出这台机器）

按 `SOURCES.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：一条查询即将发出"])
  out{"它会发到外面吗？（公开网络或第三方<br/>服务：web search、<br/>last30days、任何第三方插件）"}
  off{"用户打开了离线开关吗？<br/>（CONVENTIONS.md 的 Offline 一节）"}
  none["不发：只用别的来源，<br/>并说明没有上网查"]
  general["不要放进内部的 ID、主机名、客户数据<br/>或代码；改用一般的说法<br/>描述问题"]
  inside["不算外面（你所在组织自己的日志、指标、<br/>tracker 和聊天；这台机器上的<br/>ww 命令）：用拿到的<br/>ID 去搜"]
  done(["结束"])
  start --> out
  out -->|"是"| off
  off -->|"是"| none
  off -->|"否"| general
  none --> done
  out -->|"否"| inside
  general --> done
  inside --> done
```

### Sources：每一种来源

按 `SOURCES.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Sources：每一种来源"])
  which{"哪一种来源？"}
  cw{"过去的会话：这台机器上有<br/>ww 命令吗？"}
  skipCw["跳过这个来源，并说明<br/>你跳过了"]
  runCw[["运行 ww memory search QUESTION<br/>--project FOLDER --limit 10（FOLDER 是主检出的<br/>文件夹名，不是 worktree 的）和<br/>ww memory query QUESTION"]]
  err{"有命令报错吗？"}
  sayErr["说明这一点；报错不等于<br/>没有笔记"]
  spec{"仓库（文档、代码、git<br/>历史）：这个 feature 有 spec 吗？"}
  prd["先读它的 PRD 和 design，<br/>再看别的"]
  web{"公开网络：是哪一类问题？"}
  l30{"装了 last30days skill 吗？"}
  runL30[["用 last30days skill"]]
  plain["用普通的 web search，<br/>并说明你这样做了"]
  official["读官方文档，或用普通的 web search；<br/>不要用 last30days，即使这次查找<br/>整体上是 exploratory"]
  pers{"academic-research-skills 插件：<br/>话题是个人的吗？（用户这样说了，或<br/>AGENTS.local.md 明明白白这样写了；<br/>不要问用户）"}
  inst{"装了这个插件吗？"}
  useAc[["用这个插件"]]
  never["不要用；工作话题绝不用"]
  un{"无人值守，而且上面有规则<br/>要你说明某件事吗？"}
  hand["把它写进交回的结果"]
  done(["结束"])
  start --> which
  which -->|"过去的会话"| cw
  which -->|"仓库"| spec
  which -->|"公开网络"| web
  which -->|"academic 插件"| pers
  cw -->|"否"| skipCw
  cw -->|"是"| runCw
  runCw --> err
  err -->|"是"| sayErr
  err -->|"否"| un
  skipCw --> un
  sayErr --> un
  spec -->|"是"| prd
  spec -->|"否"| un
  prd --> un
  web -->|"宽泛的、探索式的：有些什么，<br/>最近有什么进展"| l30
  web -->|"一个具体的、稳定的事实"| official
  l30 -->|"是"| runL30
  l30 -->|"否"| plain
  runL30 --> un
  plain --> un
  official --> un
  pers -->|"是"| inst
  pers -->|"否：是工作话题"| never
  inst -->|"是"| useAc
  inst -->|"否"| never
  useAc --> un
  never --> un
  un -->|"是"| hand
  un -->|"否"| done
  hand --> done
```

## Testing Decisions

本 skill 没有自动测试；场景和通过标准在 [test-plan](../test-plan/research-test-plan.md)，由人或 agent 照着跑。
2026-07-18 用户让 agent 在空目录 `~/project/ideas` 里试跑 find-my-unknown 的流程（ca8d23f7）。
合并前的真实使用有：评审文档（30bed348，2026-07-18）、讨论 PRD（71979623，2026-07-24）、设计复杂流程（d6def41e，2026-08-01）。
合并后只找到一次使用："/research 你来考考我"（d8d2da7f，2026-08-02），它要的就是 Branch D 的小测验。
Branch C 还没有被 wayfinder 实际调用过的记录。

## Out of Scope

任务很小、需求已完全清楚、用户说已经规划好，这几种情况都不用本 skill。已在实现阶段遇到 bug 时，走查 bug 的方法（DSGN-Q）；合并实现之前，SKILL.md 的 When NOT to Use 一节还写着改用 `/bug`。

## Further Notes

需求见 [PRD](../prd/research-prd.md)，决策见 [decision-history](../decision-history/research-decision-history.md)。
合并的做法和验收见 [impl-plan](../impl-plan/research-impl-plan.md) 和 [test-plan](../test-plan/research-test-plan.md)。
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
Branch C 靠 agent 自己判断"是否有人在场"。判断错了，就会在有人时不问，或在无人时卡住（DSGN-A）。
`ww memory` 的两条命令在 walter-worker 的 memory skill 和 `SOURCES.md` 里各写一遍（ARD-S）。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| wayfinder 用无人值守的子 agent 调用 research，子 agent 卡在提问上或替用户作答 | 入口先看是否无人在场；无人在场就全程不提问，照常判断目的，再按各方法无人在场的规则做（DSGN-O、ARD-W） |
| 请求没进到 research，被别的带描述的 skill 接走 | 描述开头两句写什么时候用它、要先加载它，接着写触发词；设置里显示描述；测试里有不带 `/research` 的场景（PRD-AG） |
| 入口分错了方法 | 第一条回复的开头说明选了什么方法和依据，用户看到后可以纠正；要等这条回复出来才看得到（PRD-Y、ARD-Z） |
| 内部信息被带进公开查询 | `SOURCES.md` 写明公开查询不带内部信息（PRD-AF） |
| B5 直接写 `docs/features/` 下的设计文档，格式不符合 SPEC-STANDARD.md | SDD 仓库里 B5 交给 spec-write（ARD-M） |
| Branch C 的结论没有出处，或把猜测写成事实 | 每条说法必须带出处，查不到的标 UNKNOWN（DSGN-K）；猜测只能标为假设（DSGN-N） |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 要不要加一条无人值守的"查资料"分支，产出带出处的 markdown，供 wayfinder 调用（PRD-J）？ | 已定：加 Branch C（ARD-M） | cicidi | no |
| QUES-B | 要不要恢复实现后的小测验？ | 已定：照原样恢复为 Branch D，也可考刚讨论的话题（ARD-M） | cicidi | no |
| QUES-C | 要不要恢复"实现中遇到偏差时再访谈"这一阶段（PRD-C 说每个阶段都访谈）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：恢复成一小节，写在 `INTERVIEW.md`：现有代码能回答的自己定并告诉用户，会改架构、API 或数据模型的问一个问题。依据是 PRD-C 和 commit 9e4fb21 的原文；不写 `implementation-notes.md` | cicidi | no |
| QUES-D | 要不要恢复 `source` 和 `source_url` 出处字段？ | 已定：2026-12-12 加回这两个字段，并带上游的版权行和许可声明（QUES-O、DSGN-R） | cicidi | no |
| QUES-E | 停止条件"连续两次你看着办"要不要保留？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：保留，不改。它仍是 agent 写入的规则（ARD-I），只用于默认深度；用户说 grill 时不适用 | cicidi | no |
| QUES-F | B5 要不要改为交给 spec-write 写？ | 已定：SDD 仓库里交给 spec-write，其他仓库照旧（ARD-M） | cicidi | no |
| QUES-G | B7 要不要先写 test plan 再写 impl plan？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：先写 test-plan，再写 impl-plan，两篇都交给 spec-write。依据是用户的原话"先写test plan 在写impl plan"（d8d2da7f）；两篇都从 design 来，互不依赖，所以和 pipeline 不冲突 | cicidi | no |
| QUES-H | 触发词 prototype 和 prototype skill 重叠，归谁？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：归 prototype skill。research 的触发词里已经没有 prototype 这个词，不用再改 | cicidi | no |
| QUES-I | 各分支要不要共用一套访谈规则（PRD-B）？ | 已定：访谈合成一个方法，写在 `INTERVIEW.md`（ARD-Q） | cicidi | no |
| QUES-J | wayfinder 的接口表里还有一个叫 investigate 的接口，要不要改名（PRD-Q）？ | 已定：改名为 lookup，由 wayfinder 的 spec 记录 | cicidi | no |
| QUES-K | 仓库里找不到所属 feature 时，Branch C 的结果写到哪里（PRD-T）？ | 已定：写到 `docs/state/research/<name>.md`，交回时说明（ARD-T） | cicidi | no |
| QUES-L | 用“有没有设计文档”来区分两种调研，这个标准对不对（DSGN-M）？ | 已定：改为看自己这边有没有相关材料（DSGN-M、ARD-R） | cicidi | no |
| QUES-M | wayfinder 让子 agent 把结果放在一次性的 `research/<name>` 分支，和 PRD-T 是否冲突？ | 已定：调用方指定的优先；wayfinder 的默认改为 feature 的 `raw/research/`，由 wayfinder 的 spec 记录 | cicidi | no |
| QUES-N | 入口判断的先后顺序是：点名的方法、小测验、找根因、比较方案、查资料，都不像时按 PRD-X 追问，问完仍不清楚就按最可能的理解开始。这个顺序对不对（DSGN-O）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：就用 `SKILL.md` 表里的顺序：点名的方法、小测验、找根因、比较方案、查资料、理清想法。没有改。2026-12-26 起不再按顺序停在第一条，改为找出每个目的（ARD-Y） | cicidi | no |
| QUES-O | 上游 mattpocock/skills 是 MIT 许可。合并改写后，要不要附上游的版权声明原文（DSGN-R）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：保持较严的做法：带上游的版权行和许可声明全文，因为上游 LICENSE 要求副本里带这两样 | cicidi | no |

## Reversibility

合并之前的改动都在 `skills/research/SKILL.md`。合并还会删两个 skill 目录，改 bug、wayfinder 和 `tools/check_skills.py`；这些都能用 `git revert` 撤回。
撤不回的有两样：`~/.claude/settings.json` 里改过的配置，和已经更新掉的已安装副本。前者要手工改回；后者要等撤回提交合并后，再更新一次安装。
被删的 find-my-unknown 完整版可从 commit 9e4fb21 取回。已安装的副本要更新安装才同步（skill-factory 的 [DSGN-AA](../../../design/skill-factory-design-verify-upgrade.md)）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：按 SKILL.md 写出 research 的 design，引用 PRD-A 到 PRD-L |
| — | 2026-11-24 | 加 DSGN-K（Branch C）、DSGN-L（Branch D），改 DSGN-A、DSGN-H、DSGN-I；QUES-A、QUES-B、QUES-F 已解决（ARD-M） |
| — | 2026-12-12 | 加 DSGN-M（两种调研）、DSGN-N（查资料的三条规则），改 DSGN-H、DSGN-J、DSGN-K；加 QUES-J 到 QUES-M（ARD-N） |
| — | 2026-12-12 | 加 DSGN-O 到 DSGN-T：入口、方法文件、查 bug、访谈、来源、比较方案；改 DSGN-A、DSGN-J、DSGN-K、DSGN-M；QUES-I 到 QUES-M 已解决，加 QUES-N、QUES-O（ARD-O 到 ARD-T） |
| — | 2026-12-12 | spec-review 后：改 DSGN-A、DSGN-K、DSGN-O 到 DSGN-T，加 DSGN-U；补用户故事、风险、Reversibility；QUES-H、QUES-N、QUES-O 更新（ARD-U、ARD-V、ARD-W） |
| — | 2026-12-12 | 复审后：DSGN-A、DSGN-I、DSGN-N、Risks 去掉“无人在场直接进 Branch C”；DSGN-Q 改模式划分、报告加忽略检查和兜底路径；QUES-D 关闭，QUES-N 改写 |
| — | 2026-12-12 | IMPL-A 的审查后：DSGN-K 改正忽略文件的路径；DSGN-Q 补线上不改代码、issue 不带线上数据；DSGN-M 写明判断表在 `SOURCES.md` |
| — | 2026-12-12 | 三次只读试跑后：DSGN-Q 补“分不清线上还是开发”和“快速调试只在被要求时提交” |
| — | 2026-12-13 | 合并表移到 skill-factory 的 ARD-A，这里的指向跟着改 |
| — | 2026-12-14 | DSGN-Q：报告存到 `report/`（IMPL-H） |
| — | 2026-12-25 | 回退一节：副本靠更新安装同步，不再是重跑 `install.sh`（walter-worker 的 install-and-uninstall） |
| — | 2026-12-25 | 新增 Flow 一节，画出每一步和每个分支；改 skill 先改 spec |
| — | 2026-12-25 | 消除自相矛盾（tracker #94）：深入调查里本地修放在哪一步（DSGN-Q；位置是 agent 定的，推断）；查资料只定一次探索或定向（DSGN-U）；小测验的“改动”指代码改动（DSGN-L） |
| — | 2026-12-25 | Flow 补上 9 个「没有写」的分支：缺少对象、访谈得到确认、设计一节或 spec 没批准、查 bug 的五处（DSGN-H、DSGN-O、DSGN-Q、DSGN-R）。QUES-C、E、G、H、N、O 已定，其中 QUES-C 恢复了实现中的访谈，加一张图；已有答案的 QUES-A、B、D、F 标成已定。都是 agent 的选择，不是用户定的 |
| — | 2026-12-26 | spec 目录由 find-unknowns 改名为 research（ARD-X） |
| — | 2026-12-26 | 分流的规则改四处，五张分流图重画成两张（ARD-Y）：找出每个目的；点名只管一个目的；信息不够合成一步；访谈和比较方案按有没有候选做法分。改 DSGN-O、QUES-N |
| — | 2026-12-26 | 说明方法的那一行改到第一条回复的开头，两个目的之间不再另说一行（ARD-Z）。改 DSGN-O、分流主图、风险表 |
| — | 2026-12-26 | DSGN-O：无人在场时夹着的选择交回；DSGN-Q：用户同意后线上问题可以改本地代码（ARD-AA）。改三张图的各一个框 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-27 | DSGN-S：worktree 里用主检出的名字搜笔记；DSGN-L：小测验存在哪、怎么判分；两张图跟着改（ARD-AB）；测试一节去掉过时的一句 |
| 0.2.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.2.2 | 2026-12-27 | 回退一节：副本怎么同步只留一句，规则引用 skill-factory 的 DSGN-AA（SDD 的 ARD-EF） |
| 0.2.3 | 2026-12-27 | DSGN-P 和 Drawbacks：`check_skills.py` 查不查方法文件，改成引用 skill-builder 的 ARD-M；DSGN-Q：报告几个文件、提不提交，改成引用 SDD document-standard 的 DSGN-O；开头的 ARD-M、ARD-N 和两处 PRD-AC 加链接（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.3.0 | 2026-12-27 | 根 `SKILL.md` 的描述先写什么时候加载，再写触发词（ARD-AC） |
| 0.4.0 | 2026-12-27 | 订正 分流：信息不够、Drawbacks：说法和出处、现在的实现对齐 |
| 0.5.0 | 2026-12-27 | 命令和文件夹改用现在的名字 `ww`、`~/.ww`（walter-worker 的 ARD-Q） |
| 0.6.0 | 2026-12-27 | DSGN-S 和图：离线开关（skill-factory ARD-T） |
| 0.6.1 | 2026-12-28 | Flow：提 issue 改用 github-issue-reporter |
| 0.7.0 | 2026-12-28 | 项目的文件改用新名字 `AGENTS.local.md` 和 `AGENTS.md`（skill-factory 的 DSGN-BV、issue #138） |
| 0.7.1 | 2026-12-28 | 根 `SKILL.md` 的描述以 "Use when" 开头，第二句写先加载它（issue #145） |
