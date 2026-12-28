---
feature: create-video-workflow
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-11-24
---

# create-video-workflow — 研究文档变内容

本篇说明 `create-video-workflow` 这个 skill 现在怎么工作。
源文件：`personal-skills/create-video-workflow/SKILL.md`（commit c4159a9 加入）。加入时与 hackathon-video-gen 仓库 commit 8a9bc62 的版本完全相同，现在两份内容已经不同（DSGN-J）。
下文把 hackathon-video-gen 简称 hvg。

## Problem Statement

旧版只能把一个想法做成 30 到 60 秒的竖屏短视频，写死了 2 个模板和 6 个场景（decision-history 的 ARD-G）。
用户做完研究后，想按听众和传播渠道，把文档变成演示、视频或网站（PRD-A、PRD-B）。

## Solution

一个 8 段的流水线，编号 Phase 0 到 Phase 7，中间有 4 个检查点（checkpoint，必须停下等用户说 continue 的地方）。
阶段对应软件工程：Phase 0-2 是需求和设计，3 是 spec，4 是实施，5 是 build，6 是验收，7 是发布（PRD-H）。

## User Stories

- 作为创作者，我说"把这篇论文做成 YouTube 视频"，走完整流程，最后上传（SKILL.md 的 Standard 例子）。
- 作为工程师，我说"把会议记录做成团队幻灯片"，走轻量流程，听众 agent 只读幻灯片（Lite 例子）。
- 作为产品负责人，我要一个发布视频、一个落地页和内部文档，三个渠道分别验收、分别发布（Full 例子）。

## Implementation Decisions

skill 目录下只有 SKILL.md 一个文件，本身不带脚本。生成视频和图片要调用 hvg 仓库 `scripts/` 下的 Python 脚本（ARD-H、ARD-O）。
所有中间文件都写在 video-gen-initiative 仓库的 `projects/<name>/` 下，一个内容项目一个目录（ARD-K、ARD-O）。
hvg 脚本用自己所在目录的上一级来拼 `projects/` 路径，所以跑脚本时要用一个单独的运行文件夹：把 hvg 的脚本目录复制进去，补上脚本里没有定义的名字 `recipes`（ARD-R），再把 `projects` 和 `.env` 链接进去（QUES-G）。
第一次建这个文件夹之前先问用户；两个仓库都不改。
skill 声明了两个依赖。Phase 4 生成文档时，用 `spec-write` 决定路径和文件名（PRD-G、ARD-Q）。
Phase 1 遇到音频时，用 `transcribe-audio` 转文字（ARD-P）。

## Design

**DSGN-A Phase 0 渠道与听众。** 先问用户内容发到哪里：YouTube、抖音或公众号、公司内部文档、会议演讲、GitHub demo、网站，或多个渠道（PRD-C）。
再为每个渠道定下听众的专业程度、细节深度、语气和平台格式（PRD-B）。
和用户一起写一段 Goal 声明，说清核心信息；它是 Phase 6 验收的靶子（PRD-I）。
产出 `requirements.md`：渠道与听众、Goal、成功标准、范围。用户说不清目标时，用"教程、推介、深度技术、公告"几类例子帮用户收窄。
收窄时先为一个主要渠道写 Goal，用户提到的其他渠道仍记在 `requirements.md` 里（QUES-H）。Goal 不够明确时，回到起草那一步再改。

**DSGN-B Phase 1 素材摄入和检查点 1。** 输入可以是 markdown、PDF、网页、YouTube 链接、GitHub 仓库或公司内部文档（PRD-A）。
每种都抽成文字，合并进 `source_material.md`。付费墙、死链、无声视频这类读不了的来源，记进 gaps 一节，再问用户怎么办。
音频交给 `transcribe-audio`；视频先用 ffmpeg 抽音轨再转；没有字幕的 YouTube 先下载音频（ARD-P）。
检查点 1：列出收了什么、跳过什么，问用户素材够不够撑起 Goal。还有没确认的缺口时，列出来再问；用户给了替代来源，就把它当新来源重新导入。

**DSGN-C Phase 2 内容大纲。** 大纲不套模板，不强制 6 个场景；可以是 2 张幻灯片、1 段视频或 3 节文档（PRD-E）。
每个内容单元写明类型、主题、要点和大致长度，存为 `content_plan.md`，交给用户确认。
用户反复否定时，退回"开头、主体、结尾"的线性结构，留给 Phase 3 细化。不再问用户要不要模板（PRD-N，见 QUES-C）。
大纲没有覆盖 Goal 时，说出缺哪一点，改完再给用户看。

**DSGN-D Phase 3 文稿与 spec，检查点 2。** `transcript.md` 是给人听和看的文稿，不是学术文章（PRD-C）。
语气按渠道分五种：YouTube 像博主聊天，抖音短而有钩子，公司内部专业清楚，会议演讲配合幻灯片，GitHub demo 偏技术演示。
`spec.json` 每个内容单元一条，是 Phase 4 的输入（PRD-H）。字段有类型、文稿片段、屏幕文字、画面描述、配音 `voiceover`（PRD-M）。
还有 `engine`，按单元类型选 seedance、gemini、chatgpt 或 ffmpeg，以及输出尺寸 `format`（PRD-D）。
检查点 2：用户逐段改文稿，检查 spec 是否覆盖每个单元。
对 Goal 没有帮助的单元在这里标出来，由用户决定留还是删；语气或覆盖不合格时改好再展示一次。

**DSGN-E Phase 4 资源生成，检查点 3。** 按 spec.json 的类型分派：视频走 hvg 的旧脚本链，依次生成叙事、场景、图片、视频，再轮询任务（PRD-E）。
这些脚本不读 `spec.json`，只读自己的 `metadata.json`。所以先把视频单元写成一段 idea 交给 `gen_narrative.py` 和 `gen_scenes.py`，再逐个场景和 spec 核对，改对以后才生成图片（PRD-O）。
模板的场景数是固定的（现有两个模板都是 6 个），和视频单元数对不上时，由用户定哪些单元合并、哪些场景跳过。
生成图片前用 `compose.py` 免费预览每个场景。prompt 上限 400 字节，旁白不在 prompt 里就缩短场景，再预览一次。屏幕文字从不发给引擎，用户想要的话，在 Phase 5 用 ffmpeg 加上。每段视频只有 5 秒或 10 秒（ARD-R）。
视频一段一段生成：先把场景图写进 `continuity_refs`，提交一段，等它完成，再取尾帧给下一段。尾帧要放到公开的 HTTPS 地址，所以先问用户；用户不同意，就用上一段的场景图。
幻灯片写成带分隔符的 markdown；文档先用 spec-write 定位置（PRD-G、ARD-Q）；网站生成 HTML、CSS、JS；动画生成给引擎的 prompt。
能并行的都并行（PRD-F）。图片可以并行，视频按顺序生成，用上一段的尾帧接下一段（PRD-L）。
产物放在 `output/<type>/`，进度记在 `gen_status.json`。失败时重试、跳过或换简化 prompt。
检查点 3：用户逐个看视频、图片和文档，可以说"重做第 N 个场景"。如果有素材既没生成，失败也没记录，就先补记再展示。

**DSGN-F Phase 5 合成。** 拼接前核对每个没有跳过的场景都有片段，因为 `concat.sh` 只拼它找到的；成片从 `output/video/` 复制到 `output/final/`（ARD-R）。视频用 `concat.sh` 统一格式后拼接；幻灯片编成一个演示文件（PRD-F）。
markdown 里插入图片和视频的链接或占位符；网站把页面和资源连起来。
有多种格式时，把它们打包成一个目录，放在 `output/final/`，并写一个 README 列出所有产物。核实不通过时，按 DSGN-I 的出错做法停下。

**DSGN-G Phase 6 听众 agent 验收，检查点 4。** 听众 agent 是另起的一个 AI 实例，按 Phase 0 的听众画像设定（PRD-I）。
它要能读文字、看视频、听音频，写出观后感和一句话总结，存为 `audience_review.md`。
看视频的做法是用 ffmpeg 每 2 秒抽一帧来看，声音交给 transcribe-audio 转成文字来读；观后感里要写明看的是静帧和文字，没有判断动作和语调（QUES-E）。
总结和 Goal 不一致时，按原因找出该回哪个阶段：目标不清回 Phase 0，缺例证回 1，结构问题回 2，语气问题回 3，画面不对回 4。
Phase 6 自己不回退：回不回由用户在检查点 4 决定（ARD-E、ARD-C；PRD 的第三条 User Story）。
检查点 4：把观后感、总结和 Goal 并排给用户，用户选通过或修改。
如果用户选了通过，总结却和 Goal 不一致，就说明差距，再问一次；用户仍要发布才往下走。

**DSGN-H Phase 7 发布。** 按渠道发布：YouTube 和抖音走平台 API，内部文档推到 Confluence 或 Notion，GitHub 推代码并建 release，网站部署到托管平台（PRD-J）。
写 `release_notes.md` 记录发了什么、发到哪、何时、链接，并逐个确认链接能打开。打不开的记为"未确认上线"，交给用户处理，不自动再发一次。
没有 API 时导出文件并附手动上传说明；API 失败重试一次，再转人工。

**DSGN-I 检查点、错误和质量门。** 4 个检查点都写着 STOP，用户说 continue 才往下走（PRD-G）。
小请求只减少每个阶段的内容，不减少阶段和检查点；一次 continue 只放行刚展示的那个检查点（ARD-R）。
任何阶段出错就停在原地，记进 `errors.md`，让用户选重试、跳过、改需求或放弃。
每个阶段有一条质量门，例如 Phase 0 的 Goal 必须明确可衡量，Phase 6 的总结必须对上 Goal。

**DSGN-J 存放和入口。** 一份在 hvg 的 `.claude/skills/`，hvg 的 CLAUDE.md 把它定为主入口；另一份在本仓库 `personal-skills/`（PRD-K）。
本仓库这份是正本；hvg 那份是旧副本，两份内容已经不同（QUES-F）。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 `personal-skills/create-video-workflow/SKILL.md` 和它旁边的方法文件画成（commit 98ae80f）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

### 什么时候不用

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：收到一个把材料<br/>做成内容的请求"])
  n1{"用户已经有写好的脚本，只需要<br/>拼出一条 30-60 秒的短视频吗？"}
  old(["结束：用 SKILL.md 的 git 历史里<br/>旧的 5 步流程，或者直接<br/>调用各个工具"])
  n2{"用户只要一次性的<br/>文字总结吗？"}
  sum(["结束：这由做总结的 skill 处理"])
  n3{"材料只是一份 PDF，<br/>而且不打算做成演示吗？"}
  ext(["结束：用更简单的提取流程"])
  toP0(["转到：Phase 0"])
  start --> n1
  n1 -->|"是"| old
  n1 -->|"否"| n2
  n2 -->|"是"| sum
  n2 -->|"否"| n3
  n3 -->|"是"| ext
  n3 -->|"否"| toP0
```

### Phase 0：渠道和受众

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Phase 0：渠道和受众<br/>（需求文档）"])
  a1[/"1. 问用户：这份内容要发到哪里？YouTube、<br/>社交媒体、公司内部文档、会议演讲、<br/>GitHub demo、网站，还是多个渠道"/]
  a2["2. 对每个渠道确定：受众的专业程度、<br/>该讲多细、语气上的限制、<br/>平台对格式的要求"]
  a3["3. 和用户一起起草 Goal statement：<br/>用一段话写出核心信息；<br/>它是 Phase 6 的验收目标"]
  can{"用户说得清目标吗？"}
  fb[/"退路：举例子过一遍。这是教程吗？<br/>是推介吗？是技术深入讲解吗？<br/>是公告吗？"/]
  narrow["先为一个主要渠道写 Goal；<br/>其他渠道记在 requirements.md 里"]
  a4["4. 写 projects/NAME/requirements.md：<br/>渠道和受众画像、Goal statement、<br/>成功标准、范围（包含和不包含）"]
  g0{"Quality gate，Phase 0：Goal statement<br/>明确而且可以衡量吗？"}
  toP1(["转到：Phase 1"])
  start --> a1
  a1 --> a2
  a2 --> a3
  a3 --> can
  can -->|"是"| a4
  can -->|"否"| fb
  fb --> narrow
  narrow --> a4
  a4 --> g0
  g0 -->|"是"| toP1
  g0 -->|"否：说出哪里不明确"| a3
```

### Phase 1：导入来源

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Phase 1：导入来源"])
  b1["1. 找出所有输入来源：markdown<br/>笔记、PDF 文件、URL、音频文件"]
  kind{"2. 对每个来源：是哪一种？"}
  md["直接读"]
  pdf["用手头可用的 PDF 工具提取文字"]
  cap{"有字幕吗？"}
  ytcap[["用 yt-dlp 或 youtube-transcript-api<br/>取字幕或文字稿"]]
  ytaud["下载音频"]
  web["抓下来并转成文字"]
  gh["读 README 和相关文档"]
  internal["当作 markdown 或 PDF 处理"]
  ff[["用 ffmpeg 提取音频"]]
  ta[["调用 transcribe-audio skill（本地 GPU<br/>跑 Whisper，没有 API 费用）"]]
  whisper{"Whisper 处理得了这段音频吗？<br/>（处理不了的：噪音很大、<br/>多人同时说话）"}
  bigger["换更大的模型再试"]
  poor{"还是很差吗？"}
  flagAudio["标记出来"]
  ok{"这个来源能导入吗？（不能的：<br/>要付费、链接失效、无声视频）"}
  gaps["记到 gaps 一节里"]
  askGap[/"问用户：不要这个来源继续做，<br/>还是找替代来源？"/]
  answer{"用户选哪个？"}
  b3["3. 汇总到 projects/NAME/<br/>source_material.md：内容摘要、<br/>原文链接、标出的缺口"]
  toCp1(["转到：Checkpoint 1"])
  start --> b1
  b1 --> kind
  kind -->|"markdown 或文本"| md
  kind -->|"PDF"| pdf
  kind -->|"YouTube"| cap
  kind -->|"网页 URL"| web
  kind -->|"GitHub"| gh
  kind -->|"公司内部文档"| internal
  kind -->|"音频（m4a、mp3、wav、webm）"| ta
  kind -->|"带音轨的视频<br/>（mp4、webm、mkv）"| ff
  cap -->|"是"| ytcap
  cap -->|"否"| ytaud
  ytaud --> ta
  ff --> ta
  ta --> whisper
  whisper -->|"是"| ok
  whisper -->|"否"| bigger
  bigger --> poor
  poor -->|"是"| flagAudio
  poor -->|"否"| ok
  flagAudio --> b3
  md --> ok
  pdf --> ok
  ytcap --> ok
  web --> ok
  gh --> ok
  internal --> ok
  ok -->|"是"| b3
  ok -->|"否"| gaps
  gaps --> askGap
  askGap --> answer
  answer -->|"不要它，继续做"| b3
  answer -->|"找替代来源：用户给出后<br/>当新来源导入"| kind
  b3 --> toCp1
```

### Checkpoint 1：审阅来源

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Checkpoint 1：审阅来源"])
  stop["STOP。人在回路：用户说 continue<br/>之前不做任何生成"]
  pres[/"展示来源清单（已导入的、跳过的）和对照<br/>Phase 0 Goal 的覆盖情况。问：这些材料<br/>够了吗，还要再加什么吗？"/]
  cont{"用户确认了，<br/>并且说了 continue 吗？"}
  may["用户可以加更多来源，<br/>或去掉不相关的"]
  g1{"Quality gate，Phase 1：所有来源都已<br/>导入，或者缺口已经确认了吗？"}
  toP2(["转到：Phase 2"])
  gapList["列出还没确认的缺口"]
  start --> stop
  stop --> pres
  pres --> cont
  cont -->|"还没有"| may
  may --> cont
  cont -->|"是"| g1
  g1 -->|"是"| toP2
  g1 -->|"否"| gapList
  gapList --> pres
```

### Phase 2：内容计划

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Phase 2：内容计划（设计）"])
  c1["1. 根据 Goal 和来源材料起草内容计划：<br/>输出类型、编号的内容单元列表；每个单元<br/>写类型、主题、要点、大致长度"]
  c2["2. 写 projects/NAME/content_plan.md"]
  c3[/"3. 展示给用户：这是大纲。<br/>这个流程覆盖了我们要讲的吗？"/]
  acc{"用户否决这个计划吗？"}
  stuck{"卡住了吗？"}
  iter["再改一轮"]
  simple["退回到简单的线性结构<br/>（开头、正文、结尾），<br/>留给 Phase 3 去细化"]
  g2{"Quality gate，Phase 2：内容计划<br/>覆盖了 Goal 吗？"}
  toP3(["转到：Phase 3"])
  start --> c1
  c1 --> c2
  c2 --> c3
  c3 --> acc
  acc -->|"否"| g2
  acc -->|"是"| stuck
  stuck -->|"否"| iter
  iter --> c1
  stuck -->|"是"| simple
  simple --> g2
  g2 -->|"是"| toP3
  g2 -->|"否：说出 Goal 里<br/>缺了哪一点"| c1
```

### Phase 3：从文字稿到 spec

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Phase 3：从文字稿到 spec"])
  d1["1. 写 projects/NAME/transcript.md：<br/>口语化、像聊天的文字，为了被听到<br/>和看到而写；不是学术文体"]
  tone{"由哪个渠道定语气？"}
  t1["有吸引力、亲切、创作者风格"]
  t2["短、有力、靠钩子抓人"]
  t3["专业、清楚、适合团队"]
  t4["配合幻灯片，适合口头讲"]
  t5["偏技术，按演示流程走"]
  stiff{"文字稿对这个渠道来说<br/>太生硬吗？"}
  askRead[/"请用户把一段读出来：<br/>哪里读着磕绊？"/]
  rewrite["重写那一段"]
  d2["2. 写 projects/NAME/spec.json，每个内容<br/>单元一条：unit_id、type、source_text、<br/>on_screen_text、visual_description、<br/>voiceover、engine、format"]
  d3{"3. 对每个单元：它推进了<br/>Phase 0 的 Goal 吗？"}
  toCp2(["转到：Checkpoint 2"])
  mark["标出这个单元，留到 Checkpoint 2<br/>由用户决定留还是删"]
  start --> d1
  d1 --> tone
  tone -->|"YouTube"| t1
  tone -->|"抖音或社交媒体"| t2
  tone -->|"公司内部"| t3
  tone -->|"会议演讲"| t4
  tone -->|"GitHub demo"| t5
  t1 --> stiff
  t2 --> stiff
  t3 --> stiff
  t4 --> stiff
  t5 --> stiff
  stiff -->|"是"| askRead
  askRead --> rewrite
  rewrite --> d2
  stiff -->|"否"| d2
  d2 --> d3
  d3 -->|"是"| toCp2
  d3 -->|"否"| mark
  mark --> toCp2
```

### Checkpoint 2：审阅文字稿

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Checkpoint 2：审阅文字稿"])
  stop["STOP。人来审阅文字稿和 spec"]
  pres[/"按渠道的语气展示文字稿，指出对 Goal 没有帮助的单元。审阅 spec：所有单元<br/>都有了吗？有没有漏掉的画面描述？讨论：<br/>这对这个渠道合适吗？有要加或要删的吗？"/]
  cont{"用户说 continue 了吗？"}
  may["用户可以改任何一段"]
  g3{"Quality gate，Phase 3：文字稿符合<br/>渠道语气，而且 spec<br/>覆盖了每个单元吗？"}
  toP4(["转到：Phase 4"])
  fix3["改好不合格的文字稿或 spec"]
  start --> stop
  stop --> pres
  pres --> cont
  cont -->|"还没有"| may
  may --> cont
  cont -->|"是"| g3
  g3 -->|"是"| toP4
  g3 -->|"否"| fix3
  fix3 --> pres
```

### Phase 4：生成素材

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Phase 4：生成素材"])
  e1{"1. 对 spec.json 里的每个单元：<br/>是哪一种？"}
  gapV[/"Paths，已知缺口：运行任何脚本之前，告诉<br/>用户要建一个运行文件夹（复制 hvg 脚本，<br/>链接 projects 和 .env）；用户同意才建，<br/>不同意就按 Error Handling 停下"/]
  vcount{"视频单元数和模板的<br/>场景数一样吗？"}
  vmap[/"和用户商定：哪些单元合并，<br/>哪些场景跳过"/]
  vmeta[["把视频单元写成一段 idea，运行<br/>gen_narrative.py、gen_scenes.py，<br/>得到各场景的 metadata.json"]]
  vsame{"各场景的配音、屏幕文字、画面<br/>和 spec.json 一致吗？"}
  vfix["改对场景的 metadata.json"]
  vprev{"用 compose.py 免费预览：<br/>旁白在 prompt 里吗？"}
  vshort["缩短这个场景的动作、地点或旁白；<br/>还放不下就问用户"]
  vimg[["gen_images.py；把每张图的地址<br/>写进 continuity_refs"]]
  vhost[/"尾帧要放到公开的 HTTPS 地址，可以吗？<br/>（不同意就用上一段的场景图）"/]
  vid[["按场景顺序一段一段来：gen_videos.py<br/>--scene N、poll_tasks.py、extract_frame.py"]]
  vfail{"tasks.json 里这一段<br/>是 done 吗？"}
  vfb["重试、跳过这个场景，<br/>或标记为手动重做"]
  imgHow{"这张图属于已有 metadata.json<br/>的场景吗？"}
  gapI[/"Paths，已知缺口：和 video 一样，<br/>用户同意才建运行文件夹"/]
  img[["对这个场景运行<br/>scripts/gen_images.py"]]
  imgApi["直接调用所选引擎的 API"]
  ifail{"图片生成失败了吗？"}
  ifb["调整 prompt 后重试，<br/>或退回用占位图"]
  slide["生成幻灯片内容（用分隔符<br/>分页的 markdown）"]
  sw[["用 spec-write 决定<br/>路径和命名"]]
  pathOk{"类型和路径定得下来吗？"}
  askLoc[/"放到 projects/NAME/output/，<br/>并问用户想放在哪里"/]
  mdw["写出文档"]
  web["生成 HTML、CSS 和 JS 文件"]
  garbled{"输出是乱的吗？"}
  regen["用简化的 prompt 重新生成"]
  anim["为所选引擎生成<br/>动画 prompt"]
  e2["2. 引擎支持时，所有素材并行生成<br/>（视频工具链：图片并行，视频按顺序，<br/>用上一段的最后一帧衔接）"]
  e3["3. 把生成的素材写到<br/>projects/NAME/output/TYPE/"]
  e4["4. 在 projects/NAME/gen_status.json<br/>里记录生成状态"]
  toCp3(["转到：Checkpoint 3"])
  start --> e1
  e1 -->|"video"| gapV
  e1 -->|"image"| imgHow
  e1 -->|"slide"| slide
  e1 -->|"markdown"| sw
  e1 -->|"website"| web
  e1 -->|"animation"| anim
  gapV --> vcount
  vcount -->|"是"| vmeta
  vcount -->|"否"| vmap
  vmap --> vmeta
  vmeta --> vsame
  vsame -->|"是"| vprev
  vsame -->|"否"| vfix
  vfix --> vprev
  vprev -->|"是"| vimg
  vprev -->|"否"| vshort
  vshort --> vprev
  vimg --> vhost
  vhost --> vid
  vid --> vfail
  vfail -->|"否"| vfb
  vfail -->|"是，还有下一段"| vid
  vfail -->|"是，全部完成"| e2
  vfb --> e2
  imgHow -->|"是"| gapI
  imgHow -->|"否"| imgApi
  gapI --> img
  img --> ifail
  imgApi --> ifail
  ifail -->|"是"| ifb
  ifail -->|"否"| e2
  ifb --> e2
  sw --> pathOk
  pathOk -->|"是"| mdw
  pathOk -->|"否"| askLoc
  askLoc --> e2
  slide --> garbled
  mdw --> garbled
  web --> garbled
  garbled -->|"是"| regen
  garbled -->|"否"| e2
  regen --> e2
  anim --> e2
  e2 --> e3
  e3 --> e4
  e4 --> toCp3
```

### Checkpoint 3：审阅素材

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Checkpoint 3：审阅素材"])
  stop["STOP。人来审阅每一个生成的素材"]
  pres[/"视频：每一段都看。图片：每一张都看。<br/>幻灯片：审内容。Markdown 和网站：<br/>审准确性和风格"/]
  cont{"用户说 continue 了吗？"}
  may["用户可以说 redo scene N 并附上意见、<br/>要求调整图片，或者<br/>直接改幻灯片"]
  g4{"Quality gate，Phase 4：所有素材都已<br/>生成，或者失败都已记录了吗？"}
  toP5(["转到：Phase 5"])
  fix4["把漏掉的素材和失败<br/>记到 gen_status.json"]
  start --> stop
  stop --> pres
  pres --> cont
  cont -->|"还没有"| may
  may --> cont
  cont -->|"是"| g4
  g4 -->|"是"| toP5
  g4 -->|"否"| fix4
  fix4 --> pres
```

### Phase 5：合成

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Phase 5：合成（构建）"])
  f1{"1. 对每种输出类型：<br/>怎么合成？"}
  gap[/"Paths，已知缺口：用 Phase 4 的运行文件夹；<br/>还没有就先问用户，<br/>同意才建"/]
  clips{"每个没有跳过的场景<br/>都有片段吗？"}
  miss[/"说出缺哪几段，问用户：<br/>补上，还是标记为跳过"/]
  vid[["scripts/concat.sh 把所有场景片段统一格式<br/>并拼接起来，成片复制到 output/final/"]]
  slide["把幻灯片编成一个<br/>演示文件"]
  md["把生成的图片和视频<br/>以链接或占位符插进去"]
  web["组装页面、链接素材、<br/>确保能导航"]
  mixed["产出一个打包目录，里面有<br/>所有格式和一份索引"]
  fail{"某一种类型的<br/>合成失败了吗？"}
  partial["交出已经合成好的，其余的<br/>标记为手动合成"]
  f2["2. 把最终输出写到<br/>projects/NAME/output/final/"]
  f3["3. 生成 projects/NAME/output/final/<br/>README.md，列出所有输出"]
  g5{"Quality gate，Phase 5：合成<br/>已完成并核实了吗？"}
  toP6(["转到：Phase 6"])
  toErr(["转到：Error Handling；<br/>说出哪一项没有核实通过"])
  start --> f1
  f1 -->|"视频"| gap
  f1 -->|"幻灯片"| slide
  f1 -->|"markdown 文档"| md
  f1 -->|"网站"| web
  f1 -->|"多种格式混合"| mixed
  gap --> clips
  clips -->|"是"| vid
  clips -->|"否"| miss
  miss --> clips
  vid --> fail
  slide --> fail
  md --> fail
  web --> fail
  mixed --> fail
  fail -->|"是"| partial
  fail -->|"否"| f2
  partial --> f2
  f2 --> f3
  f3 --> g5
  g5 -->|"是"| toP6
  g5 -->|"否"| toErr
```

### Phase 6：验收

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Phase 6：验收（听众 agent）"])
  h1[["1. 启动一个听众 agent：一个独立的 AI 实例，<br/>按 Phase 0 需求文档里的<br/>受众画像来配置"]]
  h2["2. agent 读文字内容（幻灯片、markdown、<br/>文字稿），看视频内容：<br/>ffmpeg 每 2 秒抽一帧来看，声音用<br/>transcribe-audio 转成文字来读"]
  vo{"旁白是单独生成的吗？"}
  listen["这段音频也用 transcribe-audio<br/>转成文字给 agent 读"]
  h3["3. agent 写出评价（印象：吸引人吗？<br/>清楚吗？有让人困惑的地方吗？）<br/>和总结（主要收获），写明看的是<br/>静帧和文字"]
  out["输出：projects/NAME/output/final/<br/>audience_review.md"]
  h4[/"4. 把听众 agent 的评价<br/>和总结展示给用户"/]
  h5{"5. agent 的总结和 Phase 0 的<br/>Goal statement 之间有差距吗？"}
  which{"差距是哪个 Phase 带来的？"}
  toP0["记下：该回 Phase 0<br/>（改进 Goal statement）"]
  toP1["记下：该回 Phase 1<br/>（补充来源材料）"]
  toP2["记下：该回 Phase 2<br/>（修改内容计划）"]
  toP3["记下：该回 Phase 3<br/>（重写文字稿）"]
  toP4["记下：该回 Phase 4<br/>（重新生成某些素材）"]
  toCp4(["转到：Checkpoint 4"])
  start --> h1
  h1 --> h2
  h2 --> vo
  vo -->|"是"| listen
  vo -->|"否"| h3
  listen --> h3
  h3 --> out
  out --> h4
  h4 --> h5
  h5 -->|"否"| toCp4
  h5 -->|"是"| which
  which -->|"目标不清楚"| toP0
  which -->|"缺例子或证据"| toP1
  which -->|"结构问题"| toP2
  which -->|"语气或清晰度问题"| toP3
  which -->|"画面对不上"| toP4
  toP0 --> toCp4
  toP1 --> toCp4
  toP2 --> toCp4
  toP3 --> toCp4
  toP4 --> toCp4
```

### Checkpoint 4：审阅验收结果

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Checkpoint 4：审阅验收结果"])
  stop["STOP。人来审阅<br/>听众 agent 的反馈"]
  pres[/"把听众 agent 的评价和总结，和 Phase 0 的<br/>Goal statement 并排展示"/]
  dec{"用户怎么决定？"}
  back(["转到：找出的那个 Phase<br/>（Phase 0、1、2、3 或 4）"])
  g6{"Quality gate，Phase 6：听众 agent 的总结<br/>和 Phase 0 的 Goal 一致吗？"}
  toP7(["转到：Phase 7"])
  sure{"说明差距，再问一次：<br/>用户仍然要发布吗？"}
  start --> stop
  stop --> pres
  pres --> dec
  dec -->|"修改"| back
  dec -->|"通过，并说 continue"| g6
  g6 -->|"是"| toP7
  g6 -->|"否"| sure
  sure -->|"是"| toP7
  sure -->|"否"| back
```

### Phase 7：发布

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Phase 7：发布（CI/CD 流水线）"])
  i1["1. 对 Phase 0 定的每个渠道，<br/>执行发布"]
  acc{"这个渠道有 API 权限吗？"}
  exp["产出可直接导出的文件和手动上传的说明<br/>（YouTube：手动上传并附说明；<br/>抖音或 TikTok：导出成<br/>为平台优化的格式）"]
  ch{"是哪个渠道？"}
  yt["用 YouTube Data API 上传视频"]
  tk["用平台的 API 上传"]
  docs["推送到公司的文档系统<br/>（Confluence、Notion 等）"]
  gh["commit 并 push 到目标仓库，<br/>创建一个 release"]
  web["部署到目标托管平台"]
  fail{"API 失败了吗？"}
  retry["重试一次"]
  still{"还是失败吗？"}
  flag["标记为手动处理"]
  i2["2. 生成 projects/NAME/output/final/<br/>release_notes.md：发布了什么、发到哪里、<br/>什么时候、线上内容的链接"]
  i3{"3. 核实每一处发布：内容在<br/>目标 URL 上能访问吗？"}
  g7{"Quality gate，Phase 7：所有目标渠道都已<br/>确认上线、可以导出，<br/>或者交给用户处理了吗？"}
  notLive["在 release_notes.md 里记为未确认上线<br/>（导出的文件记为等待手动上传），<br/>交给用户；不自动再发一次"]
  toErr(["转到：Error Handling"])
  done(["结束：内容已发布到<br/>目标渠道，或已交给用户"])
  start --> i1
  i1 --> acc
  acc -->|"否"| exp
  acc -->|"是"| ch
  ch -->|"YouTube"| yt
  ch -->|"抖音或 TikTok"| tk
  ch -->|"公司内部文档"| docs
  ch -->|"GitHub"| gh
  ch -->|"网站"| web
  yt --> fail
  tk --> fail
  docs --> fail
  gh --> fail
  web --> fail
  fail -->|"是"| retry
  fail -->|"否"| i2
  retry --> still
  still -->|"是"| flag
  still -->|"否"| i2
  flag --> i2
  exp --> i2
  i2 --> i3
  i3 -->|"是"| g7
  i3 -->|"否，或只是导出"| notLive
  notLive --> g7
  g7 -->|"是"| done
  g7 -->|"否"| toErr
```

### Error Handling：任何一个 Phase 失败时

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：某个 Phase 失败了"])
  stop["停在当前 Phase。<br/>不要进入下一个"]
  flag["把错误记到 projects/NAME/errors.md"]
  offer[/"给出选项：重试、跳过这个单元、<br/>修改需求，或中止"/]
  pick{"用户选哪个？"}
  retry(["结束：重试"])
  skip(["结束：跳过这个单元"])
  revise(["结束：修改需求"])
  abort(["停止：中止"])
  start --> stop
  stop --> flag
  flag --> offer
  offer --> pick
  pick -->|"重试"| retry
  pick -->|"跳过这个单元"| skip
  pick -->|"修改需求"| revise
  pick -->|"中止"| abort
```

## Testing Decisions

SKILL.md 列了 3 个测试场景：论文做 YouTube 视频、内部文档做团队演示、GitHub 仓库做落地页。它们只写了期望行为，没有自动测试或评测集。
analytics.db 里没有找到调用 v3 的记录；2026-07-23 的 omnigent vlog 会话（d1bc3211）也没有用它。v3 是否完整跑通过，属于 UNKNOWN。

## Out of Scope

已有成稿、只拼 30 到 60 秒短视频的，走 git 历史里的旧 5 步流程或直接调脚本；只要文字摘要的，交给摘要类 skill。
单个 PDF 且没有演示意图的，用更简单的抽取流程（SKILL.md 的 When NOT to Use 一节）。

## Further Notes

需求见 [PRD](../prd/create-video-workflow-prd.md)，决策见 [decision-history](../decision-history/create-video-workflow-decision-history.md)。
旧版可在 hvg 仓库用 `git show c440a27:.claude/skills/create-video-workflow/SKILL.md` 查看，含模板和 tasks.json 格式。
Phase 1 的音频分流照搬 hvg commit ca6bb23（2026-07-22）里 hvg 那份 SKILL.md 的写法（ARD-P）。

## Alternatives Considered

另建一个叫 research-to-content 的编排 skill、旧 skill 当子程序：被否决，直接改写旧的（ARD-G）。
所有渠道用同一种口语化语气：被否决，改为按渠道定语气（ARD-F）。
合成完就结束、由用户手动发布：被否决，加了听众验收和发布两个阶段（ARD-C、ARD-B）。

## Drawbacks

会离开本机的数据（SKILL.md 开头写明）：Phase 1 抓取给定链接的请求；生成图片和片段时的提示词和参考图，发给 hvg 设定的云服务，要花钱；Phase 7 上传成品。材料不能离开本机时，不做云端图片和片段，Phase 7 停在可导出的文件。

8 段加 4 个检查点，对"会议记录做几张幻灯片"这类小请求偏重；Lite 例子只减少内容，不省步骤（DSGN-I）。
听众 agent 由 AI 扮演，SKILL.md 自评这一步信心为 medium，取决于模拟听众的 prompt 质量。
听众 agent 只看静帧、读转写文字，看不出动作是否流畅，也听不出语气（DSGN-G）。
skill 依赖 hvg 仓库的脚本，换到别的项目里用时，Phase 4 和 Phase 5 的视频部分跑不起来。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| hvg 再次改动脚本目录，SKILL.md 的路径又失效 | SKILL.md 的 Paths 一节集中写明路径，改一处即可（ARD-O） |
| hvg 脚本写到 hvg 仓库下的 `projects/`，和 video-gen-initiative 的项目目录对不上 | 用单独的运行文件夹把两边接上，第一次建之前先问用户（ARD-O、QUES-G） |
| 发布到公开平台后难以撤回 | 检查点 4 由用户决定通过与否；没有 API 时只导出文件（DSGN-H） |
| 视频 API 贵且排队久，用户问过"seedance 的api 这么贵"（18d4bf16，2026-04-19） | 检查点 3 逐个审阅，坏场景单独重做 |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 脚本路径改成 `scripts/` 吗？ | 已定：已改为 hvg 的 `scripts/`（ARD-O） | cicidi | no |
| QUES-B | 项目文件写在哪个仓库？ | 已定：video-gen-initiative 的 `projects/<name>/`（ARD-O） | cicidi | no |
| QUES-C | 要不要恢复"问是否要模板"（PRD-N）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不恢复，和 v3 现状一致；用户自己带模板来时照用。PRD-N 已注明，skill 没有改 | cicidi | no |
| QUES-D | Phase 1 遇到音频，要不要调 transcribe-audio？ | 已定：要调用，已照搬 hvg ca6bb23 的分流（ARD-P） | cicidi | no |
| QUES-E | 听众 agent 用什么工具"看"视频、"听"音频（PRD-I）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：用 ffmpeg 每 2 秒抽一帧来看，声音交给 transcribe-audio 转成文字；观后感写明这个限制。`SKILL.md` Phase 6 和 DSGN-G 已改 | cicidi | no |
| QUES-F | hvg 和 `personal-skills/` 两份，哪份是正本？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：`personal-skills/` 这份是正本，改动只在这里做；hvg 那份没有动，要不要换新由用户决定 | cicidi | no |
| QUES-G | hvg 脚本按 `<hvg>/projects/` 拼路径，怎么接到 video-gen-initiative？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：用一个运行文件夹：复制 hvg 的脚本目录，链接 `projects` 和 `.env`，两个仓库都不改；第一次建之前仍先问用户（ARD-O）。必须复制，因为 `concat.sh` 会解开软链接。2026-12-25 用假项目跑通 `concat.sh` 和 `extract_frame.py`；要付费的生成脚本只试了 `--help` | cicidi | no |
| QUES-H | Phase 0 的退路要不要"收窄到一个主要渠道"？`SKILL.md` 第 80 行："Narrow to one primary channel before proceeding"；第 69 行的选项里有 "or multi-channel"，第 47 行的 Full 例子 "maps three channels" | 已定（agent 按用户 2026-12-25「别再问我了」定）：保留收窄，但只是先为一个主要渠道写 Goal；其他渠道留在 `requirements.md` 里。`SKILL.md` Phase 0 的退路已改 | cicidi | no |
| QUES-I | 要不要给 Phase 6 加一种轻量做法？Lite 例子（`SKILL.md` 第 45 行）写 "Phase 6 minimal (skim validation)"；Phase 6（第 237 到 260 行）只写了一种做法，没有 minimal 这一档 | 已定（agent 按用户 2026-12-25「别再问我了」定）：不加。Lite 例子改成听众 agent 只读幻灯片；没有视频时 Phase 6 本来就轻 | cicidi | no |

## Reversibility

skill 本身是 git 跟踪的一个文件，用 `git revert` 即可撤回；旧的短视频版可从 hvg commit c440a27 取回。
已发布到 YouTube、抖音等平台的内容，只能到平台上手动删除。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：按 SKILL.md 写出 create-video-workflow 的 design，引用 PRD-A 到 PRD-N |
| — | 2026-11-24 | 按 ARD-O、P、Q 改写路径、依赖和 Phase 1；QUES-A、B、D 已答，新增 QUES-G |
| — | 2026-12-25 | 新增 Flow 一节，画出每一步和每个分支；改 skill 先改 spec |
| — | 2026-12-25 | agent-job-tracker#94：DSGN-G 和 Phase 6 的图改为只记下该回的阶段，回不回在检查点 4 定（ARD-E）；`SKILL.md` 的 Quality Gates 按 DSGN-I 改成每个阶段一条；新增 QUES-H、QUES-I |
| — | 2026-12-25 | agent 定，用户没有逐条确认：补上图里没有写的分支，QUES-C、E、F、G、H、I 已定；DSGN-A 到 H、J 和 `SKILL.md` 同步改，PRD-N 加注 |
| — | 2026-12-25 | DSGN-E 和 Phase 4 的图写明 hvg 脚本不读 `spec.json`，怎么把视频单元交给它们、生成图片前怎么核对；单张图只有属于已有场景时才跑脚本。对着 hvg 的 `scripts/` 读出来的，没有付费跑过；`SKILL.md` 同步改（agent 定） |
| — | 2026-12-26 | DSGN-E 引用新的 PRD-O |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-27 | DSGN-E、DSGN-F 和两张图：花钱前免费预览，逐段生成接尾帧，拼接前核对片段；DSGN-I：小请求也停在每个检查点（ARD-R） |
| 0.2.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.2.2 | 2026-12-27 | 开头更正：与 hvg 的版本只在加入时相同，现在已经不同，和 DSGN-J 一致 |
| 0.2.3 | 2026-12-27 | Drawbacks 里两句注明出处 DSGN-I、DSGN-G（SDD 的 ARD-EF） |
| 0.3.0 | 2026-12-27 | 订正 Solution：说法和出处、现在的实现对齐 |
| 0.3.1 | 2026-12-27 | Open Questions：QUES-A、QUES-B、QUES-D 的回答前面加上「已定」，回答本身不变（SDD 的 ARD-EH：定了的问题留在表里，带标记） |
| 0.4.0 | 2026-12-27 | Drawbacks 写明哪些数据会离开本机，SKILL.md 开头也写 |
