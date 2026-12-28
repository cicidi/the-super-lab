---
feature: pic-to-txt
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-11-24
---

# pic-to-txt — 截图转文字文档

本篇说明 `pic-to-txt` 这个 skill 现在怎么工作。
源文件：`personal-skills/pic-to-txt/SKILL.md` 和 `ocr.py`，都由 commit 1e029ae（2026-07-18）加入。

## Problem Statement

做视频研究时，资料常是一组幻灯片或屏幕截图，文字锁在图片里（PRD-A）。
OCR 能认出文字，但会有错字、断词和丢标点，不能直接用（PRD-B）。

## Solution

一个 skill 加一个 Python 脚本。脚本按语言选引擎，对整个文件夹做 OCR（PRD-C）。
然后 agent 用 LLM 修正错字，把文档存回同一文件夹（PRD-A、PRD-B）。

## User Stories

- 作为做视频研究的人，我给出一个截图文件夹，拿回一份按页序排好的文字稿。
- 作为用户，我想知道用了哪个引擎、修了哪些错，好判断结果可不可信。

## Implementation Decisions

两个引擎都是 Python 库，脚本只在用到时才导入，所以一个没装不影响用另一个（`ocr.py`）。
EasyOCR 固定 `gpu=True`；PaddleOCR 打开方向分类，能处理旋转的文字（`ocr.py`）。
`ocr.py` 用 PaddleOCR 3.x 的接口，并关掉 oneDNN，因为 paddlepaddle 3.3.1 在 CPU 上开着它会报错（2026-12-25 实测）。
LLM 修正没有单独的脚本，由运行 skill 的 agent 自己完成（b1cdd2d6 当晚的运行）。

## Design

**DSGN-A 触发。** 触发词有 extract text from images、ocr these images、图片转文字、提取图片文字等（PRD-F）。
2026-07-26 漏触发过一次（a2dcb9ad）。现在加了照片转文字、OCR these photos、HEIC、pic 2 txt、把图片导成文档（ARD-G）。

**DSGN-B 检查依赖。** 第 0 步分别试着导入 paddleocr 和 easyocr，至少一个可用才继续，否则先安装（PRD-C）。
装完还是一个都不能用时，停下，把安装报错告诉用户。

**DSGN-C 扫描和排序。** 第 1 步用 `ocr.py <folder> --list` 列出图片。名单和顺序都与 OCR 用的相同，按自然顺序排，01 在 02 前，10 在 100 前（PRD-D）。这个命令会把每张图打开一遍，说出读不了的图和不收的文件。
跑 OCR 前，必须让用户确认图片数量和顺序，并确认这些图片属于同一份文档（PRD-A）。
读不了的图片要在这时逐张说出来。如果用户说不对，就请用户改文件名、挪走多余的图或换一个文件夹，然后重新列一遍；skill 自己不改名也不删图。

**DSGN-D 选引擎。** 中文用 PaddleOCR（`lang='ch'`），英文用 EasyOCR；中英混排优先 PaddleOCR（PRD-C）。
中英混排不走 auto：auto 只看文件名和文件夹名里有没有汉字，不看图片内容（DSGN-E；`ocr.py` 的 `detect_language`）。
语言说不清时先问用户。

**DSGN-E 脚本 `ocr.py`。** 所有图片都用它做 OCR，`SKILL.md` 不再带内联代码（QUES-H）。用法是 `ocr.py <folder> [--lang zh|en|auto]`，默认 auto（PRD-C）；`--list` 只列图片，不做 OCR。
脚本收 png、jpg、jpeg、gif、bmp、tif、tiff、webp、heic、heif，不分大小写；以点开头的隐藏文件和文件夹不算。
脚本自己用 Pillow 读图，按相机记下的方向摆正，再把像素按原尺寸交给引擎。透明处补成白底；如果看得见的部分偏亮，就补成黑底，这样浅色的字才看得见。TIFF 的每一页都读，GIF 只读第一帧。
如果图片文件末尾缺了一截，就读剩下的部分，并记 `[incomplete]`。
auto 的规则：文件名或文件夹名里有汉字就判为中文，否则判为英文。
SKILL.md 照此描述，并提醒 `IMG_1234.HEIC` 这类名字总被判为英文，中文要传 `--lang zh`（ARD-H）。
每张图的结果前加一行 `--- 文件名 ---`，合起来存为 `_raw_ocr_output.txt`，同时打到标准输出（PRD-A）。
HEIC/HEIF 照片依次试 pillow-heif、`heif-convert`、`sips`（macOS 自带）、ImageMagick；后三个先转成临时 JPEG，放在系统临时目录，跑完自动删除。如果都不行，这张图算读不了，并列出安装方法（ARD-F）。
一张图或 TIFF 的一页读不了，不影响其他图：别的照样读完并保存，读不了的位置写 `[this image could not be read]`，标准错误里有 `[failed]` 一行，exit code 是 1。没认出文字的图也会说出来（`[no text]`）。
每读完一张就写进 `_raw_ocr_output.partial.txt`，全部读完才改名；中途停下时，读过的留在那个文件里，exit code 是 130。
不收的文件逐个说出来（`[not taken]`）。
一张都读不了时什么都不写，上次的 `_raw_ocr_output.txt` 留着。
文件夹不存在、不能写、里面没有图片，或者引擎没装时，报错退出。

**DSGN-F LLM 修正。** 第 3 步把原始 OCR 文本交给 LLM，只修错字、补标点和分段，保留标题和列表（PRD-B）。
不许增删内容，也不许总结；拿不准的地方标 `[sic?]` 或 `[unclear]`。

**DSGN-G 保存和报告。** 结果存为 `<文件夹>/<文件夹名>.md` 或 `.txt`，放在图片旁边（PRD-A）。
最后报告输出路径、图片张数、所用引擎、修正前后字数和主要修正。

**DSGN-H 存放位置。** skill 在本仓库的 `personal-skills/pic-to-txt/`（PRD-E）。
它在个人包 `the-super-lab-personal` 里，这个包要另外装，怎么装见 skill-factory 的 [DSGN-AA](../../../design/skill-factory-design-verify-upgrade.md)。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 `personal-skills/pic-to-txt/SKILL.md` 和它旁边的方法文件画成（commit 98ae80f）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

### Step 0 和 Step 1：检查依赖，扫描文件夹

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：用户给出一个放图片的文件夹"])
  s0[["Step 0：检查依赖：用 python3<br/>试着 import paddleocr 和 easyocr"]]
  miss{"缺少某个 OCR 库吗？"}
  docs{"要处理哪种文档？<br/>（Prerequisites）"}
  pipZh[["pip install paddlepaddle paddleocr"]]
  pipEn[["pip install easyocr"]]
  pipAll[["pip install paddlepaddle paddleocr easyocr"]]
  one{"至少有一个引擎可用吗？"}
  s1[["Step 1：扫描目标文件夹：用 ocr.py --list 列出<br/>所有图片文件，按文件名排序<br/>（自然排序：01 在 02 前，10 在 100 前）"]]
  bad{"有图片路径缺失或无效吗？"}
  grace["逐张说出哪些图片读不了，<br/>和下面的确认一起问"]
  noEng(["停止：没有可用的 OCR 引擎；<br/>把安装报错告诉用户"])
  fix[/"请用户改文件名、挪走多余的图片，<br/>或换一个文件夹；skill 自己<br/>不改名也不删图片"/]
  ask[/"请用户确认图片数量和顺序；<br/>核实文件夹里的所有图片<br/>都属于同一份文档"/]
  ok{"用户确认了吗？"}
  toS2(["转到：Step 2"])
  start --> s0
  s0 --> miss
  miss -->|"是"| docs
  miss -->|"否"| s1
  docs -->|"中文"| pipZh
  docs -->|"英文"| pipEn
  docs -->|"两种都有"| pipAll
  pipZh --> one
  pipEn --> one
  pipAll --> one
  one -->|"是"| s1
  one -->|"否"| noEng
  s1 --> bad
  bad -->|"是"| grace
  bad -->|"否"| ask
  grace --> ask
  ask --> ok
  ok -->|"是"| toS2
  ok -->|"否"| fix
  fix --> s1
```

### Step 2：运行 OCR

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Step 2，顺序已经确认"])
  rules["不要跳过语言检测，不要打乱排序<br/>来处理图片，OCR 之前不要<br/>缩小图片或降低分辨率"]
  amb{"语言说不清吗<br/>（从文件夹名看两种都有可能）？"}
  askLang[/"先问用户，再往下走"/]
  preview["最好做到：完整运行之前，<br/>先给用户看第一张图的 OCR 结果"]
  lang{"用户怎么说，<br/>或者内容是什么语言？"}
  sEn[["运行 ocr.py FOLDER --lang en"]]
  mixed{"中英文混合：<br/>走哪一种？"}
  both[["ocr.py 先跑 --lang zh，再跑 --lang en；<br/>每次跑完把 _raw_ocr_output.txt 改名，<br/>加上 _zh 或 _en"]]
  merge["合并：中文用 PaddleOCR 的，英文缺的<br/>部分用 EasyOCR 补上；写到<br/>FOLDER/_raw_ocr_output.txt"]
  cnName{"文字是中文，但文件名和文件夹名里<br/>都没有汉字吗<br/>（照片名像 IMG_1234.HEIC）？"}
  sZh[["运行 ocr.py FOLDER --lang zh"]]
  sAuto[["运行 ocr.py FOLDER --lang auto"]]
  toScript(["转到：ocr.py"])
  toS3(["转到：Step 3 到 Step 5"])
  start --> rules
  rules --> amb
  amb -->|"是"| askLang
  amb -->|"否"| preview
  askLang --> preview
  preview --> lang
  lang -->|"英文"| sEn
  lang -->|"中文"| sZh
  lang -->|"混合"| mixed
  lang -->|"auto"| cnName
  mixed -->|"PaddleOCR 加 lang ch<br/>（拿不准时优先用）"| sZh
  mixed -->|"两个引擎都跑"| both
  cnName -->|"是"| sZh
  cnName -->|"否"| sAuto
  sZh --> toScript
  sEn --> toScript
  sAuto --> toScript
  both --> merge
  merge --> toS3
```

### ocr.py

按 SKILL.md 旁边的配套脚本 ocr.py 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：ocr.py FOLDER<br/>加 --list，或 --lang zh、en、auto"])
  isDir{"FOLDER 是一个目录吗？"}
  stopDir(["停止：报错，找不到文件夹"])
  find["找出图片文件（png、jpg、jpeg、gif、bmp、<br/>tif、tiff、webp、heic、heif），按自然顺序排序"]
  any{"找到图片文件了吗？"}
  stopNone(["停止：报错，没有找到图片文件"])
  auto{"--lang 是 auto（默认值）吗？"}
  cn{"图片文件名或文件夹名里<br/>有汉字吗？"}
  setZh["语言定为 zh"]
  setEn["语言定为 en"]
  list{"给了 --list 吗？"}
  onlyList(["结束：按顺序列出图片，说出读不了的图<br/>和不收的文件；不做 OCR"])
  engine[["装载引擎：zh 用 PaddleOCR（lang ch），<br/>en 用 EasyOCR（en，gpu）"]]
  loaded{"引擎装好了吗？"}
  stopEng(["停止：报错，说出 pip install 的命令"])
  more{"还有下一张图吗？"}
  read{"能打开这张图吗？<br/>（HEIC 依次试 pillow-heif、heif-convert、<br/>sips、magick、convert）"}
  turn["按相机的方向摆正，透明处补上底色；<br/>TIFF 的每一页各算一张"]
  ocr{"引擎读完了吗？"}
  bad["日志记 failed；<br/>这张图的位置写 could not be read"]
  keep["把文字写进 partial 文件；<br/>没有文字就记 no text"]
  some{"至少读了一张吗？"}
  stopAll(["停止：报错，什么都不写"])
  tidy["删掉放临时 JPEG 的<br/>临时文件夹"]
  write["把 partial 文件改名为<br/>FOLDER/_raw_ocr_output.txt"]
  canWrite{"FOLDER 能写吗？"}
  stopWrite(["停止：报错，不能写"])
  print["把文本打印到 stdout；<br/>有读不了的图时 exit code 是 1"]
  toS3(["转到：Step 3 到 Step 5"])
  start --> isDir
  isDir -->|"否"| stopDir
  isDir -->|"是"| find
  find --> any
  any -->|"否"| stopNone
  any -->|"是"| list
  list -->|"是"| onlyList
  list -->|"否"| auto
  auto -->|"是"| cn
  auto -->|"否：给了 zh 或 en"| engine
  cn -->|"是"| setZh
  cn -->|"否"| setEn
  setZh --> engine
  setEn --> engine
  engine --> loaded
  loaded -->|"否"| stopEng
  loaded -->|"是"| canWrite
  canWrite -->|"否"| stopWrite
  canWrite -->|"是"| more
  more -->|"是"| read
  more -->|"否"| tidy
  read -->|"是"| turn
  read -->|"否"| bad
  turn --> ocr
  ocr -->|"是"| keep
  ocr -->|"否"| bad
  keep --> more
  bad --> more
  tidy --> some
  some -->|"否"| stopAll
  some -->|"是"| write
  write --> print
  print --> toS3
```

### Step 3 到 Step 5：润色，保存，报告

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Step 3 到 Step 5，<br/>原始 OCR 输出已经保存"])
  s3["Step 3：LLM 润色（必须做）：原始 OCR 输出<br/>不能当作最终结果；<br/>让一个 LLM 充当文档编辑"]
  rules["规则：改正 OCR 错误，恢复标点和分段，<br/>保持原来的内容和意思，<br/>不要添加、不要总结，<br/>保留标题、列表和章节"]
  unsure{"有拿不准的词或句子吗？"}
  flag["用 sic? 或 unclear 标出来"]
  title{"文档有清楚的<br/>题目或标题吗？"}
  keepTitle["保留它"]
  lowc["最好做到：把 OCR 把握不大的<br/>区域标出来，留给人工复查"]
  s4["Step 4：把润色后的文本保存在图片旁边；<br/>文件名用文件夹的名字"]
  fmt{"存成哪种文件？"}
  md["保存为 FOLDER/FOLDER_NAME.md"]
  txt["保存为 FOLDER/FOLDER_NAME.txt"]
  tmp{"过程中建了临时文件吗？"}
  clean["把它们清理掉"]
  s5["Step 5：向用户报告：1. 输出文件，<br/>2. 图片数量和<br/>读不了的图，3. 用的 OCR 引擎，4. 原始和<br/>润色后的字数，5. 值得一提的改正"]
  done(["结束"])
  start --> s3
  s3 --> rules
  rules --> unsure
  unsure -->|"是"| flag
  unsure -->|"否"| title
  flag --> title
  title -->|"是"| keepTitle
  title -->|"否"| lowc
  keepTitle --> lowc
  lowc --> s4
  s4 --> fmt
  fmt -->|"markdown，便于阅读"| md
  fmt -->|"纯文本"| txt
  md --> tmp
  txt --> tmp
  tmp -->|"是"| clean
  tmp -->|"否"| s5
  clean --> s5
  s5 --> done
```

## Testing Decisions

`ocr.py` 的自动测试在 `tests/test_pic_to_txt_ocr.py`，用一个假引擎，不需要装 OCR 库；识别得准不准没有评测集。
2026-12-26 用两个真引擎跑过 11 组生成的图片：各种格式、坏图、隐藏文件、竖拍的照片、空白图、中文路径、多页 TIFF、透明底、缺一截的 JPEG。
创建当天，agent 用项目里的英文幻灯片跑过 `ocr.py`，EasyOCR 正常出字（b1cdd2d6）。
随后完整跑了 26 张幻灯片，原始约 2806 词，修正后约 3065 词（同一会话）。
PaddleOCR 当天还没安装，那条路径创建时没有测过（同一会话）。
2026-12-25 用 PaddleOCR 3.7.0 测出 `ocr.py` 的中文路径一直报错，改完后中文 PNG、空白图和 HEIC 都能跑通。

## Out of Scope

手写字、单张图片、PDF、讲究版面的表格和表单、重水印或艺术字图片，都不用本 skill（SKILL.md 的 When NOT to Use 一节）。

## Further Notes

需求见 [PRD](../prd/pic-to-txt-prd.md)，决策见 [decision-history](../decision-history/pic-to-txt-decision-history.md)。
youtube-research-pipeline 第 0 步调用本 skill 的 `ocr.py`；旧路径已改（QUES-F）。

## Alternatives Considered

Tesseract：中文准确率最低，被否决（ARD-E）。自定义页序：被否决，改为按文件名排序（ARD-D）。
Unlimited-OCR（百度的视觉大模型 OCR）：2026-07-22 讨论过，没有接入，见 QUES-D。

## Drawbacks

HEIC（苹果手机照片格式）要另装一个读它的工具，哪几个可用见 DSGN-E（ARD-F）。
一个文件夹只出一份 md 或 txt。2026-08-03 用户要过 md 加 Excel，还要按图片拆成多份（会话 8be9c74b），见 QUES-E。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| 用户的说法不在触发词里，agent 自己编内容 | 2026-07-26 发生过（a2dcb9ad）；已补触发词（ARD-G） |
| auto 判断语言不准，选错引擎 | 语言说不清时先问用户（DSGN-D）；照片名里没有语言线索时传 `--lang`（ARD-H） |
| 原始 OCR 文件一直留在图片旁边 | SKILL.md 要求保留它，没有清理选项；是否需要属于 UNKNOWN |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 要不要支持 HEIC 照片（PRD-A）？ | 已定：支持，`ocr.py` 用 pillow-heif 直接读，没有它才先转成 JPEG（ARD-F） | cicidi | no |
| QUES-B | 触发词要不要加上"导成文档""转文字稿"等说法（PRD-F）？ | 已定：已加照片转文字、pic 2 txt、把图片导成文档等（ARD-G） | cicidi | no |
| QUES-C | auto 语言检测以哪个为准（PRD-C）？ | 已定：以 `ocr.py` 为准：看名字里的汉字（ARD-H） | cicidi | no |
| QUES-D | 要不要把 Unlimited-OCR 加为可选引擎（PRD-C）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不加。照 agent 2026-07-22 的建议维持现状，两个引擎够用；以后有需要再开 | cicidi | no |
| QUES-E | 要不要支持 Excel 等输出，或把一个文件夹拆成多份文档（PRD-A）？ | 当前只出一份 md 或 txt。留着：这是新功能，拆分的规则也只有用户知道。 | cicidi | no |
| QUES-F | youtube-research-pipeline 里 `ocr.py` 的旧路径要不要改（PRD-E）？ | 已定：已改。现在从 `${CLAUDE_PLUGIN_ROOT}` 写起（commit `8bdc564`）；复制安装时用 skill 被复制到的文件夹 | cicidi | no |
| QUES-G | 2026-07-18 用户选引擎的原始答案是什么（PRD-C、PRD-D）？ | 只有 agent 的复述，答案没有存档。留着：这是只有用户记得的事实，不影响现在的做法。 | cicidi | no |
| QUES-H | 不是 HEIC 的图片，什么时候用 `ocr.py`，什么时候用第 2 步的内联代码？`SKILL.md` 第 110 到 112 行说 `ocr.py` "handles the OCR heavy lifting"；第 159 到 160 行只说 HEIC 要用 `ocr.py`；第 162 到 189 行给的是两段内联代码 | 已定（agent 按用户 2026-12-25「别再问我了」定）：所有图片都用 `ocr.py`，`SKILL.md` 第 2 步的两段内联代码删掉；内联的 PaddleOCR 代码用的是旧接口，在 3.x 上跑不通 | cicidi | no |

## Reversibility

所有改动都在 git 跟踪的 `personal-skills/pic-to-txt/` 里，用 `git revert` 即可撤回。
已安装的副本要更新安装才同步（skill-factory 的 [DSGN-AA](../../../design/skill-factory-design-verify-upgrade.md)）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：按 SKILL.md 和 ocr.py 写出 pic-to-txt 的 design，引用 PRD-A 到 PRD-F |
| — | 2026-11-24 | 按 ARD-F、G、H 改写 DSGN-A、E，Drawbacks，QUES-A、B、C |
| — | 2026-12-13 | QUES-F 的答案更新到现状 |
| — | 2026-12-25 | 回退一节：副本靠更新安装同步，不再是重跑 `install.sh`（walter-worker 的 install-and-uninstall） |
| — | 2026-12-25 | 新增 Flow 一节，画出每一步和每个分支；改 skill 先改 spec |
| — | 2026-12-25 | agent-job-tracker#94：DSGN-D 写明中英混排不走 auto；`SKILL.md` 的 Language Selection 表把 mixed 从 auto 那一行移到 PaddleOCR 那一行；新增 QUES-H |
| — | 2026-12-25 | agent 定，用户没有逐条确认：补上图里没有写的分支，QUES-D、H 已定，QUES-E、G 留着；`ocr.py` 改用 PaddleOCR 3.x 接口；DSGN-B、C、E 和 `SKILL.md` 同步改 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-26 | DSGN-C、DSGN-E：`--list`；一张图读不了只算它自己的；读一张存一张；脚本自己读图并摆正；收 tif；有了自动测试 |
| 0.2.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.2.2 | 2026-12-27 | QUES-F 的答案更新到现在的路径写法 |
| 0.2.3 | 2026-12-27 | 回退一节：副本怎么同步只留一句，规则引用 skill-factory 的 DSGN-AA（SDD 的 ARD-EF） |
| 0.2.4 | 2026-12-27 | DSGN-H 里个人包怎么装改成引用 skill-factory 的 DSGN-AA；Drawbacks 里读 HEIC 的工具引用 DSGN-E；DSGN-D 里 auto 的规则注明 DSGN-E（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.3.0 | 2026-12-27 | 订正 Drawbacks：说法和出处、现在的实现对齐 |
| 0.3.1 | 2026-12-27 | Open Questions：QUES-A、QUES-B、QUES-C、QUES-F 的回答前面加上「已定」，回答本身不变（SDD 的 ARD-EH：定了的问题留在表里，带标记） |
| 0.4.0 | 2026-12-27 | DSGN-E 和图：HEIC 多试一个 `sips`，macOS 不用另装东西 |
