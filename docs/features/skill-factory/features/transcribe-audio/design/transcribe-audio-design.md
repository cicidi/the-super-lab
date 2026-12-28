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
源文件：`personal-skills/transcribe-audio/SKILL.md`（commit ee5f3d5 加入）。加入时与 hackathon-video-gen 仓库 commit ca6bb23 的版本完全相同，现在两份内容已经不同。
下文把 hackathon-video-gen 简称 hvg。

## Problem Statement

用户手里有 m4a 等录音，想得到文字稿（PRD-A）。
没有本 skill 时，create-video-workflow 收集素材时只能读文字类的，音频只能记为缺口。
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

**DSGN-A 先查 Whisper 和显卡。** 没装 Whisper 就告诉用户，提议 `pipx install openai-whisper`，用户同意才装，不同意就停。装了再查显卡；Mac 上总是用 CPU。
先问 Whisper 自己用的 PyTorch 能不能用显卡，再用 `nvidia-smi` 看显卡和空闲显存（PRD-C）。只看 `nvidia-smi` 会误判：有显卡但 PyTorch 是 CPU 版时，Whisper 仍跑在 CPU 上（2026-12-26 实测）。这时把情况告诉用户；要换成显卡版，得先经用户同意。
用不了显卡时提醒用户：CPU 上会慢 5 到 10 倍，默认改用 `base`；只想快速看一眼时用 `tiny`（QUES-F）。

**DSGN-B 处理输入。** 视频文件（mp4、mkv）、webm 和其他格式先用 ffmpeg 抽出音轨，存成临时 mp3（PRD-A）。
临时文件用原文件的全名加 `.mp3`，放在每次新建的临时文件夹里，批量时不会互相覆盖（QUES-D）。
m4a、mp3、wav 直接交给 Whisper。多个文件时用一个简单的 bash 循环批量处理；循环里的 ffmpeg 要带 `-nostdin`，否则它会吃掉文件清单，漏转文件（2026-12-26 实测）。
没有 ffmpeg 时，请用户自己先把音频抽出来。
文件不存在、读不了或没有音轨时，说出文件名和原因，不转这个文件；批量时其余文件照常转。
每个文件的原始输出放在临时文件夹里各自的子文件夹，同名文件不会混在一起。

**DSGN-C 转写并选模型。** 命令是 `whisper <文件> --model <模型> --output_format <格式> --output_dir <目录>`（PRD-A、PRD-C）。
`--language` 可选；不写时 Whisper 自动识别语言（PRD-E）。
模型从小到大有 tiny、base、small、medium、large，另有可选的 turbo；越大越准，也越慢、越占显存。
有显卡时，默认按语言选：中文或多语混合用 large，英文、其他语言或还不知道语言时用 medium，用户可以改（decision-history 的 ARD-C）。
按用途选模型的那张表只作参考，用户说了速度或准确度的要求时才按它选；没装 turbo 时改用 medium（QUES-G）。
一律用 `--output_format all` 写进临时文件夹，这样不重跑也有时间戳可用。默认给用户 txt；用户要别的格式时，再给 srt、tsv 或全部。
文件读不了时 Whisper 只打一行 `Skipping`，exit code 仍是 0，所以要看输出文件在不在，不能看 exit code。

**DSGN-D 清理文字稿。** Whisper 在静音段有时会重复同一句话，要删掉（PRD-A）。
整段连成一块时，按停顿或句末分段；可以借 tsv 里的时间间隔判断停顿。
还要删掉模型凭空编出的字幕套话，例如"Thanks for watching"。

**DSGN-E 展示结果。** 把清理好的文字稿存到输出文件夹；有同名文件就在名字后面加编号，不覆盖（Whisper 自己会直接覆盖）。
告诉用户完整路径、字数、预计阅读时间、识别出的语言，并预览前 10 行（PRD-A）。最后删掉临时文件夹。
同时提供换模型或指定语言重跑的选项。文字明显不对（语言错、乱码）时，显式加上 `--language` 重跑（PRD-E）。
输出是空的或读不通时，直说没有转出可用的文字，不当成成品，再提供同样的重跑选项。

**DSGN-F 质量门。** 四项检查：有显卡或已提醒用户；音频文件存在且可读；输出非空且通顺；语言符合预期（抽查前几行）。

**DSGN-G 与 create-video-workflow 的衔接。** 在 hvg 里，create-video-workflow 的 Phase 1 把音频和抽出音轨的视频都交给本 skill（hvg commit ca6bb23；PRD-D）。
2026-11-24 起，本仓库的 create-video-workflow 也补上了这段分流（[create-video-workflow 的 ARD-P](../../create-video-workflow/decision-history/create-video-workflow-decision-history.md#ard-p)）。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 `personal-skills/transcribe-audio/SKILL.md` 和它旁边的方法文件画成（commit 98ae80f）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

### Step 0 和 Step 1：检查显卡，处理输入

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：用户给出音频或视频"])
  has{"Step 0：装了 Whisper 吗？"}
  ask[/"告诉用户没装，问要不要用<br/>pipx install openai-whisper 安装"/]
  yes{"用户同意吗？"}
  noW(["停止：没有 Whisper"])
  s0[["Step 0：问 Whisper 的 PyTorch<br/>能不能用显卡，再看 nvidia-smi"]]
  gpu{"PyTorch 能用 GPU 吗？"}
  warn["提醒：用不了 GPU，会很慢<br/>（Whisper 在 CPU 上慢 5 到 10 倍）；<br/>改用 --model tiny 或 base；有显卡时<br/>说明是 PyTorch 装成了 CPU 版"]
  s1["Step 1：处理输入"]
  batch{"3. 是批量（多个文件）吗？"}
  loop["用一个简单的 bash 脚本<br/>逐个处理这些文件；ffmpeg 带 -nostdin"]
  kind{"输入是什么？"}
  ff{"有 ffmpeg 可用吗？"}
  manual(["结束：告诉用户<br/>自己手动提取音频"])
  extract[["1. 先用 ffmpeg 把音频提取成<br/>新建的临时文件夹里的 mp3，<br/>名字是原文件全名加 .mp3；<br/>然后转写提取出来的音频"]]
  direct["2. 把文件直接交给 Whisper"]
  exists{"音频文件存在，<br/>而且可以读取吗？"}
  toS2(["转到：Step 2"])
  bad(["停止：不转这个文件；说出文件名和原因，<br/>请用户给对的文件。批量时<br/>其余文件照常转"])
  start --> has
  has -->|"是"| s0
  has -->|"否"| ask
  ask --> yes
  yes -->|"是"| s0
  yes -->|"否"| noW
  s0 --> gpu
  gpu -->|"是"| s1
  gpu -->|"否"| warn
  warn --> s1
  s1 --> batch
  batch -->|"是"| loop
  batch -->|"否"| kind
  loop --> kind
  kind -->|"视频文件（mp4、mkv）<br/>或 webm"| ff
  kind -->|"m4a、mp3 或 wav"| direct
  kind -->|"其他格式"| ff
  ff -->|"是"| extract
  ff -->|"否"| manual
  extract --> exists
  direct --> exists
  exists -->|"是"| toS2
  exists -->|"否，或者没有音轨"| bad
```

### Step 2：转写

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Step 2，一个确认过的<br/>音频文件可以转写了"])
  over{"用户指定了别的模型吗？"}
  userModel["用用户说的那个模型"]
  gpu{"有 GPU 可用吗？"}
  small["默认：base；只想快速<br/>看一眼时用 tiny"]
  audio{"音频是什么语言？"}
  medium["默认：medium"]
  large["默认：large"]
  lang{"语言给出了吗？"}
  setLang["加上 --language LANG"]
  autoLang["不加 --language：Whisper 自动识别"]
  run[["运行本地的 Whisper 命令：whisper AUDIO-FILE<br/>--model MODEL --output_format all，<br/>写进临时文件夹里它自己的子文件夹"]]
  there{"输出文件在吗？<br/>（不看 exit code）"}
  bad(["停止：说出文件名和原因；<br/>批量时其余文件照常转"])
  toS3(["转到：Step 3 和 Step 4"])
  start --> over
  over -->|"是"| userModel
  over -->|"否"| gpu
  gpu -->|"否"| small
  gpu -->|"是"| audio
  audio -->|"英文、其他语言，<br/>或还不知道"| medium
  audio -->|"中文，或<br/>多种语言混合"| large
  userModel --> lang
  small --> lang
  medium --> lang
  large --> lang
  lang -->|"是"| setLang
  lang -->|"否"| autoLang
  setLang --> run
  autoLang --> run
  run --> there
  there -->|"是"| toS3
  there -->|"否"| bad
```

### Step 2：选模型的表

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：用户说了速度或准确度的要求，<br/>按表选一个模型"])
  when{"什么情况？"}
  tiny(["结束：tiny（约 1 GB 显存，最快，<br/>准确度低）"])
  base(["结束：base（约 1 GB 显存，快，<br/>准确度一般）"])
  small(["结束：small（约 2 GB 显存，速度中等，<br/>准确度还可以）"])
  medium(["结束：medium（约 5 GB 显存，较慢，<br/>准确度好）"])
  large(["结束：large（约 10 GB 显存，最慢，<br/>准确度最好）"])
  inst{"装了 turbo 吗？"}
  turbo(["结束：turbo（约 6 GB 显存，快，<br/>准确度接近 large）"])
  start --> when
  when -->|"快速预览，<br/>看音频能不能用"| tiny
  when -->|"音频清楚，<br/>内容简单"| base
  when -->|"播客、会议"| small
  when -->|"大多数转写<br/>的默认选择"| medium
  when -->|"口音重、多种语言<br/>混合、音频嘈杂"| large
  when -->|"速度和准确度<br/>最平衡"| inst
  inst -->|"是"| turbo
  inst -->|"否"| medium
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
  s4["Step 4：把转写稿（默认 txt；用户要时<br/>srt、tsv 或全部）存到输出文件夹；<br/>有同名文件就加编号，不覆盖"]
  filled{"输出文件不是空的，<br/>而且里面是通顺的文字吗？"}
  present["告诉用户：完整路径、字数、估计的阅读时间、<br/>识别出的语言、前 10 行作为预览"]
  wrong{"转写稿看起来不对吗（语言错了、<br/>文字乱码）？抽查<br/>开头几行"}
  rerun["明确加上 --language 再跑一次"]
  offer[/"提出可以换一个模型<br/>或语言参数再跑一次"/]
  again{"用户要再跑一次吗？"}
  toS2(["转到：Step 2"])
  empty["直说没有转出可用的文字，<br/>不当成成品交付"]
  clean["删掉临时文件夹"]
  done(["结束"])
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
  filled -->|"否"| empty
  empty --> offer
  present --> wrong
  wrong -->|"是"| rerun
  wrong -->|"否"| offer
  rerun --> toS2
  offer --> again
  again -->|"是"| toS2
  again -->|"否"| clean
  clean --> done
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

没有显卡时会很慢，默认换成准确度较低的 `base`（QUES-F）。
不能区分说话人，多人对话的稿子需要人工标注。
本 skill 与 youtube-summarize 各写了一套 Whisper 用法，一个用命令行，一个用 Python 的 `base` 模型（QUES-B；youtube-summarize 的 [DSGN-E](../../youtube-summarize/design/youtube-summarize-design.md)）。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| Whisper 编出原音频里没有的句子 | DSGN-D 删除常见套话；DSGN-F 要求人工抽查 |
| 批量处理时都写到同一个临时 mp3，后一个覆盖前一个 | 临时文件按原文件全名命名（QUES-D） |
| large 模型显存不够而失败 | 模型表写了显存需求，用户可改用更小的模型 |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 用户说的"full transcript"指什么（PRD-A）？ | SKILL.md 只有 `--output_format all` 可能对应。留着：这句话的意思只有用户知道；现在一律用 `--output_format all` 转写，默认给用户 txt，用户要时再给 srt、tsv 或全部（DSGN-C）。 | cicidi | no |
| QUES-B | 要不要把转写合到用户"已有的那个 skill"里，而不是另起一个（PRD-B）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：保持独立 skill，和现状、ARD-E 一致；两边的 Whisper 用法重复，先接受。skill 没有因此改动 | cicidi | no |
| QUES-C | 本仓库的 create-video-workflow 要不要补上 hvg ca6bb23 的 Phase 1 路由（PRD-D）？ | 已定：已补上（create-video-workflow 的 ARD-P） | cicidi | no |
| QUES-D | 批量处理时，临时音频文件要不要按输入文件命名？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：要。临时文件用原文件全名加 `.mp3`，放在 `mktemp -d` 新建的文件夹里；`SKILL.md` 第 1 步和 DSGN-B 已改 | cicidi | no |
| QUES-E | webm 算音频还是视频？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：webm 两种都可能，所以一律先用 ffmpeg 抽音轨；只有声音的 webm 也能这样处理（2026-12-25 实测）。`SKILL.md` 第 1 步和 DSGN-B 已改 | cicidi | no |
| QUES-F | 没有显卡时默认用哪个模型？`SKILL.md` 第 38 行 "use a smaller model (`tiny` or `base`)"，第 55 行 "use --model tiny or base"；第 96 行 "Default: `medium` for English, `large` for Chinese or mixed-language audio"，没有提显卡 | 已定（agent 按用户 2026-12-25「别再问我了」定）：没有显卡时默认 `base`，只想快速看一眼时用 `tiny`，用户可以改；按语言的默认值只在有显卡时用 | cicidi | no |
| QUES-G | 选模型按哪一处：第 87 到 94 行的表（按用途，"Podcasts, meetings" 用 `small`），还是第 96 行的默认值（按语言，英文用 `medium`）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：默认值按语言选，表只作参考；用户说了速度或准确度的要求时才按表选 | cicidi | no |

## Reversibility

所有改动都落在 git 跟踪的 `personal-skills/transcribe-audio/SKILL.md`，用 `git revert` 即可撤回。
hvg 的分支 `feat/v3-content-factory-7-phase` 上还有一份旧副本（commit ca6bb23），内容已经不同，两边要分别撤回。已安装的副本要更新安装才同步（skill-factory 的 [DSGN-AA](../../../design/skill-factory-design-verify-upgrade.md)）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：按 SKILL.md 写出 transcribe-audio 的 design，引用 PRD-A 到 PRD-E |
| — | 2026-11-24 | DSGN-G 和 QUES-C：本仓库 create-video-workflow 已补上 Phase 1 分流 |
| — | 2026-12-13 | 跟着 skill-factory 总文档的更新，改一处过时的指向 |
| — | 2026-12-25 | 回退一节：副本靠更新安装同步，不再是重跑 `install.sh`（walter-worker 的 install-and-uninstall） |
| — | 2026-12-25 | 新增 Flow 一节，画出每一步和每个分支；改 skill 先改 spec |
| — | 2026-12-25 | agent-job-tracker#94：新增 QUES-F（没有显卡时的默认模型）和 QUES-G（选模型的两处写法）；skill 没有改 |
| — | 2026-12-25 | agent 定，用户没有逐条确认：补上图里 5 处没有写的分支，QUES-B、D、E、F、G 已定，QUES-A 留着；DSGN-A、B、C、E 和 `SKILL.md` 同步改 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-26 | DSGN-A 到 DSGN-E 和图：显卡以 PyTorch 为准；批量不漏文件；不覆盖用户的文件；读不了的文件不算成功 |
| 0.2.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.2.2 | 2026-12-27 | 开头和回退一节更正：与 hvg 的副本只在加入时相同，现在已经不同；QUES-A 的答案改成和 DSGN-C、`SKILL.md` 一致：一律用 `--output_format all`，默认给 txt |
| 0.2.3 | 2026-12-27 | 回退一节：副本怎么同步只留一句，规则引用 skill-factory 的 DSGN-AA（SDD 的 ARD-EF） |
| 0.2.4 | 2026-12-27 | Drawbacks 里两套 Whisper 用法一句注明 QUES-B 和 youtube-summarize 的 DSGN-E（SDD 的 ARD-EF） |
| 0.2.5 | 2026-12-27 | Open Questions：QUES-C 的回答前面加上「已定」，回答本身不变（SDD 的 ARD-EH：定了的问题留在表里，带标记） |
| 0.3.0 | 2026-12-27 | DSGN-A 和图：先查有没有装 Whisper；写明 Mac 上用 CPU |
