---
feature: transcribe-audio
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-11-24
---

# transcribe-audio — 本地显卡音频转文字

本篇说明 `transcribe-audio` 这个 skill 现在怎么工作。
源文件：`personal-skills/transcribe-audio/SKILL.md`（commit ee5f3d5），与 hackathon-video-gen 仓库 commit ca6bb23 的版本完全相同。
下文把 hackathon-video-gen 简称 hvg。

## Problem Statement

用户手里有 m4a 等录音，想得到文字稿（PRD-A）。
没有本 skill 时，create-video-workflow 收集素材只能读文字类素材，音频只能记为缺口。
现在它的 Phase 1 把音频交给本 skill（见 DSGN-G）。
用户有一块好显卡，不想为转写按分钟付钱（PRD-C）。

## Solution

一个只含 SKILL.md 的 skill，指导 agent 在本机调用 Whisper 命令行工具。
流程分五步：查显卡、处理输入、转写、清理、展示结果。没有自带脚本，也不需要 API key（PRD-C）。

## User Stories

- 作为用户，我说"transcribe this"并给一个 m4a，几分钟后拿到文字稿（PRD-A）。
- 作为用户，我有一段中文采访视频，想要带时间戳的中文字幕（SKILL.md 的 Full 例子，PRD-E）。
- 作为 create-video-workflow，Phase 1 遇到音频时交给本 skill，拿回文字再汇总（PRD-D）。

## Implementation Decisions

skill 不写代码，只给出命令和判断规则，由 agent 在终端里执行。
写法改编自 openclaw 项目的 `openai-whisper` skill（SKILL.md 的 Sources 一节；PRD-B）。
Whisper 首次运行会把模型下载到本机缓存，之后离线可用（openclaw 那份 skill 的说明）。

## Design

**DSGN-A 先查显卡。** 用 `nvidia-smi` 查有没有 NVIDIA 显卡（PRD-C）。
没有时提醒用户：CPU 上会慢 5 到 10 倍，应改用 `tiny` 或 `base` 这类小模型。

**DSGN-B 处理输入。** 视频文件（mp4、webm、mkv）先用 ffmpeg 抽出音轨，存成临时 mp3（PRD-A）。
m4a、mp3、wav 直接交给 Whisper。多个文件时用一个简单的 bash 循环批量处理。
没有 ffmpeg 时，请用户自己先把音频抽出来。

**DSGN-C 转写并选模型。** 命令是 `whisper <文件> --model <模型> --output_format <格式> --output_dir <目录>`（PRD-A、PRD-C）。
`--language` 可选；不写时 Whisper 自动识别语言（PRD-E）。
模型从小到大有 tiny、base、small、medium、large，另有可选的 turbo；越大越准，也越慢、越占显存。
默认英文用 medium，中文或中英混合用 large，用户可以改（decision-history 的 ARD-C）。
输出格式有四种：txt 纯文本、srt 带时间戳的字幕、tsv 带时间戳的表格、all 一次输出全部。

**DSGN-D 清理文字稿。** Whisper 在静音段有时会重复同一句话，要删掉（PRD-A）。
整段连成一块时，按停顿或句末分段；可以借 tsv 里的时间间隔判断停顿。
还要删掉模型凭空编出的字幕套话，例如"Thanks for watching"。

**DSGN-E 展示结果。** 告诉用户字数、预计阅读时间、识别出的语言，并预览前 10 行（PRD-A）。
同时提供换模型或指定语言重跑的选项。文字明显不对（语言错、乱码）时，显式加上 `--language` 重跑（PRD-E）。

**DSGN-F 质量门。** 四项检查：有显卡或已提醒用户；音频文件存在且可读；输出非空且通顺；语言符合预期（抽查前几行）。

**DSGN-G 与 create-video-workflow 的衔接。** 在 hvg 里，create-video-workflow 的 Phase 1 把音频，以及抽出音轨的视频，交给本 skill（hvg commit ca6bb23；PRD-D）。
2026-11-24 起，本仓库的 create-video-workflow 也补上了这段分流（[create-video-workflow 的 ARD-P](../../create-video-workflow/decision-history/create-video-workflow-decision-history.md#ard-p)）。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 `personal-skills/transcribe-audio/SKILL.md` 和它旁边的方法文件画成（commit 98ae80f）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

### Step 0 和 Step 1：检查显卡，处理输入

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：用户给出音频或视频"])
  s0[["Step 0：用 nvidia-smi 检查显卡（GPU）"]]
  gpu{"检测到 GPU 了吗？"}
  warn["提醒：没有检测到 GPU，会很慢<br/>（Whisper 在 CPU 上慢 5 到 10 倍）；<br/>改用 --model tiny 或 base"]
  s1["Step 1：处理输入"]
  batch{"3. 是批量（多个文件）吗？"}
  loop["用一个简单的 bash 脚本<br/>逐个处理这些文件"]
  kind{"输入是什么？"}
  ff{"有 ffmpeg 可用吗？"}
  manual(["结束：告诉用户<br/>自己手动提取音频"])
  extract[["1. 先用 ffmpeg 把音频提取成<br/>临时文件夹里的一个 mp3；<br/>然后转写提取出来的音频"]]
  direct["2. 把文件直接交给 Whisper"]
  exists{"音频文件存在，<br/>而且可以读取吗？"}
  toS2(["转到：Step 2"])
  open(["SKILL.md 没有写"])
  start --> s0
  s0 --> gpu
  gpu -->|"是"| s1
  gpu -->|"否"| warn
  warn --> s1
  s1 --> batch
  batch -->|"是"| loop
  batch -->|"否"| kind
  loop --> kind
  kind -->|"视频文件<br/>（mp4、webm、mkv）"| ff
  kind -->|"m4a、mp3 或 wav"| direct
  kind -->|"其他（没有写）"| open
  ff -->|"是"| extract
  ff -->|"否"| manual
  extract --> exists
  direct --> exists
  exists -->|"是"| toS2
  exists -->|"否（没有写）"| open
```

### Step 2：转写

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Step 2，一个确认过的<br/>音频文件可以转写了"])
  over{"用户指定了别的模型吗？"}
  userModel["用用户说的那个模型"]
  gpu{"有 GPU 可用吗？"}
  small["用小一些的模型：tiny 或 base"]
  audio{"音频是什么语言？"}
  medium["默认：medium"]
  large["默认：large"]
  lang{"语言给出了吗？"}
  setLang["加上 --language LANG"]
  autoLang["不加 --language：Whisper 自动识别"]
  fmt{"需要哪种输出？"}
  txt["--output_format txt"]
  srt["--output_format srt"]
  tsv["--output_format tsv"]
  allF["--output_format all"]
  run[["运行本地的 Whisper 命令：whisper AUDIO-FILE<br/>--model MODEL --output_format FORMAT<br/>--output_dir OUTPUT-DIR"]]
  toS3(["转到：Step 3 和 Step 4"])
  open(["SKILL.md 没有写"])
  start --> over
  over -->|"是"| userModel
  over -->|"否"| gpu
  gpu -->|"否"| small
  gpu -->|"是"| audio
  audio -->|"英文"| medium
  audio -->|"中文，或<br/>多种语言混合"| large
  audio -->|"其他（没有写）"| open
  userModel --> lang
  small --> lang
  medium --> lang
  large --> lang
  lang -->|"是"| setLang
  lang -->|"否"| autoLang
  setLang --> fmt
  autoLang --> fmt
  fmt -->|"纯文本：<br/>阅读、搜索"| txt
  fmt -->|"带时间戳的字幕：<br/>视频字幕"| srt
  fmt -->|"带时间戳、用 tab 分隔：<br/>给程序处理"| tsv
  fmt -->|"所有格式：<br/>全部都要"| allF
  txt --> run
  srt --> run
  tsv --> run
  allF --> run
  run --> toS3
```

### Step 2：选模型的表

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：按表选一个模型"])
  when{"什么情况？"}
  tiny(["结束：tiny（约 1 GB 显存，最快，<br/>准确度低）"])
  base(["结束：base（约 1 GB 显存，快，<br/>准确度一般）"])
  small(["结束：small（约 2 GB 显存，速度中等，<br/>准确度还可以）"])
  medium(["结束：medium（约 5 GB 显存，较慢，<br/>准确度好）"])
  large(["结束：large（约 10 GB 显存，最慢，<br/>准确度最好）"])
  inst{"装了 turbo 吗？"}
  turbo(["结束：turbo（约 6 GB 显存，快，<br/>准确度接近 large）"])
  open(["SKILL.md 没有写"])
  start --> when
  when -->|"快速预览，<br/>看音频能不能用"| tiny
  when -->|"音频清楚，<br/>内容简单"| base
  when -->|"播客、会议"| small
  when -->|"大多数转写<br/>的默认选择"| medium
  when -->|"口音重、多种语言<br/>混合、音频嘈杂"| large
  when -->|"速度和准确度<br/>最平衡"| inst
  inst -->|"是"| turbo
  inst -->|"否（没有写）"| open
```

### Step 3 和 Step 4：清理，交给用户

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Step 3 和 Step 4，<br/>Whisper 已经写出原始输出"])
  s3["Step 3：清理转写稿"]
  c1["1. 去掉结尾的静音标记和<br/>重复的句子（Whisper 有时会<br/>在静音处循环）"]
  block{"2. 转写稿读起来<br/>是一整块长文字吗？"}
  para["在自然停顿处分段<br/>（TSV 里时间戳的间隔，<br/>或句子结尾）"]
  halluc{"3. 有编出来的字幕吗？比如<br/>Subtitles by... 或 Thanks for watching"}
  remove["删掉它们"]
  s4["Step 4：把转写稿写到输出文件"]
  filled{"输出文件不是空的，<br/>而且里面是通顺的文字吗？"}
  present["告诉用户：字数、估计的阅读时间、<br/>识别出的语言、前 10 行作为预览"]
  wrong{"转写稿看起来不对吗（语言错了、<br/>文字乱码）？抽查<br/>开头几行"}
  rerun["明确加上 --language 再跑一次"]
  offer[/"提出可以换一个模型<br/>或语言参数再跑一次"/]
  again{"用户要再跑一次吗？"}
  toS2(["转到：Step 2"])
  done(["结束"])
  open(["SKILL.md 没有写"])
  start --> s3
  s3 --> c1
  c1 --> block
  block -->|"是"| para
  block -->|"否"| halluc
  para --> halluc
  halluc -->|"是"| remove
  halluc -->|"否"| s4
  remove --> s4
  s4 --> filled
  filled -->|"是"| present
  filled -->|"否（没有写）"| open
  present --> wrong
  wrong -->|"是"| rerun
  wrong -->|"否"| offer
  rerun --> toS2
  offer --> again
  again -->|"是"| toS2
  again -->|"否"| done
```

## Testing Decisions

本 skill 没有自动测试或评测集，`personal-skills/transcribe-audio/` 下只有 SKILL.md 一个文件。
是否转得准，目前靠 DSGN-F 的质量门和人工抽查。
1de9cb65 里没有看到用真实录音跑过一次再提交的记录，属于 UNKNOWN。

## Out of Scope

需要区分谁在说话（speaker diarization，说话人分离）时不用本 skill；Whisper 命令行不标说话人。
内容本来是文字、YouTube 已有字幕、噪音或口音极重、没有显卡时，也不用或要降级（SKILL.md 的 When NOT to Use 一节）。

## Further Notes

需求见 [PRD](../prd/transcribe-audio-prd.md)，决策见 [decision-history](../decision-history/transcribe-audio-decision-history.md)。
上游调用方见兄弟 feature [create-video-workflow](../../create-video-workflow/design/create-video-workflow-design.md)。
skill-factory 整体的设计见 [parent design](../../../design/skill-factory-design.md)。

## Alternatives Considered

调用 OpenAI 的云端转写接口：被否决，用户要求本地显卡（ARD-B、ARD-D）。
只在 Phase 1 里写死转写命令，不单独做 skill：被否决（ARD-E）。
扩展已有的 youtube-summarize：没有被讨论过；它的第二层退路也用 Whisper 转写，见 QUES-B。

## Drawbacks

没有显卡时会很慢，而且 SKILL.md 只给提醒，不会自动换小模型。
不能区分说话人，多人对话的稿子需要人工标注。
本 skill 与 youtube-summarize 各写了一套 Whisper 用法，一个用命令行，一个用 Python 的 `base` 模型。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| Whisper 编出原音频里没有的句子 | DSGN-D 删除常见套话；DSGN-F 要求人工抽查 |
| 批量处理时都写到同一个临时 mp3，后一个覆盖前一个 | SKILL.md 没有处理，见 QUES-D |
| large 模型显存不够而失败 | 模型表写了显存需求，用户可改用更小的模型 |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 用户说的"full transcript"指什么（PRD-A）？ | SKILL.md 只有 `--output_format all` 可能对应 | cicidi | no |
| QUES-B | 要不要把转写合到用户"已有的那个 skill"里，而不是另起一个（PRD-B）？ | 现在是独立 skill，与 youtube-summarize 的 Whisper 退路重复 | cicidi | no |
| QUES-C | 本仓库的 create-video-workflow 要不要补上 hvg ca6bb23 的 Phase 1 路由（PRD-D）？ | 已补上（create-video-workflow 的 ARD-P） | cicidi | no |
| QUES-D | 批量处理时，临时音频文件要不要按输入文件命名？ | SKILL.md 写死一个临时路径 | cicidi | no |
| QUES-E | webm 算音频还是视频？ | 描述里列为音频，DSGN-B 里列为视频 | cicidi | no |
| QUES-F | 没有显卡时默认用哪个模型？`SKILL.md` 第 38 行 "use a smaller model (`tiny` or `base`)"，第 55 行 "use --model tiny or base"；第 96 行 "Default: `medium` for English, `large` for Chinese or mixed-language audio"，没有提显卡 | 未定（agent-job-tracker#94）。默认值是 agent 写的，理由 UNKNOWN（ARD-C）。流程图按"没有显卡就用 tiny 或 base"画。用小模型：快，中文准确度低。仍用 medium 或 large：准，CPU 上慢 5 到 10 倍（第 52 行） | cicidi | no |
| QUES-G | 选模型按哪一处：第 87 到 94 行的表（按用途，"Podcasts, meetings" 用 `small`），还是第 96 行的默认值（按语言，英文用 `medium`）？ | 未定（agent-job-tracker#94；ARD-C 的理由 UNKNOWN）。同一段英文播客，两处给出 `small` 和 `medium` 两个答案。按语言：表只作参考。按用途：第 96 行只在表里没有对应情况时才用 | cicidi | no |

## Reversibility

所有改动都落在 git 跟踪的 `personal-skills/transcribe-audio/SKILL.md`，用 `git revert` 即可撤回。
hvg 里还有一份相同的副本，两边要分别撤回。已安装的副本要等改动合并进 master、再更新安装才同步。

## Change Log

| Date | Change |
|------|--------|
| 2026-11-24 | 初版：按 SKILL.md 写出 transcribe-audio 的 design，引用 PRD-A 到 PRD-E |
| 2026-11-24 | DSGN-G 和 QUES-C：本仓库 create-video-workflow 已补上 Phase 1 分流 |
| 2026-12-13 | 跟着 skill-factory 总文档的更新，改一处过时的指向 |
| 2026-12-25 | 回退一节：副本靠更新安装同步，不再是重跑 `install.sh`（walter-worker 的 install-and-uninstall） |
| 2026-12-25 | 新增 Flow 一节，画出每一步和每个分支；改 skill 先改 spec |
| 2026-12-25 | agent-job-tracker#94：新增 QUES-F（没有显卡时的默认模型）和 QUES-G（选模型的两处写法）；skill 没有改 |
