---
feature: luma-event-scout
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-25
---

# luma-event-scout — Luma 湾区活动筛选

本篇说明 `luma-event-scout` 这个 skill 现在怎么工作。
源文件：`personal-skills/luma-event-scout/SKILL.md`，按 git 已提交的版本描述（2026-12-25 按 commit bba875c 核对）。

## Problem Statement

Luma 上湾区 AI 活动很多，质量参差，不少是小公司借活动推广产品（PRD-K）。
Luma 网页是 SPA（single-page application，单页应用，内容由浏览器里的 JavaScript 渲染）。
直接抓网页拿不到日期，而且只看一个社区的页面会漏掉很多活动（PRD-M）。

## Solution

一个 personal skill：用 Luma 网页自己调用的公开接口拉活动，按固定偏好过滤，再逐个查演讲人背景。
输出一份双清单：推荐，和强力不推荐。用户同意后，可以用 Playwright 代为报名。

## User Stories

- 作为用户，我说"scout Luma"或"find me events"，skill 自动跑完整个流程，写出清单。
- 作为用户，我回复 `+N` 或 `-N` 表示对第 N 场有兴趣或不去；回复 `+N register` 让 agent 报名。

## Implementation Decisions

skill 放在 `personal-skills/`，不在公共的 `skills/` 目录，因为标准是用户个人的（PRD-A）。
抓取用 Python 标准库 urllib 直接调接口，不需要登录或 API key（commit 24d4264）。
目录里没有单独的脚本；SKILL.md 里 Strategy 0 到 0c 的代码块按顺序拼起来就能运行。

## Design

**DSGN-A 触发与依赖。** 用户要找湾区 AI 活动时触发（frontmatter 的 triggers）。默认偏好不再每次确认（PRD-A）。
唯一声明的外部依赖是 maigret，用 `pip install maigret` 安装（PRD-E）。

**DSGN-B 地点、窗口和时段。** SF 与半岛、南湾同等优先；东湾和湾区其他城市只在演讲人特别强时才考虑（PRD-B）。
湾区以外的活动和只在线上的活动都不要；详情页也没写城市的活动留下，在卡片上写明地点未公布。
默认搜一个月内，过滤代码是 `WINDOW_DAYS = 30`；用户当次说了更短的窗口，就用用户说的（PRD-D、QUES-A）。
周末最优先，工作日下午 4 点以后其次；工作日 4 点前的活动，除非演讲人极强，否则跳过（PRD-C）。

**DSGN-C 活动类型和 hackathon。** 要讲座、炉边谈话、demo、论文讨论；不要纯社交活动和入门工作坊（PRD-G）。
其他类型（例如 meetup）看有没有实质内容的演讲，有就留下，没有就拒绝。
hackathon 和讲座用同一标准，演讲人或评委也要过硬门槛（DSGN-D），另外再加三条（PRD-L）。
奖金必须有现金或礼品卡，只给平台或 API credit 的拒绝。
主办方须是大厂，或 B 轮以上、有知名产品的 startup。现金奖金池 1K 美元以上算加分信号。

**DSGN-D 演讲人硬门槛。** 每个演讲人和主办方必须满足其中一项：牛校、大厂，或者在有真实产品的公司任 VP 以上（PRD-E）。
有一位不满足，整场就拒绝（QUES-I）。
背景检查分五步：maigret 用户名搜索、LinkedIn、GitHub、Google Scholar 或 arXiv、公司是否真实。
除 Luma 主页外查不到任何公开痕迹，或公司只有一个落地页，都直接判不通过。
通过的人要在卡片上写证据标签，例如"大厂 Google Director"。

**DSGN-E 产品分析。** 有产品演示的活动，要判断它是不是"AI 包装皮"，即只在 ChatGPT 或 Claude 的 API 外面套一层（PRD-K）。
降级信号有：能被 Claude 自定义指令或开源方案替代、用户极少、只有原型。没有公司或产品要介绍的活动，跳过这一步。
正面信号有：自有模型或数据、真实留存的用户、开源社区。SKILL.md 还列了几个过去被拒的例子。

**DSGN-F 话题、费用和文化过滤。** 话题须为中高级，分 8 类按优先级排：agent 类最高，其次是 LLM 架构、agent 记忆和 MCP（PRD-G）。
电影动画、医疗生物也在 8 类之中。这段规则在 SKILL.md 的 Topic Requirements 小节（QUES-H）。
只要免费活动（PRD-H）。标题或描述是中文的活动跳过（PRD-F）；这是否就是用户的原意，见 QUES-D。

**DSGN-G 抓取方法。** SKILL.md 记录了四种方法的演进，只有第四种管用（PRD-M）。
前三种是直接抓网页、解析页面内嵌的 `__NEXT_DATA__` JSON 和 Playwright 下拉；它们被 decision-history 的 [ARD-D](../decision-history/luma-event-scout-decision-history.md#ard-d) 否决，为什么不行，写在它取代的旧决定（ARD-E）的附录里。
第四种是调公开接口 `calendar/get-items`，按游标分页拉某个 calendar 的全部活动。
请求要带 User-Agent 和 Referer 两个请求头，否则返回 403。

**DSGN-H calendar 链式发现。** Luma 的 calendar 是组织者或社区的页面，不是话题分类（1de9cb65，2026-07-23）。
做法是从湾区最大的聚合 calendar（Bond AI）出发，收集它的活动里出现的其他 calendar id（PRD-M）。
再加上 EXTRA_CALENDARS 列表（10 个）和本机 `~/project/luma/calendars.json` 里以前找到的 calendar，全部拉取，再按活动 URL 去重。
拉到的活动又带出新的 calendar，就继续拉，直到没有新的为止（ARD-O）。某个 calendar 拉不到，不影响其他的，最后把它报出来。
抓活动详情页时，还要从 HTML 里提取新的 calendar id 并拉取（Strategy 0c）。
有湾区活动的新 calendar，运行结束时写进 `calendars.json`，供下次使用。不写回 SKILL.md，因为安装好的副本一更新，写回的内容就丢了（ARD-O）。

**DSGN-I 过滤和详情。** 接口数据按坐标和日期过滤：坐标要在湾区范围内，日期要在窗口内。没有坐标的线下活动保留，只在线上的活动不要（PRD-B、PRD-D、ARD-O）。
如果全部活动都没有坐标，说明接口又改了字段。这时停下来告诉用户，不要给一份没过滤的清单。
接口的 `start_at` 是 UTC，拉取时就换成太平洋时间，否则晚上的活动会算到第二天。顺序是 0a、0b、0c，0c 找到的新活动再过一遍 0b。
接口会给出是否免费、主办方的名字和 LinkedIn，但不给描述和演讲人，所以每个候选都要再抓详情页（Strategy 1）。接口已说收费的活动，不抓详情，直接拒绝（PRD-H）。
命中 agent、MCP、Claude Code 等关键字的活动，不管报名人数都要抓详情（Strategy 0d）。
原因是需审批的活动，接口里的报名人数显示为 0（commit e5a4b84）。
名字没命中的活动也抓详情，排在命中的之后，再用描述对一次话题。还是不符合就放弃，只在摘要里报个数（PRD-M）。

**DSGN-J 输出。** 清单写到 `~/project/luma/events-{YYYY}-{MM}.md`（PRD-I）。
每场一张卡片，用两列表格写：时间（含周几）、地点、内容、类型、演讲人和主办方背景、要做什么、报名人数（PRD-J）。
卡片后是两张汇总表：推荐（必须带演讲人证据标签）和强力不推荐（必须写具体理由）（PRD-K）。

**DSGN-K 偏好学习。** 偏好存在 `~/project/luma/preferences.json`，记喜欢和不喜欢的话题、演讲人、形式（PRD-I）。
出清单后请用户回复 `+N` 或 `-N`，记进文件；下次给相似的活动加分或减分。是否真在生效，见 QUES-F。

**DSGN-L 自动报名。** 只有用户回复 `+N register` 才报名，绝不自主报名（PRD-N）。
报名前再确认三件事：活动仍在一个月内、免费、这一场确实得到了同意。
表单数据从 `~/.person_info.md` 读，不写死在 skill 里（PRD-O）。
不认识的字段合理猜测或填 N/A，绝不留空；下拉框先按关键字匹配；条款勾选框一律勾上。
报名前的检查有一条不过，就不报名，并告诉用户是哪一条。
提交后必须看到"You're going"或待审批之类的页面，再到 Luma 的 my-events 页面确认状态；看不到就重报（PRD-P）。
没看到成功页面时也先去 my-events 查，免得重复报名；重报一次还看不到，就停下告诉用户没有报上。
示例脚本新开一个 Chromium 窗口，没有沿用用户已登录的 Chrome，见 QUES-E。

**DSGN-M 主流程。** Process 一节共 12 步：找候选、抓详情、查背景、过硬门槛、产品分析、其余过滤、分类。
然后应用偏好、写清单、请用户反馈、记录反馈（PRD-I、PRD-K）。先应用偏好再写，清单里才看得到加分和减分。
第 1 步是调接口拉活动（Strategy 0、0a），按 0b 过滤，用 0c 补上新 calendar，再过滤一次，和 DSGN-G 一致（ARD-D）。
2026-12-25 之前，这一步还写着"先抓 `luma.com/sf/ai` 分类页"，是 commit 24d4264 换方法时漏改的（QUES-B）。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 `personal-skills/luma-event-scout/SKILL.md` 和它旁边的方法文件画成（commit 98ae80f）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

### 什么时候不用

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：收到一个找活动的请求"])
  tech{"要找的是非技术活动<br/>（音乐会、派对）吗？"}
  area{"用户要找 Bay Area<br/>以外的活动吗？"}
  social{"是没有实质内容的<br/>纯社交活动吗？"}
  notFor(["结束：这种情况不用这个 skill"])
  toRouting(["转到：分流"])
  start --> tech
  tech -->|"是"| notFor
  tech -->|"否"| area
  area -->|"是"| notFor
  area -->|"否"| social
  social -->|"是"| notFor
  social -->|"否"| toRouting
```

### 分流

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：skill 被调用"])
  say{"用户说了什么？"}
  toProcess(["转到：Process 第 1 到 5 步<br/>（跑一次完整搜索，输出清单）"])
  fbEnd(["结束：记录反馈，更新偏好"])
  reEnd(["结束：重新搜索，只显示<br/>上次运行之后的活动"])
  boost(["结束：给讲者相近的活动加分"])
  toReg(["转到：Auto-Registration"])
  start --> say
  say -->|"find me AI events this month"| toProcess
  say -->|"+1, +3, -5"| fbEnd
  say -->|"what is new this week"| reEnd
  say -->|"I like SPEAKER"| boost
  say -->|"+N register（同意报名第 N 个活动）"| toReg
```

### Process 第 1 到 5 步：找活动、查讲者

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：完整搜索"])
  nextEv(["开始：下一个候选活动<br/>（来自 Process 第 8 到 12 步）"])
  p1[["1. 调 calendar 接口拉活动（Strategy 0、0a），<br/>按 Bay Area 和日期过滤（0b），用 0c 补上<br/>新 calendar，再过滤一次；<br/>不要只看已经知道的 calendar"]]
  kw{"候选活动的名字符合<br/>话题关键词吗？"}
  p2["2. 抓活动详情页，<br/>确认日期"]
  p3["3. 从详情页取出日期、时间、地点、<br/>描述和讲者"]
  p4[["4. 对每位讲者和主办人：<br/>运行 maigret USERNAME，查所有站点"]]
  li["查 LinkedIn：在知名公司的职位、<br/>职业经历"]
  liFail{"只写 AI enthusiast 或 prompt engineer，<br/>或者没有可核实的经历吗？"}
  gh["查 GitHub：有原创代码的活跃仓库，<br/>不只是 fork 或教程；<br/>看贡献图"]
  sch["查 Google Scholar 和 arXiv：<br/>有被引用的论文"]
  co["查公司：公司是真的吗？有收入吗？<br/>有融资吗？有多少用户？<br/>还是只有一个落地页？"]
  r1{"除了 Luma 个人页，<br/>网上查不到可核实的信息吗？"}
  r2{"公司网站只有一个落地页，<br/>没有产品吗？"}
  r3{"产品只是 ChatGPT 或 Claude 的<br/>一层薄包装，没有护城河吗？"}
  r4{"公司不到 5 人，而且没有<br/>知名投资人或收入吗？"}
  r5{"唯一的资历是 AI founder，之前没有<br/>做过工程或研究的职位吗？"}
  fail["FAIL"]
  gate{"5. 硬门槛，每一位都至少过一条：名校；大厂或顶尖<br/>AI 实验室；或在知名独角兽、有真实业绩的<br/>大公司任高级职位（VP 以上）？"}
  ev["PASS：把证据写在输出卡片上，例如<br/>Stanford CS PhD、Google Director、<br/>VP at a Series B company"]
  rej(["转到：Process 第 8 到 12 步<br/>（立刻 REJECT 这个活动）"])
  toProd(["转到：Process 第 6 步"])
  look["也抓活动详情页（排在命中的之后），<br/>确认日期，再看描述"]
  kw2{"描述符合 8 个偏好话题<br/>之一吗？"}
  off(["结束：放弃这个活动，<br/>只在摘要里报个数"])
  start --> p1
  paid{"接口说这场要收费吗？<br/>（free 是 false）"}
  p1 --> paid
  nextEv --> paid
  paid -->|"是"| rej
  paid -->|"否，或不知道"| kw
  kw -->|"是"| p2
  kw -->|"否"| look
  look --> kw2
  kw2 -->|"是"| p3
  kw2 -->|"否"| off
  p2 --> p3
  p3 --> p4
  p4 --> li
  li --> liFail
  liFail -->|"是"| fail
  liFail -->|"否"| gh
  gh --> sch
  sch --> co
  co --> r1
  r1 -->|"是"| fail
  r1 -->|"否"| r2
  r2 -->|"是"| fail
  r2 -->|"否"| r3
  r3 -->|"是"| fail
  r3 -->|"否"| r4
  r4 -->|"是"| fail
  r4 -->|"否"| r5
  r5 -->|"是"| fail
  r5 -->|"否"| gate
  fail --> rej
  gate -->|"是"| ev
  gate -->|"否"| rej
  ev --> toProd
```

### Process 第 6 步：产品分析

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：第 6 步，讲者门槛已通过"])
  p6["6. 产品分析：这家公司是真技术，<br/>还是 AI 套壳？看有没有护城河"]
  demo{"活动上有公司或产品<br/>要介绍或演示吗？"}
  d1{"只是 ChatGPT、Claude 或 Gemini API 的<br/>一层薄包装，没有自己的技术吗？"}
  d2{"用一条 Claude 自定义指令或开源的<br/>同类工具就能轻易替代吗？"}
  d3{"用户或业绩少到可以忽略吗？（查 SimilarWeb、<br/>社交媒体、应用商店评分）"}
  d4{"演示只是 vibe coded 的原型，<br/>没有上线到生产环境吗？"}
  d5{"只有 AI-powered 这类流行词，<br/>没有具体的技术创新吗？"}
  down["自动降级"]
  wrap{"反模式：AI 套壳产品（薄薄一层 API，<br/>没有护城河，容易被 Claude<br/>或开源替代）吗？"}
  tiny{"反模式：没有业绩的<br/>小公司吗？"}
  cred{"讲者有名校<br/>或大厂的资历吗？"}
  fine["产品小众或规模小没关系：<br/>这场活动靠讲者撑起来"]
  pos["加分信号：自有的模型、数据或基础设施；<br/>有留存的真实用户；发表过研究或有专利；<br/>解决真正难的问题；被真实采用的开源项目"]
  noRec(["转到：Process 第 8 到 12 步<br/>（不推荐）"])
  toFilters(["转到：Process 第 7 步，第 1 部分"])
  start --> p6
  p6 --> demo
  demo -->|"是"| d1
  demo -->|"否，跳过产品分析"| toFilters
  d1 -->|"是"| down
  d1 -->|"否"| d2
  d2 -->|"是"| down
  d2 -->|"否"| d3
  d3 -->|"是"| down
  d3 -->|"否"| d4
  d4 -->|"是"| down
  d4 -->|"否"| d5
  d5 -->|"是"| down
  d5 -->|"否"| pos
  down --> wrap
  wrap -->|"是"| noRec
  wrap -->|"否"| tiny
  tiny -->|"是"| cred
  tiny -->|"否"| pos
  cred -->|"是"| fine
  cred -->|"否"| noRec
  fine --> pos
  pos --> toFilters
```

### Process 第 7 步，第 1 部分：时间、地点、费用、语言

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：第 7 步，产品分析之后"])
  p7["7. 应用其余所有过滤条件<br/>（时间、费用、话题、文化）"]
  win{"活动在今天起 1 个月以内<br/>（或用户说的更短窗口内）吗？"}
  ign(["结束：忽略这个活动"])
  loc{"活动在哪里？"}
  exc{"讲者特别出色吗？"}
  notTaken(["结束：不选这个活动"])
  day{"活动在什么时候？"}
  top["最高优先级"]
  ext{"讲者非同一般吗？"}
  skip(["结束：跳过这个活动"])
  cost{"活动要收票价吗？"}
  zh{"只用中文吗？（标题或<br/>描述是中文）"}
  rej(["转到：Process 第 8 到 12 步<br/>（拒绝：只要免费的）"])
  toType(["转到：Process 第 7 步，第 2 部分"])
  away(["结束：不选湾区以外<br/>或只在线上的活动"])
  noCity["留下，卡片上写明<br/>地点未公布"]
  start --> p7
  p7 --> win
  win -->|"是"| loc
  win -->|"否"| ign
  loc -->|"San Francisco，或 Peninsula 和<br/>South Bay（同等优先）"| day
  loc -->|"East Bay（Berkeley、Oakland）<br/>或湾区其他城市"| exc
  loc -->|"湾区以外，或只在线上"| away
  loc -->|"详情页也没写城市"| noCity
  noCity --> day
  exc -->|"是"| day
  exc -->|"否"| notTaken
  day -->|"周末（周六或周日）"| top
  day -->|"工作日下午 4:00 以后"| cost
  day -->|"工作日下午 4:00 以前"| ext
  top --> cost
  ext -->|"是"| cost
  ext -->|"否"| skip
  cost -->|"是"| rej
  cost -->|"否，免费"| zh
  zh -->|"是"| skip
  zh -->|"否"| toType
```

### Process 第 7 步，第 2 部分：活动类型和话题难度

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：第 7 步继续，<br/>活动类型和话题难度"])
  type{"是哪一类活动？"}
  sub{"有实质内容的演讲吗？"}
  hk["可以接受，标准和演讲一样：话题必须<br/>高阶而且相关；讲者或评委的<br/>门槛照样适用"]
  prize{"奖池里有现金或礼品卡<br/>（Amazon、Visa）吗？"}
  host{"主办方是大厂（FAANG、OpenAI、Nvidia）<br/>或知名创业公司（Series B 以上，<br/>有知名产品）吗？"}
  two{"这家公司 2 年后还会在吗？"}
  skip(["结束：跳过这个活动"])
  bounty{"现金奖池有 1K 美元或更多吗？"}
  posSig["加分信号：能吸引认真的<br/>参赛者，适合结识人"]
  b1{"有 no experience required<br/>或 beginners welcome 这类说法吗？"}
  b2{"标题以 Introduction to<br/>或 Learn the basics of 开头吗？"}
  b3{"议程里有安装工具、<br/>hello-world 例子吗？"}
  topics["必须是高阶或中高阶。<br/>按 8 个偏好话题排序；最高的是：<br/>AI agents、autonomous workflows、<br/>deterministic agent systems"]
  rej(["转到：Process 第 8 到 12 步<br/>（拒绝）"])
  toClassify(["转到：Process 第 8 到 12 步"])
  start --> type
  type -->|"讲座、演讲、炉边谈话、<br/>演示、论文讨论"| b1
  type -->|"纯社交酒会、<br/>派对、happy hour"| sub
  type -->|"入门工作坊（Intro to、<br/>Learn Python or AI from scratch）"| rej
  type -->|"hackathon"| hk
  type -->|"其他（例如 meetup）"| sub
  sub -->|"是"| b1
  sub -->|"否"| rej
  hk --> prize
  prize -->|"是"| host
  prize -->|"否，只有平台<br/>或 API 额度"| rej
  host -->|"是"| two
  host -->|"否"| rej
  two -->|"是"| bounty
  two -->|"否"| skip
  bounty -->|"是"| posSig
  bounty -->|"否"| b1
  posSig --> b1
  b1 -->|"是"| rej
  b1 -->|"否"| b2
  b2 -->|"是"| rej
  b2 -->|"否"| b3
  b3 -->|"是"| rej
  b3 -->|"否"| topics
  topics --> toClassify
```

### Process 第 8 到 12 步：分类、写清单、收反馈

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：第 8 步，一个活动通过了<br/>或者被拒绝了"])
  p8{"8. 给每个活动分类：<br/>放进哪个清单？"}
  rec["Recommended，带上讲者的<br/>资历标签"]
  notrec["Strongly NOT Recommended，<br/>写明具体的拒绝理由"]
  more{"还有下一个候选活动吗？"}
  toNext(["转到：Process 第 1 到 5 步<br/>（下一个候选活动）"])
  p9["10. 把双清单写到<br/>~/project/luma/events-YYYY-MM.md：<br/>每个活动一张卡片，然后是 Recommended 和<br/>Strongly NOT Recommended 两张表"]
  p10["9. 读取 ~/project/luma/preferences.json，<br/>应用学到的偏好：给和喜欢过的活动相近的<br/>加分，给不喜欢的模式减分"]
  p11[/"11. 展示摘要并问：回复 +N<br/>（对第 N 个活动感兴趣）<br/>或 -N（不去第 N 个活动）"/]
  reply{"用户回复了什么？"}
  p12["12. 把反馈记到 preferences.json，<br/>并更新偏好"]
  toReg(["转到：Auto-Registration"])
  done(["结束"])
  start --> p8
  p8 -->|"通过了门槛和所有过滤条件"| rec
  p8 -->|"被拒绝"| notrec
  rec --> more
  notrec --> more
  more -->|"是"| toNext
  more -->|"否"| p10
  p10 --> p9
  p9 --> p11
  p11 --> reply
  reply -->|"+N 或 -N"| p12
  reply -->|"+N register"| toReg
  p12 --> done
```

### How to Scrape Luma：Strategy 0，抓一个 calendar

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：按 id 抓一个 calendar<br/>（方法 4，唯一能抓全的办法）"])
  req[["GET api.luma.com/calendar/get-items，带上<br/>calendar id，每页 50 条，加 User-Agent<br/>和 Referer 请求头以免 403"]]
  ent{"这一页有条目吗？"}
  add["记下每个活动：name、start、地点、坐标、<br/>是否线上、是否免费、主办方、<br/>calendar id、url、going（guest_count）"]
  cur{"响应里有 next_cursor 吗？"}
  cap{"已经抓了 20 页吗？"}
  nextPage["把 cursor 加到请求里"]
  done(["结束：返回这些活动"])
  start --> req
  req --> ent
  ent -->|"是"| add
  ent -->|"否"| done
  add --> cur
  cur -->|"是"| cap
  cur -->|"否"| done
  cap -->|"是"| done
  cap -->|"否"| nextPage
  nextPage --> req
```

### How to Scrape Luma：Strategy 0a、0b、0c 和 1

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：收集 Bay Area 的活动"])
  a1[["0a Step 1. 抓种子 calendar Bond AI<br/>（Bay Area 最大的聚合 calendar）"]]
  a2["0a Step 2. 收集 Bond AI 的活动里<br/>提到的子 calendar id"]
  a3["0a Step 3. 加上 EXTRA_CALENDARS 和本机<br/>calendars.json 里已知的 calendar"]
  a4[["0a Step 4. 抓所有 calendar；<br/>按 URL 给活动去重"]]
  newId{"抓到的 calendar 里提到了<br/>新的 calendar id 吗？"}
  inWin{"0b. 活动在今天起<br/>WINDOW_DAYS 天以内开始吗？<br/>（默认 30，用户说了更短的就用用户的）"}
  inBay{"0b. 坐标在 Bay Area 范围内，<br/>或者是没有坐标的线下活动吗？"}
  empty{"有任何一场活动带坐标吗？"}
  broken(["停止：接口又改了字段，<br/>告诉用户"])
  drop["不把这个活动放进 bay_events"]
  keep["把这个活动加进 bay_events"]
  c1[["0c（MUST）. 对 bay_events 里的每个活动：<br/>抓详情页，取出每一个 calendar id"]]
  err{"有页面抓取失败吗？"}
  pass["跳过那一页"]
  c2["去掉已经抓过的 calendar"]
  c3[["抓新发现的 calendar 的活动，同样追到底；<br/>按 URL 去重，再过一遍 0b 的过滤"]]
  s1[["Strategy 1. 对每个通过日期和 Bay Area<br/>过滤的活动：用 WebFetch 抓活动 URL，<br/>取完整描述、讲者姓名、简介和场地"]]
  c4["运行结束后（MUST）：把有湾区活动的新 calendar<br/>写进 ~/project/luma/calendars.json，<br/>以后的搜索才会带上它们"]
  done(["结束"])
  start --> a1
  a1 --> a2
  a2 --> a3
  a3 --> a4
  a4 --> newId
  newId -->|"是，继续链式发现"| a4
  newId -->|"否"| empty
  empty -->|"有"| inWin
  empty -->|"没有"| broken
  inWin -->|"是"| inBay
  inWin -->|"否"| drop
  inBay -->|"是"| keep
  inBay -->|"否"| drop
  drop --> c1
  keep --> c1
  c1 --> err
  err -->|"是"| pass
  err -->|"否"| c2
  pass --> c2
  c2 --> c3
  c3 --> s1
  s1 --> c4
  c4 --> done
```

### How to Scrape Luma：Strategy 0d，抓详情页

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：决定要不要给一个活动<br/>抓详情页"])
  match{"关键词强匹配吗？（agent、MCP、loop、<br/>memory、self-improv、multi-agent、<br/>Claude Code、Codex、tool-use）"}
  must(["结束：MUST 抓详情页，不管 guest_count<br/>是多少；0 going 不代表<br/>这个活动不好"])
  later(["结束：也抓详情页（Strategy 1），<br/>排在强匹配的活动之后"])
  start --> match
  match -->|"是"| must
  match -->|"否"| later
```

### Auto-Registration：代为报名

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：用户回复 +N register"])
  pc1{"Pre-check：活动还在<br/>1 个月以内吗？"}
  pc2{"Pre-check：活动免费吗？"}
  pc3{"Pre-check：用户明确同意了<br/>报名这一个活动吗？"}
  stop(["停止：不要报名（NEVER<br/>自作主张地自动报名）"])
  info["从 ~/.person_info.md 读个人资料<br/>（姓名、邮箱、公司、职位、GitHub、<br/>LinkedIn、电话、项目）；<br/>不要写死在脚本里"]
  run[["编写并运行 Playwright Python 脚本<br/>~/project/luma/register_event.py：<br/>打开活动页，点 Register 或<br/>Request to Join，填弹出的表单"]]
  kind{"是哪一种表单字段？"}
  f1["1. 用 ~/.person_info.md 的内容填；<br/>简历链接填 LinkedIn URL"]
  tw{"~/.person_info.md 里有<br/>Twitter 或 X 账号吗？"}
  twNA["Twitter 或 X 填 N/A"]
  sure{"2. 能从上下文<br/>合理地猜出该填什么吗？"}
  guess["填上猜的值"]
  na["填 N/A；任何字段都不要留空：<br/>空字段会让表单交不上去"]
  kwm{"3. 有关键词和某个选项对得上吗？"}
  pick["选对得上的那个选项"]
  first{"有第一个非占位的选项吗？"}
  pickFirst["选第一个非占位的选项"]
  chk["4. 条款和同意的勾选框<br/>一律勾上"]
  submit["提交表单"]
  v1{"5. 核实（MUST）：页面显示<br/>You're going、Pending approval<br/>或 Request submitted 吗？"}
  vis{"在 luma.com/events（我的活动页）上：<br/>这个活动出现了，状态是 Approved<br/>或 Pending 吗？"}
  redo["重新报名"]
  done(["结束：已报名并核实"])
  why(["停止：不报名，告诉用户<br/>是哪一条检查没过"])
  twFill["填文件里的<br/>Twitter 或 X 账号"]
  again{"已经重报过一次了吗？"}
  giveUp(["停止：告诉用户没有报上，<br/>以及页面上显示了什么"])
  start --> pc1
  pc1 -->|"是"| pc2
  pc1 -->|"否"| why
  pc2 -->|"是"| pc3
  pc2 -->|"否"| why
  pc3 -->|"是"| info
  pc3 -->|"否"| stop
  info --> run
  run --> kind
  kind -->|"个人资料"| f1
  kind -->|"不认识的字段"| sure
  kind -->|"下拉选择框"| kwm
  kind -->|"勾选框"| chk
  f1 --> tw
  tw -->|"否"| twNA
  tw -->|"是"| twFill
  twFill --> submit
  twNA --> submit
  sure -->|"是"| guess
  sure -->|"拿不准"| na
  guess --> submit
  na --> submit
  kwm -->|"是"| pick
  kwm -->|"否"| first
  first -->|"是"| pickFirst
  first -->|"否"| na
  pick --> submit
  pickFirst --> submit
  chk --> submit
  submit --> v1
  v1 -->|"是"| vis
  v1 -->|"否，先查有没有报上"| vis
  vis -->|"是"| done
  vis -->|"否，看不到"| again
  again -->|"否"| redo
  again -->|"是"| giveUp
  redo --> run
```

## Testing Decisions

抓取部分的代码有离线测试 `tests/test_luma_event_scout.py`：把 SKILL.md 里的代码块原样拼起来，对着假的接口运行。筛选和背景检查没有自动测试。
SKILL.md 末尾列了 4 个手工测试场景，例如用户说"+1, +3, -5"时要记录反馈。
实际的验收是用户拿已知的好活动链接，问 skill 有没有搜到（PRD-M）。这组链接没有存成固定的测试集。

## Out of Scope

非技术活动、湾区以外的活动、纯社交活动都不管（frontmatter 的 when_not_to_use）。
不用 Luma 官方付费 API，也不接 Luma 的 MCP server（decision-history 的 ARD-G）。

## Further Notes

需求见 [PRD](../prd/luma-event-scout-prd.md)，决策见 [decision-history](../decision-history/luma-event-scout-decision-history.md)。
EXTRA_CALENDARS 里的 MongoDB calendar 由 commit be1052f（2026-12-05）提交；提交说明里写着，它此前一直留在工作区里没有提交，这次按原样提交（QUES-G）。
`~/project/luma/docs/` 下有一份 2026-07-26 自动生成的 PRD 和决策时间线，可作旁证；它由 LLM 生成，不是用户原话。

## Alternatives Considered

直接抓网页、解析 `__NEXT_DATA__`、Playwright 下拉：都被否决，换成公开接口（ARD-D、ARD-E）。
Luma 官方 REST API：要付费订阅，而且只能查自己的 calendar，被否决（ARD-G）。
只从一个聚合 calendar 搜：会漏掉独立社区的活动，被否决（ARD-A、ARD-D）。

## Drawbacks

会离开本机的数据（SKILL.md 开头写明）：发给 Luma 的请求；讲者的名字，发给 `maigret` 搜的那些网站；报名时用户的姓名、邮箱和回答。问用户要报哪几场时，要说明这一点。

链式发现靠社交关系：如果一个独立社区没跟任何已知 calendar 交叉挂载，仍会被漏掉（1de9cb65，2026-07-23）。
公开接口没有文档，Luma 改版就可能失效。
新 calendar 只记在本机，别的机器要自己重新发现；链式发现多半能再找到（ARD-O）。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| 公开接口加了鉴权或改了格式 | 一场带坐标的活动都没有时停下来报告（DSGN-I）；SKILL.md 保留了方法演进表，可以参考 |
| 代为报名时填错信息或报错活动 | 只在用户逐场同意后报名，并要求看到成功页面（PRD-N、PRD-P） |
| 个人资料进入仓库 | 资料改放 `~/.person_info.md`（PRD-O）；但首版资料仍在 git 历史里，preferences.json 也还有资料字段，见 QUES-F |
| 背景检查要搜他人的公开信息 | SKILL.md 只要求在卡片上记职业证据标签；没写其他限制 |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 搜索窗口是一个月，还是 10 天（PRD-D）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：默认一个月，这是用户的原话（PRD-D）。过滤代码改成 `WINDOW_DAYS = 30`；用户当次说了更短的窗口，就用用户说的（DSGN-B） | cicidi | no |
| QUES-B | Process 第 1 步要不要改成先调接口（PRD-M）？ | 已定：已改（2026-12-25）：第 1 步先调接口，Anti-Patterns 里"先做大范围分类搜索"那条也改成链式发现（ARD-D、ARD-A；commit 24d4264 漏改） | cicidi | no |
| QUES-C | Strategy 1 里残留的 Playwright 下拉代码要不要删？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：删掉。ARD-D 已经决定删掉失败的方法，这段代码当时就返回 0 场；教训留在方法演进表里，代码可从 git 历史取回。对应的流程图一起删 | cicidi | no |
| QUES-D | PRD-F 说的是用中文办的活动吗？ | SKILL.md 按中文标题或描述过滤。留着：用户的原意只有用户知道，在那之前继续按标题或描述是中文来过滤 | cicidi | no |
| QUES-E | 报名要不要用用户已登录的 Chrome（PRD-N）？ | 示例脚本新开 Chromium；当晚用户选了"方案a"，即自己在有显示器的机器上跑。留着：要用户已登录的浏览器才能改和试，这里不能测 | cicidi | no |
| QUES-F | 偏好学习真的在用吗（PRD-I）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：到 2026-12-25 还没有用过：preferences.json 的反馈列表仍是空的，最后更新仍是 2026-07-10。功能保留，流程不变；文件里的资料字段是用户的数据，没有动 | cicidi | no |
| QUES-G | 工作区里未提交的 MongoDB calendar 要不要提交（PRD-M）？ | 已定：已提交：commit be1052f（2026-12-05）按原样提交 | cicidi | no |
| QUES-H | 话题规则要不要补回小节标题（PRD-G）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：补回，标题是 Topic Requirements，正文不动 | cicidi | no |
| QUES-I | 硬门槛是每一位讲者和主办方都要过，还是有一位过就行？`SKILL.md` 第 59 行 "For each speaker and host, run this checklist. Events that fail the hard gate are REJECTED."，第 61 行 "Hard gate (one must pass)"，第 66 行 "the speaker carries the event" | 已定（agent 按用户 2026-12-25「别再问我了」定）：每一位都要过。用户的原话是每个 speaker 和 host 都查，而且必须是牛校或大厂（PRD-E）。"the speaker carries the event" 只是说产品小众没关系，不免除其他人的门槛（DSGN-D） | cicidi | no |

## Reversibility

对 skill 的改动都在 git 跟踪的 SKILL.md 里，用 `git revert` 即可撤回。
清单、偏好和报名脚本在 `~/project/luma/`，那里不是 git 仓库，删了无法恢复。
已完成的报名，skill 撤不回，需要用户自己在 Luma 上取消。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：按已提交的 SKILL.md 写出 luma-event-scout 的 design，引用 PRD-A 到 PRD-P |
| — | 2026-11-24 | QUES-C 记录代码块已闭合（ARD-N） |
| — | 2026-12-25 | 新增 Flow 一节，画出每一步和每个分支；改 skill 先改 spec |
| — | 2026-12-25 | MongoDB calendar 已由 commit be1052f 提交：改 DSGN-H 的个数、Further Notes、Drawbacks，QUES-G 有答案；开头写明核对到哪个 commit |
| — | 2026-12-25 | agent-job-tracker#94：DSGN-M 和 Process 第 1 步的图改成先调接口（ARD-D），QUES-B 已答；新增 QUES-I |
| — | 2026-12-25 | agent-job-tracker#94：`SKILL.md` 的 Anti-Patterns 两处改成和正文一致：付费活动不推荐（PRD-H），"Excluded" 改叫 "Strongly NOT Recommended"（ARD-I，commit 0a50040） |
| — | 2026-12-25 | Flow 里 9 处「没有写」的分支都定了走法，QUES-A、C、F、H、I 已定，QUES-D、E 写明为什么留着；删掉 Strategy 1 里失效的 Playwright 下拉代码和它的图；DSGN-B 到 DSGN-F、DSGN-I、DSGN-L 和 `SKILL.md` 同步改。都是 agent 按用户「别再问我了」定的，不是用户逐条选的 |
| — | 2026-12-26 | DSGN-I 和 Flow：时间换成太平洋时间；0b 在 0c 之前，之后再过滤一次（skill-factory 的 ARD-O） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-27 | DSGN-H、DSGN-I、DSGN-M 和 Flow：接口的地点字段改了名，改按坐标过滤；calendar 追到底；新 calendar 存在本机；先应用偏好再写清单（ARD-O） |
| 0.2.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.2.2 | 2026-12-27 | DSGN-G：前三种方法为什么不行不再抄一遍，改成引用 ARD-E；DSGN-C 提到的硬门槛注明 DSGN-D（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.2.3 | 2026-12-27 | Open Questions：QUES-B、QUES-G 的回答前面加上「已定」，回答本身不变（SDD 的 ARD-EH：定了的问题留在表里，带标记） |
| 0.3.0 | 2026-12-27 | Drawbacks 写明哪些数据会离开本机，SKILL.md 开头也写 |
| 0.3.1 | 2026-12-28 | DSGN-G：不再直接链接已作废的 ARD-E，改成引用取代它的 ARD-D，并说明原因写在哪里 |
