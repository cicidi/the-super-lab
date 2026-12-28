---
feature: youtube-summarize
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-11-24
---

# youtube-summarize — YouTube 视频转写与总结

本篇说明 `youtube-summarize` 这个 skill 现在怎么工作。
源文件：`personal-skills/youtube-summarize/SKILL.md`（2026-07-18 分四次提交写成，最后一次是 commit d64e05c；之后的改动见本篇的 Change Log）。

## Problem Statement

做频道调研时，要知道几十个同类频道的视频讲了什么，一条条看完太慢（PRD-B）。
很多视频没有字幕，只有声音或烧进画面的硬字幕（PRD-D）。
语音识别和文字识别的结果错误很多，尤其是中英混说的专业术语，不能原样使用（PRD-F）。

## Solution

一个 skill，给一个链接，按六步走：取视频 id、抓元数据、分层转写、精校、总结、交付。
转写分三层，从最快的开始试，失败才往下一层退（PRD-C、PRD-D、PRD-E）。

## User Stories

- 作为频道运营者，我贴一个链接，拿回一份总结和一份修正过的文字稿。
- 作为研究者，视频没有字幕时，我不用自己下载和转写。

## Implementation Decisions

整个流程写在一份 SKILL.md 里，没有附带脚本；代码片段由运行 skill 的 agent 照着执行。
Whisper 是 OpenAI 开源的语音识别模型；OCR（光学字符识别）指从图片里认出文字。
EasyOCR 是一个支持中英文的开源 OCR 库。yt-dlp 是下载 YouTube 音视频的命令行工具。
兄弟 skill [pic-to-txt](../../pic-to-txt/design/pic-to-txt-design.md) 创建时，agent 读过本 skill 的结构作为参考（会话 b1cdd2d6，2026-07-18）。

## Design

**DSGN-A 触发和范围。** 用户给出 YouTube 链接，想知道内容、要 TL;DR 或要一份干净的文字稿时触发（PRD-B）。
不用于 60 秒以内的 Shorts、下载视频本身、非公开或有年龄限制的视频（SKILL.md 的 `when_not_to_use` 和 When NOT to Use 一节）。
超过 2 小时的视频，用户确认后才处理（PRD-K、QUES-H）。

**DSGN-B 取视频 id。** 从链接的 `v=` 参数，或 `youtu.be/`、`/live/`、`/shorts/`、`/embed/` 后面的路径里取出视频 id（Step 1）。
之后的命令都用 `https://www.youtube.com/watch?v=<id>`，不用原链接：带 `list=` 的链接会让 yt-dlp 下载整个播放列表（2026-12-26 实测一条是 182 个视频）。
只有播放列表、没有视频 id 时，问用户要哪一个。

**DSGN-C 抓元数据和评论。** 用 Playwright 浏览器打开视频页，取标题、频道和订阅数、播放量、上传日期、完整描述、按相关度排的前 20 到 30 条评论（Step 2）。
时长用 yt-dlp 取，视频有没有超过 1 小时和 2 小时两条线都按它判断（DSGN-K）。还在直播的视频没有时长，这时告诉用户等直播结束。
这些信息有两个用途：第三层兜底，以及精校时的上下文（PRD-E、PRD-F）。

**DSGN-D 第一层：字幕接口。** 用 youtube-transcript-api 取手动或自动生成的字幕，拼成带时间戳的全文（PRD-C）。先列出这条视频有哪些语言的字幕，把原声语言排在最前再取。原声语言这样判断：有自动生成的字幕时，以它的语言为准；没有时，按第 2 步的标题和描述判断。不指定语言时，接口只找英文字幕，中文视频就会被误判成没有字幕。
成功就用它当原始文字稿，跳过第二层；它同样要经过精校（QUES-I）。

**DSGN-E 第二层 a：音频加 Whisper。** 没有字幕时，用 yt-dlp 下载 mp3，交给 Whisper 的 `base` 模型转写，有显卡就用显卡（PRD-C、PRD-D）。文字稿逐段带上时间戳。
Whisper 不指定语言时会自动识别，中文、英文和中英混说都能转（PRD-H）。

**DSGN-F 第二层 b：截图加 OCR。** 针对硬字幕：先用 yt-dlp 下载不高于 720p 的视频，再用 ffmpeg 每 10 秒抽一帧，EasyOCR 以中文简体加英文识别每一帧（PRD-D、PRD-H）。每一帧的文字都留下，带上时间；和上一帧相同的不重复记。
两层都有结果时合并。有三种情况才跑这一层：Whisper 结果稀疏；从视频页面、描述或评论已经知道画面上有重要文字或硬字幕；用户确认有硬字幕（QUES-J）。

**DSGN-G 第三层：只用元数据。** 前面都失败时，只用 DSGN-C 抓到的信息写总结，不出文字稿（PRD-E）。

**DSGN-H 精校。** 把原始转写、标题、描述、评论、频道主题一起交给 LLM，要求按上下文改正听错的术语（PRD-F）。
规则：不改说话人的观点；不加原文没有的内容；拿不准的改动用方括号标出；保留时间戳；输出纯文本。
第一层和第二层的结果都必须经过这一步，原始输出不能当最终文字稿（QUES-I）。

**DSGN-I 结构化总结。** 从精校后的文字稿（第三层时从元数据）写出五块：一句话核心观点、3 到 7 条要点、目标观众、可操作建议、值得引用的话或数据（PRD-B）。

**DSGN-J 交付。** 返回三样东西：存成文本文件的文字稿、内联的 markdown 总结、处理报告（用了哪几层、耗时、置信度说明）（PRD-G）。
文字稿必须保存，默认存到当前工作目录，文件名是 `<视频 id>-transcript.txt`，并把完整路径告诉用户。
已有同名文件就在名字后面加编号，不覆盖；清理临时文件时不能碰它（QUES-C）。

**DSGN-K 质量门。** 必须先试第一层再下载；精校前必须先抓元数据；第一层和第二层之后都必须精校；必须报告用了哪几层。
必须支持中英文；处理完必须删掉音频和截帧等临时文件；处理超过 1 小时的视频之前，必须提醒用户。
超过 2 小时的视频，没有用户确认不处理（PRD-K；Anti-Patterns 一节）。

**DSGN-L 存放位置。** skill 文件在本仓库的 `personal-skills/youtube-summarize/`，业务项目只把它列为推荐 skill（PRD-I）。

**DSGN-M 尚未落地的需求。** 到 GitHub 找现成 skill 的结果从未汇报（PRD-A），见 QUES-A。
和 `youtube-research-pipeline` 合成一个、开头先问要做什么的 `/youtube`，2026-08-02 推迟后没有再做（PRD-J），见 QUES-B。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 `personal-skills/youtube-summarize/SKILL.md` 和它旁边的方法文件画成（commit 98ae80f）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

### Step 1 到 Step 3：视频 ID、元数据和 Tier 1 字幕

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：用户给出一个 YouTube URL"])
  s1["Step 1：解析 YouTube URL，<br/>取出视频 ID"]
  form{"URL 是哪种形式？"}
  vParam["取 v= 参数"]
  short["取路径部分"]
  askWhich[/"没有视频 ID：问用户<br/>要列表里的哪一个"/]
  dur[["用 yt-dlp 取时长，<br/>按「视频时长规则」判断"]]
  s2[["Step 2：用 Playwright 浏览器打开视频页面；<br/>取出标题、频道名、订阅数、播放量、<br/>上传日期、完整描述，以及按相关度<br/>排在最前的 20-30 条评论"]]
  use["这些数据供 Tier 3 退路和文字稿精校使用；<br/>MUST 在精校这一步之前取到"]
  t1[["Step 3，Tier 1：用 youtube-transcript-api<br/>取字幕；MUST 先试这一步，<br/>再试任何下载的办法"]]
  ok{"取到了吗？"}
  join["把所有片段合成一份<br/>带时间戳的文字稿"]
  truth["用它当原始文字稿：跳过 Tier 2，<br/>但仍要在 Step 4 精校"]
  toS4(["转到：Step 4 到 Step 6"])
  toT2(["转到：Step 3，Tier 2"])
  start --> s1
  s1 --> form
  form -->|"带 v= 参数"| vParam
  form -->|"路径里带 ID：youtu.be、<br/>live、shorts、embed"| short
  form -->|"只有播放列表"| askWhich
  askWhich --> s1
  vParam --> s2
  short --> s2
  s2 --> dur
  dur --> use
  use --> t1
  t1 --> ok
  ok -->|"是"| join
  ok -->|"没有字幕可取"| toT2
  join --> truth
  truth --> toS4
```

### Step 3，Tier 2：音频转写和截图 OCR

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Step 3，Tier 2，<br/>没有字幕可取"])
  has{"这个视频有什么？<br/>（Tier Selection Heuristic）"}
  a1[["Tier 2a 1. 用 yt-dlp 把音频下载成 mp3，<br/>放进临时目录"]]
  a2[["Tier 2a 2. 用 Whisper 的 base 模型转写<br/>（有 GPU 就用 GPU）"]]
  sparse{"Tier 2a 转出来的内容很少吗？"}
  subs{"已知画面上有重要文字或烧录字幕，<br/>或者用户确认有烧录字幕吗？"}
  noB["不要尝试 Tier 2b"]
  b1[["Tier 2b 1. 用 yt-dlp 下载视频；用 ffmpeg 按间隔<br/>抽帧（每 10 秒一帧），<br/>不要对每一帧都跑 OCR"]]
  b2[["Tier 2b 2. 对每一帧跑 easyocr<br/>（中文和英文）"]]
  both{"Whisper 的输出和 OCR 的文字<br/>都有吗？"}
  b3["Tier 2b 3. 把 OCR 的文字<br/>和 Whisper 的输出合并"]
  toS4(["转到：Step 4 到 Step 6"])
  start --> has
  has -->|"没有字幕，有音频"| a1
  has -->|"有音频，也有烧录字幕"| a1
  has -->|"只有烧录字幕"| b1
  a1 --> a2
  a2 --> sparse
  sparse -->|"是"| b1
  sparse -->|"否"| subs
  subs -->|"是"| b1
  subs -->|"否"| noB
  noB --> toS4
  b1 --> b2
  b2 --> both
  both -->|"是"| b3
  both -->|"否"| toS4
  b3 --> toS4
```

### Step 4 到 Step 6：精校、总结和交付

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Step 4 到 Step 6，<br/>Step 3 已结束"])
  failed{"各层转写都失败了吗？"}
  t3["Tier 3：只用 Step 2 取到的元数据和评论；<br/>这样只有总结，没有文字稿文档"]
  s4["Step 4：文字稿精校；原始文字稿<br/>不能直接使用"]
  s41["1. 备齐上下文材料：原始文字稿、视频标题、<br/>完整描述、最前的 20-30 条观众评论、<br/>频道名和频道主题"]
  s42["2. 让 LLM 带着这些上下文审阅并改正<br/>原始文字稿；不要改变说话人的语气和观点，<br/>不要加原文不支持的内容"]
  unsure{"有拿不准的改动吗？"}
  flag["用方括号标出来"]
  stamps{"有时间戳吗？"}
  keepTs["保留时间戳"]
  s43["3. 输出干净的纯文本：一份改正后的<br/>文字稿文档，存到当前工作目录的<br/>VIDEO_ID-transcript.txt；<br/>有同名文件就加编号，不覆盖"]
  s5["Step 5：生成结构化总结：核心论点、<br/>3-7 个要点、目标受众、<br/>值得引用的原话和数据"]
  act{"适合给出可执行的建议吗？"}
  takeaways["加上可执行的建议：观众看完后<br/>可以具体去做的事"]
  s6["Step 6：把结果交给用户"]
  hasT{"有改正后的文字稿吗？"}
  s61["1. 改正后的文字稿：<br/>告诉用户文件的完整路径"]
  s62["2. 结构化总结，用 markdown 直接写在回复里"]
  s63["3. 处理报告：用了哪几层、<br/>时长、对可信度的说明"]
  clean["清理临时文件（音频、帧图），<br/>不删文字稿"]
  done(["结束"])
  start --> failed
  failed -->|"是"| t3
  failed -->|"否"| s4
  t3 --> s5
  s4 --> s41
  s41 --> s42
  s42 --> unsure
  unsure -->|"是"| flag
  unsure -->|"否"| stamps
  flag --> stamps
  stamps -->|"是"| keepTs
  stamps -->|"否"| s43
  keepTs --> s43
  s43 --> s5
  s5 --> act
  act -->|"是"| takeaways
  act -->|"否"| s6
  takeaways --> s6
  s6 --> hasT
  hasT -->|"是"| s61
  hasT -->|"否（Tier 3）"| s62
  s61 --> s62
  s62 --> s63
  s63 --> clean
  clean --> done
```

### 视频时长规则

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Step 2 取到时长之后"])
  live{"还在直播，<br/>没有时长吗？"}
  wait(["停止：告诉用户等直播结束"])
  h1{"视频超过 1 小时吗？"}
  warn[/"处理之前先提醒用户"/]
  h2{"视频超过 2 小时吗？"}
  ask[/"请用户确认"/]
  conf{"用户确认了吗？"}
  go(["结束：处理这个视频"])
  stop(["停止：不要处理这个视频"])
  start --> live
  live -->|"是"| wait
  live -->|"否"| h1
  h1 -->|"是"| warn
  h1 -->|"否"| go
  warn --> h2
  h2 -->|"是"| ask
  h2 -->|"否"| go
  ask --> conf
  conf -->|"是"| go
  conf -->|"否"| stop
```

## Testing Decisions

本 skill 没有自动测试或评测集，目录下只有 SKILL.md 一个文件。
创建当晚用两条视频人工跑过：一条中文视频没有字幕，走第二层 a 并精校；一条英文视频有字幕，走第一层（ee946b73，2026-07-18）。
当时服务器上的 PyTorch 是 CPU 版，Whisper 跑在 CPU 上；后来重装显卡版才用上 GPU（同一会话）。

## Out of Scope

60 秒以内的 Shorts、下载视频本身、非公开或有年龄限制的视频，都不用本 skill（SKILL.md 的 `when_not_to_use` 和 When NOT to Use 一节）。
批量处理整个频道也不在本 skill 里；当晚的 40 个频道批量转写是 agent 另写脚本完成的（ee946b73，2026-07-18），见 QUES-E。

## Further Notes

需求见 [PRD](../prd/youtube-summarize-prd.md)，决策见 [decision-history](../decision-history/youtube-summarize-decision-history.md)。
本地音频转写另有兄弟 skill [transcribe-audio](../../transcribe-audio/design/transcribe-audio-design.md)，两者的 Whisper 用法重复，那边的 QUES-B 已经记下。
首版只读网页的写法可用 `git show db0261d` 查看。

## Alternatives Considered

只读网页上的标题、描述和评论：首版这样做，约 5 分钟后被三层转写取代（ARD-G、ARD-E）。
只靠 yt-dlp 下载字幕：agent 实测后发现很多视频没有字幕，改用字幕接口加 Whisper 退路（ARD-E）。
直接用 Whisper 或 OCR 的原始输出：被否决，改为必须精校（ARD-B）。

## Drawbacks

会离开本机的数据（SKILL.md 开头写明）：只有对那一个视频的请求；Whisper 和 OCR 都在本机跑。

Whisper 固定使用 `base` 模型（DSGN-E），中文准确率有限；兄弟 skill transcribe-audio 有显卡时中文默认用 `large`（transcribe-audio 的 [DSGN-C](../../transcribe-audio/design/transcribe-audio-design.md)），见 QUES-D。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| 清理临时文件时把文字稿也删了 | 当晚真的发生过，用户追问文字稿去哪了（PRD-G）；现在规定了保存位置，清理时不碰它（DSGN-J） |
| 文字稿全挤在一行，看起来像没转完 | 当晚一条 30 分钟视频就这样，用户问"why transcript so short"（ee946b73，history.jsonl）；SKILL.md 没有排版规则 |
| 机器有显卡但 PyTorch 是 CPU 版，Whisper 很慢 | 当晚重装显卡版解决（ee946b73）；SKILL.md 只说"有显卡就用"，不检查 |
| 精校时 LLM 编造内容 | 提示词禁止加原文没有的内容，拿不准的用方括号标出（DSGN-H） |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 要不要补做 GitHub 搜索，和现成的开源 skill 比一比（PRD-A）？ | 从未汇报过搜索结果。留着：要上网搜索和比较，这次不能联网；要不要换成现成的 skill 也得用户定 | cicidi | no |
| QUES-B | 要不要把本 skill 和 youtube-research-pipeline 合成 `/youtube`（PRD-J）？ | 2026-08-02 推迟，用户回的"B"含义不明。留着：要合并、去掉一个 skill，而且用户回的"B"是什么意思只有用户知道 | cicidi | no |
| QUES-C | 文字稿要不要改成必须保存，并规定保存位置（PRD-G）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：改成必须保存，因为用户追问过文字稿去哪了（PRD-G）。默认存到当前工作目录的 `<视频 id>-transcript.txt`，不覆盖已有文件，并告诉用户完整路径（DSGN-J） | cicidi | no |
| QUES-D | 转写要不要改用 transcribe-audio，或按语言选模型？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不改，继续固定用 `base`，和现在的 SKILL.md 一致。中文准确率有限这一点仍记在 Drawbacks；用户要更准时可以另用 transcribe-audio | cicidi | no |
| QUES-E | 要不要支持一次处理一个频道最近一年的视频？ | 当晚用户要过，agent 另写了脚本，skill 没有。留着：批量处理是一个新的大功能，要用户决定做不做 | cicidi | no |
| QUES-F | 第一层与第二层 a 的先后、1 小时和 2 小时两条线，以哪个为准？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：永远先试第一层；第二层 a 只给没有字幕的视频用。超过 1 小时先提醒，超过 2 小时要用户确认（质量门的写法） | cicidi | no |
| QUES-G | "把skill 放到initiative 里面"是不是指只登记为推荐 skill（PRD-I）？ | agent 这样理解，用户没确认。留着：用户这句话是什么意思，只有用户知道 | cicidi | no |
| QUES-H | 超过 2 小时的视频是不处理，还是用户确认后处理？`SKILL.md` 第 29 行和第 56 行（When NOT to Use："Video is over 2 hours long"）；第 243 行 "Do NOT process videos over 2 hours without user confirmation" | 已定（agent 按用户 2026-12-25「别再问我了」定）：用户确认后处理，流程图本来就这样画。When NOT to Use 去掉这一条，另写一句说明要先确认（DSGN-A、DSGN-K） | cicidi | no |
| QUES-I | Tier 1 拿到的字幕要不要过 Step 4 精校？`SKILL.md` 第 104 行 "this is the ground truth"，第 230 行只要求 "after any Tier 2 transcription"；第 155 行 "The raw transcript CANNOT be used directly"，第 158 行 "from Tier 1, 2a, or 2b" | 已定（agent 按用户 2026-12-25「别再问我了」定）：要过。自动生成的字幕也有错字，流程图本来就这样画。"ground truth" 那句改成"用作原始文字稿"（DSGN-D、DSGN-H） | cicidi | no |
| QUES-J | 什么条件下跑 Tier 2b？`SKILL.md` 第 217 行："Burned-in subs only" 直接用 Tier 2b；第 221 到 223 行："when you know the video has important on-screen text or burned-in subtitles"；第 246 到 247 行："unless Tier 2a produced sparse results or user confirms burned-in subs exist" | 已定（agent 按用户 2026-12-25「别再问我了」定）：按流程图：Whisper 结果稀疏、已经知道画面上有重要文字或硬字幕、用户确认有硬字幕，三者有一个就跑；只有硬字幕的视频直接跑。"已经知道"要有页面、描述或评论作依据，不能猜（DSGN-F） | cicidi | no |

## Reversibility

所有改动都落在 git 跟踪的 `personal-skills/youtube-summarize/SKILL.md`，用 `git revert` 即可撤回。
已安装的副本要更新安装才同步（skill-factory 的 [DSGN-AA](../../../design/skill-factory-design-verify-upgrade.md)）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：按 SKILL.md 写出 youtube-summarize 的 design，引用 PRD-A 到 PRD-J |
| — | 2026-12-25 | 回退一节：副本靠更新安装同步，不再是重跑 `install.sh`（walter-worker 的 install-and-uninstall） |
| — | 2026-12-25 | 新增 Flow 一节，画出每一步和每个分支；改 skill 先改 spec |
| — | 2026-12-25 | agent-job-tracker#94：新增 QUES-H（超过 2 小时）、QUES-I（Tier 1 要不要精校）、QUES-J（Tier 2b 的条件）；skill 没有改 |
| — | 2026-12-25 | QUES-C、D、F、H、I、J 已定，QUES-A、B、E、G 写明为什么留着；DSGN-A、D、F、H、J、K、Flow 和 `SKILL.md` 同步改。都是 agent 按用户「别再问我了」定的，不是用户逐条选的 |
| — | 2026-12-25 | `SKILL.md` 的示例命令对上了：Whisper 读 yt-dlp 写出的同一个文件，第二层 b 补上下载视频的命令，临时文件名都带视频 id；Drawbacks 去掉这一条 |
| — | 2026-12-26 | DSGN-D：先列语言再取字幕（skill-factory 的 ARD-O） |
| — | 2026-12-26 | DSGN-A、DSGN-K 引用新的 PRD-K |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-26 | DSGN-B、C、E、F 和图：只下载这一个视频；先取时长；Whisper 和 OCR 的文字带时间戳，OCR 不再只留最后一帧 |
| 0.2.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.2.2 | 2026-12-27 | 更正开头的「之后没有再改过」：2026-12-25 和 2026-12-26 都改过 SKILL.md |
| 0.2.3 | 2026-12-27 | 回退一节：副本怎么同步只留一句，规则引用 skill-factory 的 DSGN-AA（SDD 的 ARD-EF） |
| 0.2.4 | 2026-12-27 | Drawbacks 里两个模型注明 DSGN-E 和 transcribe-audio 的 DSGN-C（SDD 的 ARD-EF） |
| 0.3.0 | 2026-12-27 | 订正 Drawbacks、DSGN-A、Out of Scope：说法和出处、现在的实现对齐 |
| 0.4.0 | 2026-12-27 | Drawbacks 写明哪些数据会离开本机，SKILL.md 开头也写 |
