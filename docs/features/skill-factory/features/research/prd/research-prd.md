---
feature: research
type: prd
state: draft
health: active
owner: cicidi
last_verified: 2026-12-12
---

# research — 需求

本篇从过去的对话和提交记录里，整理用户对 `research` 这个 skill 的需求。
子 feature 和 skill 同名；2026-12-26 以前叫 find-unknowns，见 [decision-history](../decision-history/research-decision-history.md) 的 ARD-X。
实现见 [design](../design/research-design.md)。
Claude Code 会话按 `~/.claude/history.jsonl` 里会话 id 的前八位引用。

## Overview

`research` 用在动手写代码之前，帮用户找出还没想清楚的地方，这些地方叫 unknowns（未知点）。
它原有四个分支：发现未知（Discover unknowns）、写设计文档（Design spec）、无人值守调研（Unattended research）和小测验（Quiz）。
2026-12-12 起它是唯一的调研入口，访谈、比较方案、查 bug、查资料都从这里进（PRD-V）。
源头是 2026-07-18 用户发来 Thariq Shihipar 的一篇文章，说"读这个文章，帮我转变称一个skill"（会话 ca8d23f7）。
文章讲怎样找出自己的未知，产出的 skill 起名 find-my-unknown（同一会话）。
brainstorming 是 superpowers 插件里的 skill，通过一问一答把想法变成设计文档。
2026-08-02 用户要求把这两个合并，合并后叫 research（会话 8903e04e，commit 6086424）。
2026-11-24 用户批准加上无人值守调研分支、恢复小测验（PRD-M、PRD-N）。

## Goals and Success Metrics

目标一：写代码前找出用户的未知，用户原话是"find user unknown的部分"（ca8d23f7，2026-07-18）。
目标二：减少 skill 数量，用户说 skill"太多了，不好管理"（8903e04e，2026-08-02）。
目标三：给别的 skill 提供"找未知、查资料"的能力，见 PRD-J、PRD-K 和 PRD-M。
成功指标：UNKNOWN。对话里没有给出可量化的指标。

## User Stories

- 作为开发者，我有任务但不知道漏了什么，想让 agent 一次问一个问题帮我理清。
- 作为开发者，我只有模糊的想法，想让 agent 陪我比较方案，再写成设计文档。
- 作为 wayfinder 这类规划 skill，我需要一个不用人参与、能交回带出处文件的调研能力。
- 作为开发者，我刚听完一段讲解或看完一次改动，想让 agent 考考我是否真懂了。
- 作为开发者，线上出了问题或测试挂了，我想让 agent 找出根因并写成报告。
- 作为开发者，我有一个事实问题，想让 agent 查清楚并给出出处。

## Functional Requirements

**PRD-A 先选分支。** 用户问"find-my-unknown 和 brainstorming 有什么相似度"，随后答"合并"（8903e04e，2026-08-02）。
同一会话要求：分支需要的参数和条件，"skill 一开始的时候要问清楚"。
2026-12-12 起，入口不再问用户选哪条分支，改为由 skill 判断目的（PRD-W、ARD-R）。

**PRD-B 合并要融合逻辑。** 用户说合并 skill 时"不要原封不动保留"（8903e04e，2026-08-02）。
能合并的逻辑合并，不能合并的加分支（同一会话）。

**PRD-C 以访谈为主线。** interview（访谈）指 agent 提问、用户回答，agent 再根据回答追问。
用户要求"通过interview 的手段"找未知，"可以根据每一个问题，继续追问"（ca8d23f7，2026-07-18）。
用户还说"每个阶段"都要用类似的访谈方式和用户交流、提炼结果（同一会话）。

**PRD-D 一次只问一个问题。** 用户原话"每次一个问题"（ca8d23f7，2026-07-18）。
用户贴的参考提示词也写着"only one question at a time"（同一会话）。

**PRD-E 可以默默扫描，关键处必须问。** 用户说 agent"可以默默扫描"代码（ca8d23f7，2026-07-18）。
但不清楚的，或"对决策方向有大的影响的一定要问清楚"（同一会话）。

**PRD-F 按改错的代价决定追问深度。** backend、API、data model（数据模型）这类以后不好改的决定，要问得深一点（ca8d23f7，2026-07-18）。
选哪个 LLM provider 这类以后能换的决定属于优化，"不用那么深"；不影响当前开发的问题不追问（同一会话）。
一个话题问了 2 到 3 轮，就换下一个话题（同一会话）。

**PRD-G 其他技巧做辅助。** 文章给了五种技巧，agent 起初写成"五选一"（ca8d23f7，2026-07-18）。
用户要求"把 1 2 4 作为辅助手段加回去，主线还是 interview"（同一会话）。
1、2、4 指盲区扫描、头脑风暴加原型、参考已有实现，见同一会话里 agent 列的表。

**PRD-H 设计文档分支沿用 brainstorming。** [skill-factory 的 ARD-A](../../../decision-history/skill-factory-decision-history.md#ard-a) 的合并表写明，research 吸收了 superpowers 的 brainstorming。
用户此前常用 brainstorming 推进设计，例如 ses_14b5b4b7（opencode，2026-06-10）和 b1cdd2d6（2026-07-18）。
吸收时保留哪些步骤，没有找到用户的原话，属于 UNKNOWN。

**PRD-I 设计文档放在 feature 目录。** 输出路径随项目的文档约定改过两次：commit c2b3f22（2026-09-24）和 c127ef7（2026-11-04）。
两次都是全仓库批量改动的一部分，没有找到单独讨论 research 的对话。

**PRD-J 做 wayfinder 的调研实现。** wayfinder 是从 mattpocock/skills 导入的规划 skill（commit 7c11a7b）。
用户要求它依赖的 skill 能替换，并说"对于ai -cowork 我有自己的research，其他的都用 matt 的"（d8d2da7f，2026-08-02）。

**PRD-K 做 SDD 的盲区发现工具。** SDD 即 spec-driven development，从 spec 驱动开发。
SDD 的决策 ARD-L（2026-10-30）定下：盲区由现有的 research 和 grill-with-docs 发现，不另造新 skill。
2026-12-12 起 grill-with-docs 并入 research 的访谈方法，盲区发现只剩 research 一个入口（ARD-Q）。
出处：[SDD decision-history](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md)。

**PRD-L 通用 skill，不带前缀。** 用户把名字从 ai-coworker-find-my-unknown 改成 find-my-unknown，"去掉前缀"（ca8d23f7，2026-07-18）。
同一会话定下放置规则：不依赖 ai-coworker 也能工作的通用 skill，放在 skill 仓库，而不是 ai-coworker 项目里。

**PRD-M 无人值守调研。** AFK（away from keyboard）指用户不在场，agent 独自完成。
wayfinder 把 research 当作 AFK 子 agent 调用，要求它交回一份带出处的 markdown 文件（`import-skills/wayfinder/SKILL.md` 第 124、137、306 行）。
这时不能问用户问题；查不到的事实标为 UNKNOWN。出处：用户 2026-11-24 审阅回复。
请求里夹着的选择不比较，作为阻塞项交回（用户 2026-12-26 定，ARD-AA）。

**PRD-N 小测验。** 用户在听完 wayfinder 的讲解后输入"/research 你来考考我"（d8d2da7f，2026-08-02）。
这个小测验在 find-my-unknown 里有（commit 9e4fb21），合并时被删掉；用户 2026-11-24 批准照原样恢复。

**PRD-O 设计文档交给 spec-write。** SDD 的决策 ARD-AJ 定下 spec-write 是写 spec 的入口（SDD decision-history）。
在有 SDD spec 的仓库里，写设计文档要交给 spec-write，格式才符合 SPEC-STANDARD.md。出处：用户 2026-11-24 审阅回复。

**PRD-P 调研分两种。** 对一个东西还不了解、概念模糊时，要像爬虫一样广泛搜索。
东西已经定义得差不多时，先看已有的设计，再查具体的小问题（8f2adb13，2026-12-12）。
判断标准：自己这边有相关材料（仓库里的文档和代码、以前的会话和报告），就先读这些材料；什么都没有才广泛搜；用户明说广泛搜时以用户为准（同一会话）。

**PRD-Q investigate 一词只表示查 bug。** 它不再是调研分支的名字；在 research 里它指向查 bug 的方法（PRD-AA）。
这是同一天里后改的说法，先前说的是查 bug 另用独立 skill（8f2adb13，2026-12-12）。

**PRD-R 先自己收敛，关键处才问。** 查资料时先自己把范围缩小，这一步不用问用户。
遇到关键的是或否问题，或会明显影响后面决策的地方，必须停下来问（8f2adb13，2026-12-12）。
无人在场时不能提问，就把这个问题作为阻塞项交回，不替用户决定（用户同日批准的改动计划）。

**PRD-S 猜测只用来收窄。** 猜测或假设只用来决定下一步查什么，或给人一个提示，不能当结论。
哪些内容是假设，要写清楚（8f2adb13，2026-12-12）。

**PRD-T 调研结果放在 feature 里。** 输出放在所属 feature 或子 feature 的 `raw/research/` 下。
不另设单独的 research 目录（8f2adb13，2026-12-12）。查 bug 的报告例外，存到同一个 feature 的 `report/`（PRD-AB）。
调用方指定了位置时听调用方的；找不到所属 feature 时写到 `docs/state/research/`（ARD-T）。

**PRD-U 实现计划交给 spec-write。** 不再用 superpowers:writing-plans，实现计划一律由 spec-write 写。
superpowers 插件已于同日卸载（8f2adb13，2026-12-12）。

**PRD-V research 是唯一的调研入口。** 用户只说 research，由 skill 自己判断用哪种方法。
理由是 skill 太多，用户自己判断不过来该用哪个（8f2adb13，2026-12-12）。

**PRD-W 先判断目的。** 目的分四类：理清自己的想法（访谈）、在几个做法里选（比较方案）、找根因（查 bug）、回答一个事实问题（查资料）。
去哪里找由方法自己决定：以前的会话、仓库、公开网络，可以同时用几个（8f2adb13，2026-12-12）。
比较方案默认只给推荐和取舍；用户要设计文档时才接着写文档。“帮我写个设计文档”也归这一类（ARD-U）。
访谈和比较方案这样分：用户手上已经有两个以上候选做法，或要的是一个推荐，走比较方案；用户还没想清楚自己要什么，走访谈（agent 定，ARD-Y）。

**PRD-X 最多追问两题。** 追问前先看现有上下文：当前仓库、当前 feature、用户前面说过的话。
最多问两题，问目的用选择题；之后还不清楚，就按最可能的理解开始，并写明这个假设（8f2adb13，2026-12-12）。
对象不清楚时问的那一题也算在这两题里。目的和对象都不清楚时，先问对象；问完以后对象仍然缺，就说明缺什么，不做这个目的（agent 定，ARD-Y）。

**PRD-Y 直接开始，回复的开头说明方法。** 选定方法后直接开始，不等确认（8f2adb13，2026-12-12）。
方法确定之后的第一条回复，最上面用一行写三件事：用什么方法、依据是什么、先查了哪里（ARD-Z）。

**PRD-Z 多个目的按顺序做。** 一个请求有多个目的时，做完前一个就继续做下一个，不等确认；PRD-Y 说的那一行按顺序写出每个方法（ARD-Z）。
先找出请求里的每个目的，按依赖排顺序：后面的目的需要的东西先做。点名的方法只管它点名的那个目的（agent 定，ARD-Y）。
只在必须由用户定的关键问题上停（8f2adb13，2026-12-12）。

**PRD-AA 查 bug 是 research 的一个方法。** 它分两种模式：快速调试用于开发中的代码 bug，深入调查用于线上问题（8f2adb13，2026-12-12）。开发中的 bug 查两轮仍没有结果时也转深入调查（agent 定，ARD-W）；涉及多处代码时也转（design 的 [DSGN-Q](../design/research-design.md)）。
线上的问题一律用深入调查，哪怕只有一处报错堆栈（ARD-W）。

**PRD-AB 深入调查只出报告。** 它不直接改线上的东西，修法写进报告由用户决定；也不自动提 GitHub issue，用户要求时才提（8f2adb13，2026-12-12）。
用户看过根因以后说「修吧」或「按你的判断来」，就可以改本地代码；用户要求时才提交，不碰线上（用户 2026-12-26 定，ARD-AA）。
报告保存成文件，章节按 `report` 文档类型的八节（spec-driven-development 的 ARD-CU）；存在哪里见 design 的 [DSGN-Q](../design/research-design.md)。

**PRD-AC 查不到就停下来问。** 这一条只用于深入调查。粗略估算，花了大约 15 到 20 分钟或十美元左右，仍然没有任何信息，就停下来问，并附上已经查过的内容。
有进展但没结论时，到这个量也汇报一次；用户说一直跑时不受此限（8f2adb13，2026-12-12）。
agent 看不到花费，所以用开始时间和查询的轮数来估，大约十轮算到量；十轮这个数是 agent 提的，用户没有确认。无人在场时不提问，把查过的内容和阻塞项交回（ARD-W）。

**PRD-AD 第三方 skill。** 公开网络的探索型搜索用 last30days，它是查最近 30 天公开讨论的插件；查稳定的事实用官方文档和普通的网页搜索。academic-research-skills 只用于个人课题，工作里不用（8f2adb13，2026-12-12）。

**PRD-AE 默认当作工作课题。** 用户明说，或项目的 `AGENTS.local.md` 里标明，才算个人课题。
不为这件事追问（8f2adb13，2026-12-12）。

**PRD-AF 公开查询不带内部信息。** 发到公开网络或第三方服务的查询里，不写内部的 ID、主机名、客户数据和代码。
这条由 spec-review 提出，agent 判断后写入，用户没有逐条确认（ARD-W）。

**PRD-AG 入口要能被选中。** `research` 的描述开头写清什么时候先加载它，接着写关键触发词，包括访谈类和找根因类的；用户设置里这个 skill 要显示描述。
否则一句“research 一下 X”会被别的带描述的 skill 接走（ARD-V、ARD-AC；用户 2026-12-12 确认，会话 8f2adb13）。

## Out of Scope

拼写错误、一行改动这类小任务，以及需求已写得毫无歧义的任务，不用本 skill（SKILL.md 的 When NOT to Use 一节）。
已经在写代码时遇到 bug，走本 skill 查 bug 的方法（PRD-AA）；合并前 SKILL.md 写的是改用 `/bug`（同一节）。对话里没找到用户划这条范围的原话，出处属于 UNKNOWN。
prototype、youtube-summarize、youtube-research-pipeline 仍是独立的 skill，不并进来（ARD-O）。
值班时的分流和找先例、决策依赖图、三段式版本号，不在这次范围内（tracker 地图 cicidi/agent-job-tracker#17）。

## Resources Needed

限制：入口最多追问两题（PRD-X）；深入调查不改线上的东西（PRD-AB）。偏好：有推荐做法的就直接做，只在关键问题上问用户（PRD-R）。时间：not apply，用户没有给期限。
人力：访谈和比较方案要用户回答问题，一次一个（PRD-D）；无人值守调研不需要人（PRD-M）。
工具：Design spec 分支最后交给 spec-write 写实现计划（PRD-U，SKILL.md 的 B7 一节）。
在 SDD 仓库里，B5 还要用到 spec-write（PRD-O）。
资源：搜以前的会话要用 walter-worker 的 `ww` 命令行工具，探索型的公开搜索要用 last30days 插件。这两样没装时怎么办，见 design 的 [DSGN-S](../design/research-design.md)。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：从过去的对话和提交记录反推 research 的 PRD |
| — | 2026-11-24 | 加 PRD-M、PRD-N、PRD-O：无人值守调研、小测验、B5 交给 spec-write；子 feature 改名 find-unknowns |
| — | 2026-12-12 | 加 PRD-P 到 PRD-U：两种调研、investigate 留给查 bug、关键处才问、猜测只收窄、输出进 `raw/research/`、实现计划交给 spec-write |
| — | 2026-12-12 | 加 PRD-V 到 PRD-AE：唯一入口、先判断目的、追问上限、查 bug 并入、停止标准、第三方 skill、工作和个人课题；改 PRD-P、PRD-Q |
| — | 2026-12-12 | spec-review 后：加 PRD-AF、PRD-AG；改 PRD-T、PRD-W、PRD-Z、PRD-AA 到 PRD-AD；补两条用户故事和范围外（ARD-U、ARD-V、ARD-W） |
| — | 2026-12-12 | 复审后：PRD-AA 补开发中的 bug 何时转深入调查；PRD-AC 补轮数；PRD-AF 改正依据；Resources Needed 改正公开搜索一句 |
| — | 2026-12-13 | 合并表移到 skill-factory 的 ARD-A，这里的指向跟着改 |
| — | 2026-12-14 | PRD-T 写明查 bug 的报告存到 `report/` |
| — | 2026-12-26 | spec 目录改名为 research，开头一句跟着改（ARD-X） |
| — | 2026-12-26 | PRD-W、PRD-X、PRD-Z 各补一句分流的规则（ARD-Y） |
| — | 2026-12-26 | PRD-Y、PRD-Z：说明方法的那一行改到第一条回复的开头（ARD-Z） |
| — | 2026-12-26 | PRD-M、PRD-AB 各补一句：夹着的选择交回；用户同意后可以改本地代码（ARD-AA） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.1.2 | 2026-12-27 | Resources Needed：两样工具没装时怎么办，改成引用 design 的 DSGN-S；PRD-AB 的 DSGN-Q 加链接（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.2.0 | 2026-12-27 | PRD-AG：描述先写什么时候加载，再写触发词（ARD-AC） |
| 0.3.0 | 2026-12-27 | 订正 PRD-AA、PRD-X、Resources Needed：说法和出处、现在的实现对齐 |
| 0.4.0 | 2026-12-27 | 命令和文件夹改用现在的名字 `ww`、`~/.ww`（walter-worker 的 ARD-Q） |
| 0.5.0 | 2026-12-28 | 项目的文件改用新名字 `AGENTS.local.md` 和 `AGENTS.md`（skill-factory 的 DSGN-BV、issue #138） |
