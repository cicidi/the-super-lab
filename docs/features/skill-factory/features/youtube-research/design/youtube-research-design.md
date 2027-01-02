---
feature: youtube-research
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-11-24
---

# youtube-research — 从题目到视频稿 HTML

本篇说明 `youtube-research-pipeline` 这个 skill 现在怎么工作。
源文件：`personal-skills/youtube-research-pipeline/SKILL.md`（commit d7723a2 新建，70959e9 加图片和主题，c2b3f22 改输出目录）。
2026-11-24 修了 `ocr.py` 路径和旧 skill 名（ARD-B、ARD-C）。

## Problem Statement

用户做 YouTube 频道，每期视频都要调研、找数据、写稿、配图（PRD 的 Overview）。
2026-07-18 用户手动走了一遍这些步骤，步骤多，顺序也固定（b1cdd2d6，L1334）。
每次重做费时，而且容易漏掉出处或反方观点（PRD-B、PRD-D）。

## Solution

一个 skill 串起五个阶段：图片转文字、三路调研、汇总、反方辩论、写成一个 HTML 网页（PRD-A）。
HTML 是唯一交付物，里面有口语化的文字稿、会动的图表和配图（PRD-F）。

## User Stories

- 作为 YouTube 博主，我说"把这个题目做成视频"，skill 从调研一路做到 HTML。
- 作为 YouTube 博主，我给一个截图文件夹，skill 先 OCR 再调研。

## Implementation Decisions

本 skill 有一个 SKILL.md 和一个脚本 `embed_images.py`，后者把图嵌进成品 HTML（ARD-M）；其余全靠 agent 读文字执行。
外部脚本是 pic-to-txt 的 `ocr.py`（ARD-B）。
调研、汇总、辩论、出 HTML、审图都交给子 agent 做，主 agent 负责调度（ARD-I、ARD-E）。

## Design

**DSGN-A 五个阶段。** 顺序是：Phase 0 图片转文字、Phase 1 三路调研、Phase 1b 汇总、Phase 2 反方辩论、Phase 3+4 写 HTML、Phase 5 整理文件（PRD-A）。
题目不限；同一套流程用于任何题目（ARD-J）。

**DSGN-B Phase 0：图片转文字。** 只有用户给了图片文件夹时才跑；已有文字，或者只有一个题目，就跳过（PRD-H）。
命令是 `python3 "${CLAUDE_PLUGIN_ROOT}/pic-to-txt/ocr.py" <folder> --lang auto`（ARD-B）。
有图片读不了时，这个脚本怎么退出、留下什么，见 pic-to-txt 的 [DSGN-E](../../pic-to-txt/design/pic-to-txt-design.md)。读不了、不完整、没认出文字或不收的图，每一张都要告诉用户。
`${CLAUDE_PLUGIN_ROOT}` 是个人包的根；它没有被填上时（复制安装），改用 skill 被复制到的文件夹，例如 `~/.claude/skills/`，运行那里的 `pic-to-txt/ocr.py`（ARD-B、skill-factory 的 PRD-W）。

**DSGN-C Phase 1：三路调研。** 没有授权或并行能力时停下说明，否则同时派出三个子 agent，题目和已有材料相同，方向不同（PRD-C、ARD-I）。
A 查学术论文，B 查行业和市场数据，C 查新闻、政策和趋势；已有的调研文字也一并交给它们，作为调研的基础（PRD-L）。
SKILL.md 里点名的数据源和配图搜索词是房价题目的例子，换题目时改用同类的来源（QUES-C）。
每个数据都要附 URL 出处，而且要打开过那一页、看到那个数；只在搜索摘要里见过的不算（ARD-M）。关键图表用 Playwright 截图存到 `screenshots/`（PRD-B）。漏截的图，派回对应的 agent 补截一次；还是截不到，就留下链接，并写明没有截图。
三个 agent 的原始结果分别写到 `raw/agent-*-output.md`。

**DSGN-D Phase 1b：汇总。** 三个都做完后，第四个 agent 合并结果、去重、交叉核对出处，并标出互相矛盾的地方（PRD-B）。
产出两个文件：`research/` 下的调研文档，和列出全部出处的 `.evidence.md`。
没有出处的数据再找一次；还是没有，就不写进调研文档，只在 `.evidence.md` 里记成没有出处。

**DSGN-E Phase 2：反方辩论。** 另派一个 agent 扮演反方，逐条反驳主要结论（PRD-D）。
它要问：数据是不是挑过的、方法有没有问题、怀疑者会怎么说，并上网找反例。反例的数字和调研的数字遵守同一条规则：打开过出处才算（DSGN-C）。
哪个论断找不到外部反例，就按数据的局限写一条反方意见，并写明没有找到外部证据。
记录写到 `raw/advocate-discussion/`（ARD-H）。

**DSGN-F Phase 3+4：文字稿。** 一个 agent 把调研和辩论写成一个 HTML（PRD-F、ARD-H）。
语气像跟朋友聊天，长度约 2500 到 5000 词，读完 10 到 20 分钟（PRD-E）。
结构是：开场钩子、背景、主要发现、反方观点、结论、出处；每个数字旁边都标出处。

**DSGN-G 配图和审图。** 每个主要段落找一张真实照片当配图，不用插画或 logo（PRD-J、ARD-F）。
用 Playwright 打开单张图片的地址，只截 `img` 元素，存为 `screenshots/video-<段落名>.png` 并记下出处。
截完后由主 agent 另派一个子 agent 逐张审核，截图的 agent 不审自己的图。审核问四件事：切不切题、够不够具体、可不可信、能不能当视频画面。四问有一问不过就是不合格，要换关键词重找；不合格的图不放进 HTML（PRD-K、ARD-E、QUES-E）。
每个主要段落一张，全文至少 5 张（QUES-D）。每段最多搜 3 次；还是不够就用现有的图，交付时告诉用户哪些段落没有图。

**DSGN-H 图表。** agent 看数据的形状选图表：时间序列用折线图，排名用柱状图，占比用环形图，地区数据用带色条的表格（PRD-A、ARD-J）。对不上任何一种形状的数据用普通表格，不硬套图表。
图表一律用 Chart.js，并带 1 秒的入场动画（PRD-F）。

**DSGN-I 主题。** 默认用 scatterbrain 主题：暖色纸张底、软木板背景、便利贴样式的段落、拍立得样式的截图（PRD-I、ARD-G）。
SKILL.md 列出了配色表和四种 Google 字体，其中一种用于中文标题。

**DSGN-J Phase 5：整理文件。** 所有产物从 Phase 1 起就放在 `docs/features/<topic>/` 下，HTML 存为 `prd/presentation.html`（PRD-F、PRD-G、ARD-D）。
可以编辑的那份是 `raw/presentation.html`，`embed_images.py` 从它生成 `prd/` 里的成品；有图找不到时，脚本会指出是哪一张，并且不写成品（ARD-M）。
文件位置以 SKILL.md 的 Phase 5 目录树为准，它在 SPEC-STANDARD.md 之外多出几个文件夹（QUES-B、ARD-C）。最后在 INDEX.md 里加一条。
放错的文件移到目录树里规定的位置；那里已经有别的文件时，两个都不动，把路径告诉用户。

**DSGN-K 质量门。** 三个调研 agent 必须并行，全部完成后才汇总（PRD-C）。
成品要在浏览器里打开过，断图、图表数和手机宽度都由页面自己报出来。Playwright 不开 `file://`，所以要先在本机起一个网页服务（ARD-M）。
每个数据必须有出处；每个主要结论至少有一条反方意见；HTML 必须有效、手机上能读，文字稿要读出声来检查是否口语（PRD-B、PRD-D、PRD-E）。
哪一项不过就改哪一项再查；同一项改过 3 次还不过，就停下告诉用户，不说已经完成。
完成条件缺一项时，只补缺的那一项；补过一次还缺，也停下告诉用户。

**DSGN-L 名字。** skill 名是 `youtube-research-pipeline`，spec 所在的子 feature 名是 `youtube-research`（ARD-A）。
两个名字不同，是因为 skill 名里的 `pipeline` 和 SDD 的 `pipeline` 子 feature 冲突（document-standard 的 [DSGN-K](../../../../spec-driven-development/features/document-standard/design/document-standard-design.md#dsgn-k--名字撞车时怎么处理) 命名规则）。
skill 名没有改，已安装的副本和触发词都不受影响。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 `personal-skills/youtube-research-pipeline/SKILL.md` 和它旁边的方法文件画成（commit 98ae80f，2026-12-25 又按 `3e291d5` 核对）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

### Phase 0：图片转文字

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：用户给出一个题目<br/>或一个图片文件夹"])
  imgs{"用户有没有给图片文件夹<br/>（截图、扫描的幻灯片）？"}
  inst{"CLAUDE_PLUGIN_ROOT 这个变量<br/>被 Claude Code 填上了吗？"}
  ocrInst[["运行 CLAUDE_PLUGIN_ROOT 下<br/>pic-to-txt/ocr.py，<br/>对 FOLDER 加 --lang auto"]]
  ocrRepo[["用安装路径解析出的个人包根下的<br/>pic-to-txt/ocr.py"]]
  first["Phase 0 必须（MUST）在 Phase 1 之前完成"]
  txt{"是否已经有文字<br/>（调研文档、笔记）？"}
  skip["整个 Phase 0 跳过"]
  toP1(["转到：Phase 1"])
  bare["只有题目：Phase 0 也跳过，<br/>从题目直接开始调研"]
  start --> imgs
  imgs -->|"是"| inst
  imgs -->|"否"| txt
  inst -->|"是"| ocrInst
  inst -->|"否（复制安装）"| ocrRepo
  ocrInst --> first
  ocrRepo --> first
  first --> toP1
  txt -->|"是"| skip
  txt -->|"否，只有题目"| bare
  skip --> toP1
  bare --> toP1
```

### Phase 1：深度调研

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Phase 1"])
  launch["同时派出 3 个 agent，不是一个接一个；<br/>每个拿到相同的题目和已有的调研材料，<br/>但看的方向不同"]
  rules["3 个 agent 都必须（MUST）：每个数据都附<br/>打开过的 URL 出处，用 Playwright MCP 给关键图表<br/>截图，交回有结构的发现"]
  agA["Agent A，学术和研究论文：搜索，<br/>找 2024 到 2026 年的论文，记录要点，<br/>截图存到 screenshots/；<br/>写 raw/agent-academic-output.md"]
  agB["Agent B，行业和市场数据：搜索，<br/>找统计数字和预测，记录要点，<br/>截图存到 screenshots/；<br/>写 raw/agent-industry-output.md"]
  agC["Agent C，新闻、政策和趋势：搜索，<br/>找最近的事件和案例，记录要点，<br/>截图存到 screenshots/；<br/>写 raw/agent-news-output.md"]
  allDone{"3 个 agent 都做完了吗？"}
  waitAll["等 3 个 agent 都做完，<br/>再开始汇总"]
  shots{"关键的数据图表是否都截了图，<br/>而不只是给了链接？"}
  toP1b(["转到：Phase 1b"])
  retake["派回对应的 agent 补截一次；<br/>还是截不到，就留链接，<br/>并写明没有截图"]
  start --> ready{"有授权和所需的派工能力吗？"}
  ready -->|否| halt(["停下说明"])
  ready -->|是| launch
  launch --> rules
  rules --> agA
  rules --> agB
  rules --> agC
  agA --> allDone
  agB --> allDone
  agC --> allDone
  allDone -->|"否"| waitAll
  waitAll --> allDone
  allDone -->|"是"| shots
  shots -->|"是"| toP1b
  shots -->|"否"| retake
  retake --> toP1b
```

### Phase 1b：汇总调研

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Phase 1b，<br/>3 个 agent 都已做完"])
  run["运行第 4 个 agent"]
  b1["1. 读全部 3 份原始结果"]
  b2["2. 合并发现<br/>（重复的数据只留一份）"]
  b3["3. 交叉核对出处"]
  same{"是否有两个 agent 找到了同一个数字？"}
  higher["这个数字的可信度更高"]
  b4["4. 标出各出处之间互相矛盾的地方"]
  b5["5. 写 research/DATE-TOPIC-research.md<br/>（干净、有结构的调研文档）和<br/>research/DATE-TOPIC-research.evidence.md<br/>（全部出处 URL，带注解）"]
  cited{"调研里的每个数据<br/>是否都有出处 URL？"}
  toP2(["转到：Phase 2"])
  nosrc["再找一次出处；还是没有，<br/>就从调研文档里拿掉这个数据，<br/>在 evidence 文件里记成没有出处"]
  start --> run
  run --> b1
  b1 --> b2
  b2 --> b3
  b3 --> same
  same -->|"是"| higher
  same -->|"否"| b4
  higher --> b4
  b4 --> b5
  b5 --> cited
  cited -->|"是"| toP2
  cited -->|"否"| nosrc
  nosrc --> toP2
```

### Phase 2：反方辩论

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Phase 2"])
  launch["派出一个 agent，给它 devil's advocate<br/>（反方）的指令；不要跳过这场辩论"]
  d1["1. 读合并后的调研文档"]
  d2["2. 对每个主要论断或结论试着反驳：<br/>数据是不是挑过的？方法上的假设可疑吗？<br/>怀疑者会怎么说？有没有别的解释？"]
  d3["3. 找具体的反面证据<br/>（上网搜索相反的观点）；<br/>数字也要打开过出处"]
  counter{"每个主要论断是否至少<br/>有一条反方意见？"}
  d4["4. 写 raw/advocate-discussion/<br/>DATE-advocate-debate.md"]
  toP34(["转到：Phase 3+4"])
  limit["给缺的论断按数据的局限<br/>写一条反方意见，并写明<br/>没有找到外部证据"]
  start --> ready{"有授权和所需的派工能力吗？"}
  ready -->|否| halt(["停下说明"])
  ready -->|是| launch
  launch --> d1
  d1 --> d2
  d2 --> d3
  d3 --> counter
  counter -->|"是"| d4
  counter -->|"否"| limit
  limit --> d4
  d4 --> toP34
```

### Phase 3+4：制作 HTML

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Phase 3+4"])
  launch["派出一个 agent 制作最终的 HTML"]
  tone["用聊天、口语的语气写（像讲给朋友听）；<br/>把原始调研重写一遍，<br/>不要直接拿它当正文"]
  len["阅读时间 10 到 20 分钟<br/>（大约 2500 到 5000 词）"]
  struct["结构：开场钩子、背景、主要发现<br/>（带数据和图）、反方观点、结论、出处"]
  jargon{"学术术语是否用<br/>平常的话解释了？"}
  keep["这个术语可以用"]
  drop["不用学术术语"]
  cite["每个数据都有看得见的出处标注<br/>（小字或上标）"]
  inHtml["文字稿就放在 HTML 里面：不要另外<br/>生成分开的 HTML 文件和文字稿文件"]
  toImg(["转到：Phase 3+4 找配图"])
  start --> ready{"有授权和所需的派工能力吗？"}
  ready -->|否| halt(["停下说明"])
  ready -->|是| launch
  launch --> tone
  tone --> len
  len --> struct
  struct --> jargon
  jargon -->|"是"| keep
  jargon -->|"否"| drop
  keep --> cite
  drop --> cite
  cite --> inHtml
  inHtml --> toImg
```

### Phase 3+4：找配图

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Phase 3+4 找配图"])
  each["给文章的每个主要段落找一张配图：<br/>有感染力的真实照片，<br/>不是插画，也不是 logo"]
  i1["1. 用 WebSearch 搜图片<br/>（从示例的搜索词开始）"]
  i2[["2. 对找到的每张图片用 Playwright：<br/>打开这一张图片自己的 URL，<br/>再只截图片元素"]]
  i3["3. 存为<br/>screenshots/video-SECTION-NAME.png"]
  i4["4. 记下出处 URL，用来署名"]
  i5["5. 作为相框嵌进 HTML，<br/>出处写在图注里"]
  more{"还有下一个主要段落吗？"}
  toGate(["转到：Phase 3+4 审图关"])
  start --> each
  each --> i1
  i1 --> i2
  i2 --> i3
  i3 --> i4
  i4 --> i5
  i5 --> more
  more -->|"是"| i1
  more -->|"否"| toGate
```

### Phase 3+4：审图关

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Phase 3+4 审图关<br/>（截完图之后必须运行，MUST）"])
  launch["主 agent 另派一个 subagent（不是截图的那个），<br/>审查全部（ALL）截下来的图片是否切题"]
  r1["1. 这张图是否用画面表达了<br/>它那一段的核心意思？"]
  r2["2. 这张图够具体吗？"]
  generic{"它是一张通用的图库照片吗？"}
  exists{"这个题目有没有<br/>更具体的图片？"}
  genOk["这张通用图库照片可以接受"]
  genNo["这张通用图库照片<br/>不可以接受"]
  r3["3. 这张图可信吗？不要用 AI 生成的<br/>或明显摆拍的照片"]
  r4["4. 它能当 YouTube 视频的 b-roll 吗？<br/>（画面有看头，文字不多）"]
  verdict{"对这张图交回的是什么？"}
  fail["建议一个别的搜索词，<br/>然后重新截图"]
  more{"还有下一张图要审吗？"}
  min{"是否每个主要段落都有一张通过的图，<br/>而且全文至少 5 张？"}
  toChart(["转到：Phase 3+4 选图表"])
  tries{"这一段已经搜过 3 次图了吗？"}
  noPic["这一段不放图，记下段落名"]
  left{"还有没搜满 3 次的段落吗？"}
  toFind(["转到：Phase 3+4 找配图<br/>（只找这些段落）"])
  tell["用现有的图继续；交付时告诉用户<br/>哪些段落没有图、全文有几张"]
  start --> ready{"有授权和所需的派工能力吗？"}
  ready -->|否| halt(["停下说明"])
  ready -->|是| launch
  launch --> r1
  r1 --> r2
  r2 --> generic
  generic -->|"是"| exists
  generic -->|"否"| r3
  exists -->|"否"| genOk
  exists -->|"是"| genNo
  genOk --> r3
  genNo --> r3
  r3 --> r4
  r4 --> verdict
  verdict -->|"四问都过：<br/>PASS 和理由"| more
  verdict -->|"有一问不过：<br/>FAIL 和理由"| tries
  tries -->|"否"| fail
  tries -->|"是"| noPic
  noPic --> more
  fail --> r1
  more -->|"是"| r1
  more -->|"否"| min
  min -->|"是"| toChart
  min -->|"否"| left
  left -->|"是"| toFind
  left -->|"否"| tell
  tell --> toChart
```

### Phase 3+4：选图表

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Phase 3+4 选图表"])
  exam["查看调研数据；由 agent 自己选图表，<br/>不要把图表类型写死"]
  shape{"数据是什么形状？"}
  line["line chart（折线图）：随时间的趋势"]
  bar["bar chart（柱状图）：比较大小"]
  dough["doughnut 或 polarArea chart<br/>（环形图或极区图）：构成"]
  grouped["grouped bar chart（分组柱状图）：<br/>并排比较"]
  horiz["horizontal bar chart（横向柱状图）：<br/>容易读"]
  table["带色条的格式化表格"]
  anim["所有图表都用 Chart.js，并带动画<br/>（duration 1000 毫秒，<br/>easing easeOutQuart）"]
  toDesign(["转到：Phase 3+4 设计系统和输出"])
  plain["普通表格，不硬套图表"]
  start --> exam
  exam --> shape
  shape -->|"时间序列<br/>（日期和数值）"| line
  shape -->|"分类排名"| bar
  shape -->|"加起来等于 100<br/>的百分比"| dough
  shape -->|"多组数据<br/>的比较"| grouped
  shape -->|"大的单个数值<br/>的比较"| horiz
  shape -->|"地区数据<br/>（MSA、州）"| table
  shape -->|"其他"| plain
  line --> anim
  bar --> anim
  dough --> anim
  grouped --> anim
  horiz --> anim
  anim --> toDesign
  table --> toDesign
  plain --> toDesign
```

### Phase 3+4：设计系统和输出

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Phase 3+4 设计系统和输出"])
  theme["用 Scatterbrain 设计系统（默认）：<br/>配色表、字体、软木板背景、<br/>便利贴组件"]
  fonts["加上必需的 Google Fonts 链接：Shrikhand、<br/>Zilla Slab、Caveat、ZCOOL KuaiLe"]
  labels["所有 Chart.js 图表的标签<br/>都用 Zilla Slab 字体"]
  out["写出 raw/presentation.html"]
  emb[["embed_images.py：把图嵌进去，<br/>生成 prd/presentation.html"]]
  serve["在本机起一个网页服务，<br/>用 Playwright 打开成品"]
  valid{"HTML 是否有效<br/>（没有坏标签，没有断图）？"}
  chartjs{"HTML 是否用 Chart.js<br/>做数据动画？"}
  spoken{"文字稿是不是口语？<br/>（读出声来检查）"}
  mobile{"HTML 在手机上能读吗<br/>（响应式 CSS）？"}
  dark["有更好（Nice to have）：<br/>加上深色模式的 CSS 偏好设置"]
  toP5(["转到：Phase 5"])
  tries{"同一项已经改过 3 次<br/>还是不过吗？"}
  fix["改 raw/presentation.html 里<br/>不过的那一项，再从头检查"]
  stop(["停止：告诉用户哪一项不过，<br/>不说已经完成"])
  start --> theme
  theme --> fonts
  fonts --> labels
  labels --> out
  out --> emb
  emb --> serve
  serve --> valid
  valid -->|"是"| chartjs
  valid -->|"否"| tries
  chartjs -->|"是"| spoken
  chartjs -->|"否，但有能画的数据"| tries
  chartjs -->|"否，没有能画的数据<br/>（交付时告诉用户）"| spoken
  spoken -->|"是"| mobile
  spoken -->|"否"| tries
  mobile -->|"是"| dark
  mobile -->|"否"| tries
  tries -->|"否"| fix
  tries -->|"是"| stop
  fix --> emb
  dark --> toP5
```

### Phase 5：整理产出

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Phase 5"])
  idx["在 INDEX.md 里新建一条"]
  tree["确保所有文件都按 docs/features/TOPIC<br/>下的结构放：raw/、research/、<br/>prd/presentation.html、screenshots/"]
  ocr{"用过 OCR 吗？"}
  slides["slides/ 放原始图片；<br/>_raw_ocr_output.txt 放 OCR 的原始输出"]
  paths{"所有文件是否都在<br/>上面目录树的位置？"}
  x1{"1. prd/presentation.html<br/>是否存在，并且有效？"}
  x2{"2. 所有调研文档是否<br/>都连同出处存好了？"}
  x3{"3. 反方辩论是否有记录？"}
  x4{"4. INDEX.md 是否已经<br/>写进全部产出？"}
  done(["结束：整条流水线完成"])
  clash{"该放的位置上<br/>已经有别的文件吗？"}
  mv["把放错的文件移过去"]
  both["两个文件都不动，<br/>把两个路径告诉用户"]
  missed{"缺的这一项<br/>已经补过一次了吗？"}
  patch["回到产出它的那个 Phase，<br/>只补缺的这一项"]
  stop(["停止：告诉用户缺哪一项，<br/>不说已经完成"])
  start --> idx
  idx --> tree
  tree --> ocr
  ocr -->|"是"| slides
  ocr -->|"否"| paths
  slides --> paths
  paths -->|"是"| x1
  paths -->|"否"| clash
  clash -->|"否"| mv
  clash -->|"是"| both
  mv --> x1
  both --> x1
  x1 -->|"是"| x2
  x1 -->|"否"| missed
  x2 -->|"是"| x3
  x2 -->|"否"| missed
  x3 -->|"是"| x4
  x3 -->|"否"| missed
  x4 -->|"是"| done
  x4 -->|"否"| missed
  missed -->|"否"| patch
  missed -->|"是"| stop
  patch --> x1
```

## Testing Decisions

`embed_images.py` 有自动测试（`tests/test_embed_images.py`）。流程本身没有自动测试或评测集；2026-12-27 用小模型真做了一期（ARD-M）。
首次真实运行就是创建它的那次：2026-07-18 用"The impact of AI on home prices"跑通（b1cdd2d6）。
opencode 的 skill 使用计数里记了 1 次使用，最后一次在 2026-07-23（`~/.local/share/opencode/opencode.db`，会话 ses_043c755b 读到的计数文件）。
那次用在哪个题目、效果如何，属于 UNKNOWN。

## Out of Scope

不要视频稿的调研、只做 OCR、改已有稿子、没有数据可画的题目，都不用本 skill（SKILL.md 的 When NOT to Use 一节）。
和 youtube-summarize 合成 `/youtube` 已推迟（youtube-summarize 的 ARD-A）。

## Further Notes

需求见 [PRD](../prd/youtube-research-prd.md)，决策见 [decision-history](../decision-history/youtube-research-decision-history.md)。
本 skill 在 skill-factory 里的位置见 [skill catalog](../../../design/skill-factory-design-skill-catalog.md)。
OCR 的细节见 [pic-to-txt design](../../pic-to-txt/design/pic-to-txt-design.md)。

## Alternatives Considered

一个 agent 串行调研：被否决，改为三个子 agent 并行再汇总（ARD-I）。
按题目写死图表：被否决，改为按数据形状选（ARD-J）。
文字稿和 HTML 分开：被否决，文字稿嵌在 HTML 里（ARD-H）。
写死 skill 仓库里的 `ocr.py` 路径：被否决，现在的写法见 DSGN-B（ARD-B、skill-factory 的 PRD-W）。

## Drawbacks

会离开本机的数据（SKILL.md 开头写明）：搜索用的词和打开网页的请求。材料里的私人名字、数字和原文不给 agent 拿去搜；材料保密时，Phase 1 之前先问用户。

图已经嵌在 HTML 里，但 Chart.js 和字体从网上加载，离线打开时图表和字体会缺失（DSGN-H、DSGN-I）。
图片取自网上搜索，版权只靠记下出处，没有检查授权（DSGN-G）。
SKILL.md 里的配图关键词表是房价题目的例子，换题目时 agent 需要自己改写（DSGN-G）。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| 复制安装时变量没有被填上，第 0 步找不到 `ocr.py` | SKILL.md 写明改用 skill 被复制到的文件夹，例如 `~/.claude/skills/`（DSGN-B） |
| 三个调研 agent 引用了过时或错误的数据 | 汇总时交叉核对出处，反方辩论再挑一遍（DSGN-D、DSGN-E） |
| 搜到的图和段落意思不符 | 另派子 agent 审图，不合格就重找（DSGN-G） |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 用户点名用 superpowers:brainstorming 补充已有调研（PRD-L），要不要在流程里加这一步？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不加。用户点名它是为了当次补充已有调研；把已有材料交给三个调研 agent 已经做到这一点（PRD-L）。流程不变 | cicidi | no |
| QUES-B | `docs/features/<topic>/` 下的 `research/`、`screenshots/`、`prd/presentation.html` 是否符合 SPEC-STANDARD.md？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：核对过，不完全符合：SPEC-STANDARD.md 没有 `research/`、`screenshots/`，`prd/` 也不放 HTML。目录不改，因为 HTML 放 `prd/` 是用户说的（PRD-F）；质量门改成以 Phase 5 的目录树为准（DSGN-J） | cicidi | no |
| QUES-C | 三路调研的数据源（Moody's、Zillow、FHFA 等）偏房产，换题目时要不要改成通用写法？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：改成通用写法。房产来源保留作例子，SKILL.md 加一句：换题目时用同类的来源和搜索词（DSGN-C） | cicidi | no |
| QUES-D | 配图的下限是 5 张还是 7 张？`SKILL.md` 第 230 行 "**Minimum images:** At least 5-7 supporting images"，一个范围当不了下限 | 已定（agent 按用户 2026-12-25「别再问我了」定）：每个主要段落一张（PRD-J、ARD-F），全文至少 5 张。取原来那个范围的下限（DSGN-G） | cicidi | no |
| QUES-E | 审图的四个问题，哪些答案算 FAIL？`SKILL.md` 第 217 到 224 行列了四问，第 226 行只说 "For each image, return: PASS / FAIL + reason" | 已定（agent 按用户 2026-12-25「别再问我了」定）：四问有一问不过就 FAIL。DSGN-G 本来就把四问都列为审核标准。每段最多搜 3 次，免得一直换图 | cicidi | no |

## Reversibility

所有改动都落在 git 跟踪的 `personal-skills/youtube-research-pipeline/SKILL.md`，用 `git revert` 即可撤回。
已安装的副本要更新安装才同步（skill-factory 的 [DSGN-AA](../../../design/skill-factory-design-verify-upgrade.md)）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：按 SKILL.md 写出 youtube-research 的 design，含 ARD-B、ARD-C 的修复 |
| — | 2026-12-25 | 回退一节：副本靠更新安装同步，不再是重跑 `install.sh`（walter-worker 的 install-and-uninstall） |
| — | 2026-12-25 | 新增 Flow 一节，画出每一步和每个分支；改 skill 先改 spec |
| — | 2026-12-25 | Flow 一节按新的 SKILL.md 重画：Phase 0 的 ocr.py 从 plugin 的文件夹里运行 |
| — | 2026-12-25 | agent-job-tracker#94：新增 QUES-D（配图下限）和 QUES-E（审图的 FAIL 条件）；skill 没有改 |
| — | 2026-12-25 | Flow 里 15 处「没有写」的分支都定了走法，QUES-A 到 QUES-E 已定；DSGN-B 到 DSGN-H、DSGN-J、DSGN-K 和 `SKILL.md` 同步改。都是 agent 按用户「别再问我了」定的，不是用户逐条选的 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-26 | 第 0 步：`ocr.py` 的 exit code 1 是什么意思，哪些图要告诉用户 |
| 0.3.0 | 2026-12-27 | 出处要打开过；成品嵌图并在浏览器里检查；审图的不是截图的 agent；三张图同步（ARD-M） |
| 0.3.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.3.2 | 2026-12-27 | DSGN-B、Alternatives 和风险表里 `ocr.py` 的备用位置改成 skill 被复制到的文件夹，和 Flow、`SKILL.md` 一致 |
| 0.3.3 | 2026-12-27 | 回退一节：副本怎么同步只留一句，规则引用 skill-factory 的 DSGN-AA（SDD 的 ARD-EF） |
| 0.3.4 | 2026-12-27 | DSGN-B 里 `ocr.py` 读不了图时的行为改成引用 pic-to-txt 的 DSGN-E；Alternatives 里的路径写法引用 DSGN-B；DSGN-L 的 document-standard DSGN-K 带上链接（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.4.0 | 2026-12-27 | Drawbacks 写明哪些数据会离开本机，SKILL.md 开头也写 |
