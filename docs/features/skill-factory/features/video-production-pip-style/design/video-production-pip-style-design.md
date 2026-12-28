---
feature: video-production-pip-style
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-11-24
---

# video-production-pip-style — 画中画引用式视频制作指南

本篇说明 `video-production-pip-style` 这个 skill 现在怎么工作。
源文件：`personal-skills/video-production-pip-style/SKILL.md`（commit 9e4fb21 加入本仓库，之后的改动见本篇的 Change Log）。
目录下只有 SKILL.md 一个文件。

## Problem Statement

用户在做一个 YouTube 频道，看中一位博主"讲话人加大量引用"的视频形式，想照着做（PRD-A、PRD-B）。
但这种形式由哪些画面组成、各占多少时间、背景怎么做，用户并不清楚，还问了能不能用绿幕（PRD-C）。

## Solution

先按用户要求每 10 秒截一帧，量化样例视频的风格（PRD-D）。
再把结果写成一份制作指南：设备、背景、PiP spec、五个制作阶段、分镜模板和检查清单（PRD-E）。
PiP 指讲话人缩成一个圆形小窗、主画面放引用素材的画面形式；小窗多数在左侧居中（DSGN-D）。

## User Stories

- 作为创作者，我写稿时就标出哪里要放引用，剪辑时照着标记做 PiP。
- 作为创作者，我按检查清单从拍摄走到导出，不漏掉来源标注等步骤。

## Implementation Decisions

本 skill 只有文字指南，没有脚本，也不调用任何工具（decision-history 的 ARD-D）。
指南里的比例和位置数字全部来自一支样例视频的分析（ARD-E）。
详细的逐帧统计不在本仓库，而在一个私有视频项目的 `docs/superpowers/specs/2026-07-18-andrei-jikh-style-analysis.md`（ARD-B）。

## Design

**DSGN-A 何时使用。** 适合观点分析类视频：需要大量引用图片、片段、文章和数据，又要讲话人一直在画面里（PRD-A、PRD-E）。
纯口播、录屏教程、几乎不剪辑的视频不适用。触发词包括"pip video production"和"视频制作风格"。

**DSGN-B 风格基准。** 样例时长 30 分 47 秒。2026-12-27 逐张看了它的 YouTube 缩略图，共 186 帧（每 10 秒一帧，320x180，ARD-I）。

| 画面 | 帧数 | 占比 |
|---|---|---|
| 全屏讲话 | 93 | 50% |
| 圆形 PiP | 54 | 29% |
| 全屏片段，讲话人不在 | 35 | 19% |
| 左右分屏 | 3 | 2% |
| 其他 | 1 | 1% |

一段的长度（中位数）：讲话和 PiP 各约 30 秒，片段约 20 秒。PiP 的位置和大小用 2026-11-24 量出的数字（ARD-H）。

**DSGN-C 设备与背景。** 设备分最低和推荐两档，最低档是 1080p 摄像头、纯色背景、两盏柔光灯和领夹麦。
背景给三个方案（PRD-C）。最接近样例的是真实房间：背景虚化，有架子、植物和一盏暖灯（ARD-I）。
方案 A 是素色背景布，最省事。方案 B 是绿幕，后期换成虚化的房间、浅灰渐变或品牌色。
样例里的浅灰色是文章和图表的底板，不是墙。
如果想以绿色作为品牌色，SKILL.md 建议换成饱和度约 30% 的绿色渐变，而不是直接留着抠像用的绿。

**DSGN-D PiP spec 与用法。** PiP 是圆形，直径约占画面宽 22%，放在引用画面空着的地方，多数在左侧居中，可加细白边（PRD-B、ARD-H）。
一张场景表规定用哪种画面：讲观点、回应素材、解释名词、换段和结尾用全屏讲话；放标题、文章、网站和图表时用 PiP；别人说话的视频片段放全屏，不放讲话人（ARD-I）。

**DSGN-E 五个制作阶段。** 第一阶段写稿，用 `[FULL]`（全屏讲话）、`[PIP]`（画中画）和 `[CLIP]`（全屏片段）标出每次换画面的地方，三者约占 50%、30%、20%，每 10 到 30 秒换一个新画面（ARD-F、ARD-I，PRD-A）。
第二阶段先把整篇稿当口播录完。第三阶段按稿件分段收集截图、图表和视频片段。
第四阶段在 DaVinci Resolve 里剪：引用素材放下层轨道，讲话人放上层轨道，用 Resolve 21 自带的 Picture in Picture 效果做成圆形，默认放左侧居中（PRD-B、ARD-H、ARD-I）。
讲话人缩小时用约半秒的关键帧动画，引用之间直接硬切；下一个片段用 Paste Attributes 复用同一套设置。
第五阶段调音频和画面：人声峰值 -6 到 -3 dBFS，成片约 -14 LUFS，背景音乐比人声低约 25 dB 并在说话时自动压低。

**DSGN-F 引用来源标注。** 每个引用都要在素材下方、不碰圆形小窗的地方加一行小字，格式是"Source: 刊物名 — 日期"（PRD-A）。
白字配半透明黑底，随引用淡入，显示时长和引用相同。这是本 skill 自己的规则，样例多半只留下文章署名或电视台标。

**DSGN-G 分镜模板。** 开头 1 分 40 秒照样例的顺序：钩子、片段、讲话、片段、讲话、两个标题、讲话。
正文按"讲话、标题或图表、讲话、别人的片段"循环，每段 10 到 40 秒（ARD-I）。结尾一分钟全部用全屏讲话（PRD-A、PRD-B）。

**DSGN-H 检查清单与完成标准。** 清单分前期、拍摄、后期三段（PRD-E）。
完成标准有六条：每个 `[PIP]` 段都做了 PiP，每个引用都有来源标注，缩放动画平滑，音频干净，导出文件按导出的分辨率（1080p 或 4K）能正常播放，时长和稿件相符。
有一条不满足时，回到对应的那一步改好，重新导出，再从第一条查起；时长不符时，由用户决定剪短还是接受。
SKILL.md 还列了反模式，例如 PiP 框过大、没有来源标注、一分钟才一个引用。

**DSGN-I 相关 skill。** 研究和写稿交给 youtube-research-pipeline，图片转文字交给 [pic-to-txt](../../pic-to-txt/design/pic-to-txt-design.md)，文档整理交给 spec-write（SKILL.md 的 Companion Resources；ARD-G）。
把研究文档做成视频的完整流程见 [create-video-workflow](../../create-video-workflow/design/create-video-workflow-design.md)，音频转文字见 [transcribe-audio](../../transcribe-audio/design/transcribe-audio-design.md)。
本 skill 没有被这两个兄弟 skill 引用，也不引用它们。

**DSGN-J 和用户原意的差距。** 用户要的是"能把我的视频做成他这种类型"（PRD-E），当前 skill 只告诉人怎么做，不处理视频文件，见 QUES-B。
SKILL.md 的 Background Tips 一节直接引用了用户当时的提问，是写给那一次对话的回答（PRD-C）。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 `personal-skills/video-production-pip-style/SKILL.md` 和它旁边的方法文件画成（commit 98ae80f）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

### 什么时候不用

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：要做一条视频"])
  vlog{"纯粹对着镜头讲的 vlog，<br/>不需要引用材料吗？"}
  tut{"是录屏或教程类内容<br/>（另一种形式）吗？"}
  minEdit{"是几乎不剪辑的视频吗？（这种风格<br/>需要大量后期制作）"}
  notFor(["结束：这种情况不用这个 skill"])
  toWork(["转到：Production Workflow，<br/>Phase 1 到 Phase 3"])
  start --> vlog
  vlog -->|"是"| notFor
  vlog -->|"否"| tut
  tut -->|"是"| notFor
  tut -->|"否"| minEdit
  minEdit -->|"是"| notFor
  minEdit -->|"否"| toWork
```

### 准备：设备和背景

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：选设备和背景"])
  eq{"用哪一套设备？"}
  eqMin["摄像头（至少 1080p）、素色背景、<br/>2 个柔光箱或主光灯、领夹麦、<br/>用来剪辑的电脑"]
  eqRec["单反或微单相机、带三点布光的绿幕、<br/>提词器、电容麦、<br/>2 台或更多显示器"]
  bg{"用哪一种背景方案？"}
  a1["哑光的浅灰或白色背景布；用 2 个柔光箱<br/>打匀（左右各一个，45 度）；<br/>人离背景布 3-6 英尺"]
  aDone["干净、专业，不需要抠像"]
  z1["坐在整洁的架子或墙前 3-6 英尺，<br/>大光圈虚化；背景放一盏暖灯和植物，<br/>脸上打柔光"]
  b1["绿幕加三点布光"]
  b2[["后期抠像（DaVinci Resolve：<br/>3D Keyer、Qualifier 选绿色、<br/>Clean Black and White、<br/>Spill suppression）"]]
  brand{"想用绿色背景作为<br/>品牌的标志色吗？"}
  g1["1. 绿幕只用来抠像"]
  g2["2. 换成纯绿色渐变（品牌绿，<br/>不是抠像绿），饱和度<br/>约 30%"]
  g3["3. 加一点暗角或灯光效果，<br/>让它看起来是有意为之"]
  repl{"换成哪一种背景？"}
  r1["浅灰渐变"]
  r2["带 logo 和品牌色的<br/>定制背景"]
  r3["轻微的动态背景（流动的<br/>渐变、粒子效果）"]
  r4["虚化的办公室或书架<br/>（最接近样例视频）"]
  req["定制背景应当干净、不杂乱，和肤色、发色<br/>有反差，不要花哨或分散注意力，<br/>颜色要和你的品牌一致"]
  done(["结束：背景准备好了"])
  start --> eq
  eq -->|"最简（起步）"| eqMin
  eq -->|"推荐"| eqRec
  eqMin --> bg
  eqRec --> bg
  bg -->|"Option 0：真实房间<br/>（最接近样例）"| z1
  z1 --> done
  bg -->|"Option A：实体背景布<br/>（求简单）"| a1
  bg -->|"Option B：绿幕<br/>（求灵活）"| b1
  a1 --> aDone
  aDone --> done
  b1 --> b2
  b2 --> brand
  brand -->|"是"| g1
  brand -->|"否"| repl
  g1 --> g2
  g2 --> g3
  g3 --> req
  repl -->|"浅灰渐变"| r1
  repl -->|"定制品牌背景"| r2
  repl -->|"轻微动态"| r3
  repl -->|"虚化的房间照片"| r4
  r1 --> req
  r2 --> req
  r3 --> req
  r4 --> req
  req --> done
```

### 一个场景用全屏出镜还是 PiP

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：脚本里的一个场景"])
  st{"是哪一种场景？"}
  full(["结束：全屏出镜"])
  pip(["结束：PiP，文章放在浅灰底板上"])
  clip(["结束：全屏片段，不放讲话人"])
  card(["结束：全屏出镜，下方加文字卡"])
  pipChart(["结束：PiP + 全屏图表"])
  start --> st
  st -->|"开场的钩子（10-20 秒内<br/>就接片段或标题）"| full
  st -->|"转场或铺垫<br/>（新的一节开始）"| full
  st -->|"引用来源<br/>（标题、文章、网站）"| pip
  st -->|"别人在说话<br/>（电视采访、YouTube 片段）"| clip
  st -->|"对内容做反应<br/>（紧跟在片段或引用之后）"| full
  st -->|"解释一个名词"| card
  st -->|"情绪时刻<br/>（严肃的结论、观点）"| full
  st -->|"深入讲数据<br/>（统计和图表）"| pipChart
  st -->|"结尾<br/>（收尾、CTA）"| full
```

### Production Workflow：Phase 1 到 Phase 3

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Production Workflow"])
  ph1["Phase 1：写脚本；每次换画面都加标记：<br/>FULL、PIP 或 CLIP"]
  dens["占比约 FULL 50%、PIP 30%、CLIP 20%，<br/>录之前先加一遍时间；<br/>每 10-30 秒换一个新画面"]
  ph2["Phase 2：录制出镜讲话"]
  r1["1. 布置好背景和灯光"]
  r2["2. 把整份脚本录成出镜讲话<br/>（先不放引用内容）"]
  r3["3. 用提词器，讲得更顺"]
  r4{"4. 能录 4K 吗？"}
  rec4k["用 4K 录"]
  recHi["用能达到的最高画质录"]
  r5["5. 眼睛一直看镜头"]
  r6["6. 手势自然：PiP 里看不到手，<br/>但上半身的肢体语言有用"]
  ph3["Phase 3：收集所有要展示的内容：文章截图<br/>（整页，不裁剪）、标题、视频片段、社交媒体<br/>帖子、自己做的图和标注、数据图表"]
  chart{"需要自己做数据图表吗？"}
  mk[["用 Canva 或 Flourish 做"]]
  org["把材料按脚本的章节<br/>分文件夹整理"]
  toP4(["转到：Phase 4"])
  start --> ph1
  ph1 --> dens
  dens --> ph2
  ph2 --> r1
  r1 --> r2
  r2 --> r3
  r3 --> r4
  r4 -->|"是"| rec4k
  r4 -->|"否"| recHi
  rec4k --> r5
  recHi --> r5
  r5 --> r6
  r6 --> ph3
  ph3 --> chart
  chart -->|"是"| mk
  chart -->|"否"| org
  mk --> org
  org --> toP4
```

### Phase 4：在 DaVinci Resolve 里做 PiP 剪辑

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Phase 4：在 DaVinci Resolve 里<br/>做 PiP 剪辑"])
  s1["1. 导入出镜讲话的视频<br/>和所有引用材料"]
  s2["2. 布置时间线，每一节：<br/>Track 1 放引用内容和片段，<br/>Track 2 放出镜讲话（全屏或圆形，<br/>放片段时留空）"]
  ver{"3. 做 PiP 效果：<br/>Resolve 是 21 或更新吗？"}
  s3["把 Picture in Picture 效果拖到出镜片段上；<br/>Rounding 设 1，宽约画面的 22%；<br/>用 Content 的三项把脸放进圆里"]
  s3old["在 Color 页画圆形窗口，加 Add Alpha Output<br/>并接上蓝色输出（不接，圆外是黑的）；<br/>再用 Transform 缩小"]
  pos{"引用内容在左侧中部<br/>留出位置了吗？"}
  left["默认放左侧中部：圆心离左边<br/>约 16-18%，<br/>上下居中"]
  other["右侧、上方或中间：图表或文章<br/>哪里有空就放哪里"]
  border{"加边框吗？（可选）"}
  bord["细的白色边框"]
  s4{"4. 把引用内容放在 Track 1：<br/>是哪一种？"}
  img["网站或照片：可以铺满屏幕"]
  clip["视频片段：全屏，不放圆形小窗；<br/>片中人说话时留原声"]
  chart["标题、文章、图表：放在浅灰底板上，<br/>在圆形小窗旁边，不要互相挡住"]
  s5{"5. 转场：是哪一种切换？"}
  t1["用关键帧做约半秒的缩小动画，<br/>不再叠加溶解"]
  key["PiP 关键帧：第 0 帧全屏，Rounding 0；<br/>第 6 帧正在缩小；第 12 帧到位；<br/>ease-in 和 ease-out；具体数值未验证，<br/>调一次后复制给别的片段"]
  t2["硬切（尽量少用转场）"]
  t3["用 0.5 秒 cross dissolve 回到<br/>全屏出镜"]
  toP5(["转到：Phase 5 和 Exit Criteria"])
  start --> s1
  s1 --> s2
  s2 --> ver
  ver -->|"是"| s3
  ver -->|"否"| s3old
  s3 --> pos
  s3old --> pos
  pos -->|"是"| left
  pos -->|"否"| other
  left --> border
  other --> border
  border -->|"是"| bord
  border -->|"否"| s4
  bord --> s4
  s4 -->|"网站或照片"| img
  s4 -->|"视频片段"| clip
  s4 -->|"标题、文章或图表"| chart
  img --> s5
  clip --> s5
  chart --> s5
  s5 -->|"从全屏出镜切到 PiP"| t1
  s5 -->|"两个引用之间"| t2
  s5 -->|"新的一节开始"| t3
  t1 --> key
  key --> toP5
  t2 --> toP5
  t3 --> toP5
```

### Reuse the PiP：下一个片段复用

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：下一个片段复用 PiP"])
  m1["1. 选中做好的 PiP 片段，复制"]
  m2["2. 选中别的出镜片段，<br/>Edit，Paste Attributes"]
  m3(["结束：3. 勾选 Picture in Picture，Apply；<br/>按引用内容挪动圆形"])
  start --> m1
  m1 --> m2
  m2 --> m3
```

### Phase 5 和 Exit Criteria：音频、润色和完成标准

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Phase 5：音频和润色"])
  a1["1. 音量：人声峰值 -6 到 -3 dBFS，<br/>成片约 -14 LUFS"]
  a2["2. 背景音乐：低沉的持续音或氛围音，<br/>比人声低约 25 dB，说话时压低"]
  a3["3. 引用文字标签：每个引用都加一个小的来源<br/>标签，在素材下方，不碰圆形小窗；半透明<br/>黑底上的白色无衬线字；淡入后<br/>和引用一起留在画面上"]
  point{"4. 要指出引用里的<br/>某个地方吗？"}
  callout["加一个不显眼的黄色圆圈或箭头<br/>动画（时长 0.5 秒）"]
  a5["5. 调色：出镜画面略偏暖<br/>（色温 +200K）"]
  a6["6. 导出：1080p 或 4K，24fps 或 30fps"]
  x1{"Exit 1. 脚本里每个 PIP 都有 PiP 剪辑，<br/>每个 CLIP 都有片段吗？"}
  x2{"Exit 2. 每个引用都有<br/>看得见的来源标签吗？"}
  x3{"Exit 3. PiP 动画流畅<br/>（不突兀）吗？"}
  x4{"Exit 4. 音频干净（没有背景<br/>噪音，音量一致）吗？"}
  x5{"Exit 5. 最终导出的文件按导出的<br/>分辨率（1080p 或 4K）<br/>能正常播放吗？"}
  x6{"Exit 6. 总时长和计划的<br/>脚本长度一致吗？"}
  toP4(["转到：Phase 4，改好 PiP，<br/>再走一遍 Phase 5"])
  len[/"告诉用户差多少，问：<br/>剪短，还是接受这个时长？"/]
  lenPick{"用户选哪个？"}
  done(["结束：视频完成"])
  start --> a1
  a1 --> a2
  a2 --> a3
  a3 --> point
  point -->|"是"| callout
  point -->|"否"| a5
  callout --> a5
  a5 --> a6
  a6 --> x1
  x1 -->|"是"| x2
  x1 -->|"否"| toP4
  x2 -->|"是"| x3
  x2 -->|"否：补上标签"| a3
  x3 -->|"是"| x4
  x3 -->|"否"| toP4
  x4 -->|"是"| x5
  x4 -->|"否：重调音频；噪音在<br/>原始录音里就重录那一段"| a1
  x5 -->|"是"| x6
  x5 -->|"否：重新导出"| a6
  x6 -->|"是"| done
  x6 -->|"否"| len
  len --> lenPick
  lenPick -->|"接受"| done
  lenPick -->|"剪短"| toP4
```

### Playbook：视频结构

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：视频的结构"])
  o1["Opening，00-10 秒。全屏出镜：<br/>钩子、大胆的论断"]
  o2["10-30 秒。片段：大家都看到的新闻"]
  o3["30-70 秒。全屏出镜，中间插 10 秒<br/>另一个声音的片段"]
  o4["70-90 秒。PiP：两个标题"]
  o5["90-100 秒。全屏出镜：<br/>这支视频回答什么"]
  b1["Body Section。全屏出镜，20-40 秒：<br/>论点，或上一个片段说明什么"]
  b2["PiP，20-40 秒：1-3 个标题，<br/>或一张标出重点的图表"]
  b3["全屏出镜，20-40 秒：你的分析；<br/>要解释名词时加文字卡"]
  b4["片段，10-30 秒：<br/>别人也这么说，或说法相反"]
  more{"还有下一个 Body Section 吗？<br/>（这个模式重复）"}
  e1["Ending，最后 60 秒，全屏出镜：有感染力<br/>或有力的结论；行动号召（订阅、<br/>评论）；接下来看什么"]
  done(["结束"])
  start --> o1
  o1 --> o2
  o2 --> o3
  o3 --> o4
  o4 --> o5
  o5 --> b1
  b1 --> b2
  b2 --> b3
  b3 --> b4
  b4 --> more
  more -->|"是"| b1
  more -->|"否"| e1
  e1 --> done
```

### Checklist：检查清单

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Checklist"])
  pre1["Pre-Production：写带 FULL、PIP 和 CLIP<br/>标记的脚本，核对占比；收集所有引用材料<br/>（文章、片段、图表）"]
  gs1{"用绿幕吗？"}
  pre2["做定制背景"]
  pre3["测试灯光和音量"]
  pr1["Production：录下所有出镜讲话的段落<br/>（一条连续的镜头）；录下<br/>其他需要的旁白"]
  scr{"需要录屏吗？"}
  pr2["录屏"]
  pr3["导出引用用的片段和图片"]
  po1["Post-Production：把所有素材导入<br/>时间线；给标了 PIP 的段落<br/>加上 PiP 效果"]
  gs2{"用绿幕吗？"}
  po2["抠掉绿幕"]
  po3["替换背景；加引用<br/>来源标签；在关键数据上<br/>加标注和高亮"]
  po4["加背景音乐；混音；<br/>给出镜画面调色；<br/>加片头和片尾"]
  done(["结束：导出最终视频"])
  start --> pre1
  pre1 --> gs1
  gs1 -->|"是"| pre2
  gs1 -->|"否"| pre3
  pre2 --> pre3
  pre3 --> pr1
  pr1 --> scr
  scr -->|"是"| pr2
  scr -->|"否"| pr3
  pr2 --> pr3
  pr3 --> po1
  po1 --> gs2
  gs2 -->|"是"| po2
  gs2 -->|"否"| po3
  po2 --> po3
  po3 --> po4
  po4 --> done
```

### Common Anti-Patterns：常见反模式

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：检查剪辑里有没有反模式"])
  big{"PiP 比屏幕宽度的约 22%<br/>大很多吗？"}
  bigFix["看起来业余：圆形应该约占<br/>屏幕宽度的 22%"]
  small{"PiP 小到认不出人吗？"}
  smallFix["应该仍然认得出人；<br/>在手机尺寸上试一下"]
  label{"没有来源标签吗？"}
  labelFix["观众需要知道引用<br/>来自哪里"]
  static{"PiP 是静态的吗？"}
  staticFix["给缩小加动画（ease in 和 ease out），<br/>否则看起来很突兀"]
  busy{"内容和 PiP 同时在屏幕上，而 PiP 那一角<br/>后面有抢眼的文字或人脸吗？"}
  busyFix["PiP 后面的背景，在那一角<br/>不应该有抢眼的文字或人脸"]
  sparse{"一分钟只有一个引用吗？"}
  sparseFix["这种风格要求很高的引用密度"]
  react{"PiP 里的讲者没有反应吗？"}
  reactFix["点头、做表情、动一动上半身：你仍然是<br/>主讲人，不是角落里一张被动的脸"]
  done(["结束"])
  start --> big
  big -->|"是"| bigFix
  big -->|"否"| small
  bigFix --> small
  small -->|"是"| smallFix
  small -->|"否"| label
  smallFix --> label
  label -->|"是"| labelFix
  label -->|"否"| static
  labelFix --> static
  static -->|"是"| staticFix
  static -->|"否"| busy
  staticFix --> busy
  busy -->|"是"| busyFix
  busy -->|"否"| sparse
  busyFix --> sparse
  sparse -->|"是"| sparseFix
  sparse -->|"否"| react
  sparseFix --> react
  react -->|"是"| reactFix
  react -->|"否"| done
  reactFix --> done
```

## Testing Decisions

本 skill 没有自动测试或评测集。
剪辑步骤对照过 DaVinci Resolve 21.1 的官方手册，没有在软件里实际做过，见 QUES-D。
2026-12-27 用小模型按旧版和新版各写了一份 8 分钟的拍摄计划来比较（ARD-I）。
是否好用，目前只能拍一支视频后人工判断。

## Out of Scope

纯口播 vlog、录屏教程、几乎不剪辑的视频（DSGN-A；SKILL.md 的 `when_not_to_use`）。
选题研究和写稿（交给 youtube-research-pipeline）。

## Further Notes

需求见 [PRD](../prd/video-production-pip-style-prd.md)，决策见 [decision-history](../decision-history/video-production-pip-style-decision-history.md)。
skill-factory 整体设计见 [parent design](../../../design/skill-factory-design.md)。
逐帧统计、背景色值和转场时间线，见一个私有视频项目里的分析报告（commit 56b2585）。

## Alternatives Considered

只用绿幕：没有采用；首推真实房间，素色背景和绿幕作为备选（ARD-C、ARD-I）。
用脚本自动合成 PiP：对话里没有讨论，当前是手工指南（ARD-D）。
参考多支视频取平均：对话里没有讨论，当前只用一支样例（ARD-E）。

## Drawbacks

所有数字来自一支视频，换一位博主或换一期节目，比例可能不同。
SKILL.md 里有写给那一次对话的段落（Your Specific Questions），别人用时会觉得突兀。
指南绑定 DaVinci Resolve，用其他剪辑软件的人要自己换算参数。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| 圆形小窗做得太大，看起来业余 | SKILL.md 的尺寸已统一为实测的约占画面宽 22%，反模式里也写了这一条（ARD-H、QUES-C） |
| 关键帧的具体数值没有在 Resolve 里实测过，第一次做时要自己调 | SKILL.md 已去掉旧坐标，写明先调好一次再照抄；见 QUES-D |
| 分析报告在另一个项目里，项目删掉后来源就断了 | 本篇和 decision-history 已摘录主要数字；是否搬进本仓库见 QUES-F |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 用户说的"望着"指什么（PRD-A）？ | 不确定；SKILL.md 按新闻文章和社交媒体帖子处理。留着：这个词的意思只有用户知道。 | cicidi | no |
| QUES-B | "把我的视频做成这种类型"是要指南还是自动工具（PRD-E）？ | 当前只有手工指南。留着：做成自动工具是一个新程序，而且只有用户知道原意。 | cicidi | no |
| QUES-C | PiP 框到底多大？ | 已定：实测为圆形，直径约占画面宽 22%（ARD-H）。原先 SKILL.md 同时写了占宽 25% 到 30%、缩放 50% 到 55%、不超过屏幕 25%，三者不一致。原始分析报告也自相矛盾：占宽 25% 到 30%，又写占面积约 25% | cicidi | no |
| QUES-D | 关键帧和宏的参数在 DaVinci Resolve 里是否可用？ | 一半已答：原来的宏和圆形遮罩步骤照手册做不出来，已换成 Resolve 21.1 手册写的做法（ARD-I）。留着：没有在软件里实测，关键帧的具体数值仍未验证。 | cicidi | no |
| QUES-E | 要不要再分析几支视频，校正 74% 等数字？ | 已定：74% 已被重新数过的数取代（ARD-I）；仍然只看一支视频。已定（agent 按用户 2026-12-25「别再问我了」定）：现在不再分析。`SKILL.md` 的 Analysis Source 一节已写明数字来自一支视频，当参考用 | cicidi | no |
| QUES-F | 分析报告要不要搬进本仓库？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不搬。原项目是私有的，本仓库是公开的；主要数字已摘录在本篇和 decision-history | cicidi | no |
| QUES-G | 本 skill 要不要留在 git 里？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：留在 git 里。skill-factory 的 ARD-H（2026-12-14）已定 `personal-skills/` 继续公开 | cicidi | no |
| QUES-H | 导出 4K 时，完成标准第 5 条怎么算？`SKILL.md` 第 242 行 "Export: 1080p or 4K"；第 366 行 "The final export plays correctly at 1080p" | 已定（agent 按用户 2026-12-25「别再问我了」定）：两种都行。完成标准第 5 条改成按导出的分辨率检查，`SKILL.md` 已改 | cicidi | no |
| QUES-I | PiP 里要不要打手势？`SKILL.md` 第 174 行 "your hands won't be visible in PiP"；第 356 行 "In PiP, nod, react, gesture" | 已定（agent 按用户 2026-12-25「别再问我了」定）：PiP 里看不见手，反模式那一条改成点头、做表情、动上半身；Phase 2 那句保留。`SKILL.md` 已改 | cicidi | no |

## Reversibility

所有改动都落在 git 跟踪的 `personal-skills/video-production-pip-style/SKILL.md`，用 `git revert` 即可撤回。
已安装的副本要更新安装才同步（skill-factory 的 [DSGN-AA](../../../design/skill-factory-design-verify-upgrade.md)）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：按 SKILL.md 写出 video-production-pip-style 的 design，引用 PRD-A 到 PRD-E |
| — | 2026-11-24 | DSGN-I 改指 spec-write（ARD-G）；QUES-C 补上原始报告的证据 |
| — | 2026-11-24 | QUES-C 已答：PiP 实测（ARD-H） |
| — | 2026-12-25 | 回退一节：副本靠更新安装同步，不再是重跑 `install.sh`（walter-worker 的 install-and-uninstall） |
| — | 2026-12-25 | 新增 Flow 一节，画出每一步和每个分支；改 skill 先改 spec |
| — | 2026-12-25 | agent-job-tracker#94：DSGN-B 写明 185 帧和 186 帧是两次取样；新增 QUES-H（导出分辨率）和 QUES-I（PiP 里的手势）；skill 没有改 |
| — | 2026-12-25 | agent-job-tracker#94：`SKILL.md` 第 238 行的 12pt 是个例子，落在第 261 行的 12-14pt 之内，两句可以同时照做，没有改 |
| — | 2026-12-25 | agent 定，用户没有逐条确认：补上完成标准不满足时的 6 处分支，QUES-E、F、G、H、I 已定，QUES-A、B、D 留着；DSGN-H 和 `SKILL.md` 同步改 |
| — | 2026-12-25 | DSGN-B、DSGN-D、DSGN-E 里旧的「右下角、圆角方框」改成 ARD-H 量出来的圆形、左侧居中；`SKILL.md` 早已是这样，没有改 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-27 | DSGN-B 到 DSGN-G 和五张图：画面占比、背景、分镜按重新数过的样例改；PiP 步骤按官方手册改（ARD-I） |
| 0.2.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.2.2 | 2026-12-27 | 更正三处过时的说法：skill 加入后改过；PiP 是圆形小窗、多数在左侧居中，不是角落小框；尺寸矛盾已由 ARD-H 解决、旧坐标已去掉，风险表照此改 |
| 0.2.3 | 2026-12-27 | 回退一节：副本怎么同步只留一句，规则引用 skill-factory 的 DSGN-AA（SDD 的 ARD-EF） |
| 0.2.4 | 2026-12-27 | Out of Scope 第一句注明 DSGN-A（SDD 的 ARD-EF） |
| 0.2.5 | 2026-12-27 | Open Questions：QUES-C 开头的「已答」改成「已定」，QUES-E 的回答前面加上「已定」，回答本身不变（SDD 的 ARD-EH：定了的问题留在表里，带标记） |
| 0.3.0 | 2026-12-27 | SKILL.md 的描述改成以 Use when 开头；写明 PiP 的两次测量各自数了多少帧 |
