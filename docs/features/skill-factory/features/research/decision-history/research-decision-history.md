---
feature: research
type: decision-history
state: draft
health: active
owner: cicidi
last_verified: 2026-12-12
---

# research — 决策记录

本篇按时间倒序记录 `research` 这个 skill 的关键决策。
需求见 [PRD](../prd/research-prd.md)，设计见 [design](../design/research-design.md)。
Claude Code 会话按 `~/.claude/history.jsonl` 里会话 id 的前八位引用。
会话 ca8d23f7 的完整对话存在本机 `~/.coworker/analytics/analytics.db` 的 messages 表。

## Decision Log

| ID | Date | Decision |
|---|---|---|
| ARD-AC | 2026-12-27 | `research` 的描述开头写「什么时候先加载它，看着简单的也算」（2026-12-28 起是第二句），触发词放在后面（agent 推荐） |
| ARD-AB | 2026-12-27 | 搜以前的会话时用主检出的文件夹名，不用 worktree 的；小测验的报告存到 `docs/state/quiz/`，题目也写在回复里，答完逐题判分（agent 推荐） |
| ARD-AA | 2026-12-26 | 线上问题：用户看过根因并同意后，可以改本地代码，不提交，不碰线上。无人在场时，夹在请求里的选择不比较，交回给用户 |
| ARD-Z | 2026-12-26 | 说明方法、依据和先查哪里的那一行，写在方法确定之后第一条回复的最上面；查资料途中不再要求 |
| ARD-Y | 2026-12-26 | 分流简化：找出每个目的；点名只管一个目的；信息不够合成一步，先问对象；访谈和比较方案按用户要推荐还是要理清想法分；五张分流图重画成两张 |
| ARD-X | 2026-12-26 | spec 目录由 find-unknowns 改名为 research，和 skill 同名 |
| ARD-W | 2026-12-12 | spec-review 提出、agent 按推荐写入的规则：无人在场是运行条件；公开查询不带内部信息；访谈深浅两档；写文件前查忽略规则；停止标准怎么估 |
| ARD-V | 2026-12-12 | `research` 的描述开头写触发词，用户设置里显示它的描述，保证请求能进到这个入口 |
| ARD-U | 2026-12-12 | 比较方案先轻后重：默认只给推荐和取舍，用户要设计文档时才写文档 |
| ARD-T | 2026-12-12 | 找不到所属 feature 时，调研结果写到 `docs/state/research/` |
| ARD-S | 2026-12-12 | 探索型的公开搜索用 last30days；academic 只用于个人课题，默认当工作课题；memory skill 不搬，只在 `SOURCES.md` 写用法 |
| ARD-R | 2026-12-12 | 入口先判断目的，来源自动选；最多追问两题；定向还是探索看自己有没有材料 |
| ARD-Q | 2026-12-12 | 发现未知、grilling、grill-with-docs 合成一个访谈方法 |
| ARD-P | 2026-12-12 | 查 bug 并进 research，一个方法两种模式；深入调查只出报告。改掉 ARD-N 里的一句 |
| ARD-O | 2026-12-12 | research 是唯一的调研入口；一个 skill 加六份方法文件，放顶层、文件名大写 |
| ARD-N | 2026-12-12 | 调研分探索型和定向型；investigate 留给查 bug；关键处才问，无人时交回阻塞项；猜测只收窄；输出进 `raw/research/`；B7 改交 spec-write |
| ARD-M | 2026-11-24 | 加无人值守调研分支（Branch C）、照原样恢复小测验（Branch D）；SDD 仓库里 B5 交给 spec-write |
| ~~ARD-L~~ | ~~2026-11-24~~ | ~~子 feature 名用 find-unknowns，不用 skill 名 research~~ 已被 [ARD-X](#ard-x) 取代 |
| ARD-A | 2026-11-04 | Design spec 分支的输出改为 `docs/features/<feature>/design/<topic>-design.md` |
| ARD-B | 2026-10-30 | SDD 的盲区发现直接用 research 和 grill-with-docs，不新建 skill |
| ~~ARD-C~~ | ~~2026-09-24~~ | ~~输出改为 `docs/features/<feature>/spec/<topic>-spec.md`~~ 已被 [ARD-A](#ard-a) 取代 |
| ARD-D | 2026-08-02 | research 作为 wayfinder 调研（investigate）接口的默认实现 |
| ARD-E | 2026-08-02 | find-my-unknown 和 brainstorming 合成两分支的 research，开头只问一个问题 |
| ARD-F | 2026-08-02 | 合并时删掉实现中、实现后两个阶段和小测验，文件从 264 行压到 147 行；小测验后由 [ARD-M](#ard-m) 恢复 |
| ARD-G | 2026-07-18 | 判定 brainstorming 和 find-my-unknown 互补：前者发散出方案，后者收敛出决策 |
| ARD-H | 2026-07-18 | 访谈做主线，贯穿每个阶段；五种技巧中的三种降为辅助工具 |
| ARD-I | 2026-07-18 | 追问深度按改错代价定，每个话题最多 2 到 3 轮 |
| ARD-J | 2026-07-18 | 命名 find-my-unknown，去掉 ai-coworker- 前缀，放进 skill 仓库 |
| ARD-K | 2026-07-18 | 把 Thariq Shihipar 讲"找出你的未知"的文章转成一个 skill |

## Evidence Appendix

<a id="ard-ac"></a>

### ARD-AC

**原因。** 描述以一串触发词开头时，小模型（Haiku 5.5）常常不加载 `research`，自己直接回答。
有一次请求是线上问题，它没有加载，就直接改了代码；ARD-AA 要求先让用户同意。

**试出来的结果。** 2026-12-27，用 Haiku 5.5 在一次性仓库里跑，只跑开头三步，数加载的次数。

| 请求 | 旧写法 | 新写法 |
|---|---|---|
| 测试失败、线上问题，写描述时用的说法 | 3/8 | 16/16 |
| 同类请求，换成没见过的说法，含中文 | 2/12 | 12/12 |
| 查资料，问法带「how many」 | 0/4 | 9/12 |
| 查资料，一句很简单的问题 | 没有测 | 0/8 |
| 选哪种方案 | 0/2 | 0/6 |
| 只改一个函数名（不该加载） | 0/4 | 0/4 |

请求属于 devil-advocate、bug、spec-review、spec-write 时没有被它接走。

**没有选的做法。** 保留旧写法，靠用户输入 `/research`。把「选方案」也写进第一句：选方案只有 1/4 加载，查资料降到 2/4。

**后来的修改。** 2026-12-28 起描述以 "Use when" 开头，「先加载它」是第二句，触发词仍在后面；重测的次数见 skill-factory 的 [ARD-Q](../../../decision-history/skill-factory-decision-history.md#ard-q)。

**Depends on:** ARD-V

<a id="ard-ab"></a>

### ARD-AB

理由：walter-worker 把一个仓库所有 worktree 的笔记都记在主检出的名字下（walter-worker 的 `src/coworker/memory/capture.py` 的 `resolve_project`，commit `d816dfd9`）。`SOURCES.md` 却要求用 worktree 的文件夹名。2026-12-27 实测：用 worktree 名搜，命令会说这个项目下没有笔记；改用主检出名就搜得到。
小测验：`QUIZ.md` 没写报告存在哪，小模型把它写到了项目外面；也没写用户答完以后做什么。
被否决的方案：不带 `--project` 搜（会混进别的项目的笔记）；报告放进所属 feature 的 `raw/`（考的常常只是一次提交，不属于哪个 feature）。
出处：定时巡检第 37 轮（2026-12-27）的测试；agent 定的，用户还没有确认。

**Depends on:** ARD-M, ARD-S

<a id="ard-aa"></a>

### ARD-AA

理由：2026-12-26 的 22 个场景测试发现两处规则没写清楚。
第一，线上问题查完后，用户说「你按你的判断来」，agent 六次都改了本地代码。而 `DEBUG.md` 写的是本地也不改、由用户决定，没写用户说了这句话算不算已经决定。
第二，无人在场的 brief 里夹着一个二选一（场景 7），测试计划只写查资料，`SKILL.md` 却要求每个目的都按表选方法，所以 agent 有几次多做了比较。
用户 2026-12-26 同意 agent 的两条建议：「两条都按建议改，重测后开 PR 合并」。
agent 补的细节，用户没有逐条确认：第一次请求里的「按你的判断来」不算同意，因为那时还没有根因；没查出根因就不改；无人在场时不改；请求只有一个选择、或点名了 compare 时仍走比较方案。
还有几条也是 agent 定的：「修吧」同样算同意，但明显在回答别的问题时不算；用户另外要求时可以提交；推荐重写时，先说明范围再问；无人在场、请求又问修还是重写时，停在根因、不改代码，因为动手修就等于替用户选了。
重测（2026-12-26）：场景 2、3、4、7、8、14、16、17、23 各跑三次，27 次都符合预期；其余场景没有用这一版重测。
被否决的方案：线上问题一律不改本地代码（用户已经授权，却还要再问一次）；无人在场时照样比较并给推荐（下游容易以为已经定了）。
出处：会话 24324874（2026-12-26）；报告 `raw/review/2026-12-26-routing-22-scenarios.md`（只在本机）；tracker cicidi/agent-job-tracker #44。

<a id="ard-z"></a>

### ARD-Z

理由：原来的规则要求 agent 读完方法文件以后，在下一次工具调用之前先说一行。2026-12-26 把 22 个场景各跑三次，方法都没有选错，但场景 8 三次都没有这一行，场景 19 只有一次有。
措辞改过两次，都撤掉了。第一次要求这一行和下一次工具调用写在同一条消息里，只跑了一次，插件名还不对，所以只作参考。第二次又在五份方法文件开头各加一条提醒，重测还是 0/3 和 1/3。
第一条回复里六次都点明了方法，缺的是依据和先查了哪里，所以把三件事都放到第一条回复的最上面。用户 2026-12-26 同意：「按建议改，重测通过后开 PR，CI 全绿后合并」。
两个目的之间的那一行（PRD-Z）也是在查资料途中说的，场景 8 跑三次只有一次有，所以一起改成在开头那一行按顺序写出每个方法。这一处是 agent 按同一个理由推的，用户没有单独确认。
改完后重测 18 个场景各三次（没有重测 10、11、12、15）：每个场景都过了门槛，场景 8 和 19 都是 3/3。应该有这一行的 53 次里，52 次都有，漏掉的一次是小测验（场景 6）。
代价：用户要等第一条回复出来，才能纠正选错的方法。
被否决的方案：保留原来的要求、继续改措辞（第二次重测没有改善）；只要求写方法名（用户看不出为什么选它）。
出处：会话 24324874（2026-12-26）；报告 `raw/review/2026-12-26-routing-22-scenarios.md`（只在本机）；tracker cicidi/agent-job-tracker #44。

### ARD-Y

理由：用户 2026-12-26 看着分流的图说「这个research 的分流 有些复杂啊」，听完 agent 的分析后说「优化一下 ,然后优化一下 图 让我更容易理解」。
用户要的是规则更合理、图更好懂。下面四条规则的具体写法是 agent 定的，用户没有逐条确认，可以改。
第一，找出请求里的每个目的，再按依赖排顺序。原来写「停在第一条符合的」，和「多个目的按顺序做」（PRD-Z）矛盾：「老是坏，修还是重写」按前一句只查根因。
第二，点名的方法只管它点名的那个目的。原来写点名后不再判断，「用 debug 查一下，再决定要不要重写」会漏掉后面的比较。
第三，目的不清楚和缺少对象合成一步：先自己找，再问，总共最多两题，两样都缺时先问对象。原来两种情况各有一套做法，没有写两题都用来问目的以后，对象仍不清楚怎么办。
第四，有两个以上候选做法，或用户要一个推荐，走比较方案；还没想清楚自己要什么，走访谈。原来靠关键词，brainstorm 归哪一边说不清。要设计文档仍走比较方案，[ARD-U](#ard-u) 不变。
图：`## Flow` 开头的五张分流图重画成两张，判断框由 20 个减到 7 个。这是用户明说要的重画，所以这一处改动超过了每次十行的限制。
agent 做了一次只读试跑（2026-12-26，十条请求，只读较早的一版 `SKILL.md`），选的方法都符合预期，也发现几处没写清楚。agent 补了五句：只问一个做法要不要做算比较；互不依赖的目的按用户说的先后做；两题按整个请求算、先问再读方法文件；问完对象仍然缺就停下；无人值守又缺对象时不读方法文件。
同一天用 devil-advocate 辩论了一轮，裁决是「改了才站得住」，于是又改了五处：wayfinder 的 brief 只有一个目的；没有候选做法时看用户要不要推荐（初稿写的是一律走访谈，和 `COMPARE.md` 自己会提方案矛盾）；要求考一考的走小测验；方法自己查的事实不算另一个目的；缺对象时只停这个目的。报告在 `raw/review/2026-12-26-devil-advocate-research-routing.md`。
改完以后拿新旧两版 `SKILL.md` 各跑一次同样的 17 条请求（每版一个 agent，只读规则不执行）：旧版有 5 条请求能从原文读出两种互相冲突的做法，新版剩 1 条（wayfinder 的 brief），随后补了一句。测试计划要求每个场景跑三次，当时还没有跑，同一天稍后才跑，见 [ARD-Z](#ard-z)。
能说的只是矛盾消除了、缺口补上了。`SKILL.md` 的 Step 1 比原来长，变简单的是图。
被否决的方案：只重画图、规则不动（图会照着有矛盾的规则画）；做法已定、只要设计文档时直接交给 spec-write（会改掉用户定的 ARD-U）。
出处：会话 24324874（2026-12-26）；tracker cicidi/agent-job-tracker #129。

<a id="ard-x"></a>

### ARD-X

理由：用户 2026-12-26 的原话是「spec 改成research 不叫find unknow」。这句话由另一个 Claude 会话（名为 Research skill 当前版本）转来，本条的作者没有直接看到。
当初不用 research，是因为它和 `docs/features/discovery-research` 撞车（[ARD-L](#ard-l)）；那个目录已经删除（[skill-factory 的 ARD-M](../../../decision-history/skill-factory-decision-history.md#ard-m)），这个理由不再成立。
代价：spec 检查仍会报 research 和 `youtube-research` 撞名，因为前一个名字的词全在后一个里面。这一对加进了 `tools/run_spec_checks.py` 的例外清单 `COLLISION_ALLOW`，是 agent 加的。
旧记录和 tracker 上写的 find-unknowns 就是现在的 research，编号没有变。

### ARD-W

理由：这几条是 spec-review 指出的缺口。用户说过有推荐的由 agent 先定，所以 agent 按审查的建议写入；用户没有逐条确认，可以改。
无人在场原来被当成一个去处，所以无人在场时要查 bug，就走不到查 bug 的方法。现在它是运行条件，调用方点名的方法直接用（DSGN-O）。
公开查询不带内部信息：审查提出，agent 判断后写入（PRD-AF）。
grilling 要求追问到底，发现未知按改错的代价限制深度，合并后两条互相矛盾，所以定成两档（DSGN-R）。
别的仓库不一定忽略输出目录，所以写之前先查（DSGN-K）。agent 看不到花费，所以停止标准按开始时间和查了几轮来估，而且只用于深入调查（PRD-AC）。
同一次审查还定了三处：线上的问题一律用深入调查（PRD-AA）；有人在场时查资料的步骤（DSGN-U）；上游的版权声明按较严的做法带上（QUES-O）。
被否决的方案：没有比较其他方案，每一条都是审查给出的唯一建议。
出处：审查报告 `raw/review/2026-12-12-spec-review-research-one-entry.md` 第 4、6、8、20、22、25、26、27、28 条。第 2、29 条是照用户已定的方向改正，不算 agent 新定。
同一天的复审后，agent 又定了四条：开发中的 bug 默认快速调试、查两轮没结果转深入调查，转过去后可以在本地修；停止标准的轮数按十轮；无人在场的快速调试可以在本地修。
还有两条：行为场景全部必须通过（三次里对两次）；深入调查的报告写之前也检查忽略规则。复审报告是 `raw/review/2026-12-12-spec-review-research-one-entry-round2.md`。
IMPL-A 的审查（2026-12-12）后 agent 又定了三条：线上的问题本地也不改代码；issue 里不带线上数据；无人在场的快速调试不提交。
**后来的修改。** “线上的问题本地也不改代码”改为：用户看过根因并同意后可以改本地代码（[ARD-AA](#ard-aa)）。
三次只读试跑（2026-12-12）后 agent 又定了两条：快速调试只在被要求时才提交（原来的 Hunt 分支默认提交）；分不清线上还是开发时，有人就问，没人按线上处理。

### ARD-V

理由：spec-review 查到 `~/.claude/settings.json` 里 `research` 只显示名字，而第三方的 deep-research 类 skill 带着完整描述和“research、研究”这些触发词。
agent 选 skill 时只看得到名字和描述，所以工作课题可能被它们接走，这正是 ARD-S 不允许的（PRD-AG）。
设置文件是用户自己的：实现时改它之前再问用户一次。
被否决的方案：只把触发词写进描述，设置不动；不处理，靠用户手动输入 `/research`。
出处：会话 8f2adb13（2026-12-12）；审查报告 `raw/review/2026-12-12-spec-review-research-one-entry.md` 第 1 条。

**后来的修改。** 触发词不再放在描述的最前面，见 [ARD-AC](#ard-ac)；设置里显示描述没有变。

### ARD-U

理由：spec-review 指出，目的叫比较方案，方法却是整条写设计文档的流程：一句“A 还是 B”会进重流程，“帮我写个设计文档”又对不上四类目的。
用户选了先轻后重（PRD-W、DSGN-T）。
被否决的方案：每次都走完整条流程，并把目的改名；拆成两个方法，写设计文档另算第五类目的。
出处：会话 8f2adb13（2026-12-12）；审查报告 `raw/review/2026-12-12-spec-review-research-one-entry.md` 第 3 条。

### ARD-T

理由：调研结果找不到所属 feature 时要有固定的去处。标准把 `docs/state/` 留给 feature 起名之前的草稿，只在本地（`SPEC-STANDARD.md` 第 9 行）。
调用方指定了位置时仍然听调用方的。没有比较其他方案：agent 只提了这一个做法，用户同意。
风险：没有装 SDD 的仓库不一定忽略 `docs/state/`，文件有被误提交的可能，所以交回时必须说出文件位置。
出处：会话 8f2adb13（2026-12-12）；tracker cicidi/agent-job-tracker #24。

### ARD-S

理由：用户说工作里不用 academic-research-skills，个人课题（例如股票）可以用；公开网络的探索型搜索用 last30days（PRD-AD）。
默认当作工作课题，这是较严的一档：判断错了也只是少用一个工具（PRD-AE）。
memory skill 不搬进来，是因为它只是 `coworker memory` 命令的包装，属于 walter-worker 仓库，那边的 README 等处还引用它。
结果是 skill 列表里暂时还有 memory，两条命令在两处各写一遍。用户原来选的是把 memory 变成方法文件，后来同意了这个做法。
被否决的方案：只用 last30days、任何情况都不用 academic（这是 agent 的推荐，用户改了）；两个都不用；这次就跨仓库删掉 memory skill。
出处：会话 8f2adb13（2026-12-12）；tracker cicidi/agent-job-tracker #25、#26。

### ARD-R

理由：用户选的是先判断目的，来源自动选（PRD-W）。目的只有四类；来源可以同时用几个，不需要用户来选。
追问最多两题，是因为用户说过大多数请求本身是清楚的，只在会改变方向时才该问（PRD-X、PRD-R）。
定向还是探索，改为看自己这边有没有相关材料。原来的标准“feature 下有没有 prd 或 design”是 agent 写的，用户没有确认过（QUES-L）。
被否决的方案：七种方法平级选一个；按关键词触发；选定方法后先等用户确认再开始。
出处：会话 8f2adb13（2026-12-12）；tracker cicidi/agent-job-tracker #18。
**后来的修改。** 两题里也算问对象的那一题，两样都缺时先问对象；不再停在第一条符合的目的（[ARD-Y](#ard-y)）。

### ARD-Q

理由：发现未知分支、grilling、grill-with-docs 三者都是通过提问把想法和计划理清，用户选择合成一个访谈方法（DSGN-R）。
这取代了 QUES-I 原来的答案“各写一套，只共用入口”。领域建模留作可选步骤，做的时候调用独立的 domain-modeling skill。
被否决的方案：三个都保留，由入口分流；只留 grilling 两个，删掉 research 里的发现未知访谈。
出处：会话 8f2adb13（2026-12-12）；tracker cicidi/agent-job-tracker #17 的 Notes。
**后来的修改。** 问多深由一条规则改成两档：只为和用户对齐的访谈问到理解一致，为 spec 做的访谈按改错的代价停（[ARD-W](#ard-w)）。

### ARD-P

理由：用户决定查 bug 也从 research 进，合成一个方法、两种模式（PRD-AA）。这改掉了 ARD-N 里“investigate 留给独立的查 bug skill”那一句。
两种模式沿用 `bug` skill 的 Hunt 分支，它本来就分快速调试和深入调查（`skills/bug/SKILL.md` 第 63 到 68 行）。
深入调查只出报告，修法写进报告由用户决定（PRD-AB）。停止标准是用户给的粗略数字，由 agent 自己估算（PRD-AC）。
用户工作电脑上还有一份查 bug 的 skill 和报告样例没有拿到；经验性的内容等它们到了再并入。
被否决的方案：查 bug 保持独立的 skill；等工作电脑上的 skill 到了再定。
出处：会话 8f2adb13（2026-12-12）；tracker cicidi/agent-job-tracker #20。
**后来的修改。** [ARD-W](#ard-w) 改了两处：线上问题一律深入调查，开发中的 bug 默认快速调试；停止标准只用于深入调查，按时间和轮数估。

### ARD-O

理由：用户说调研类的 skill 太多，自己判断不过来该用哪个，所以要求只留 research 一个入口，由它判断用哪种方法（PRD-V）。
一个 skill 加多份方法文件，是因为每次只需读选中的那一份，根文件可以保持短小；last30days 插件也是根文件加按需读的参考文件，不过它的参考文件放在 `references/` 子目录里。
方法文件放顶层、文件名大写，是因为仓库里已有 4 个 skill 和 spec-html-standard 目录这样放，而且 walter-worker 的安装脚本只复制 skill 目录顶层的文件（`setup/install.sh` 的 `deploy_skill_copy`）。
来源合成一份，这样来源的用法只写一遍（DSGN-P）。六个文件名是 agent 按推荐定的，用户同意。
被否决的方案：research 只当分流器、各 skill 保留；全部写进一个文件；放进 `methods/` 子目录；只按目的拆成五份；来源也各拆一份。
写设计文档分支留在 research，当作比较方案方法；被否决的是把它移到 SDD 流程，或者删掉。
prototype、youtube-summarize、youtube-research-pipeline 不并进来，仍是独立的 skill：用户在多选题里只选了 memory。
出处：会话 8f2adb13（2026-12-12）；tracker cicidi/agent-job-tracker #17、#19。
**后来的修改。** 比较方案改成先轻后重：默认只给推荐和取舍，用户要设计文档时才写（[ARD-U](#ard-u)）。

### ARD-N

理由：用户 2026-12-12 在讨论怎样把调研用到工作里时，逐条定下这些改动（会话 8f2adb13）。
调研分两种，是因为不了解的题目要广泛搜索，已经定义好的题目只需查具体的小问题（PRD-P）。
investigate 留给独立的查 bug skill，避免两个 skill 抢同一个触发词（PRD-Q）。
关键问题必须问人，是因为 agent 拿不确定的猜测做决定会把方向带错；猜测只用来收窄下一步的搜索（PRD-R、PRD-S）。
输出统一放进 feature 的 `raw/research/`，用户不要单独的 research 目录（PRD-T）。
B7 改交 spec-write，是因为 writing-plans 写出的计划不符合 SDD 的格式；superpowers 插件已卸载（PRD-U）。
被否决的方案：Branch C 遇到关键问题时照旧自己选一个理解继续做；保留工作目录下的 `research/<name>.md`；继续用 writing-plans。
出处：会话 8f2adb13（2026-12-12）。
**后来的修改。** “investigate 留给独立的查 bug skill”这一句已由 [ARD-P](#ard-p) 改掉：查 bug 成为 research 的一个方法。输出位置由 [ARD-T](#ard-t) 加了一条：找不到所属 feature 时写到 `docs/state/research/`。其余各句不变。

### ARD-M

理由：wayfinder 把 research 当作无人值守的子 agent 调用，要求它交回带出处的 markdown 文件（`skills/wayfinder/SKILL.md` 第 124、137、306 行；PRD-M）。
旧的 Step 0 先问用户，两条分支都要访谈，子 agent 会卡住或替用户作答（旧 design 的 QUES-A）。
小测验照 commit 9e4fb21 里 find-my-unknown 的 Quiz 一节恢复：HTML 报告含背景、思路、改动和 3 到 5 道理解题（PRD-N）。
用户用过的"/research 你来考考我"考的是刚讨论的话题，没有代码改动（d8d2da7f），所以题目对象也可以是刚讨论的话题。
B5 在有 `docs/features/spec-driven-development/` 的仓库里交给 spec-write（PRD-O）；其他仓库照旧写文件，ARD-A 的路径仍然有效。
被否决的方案：另造一个调研 skill 给 wayfinder 用；小测验重新设计成一问一答。前者违背 ARD-B 的"不新建 skill"，后者没有历史依据。
出处：用户 2026-11-24 审阅回复；commit 6086424（删除小测验）、9e4fb21（原文）。
**后来的修改。** [ARD-N](#ard-n) 改了两处：Branch C 遇到关键问题时交回阻塞项；默认输出路径改为 `raw/research/`。
**后来的修改。** 无人在场不再直接进 Branch C，改为运行条件：先判断目的，再按各方法无人在场的规则做（[ARD-W](#ard-w)）。

<a id="ard-l"></a>

### ARD-L

理由：SDD 的命名规则（[document-standard 的 DSGN-K](../../../../spec-driven-development/features/document-standard/design/document-standard-design.md)）不许新名字和已有 feature 撞车。
`research` 和已有的 `docs/features/discovery-research` 撞车（[skill catalog](../../../design/skill-factory-design-skill-catalog.md)）。
被否决的方案：沿用 skill 名做子 feature 名；`research-skill`（和已有子 feature `skill` 撞车）；给 skill 改名。skill 名保持不变，只有 spec 目录换名。
出处：用户 2026-11-24（会话 80291c19）"其他几个按照你说的修"，即采用推荐名 find-unknowns。

### ARD-A

理由：commit c127ef7 加了"五篇文档"检查，设计文档统一放 `design/` 目录（PRD-I）。
被否决的方案：沿用 `spec/` 目录。出处：commit c127ef7。讨论这次改动的会话没有找到，属于 UNKNOWN。

### ARD-B

理由：SDD 的 PRD-H 要求优先用现有工具；research 已有"发现未知"分支（PRD-K）。
被否决的方案：专门新建一个盲区发现 skill。出处：SDD decision-history 的 ARD-L。
**后来的修改。** grill-with-docs 已并入 research 的访谈方法，盲区发现只剩 research 一个入口（[ARD-Q](#ard-q)）。

### ARD-C

理由：项目把 initiative 一词改成 feature，路径随之改名（commit c2b3f22，PRD-I）。
被否决的方案：保留 `docs/<initiative>/spec/`。后来被 ARD-A 取代。

### ARD-D

理由：用户要求 wayfinder 依赖的 skill 都是可替换的接口，并说"对于ai -cowork 我有自己的research"（d8d2da7f，2026-08-02）。
被否决的方案：调研接口也用 mattpocock 原版。出处：commit 7c11a7b；`skills/wayfinder/SKILL.md` 接口表的 investigate 一行（PRD-J）。
wayfinder 把它当作不需要人参与的子 agent 来调用，和当时先问用户的做法有冲突；ARD-M 加了 Branch C 解决。
**后来的修改。** wayfinder 的这个接口已改名为 lookup，默认实现仍是 research（wayfinder 的 ARD-M）。

### ARD-E

理由：用户嫌 skill 太多，问二者相似度后答"合并"，并要求开头问清走哪条分支（8903e04e，2026-08-02；PRD-A）。
被否决的方案：两个 skill 各自独立，这是 ARD-G 当时的结论。出处：commit 6086424；parent design 合并表第 10 行。
**后来的修改。** “开头只问一个问题”已由 [ARD-R](#ard-r) 改为：由入口判断目的，最多追问两题。

### ARD-F

理由：UNKNOWN。用户说过合并时"不要原封不动保留"（PRD-B），但没有指明删哪些内容。
commit 6086424 删掉的有：四类未知的表、实现中的访谈、实现后的审查和小测验、反模式表、`source` 出处字段。
被否决的方案：保留 find-my-unknown 完整版（commit 9e4fb21 里的 264 行）。是否有意删减属于 UNKNOWN，见 design 的 QUES-C。
小测验在 2026-11-24 由 ARD-M 恢复；其余删掉的内容仍未恢复。

### ARD-G

理由：用户让 agent 对比二者"互补还是重叠"；agent 的结论是互补，"不是谁比谁好，而是前后手"（ca8d23f7，2026-07-18）。
该会话在 analytics.db 的 session_summaries 里记为用户认可这个结论。被否决的方案：二选一，只留一个。
两周后的 ARD-E 把二者合成一个 skill，但仍分成两条分支，没有推翻"互补"这个判断。

### ARD-H

理由：用户问"五选一什么意思"，随后说"每个阶段"都要用访谈方式（PRD-C）。
用户再要求"把 1 2 4 作为辅助手段加回去"（PRD-G）。第 5 种"写实现计划"变成结尾交给 writing-plans。
被否决的方案：五种技巧按情况五选一。出处：ca8d23f7（2026-07-18）。

### ARD-I

理由：用户说 backend、API、data model 要问深，LLM provider 这类不用深，问了 2 到 3 轮就换话题（PRD-F）。
"连续两次回答'你看着办'就停止访谈"这条由 agent 写入，用户没有逐条确认，见 design 的 QUES-E。
被否决的方案：所有问题同样深度。出处：ca8d23f7（2026-07-18）。

### ARD-J

理由：agent 先起名 ai-coworker-find-my-unknown，用户要求"去掉前缀"（PRD-L）。
同一会话定下：通用 skill 放 skill 仓库，和 ai-coworker 深度绑定的才放 ai-coworker 项目。
被否决的方案：留在 ai-coworker 的 `skills/` 下（最初 fable-guide 的位置）。
出处：ca8d23f7（2026-07-18）。这个 skill 首次入库在 commit 9e4fb21（2026-07-23）。那是一次 luma-event-scout 提交，顺带把这个文件带了进来。

### ARD-K

理由：用户发来文章链接，说"读这个文章，帮我转变称一个skill"（ca8d23f7，2026-07-18）。
最初叫 fable-guide，放在 ai-coworker 项目（同一会话）。被否决的方案：UNKNOWN，对话里没有讨论别的做法。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：从过去的对话和提交记录反推 research 的决策 |
| — | 2026-11-24 | 加 ARD-L（子 feature 名 find-unknowns）和 ARD-M（Branch C、Branch D、B5 交给 spec-write） |
| — | 2026-12-12 | 加 ARD-N：两种调研、investigate 留给查 bug、提问和猜测的规则、输出路径、B7 改交 spec-write |
| — | 2026-12-12 | 加 ARD-O 到 ARD-T：唯一入口和方法文件、查 bug 并入、访谈合一、先判断目的、第三方 skill 和 memory、找不到 feature 时的去处；ARD-N 加一行后来的修改 |
| — | 2026-12-12 | spec-review 后：加 ARD-U、ARD-V、ARD-W；改正 ARD-O、ARD-Q、ARD-S 里被否决的方案；ARD-B、ARD-D、ARD-E 加一行后来的修改 |
| — | 2026-12-12 | 复审后：ARD-S 行改正公开搜索一句；ARD-W 改正出处并补复审后定的几条；ARD-M、ARD-O、ARD-P、ARD-Q 各加一行后来的修改 |
| — | 2026-12-12 | IMPL-A 的审查后：ARD-W 补三条 |
| — | 2026-12-12 | 三次只读试跑后：ARD-W 补两条 |
| — | 2026-12-26 | 新增 ARD-X：spec 目录改名为 research，取代 ARD-L |
| — | 2026-12-26 | 新增 ARD-Y：分流的四条规则和两张图；ARD-R 加一行后来的修改 |
| — | 2026-12-26 | 新增 ARD-Z：说明方法的那一行写在第一条回复的最上面 |
| — | 2026-12-26 | 新增 ARD-AA：线上问题的本地修、无人在场时夹着的选择；ARD-W 加一行后来的修改 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-27 | 新增 ARD-AB：worktree 里用哪个项目名搜笔记；小测验存在哪、怎么判分 |
| 0.2.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.3.0 | 2026-12-27 | 新增 ARD-AC：描述先写什么时候加载；ARD-V 加一行后来的修改 |
| 0.3.1 | 2026-12-28 | ARD-AC 加一行后来的修改：描述以 "Use when" 开头（issue #145） |
| 0.3.2 | 2026-12-28 | ARD-AC 的摘要行：「先加载它」现在是第二句（issue #145） |
