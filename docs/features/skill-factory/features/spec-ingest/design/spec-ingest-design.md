---
feature: spec-ingest
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-28
---

# spec-ingest — 把已有信息分拣进 spec

本篇说明 `spec-ingest` 怎么工作。源文件：`skills/spec-ingest/SKILL.md`。
需求见 [PRD](../prd/spec-ingest-prd.md)，决策见 [decision-history](../decision-history/spec-ingest-decision-history.md)。
姊妹 skill 见 [spec-ticket design](../../spec-ticket/design/spec-ticket-design.md)。

## Problem Statement

讨论有了结论，或者手上有一份旧文档，用户想把内容并进某个 feature 的 spec。
现在只能用 Matt 的 to-spec，它按一份 PRD 模板整理，不认识用户的五类文档（PRD-A）。
如果另做一个会写文档的 skill，又会和 spec-write 形成两条写入路径，规则分叉（PRD-B）。

## Solution

spec-ingest 读输入，把内容切成一条条"条目"（item，即一句能单独成立的事实），给每条找出处、定文档类型、定目标 feature。
结果是一张分拣表。用户确认后，整张表交给 spec-write 去写（PRD-B）。
spec-ingest 自己不改任何提交进仓库的文档。

## User Stories

- 作为开发者，我说"把刚才聊的分拣进 spec"，agent 给我一张表：每条内容去哪个文档，出处是哪句话。
- 作为开发者，我给一个 pdf 路径，agent 读完后同样给我一张表，没出处的条目标 UNKNOWN。
- 作为维护者，我希望写进哪个文件只由 spec-write 一处决定，规则不分叉。

## Implementation Decisions

skill 只有一个 SKILL.md，自己不带脚本。分类、找出处由 agent 按本篇的规则做。
空的分拣表由命令 `tools/spec.py new <feature> sort-table` 建（SDD document-standard 的 [DSGN-P](../../../../spec-driven-development/features/document-standard/design/document-standard-design.md#dsgn-p--写固定格式的脚本)，[SDD 的 ARD-EM](../../../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-em)）。它定路径和文件名，写表头，并让 git 忽略这个文件；agent 填表里的内容。
pdf 用 agent 的文件读取工具读，不另装解析库（PRD-C）。
分拣表存为 `docs/features/<f>/raw/state/spec-ingest/<date>-sort.md`；git 没有忽略它时，命令把这两个目录加进本机的 `info/exclude`，不动 `.gitignore`；加不了也照样建表，并说明 git 还没有忽略它，agent 把这句话告诉用户（ARD-J、ARD-O）。命令不在时，agent 照同样的规则手写这张表，加进 `info/exclude` 以后再用 `git check-ignore` 查一次；它打印出路径，才算忽略了。

## Design

**DSGN-A 输入。** 第一版只接受两种输入（PRD-C）。
一是当前聊天的上下文：从用户指定的起点到现在的消息；没指定起点就用整段会话。
二是本地文件：扩展名为 `.md`、`.pdf`、`.txt` 的路径，可以一次给多个。
给了网址、音视频、代码目录等其他输入时，spec-ingest 停下，说明第一版不支持，并列出以后的方向。
pdf 没有文字层（例如扫描件）读不出字时，同样停下报告，不猜内容，并建议把每一页存成图片、先用 pic-to-txt 转成文字（QUES-C）。

**DSGN-B 切条目，带出处。** 每个条目只说一件事。一句话同时含需求和理由时，拆成两条：需求归 PRD，理由作为背后的决定归 decision-history。
出处的写法：聊天消息写"用户 日期（会话 id 前缀）"；文件写行里点名的人或引用，再加路径和行号（pdf 加页码）。
文件里既没点名也没引用的事实，出处写 UNKNOWN 并附位置；待定问题不需要依据，只写位置。
只提到一类来源、读者没法去查的说法（如「按国家标准」「业界都这样」，没有文件名、编号或链接），不算引用，出处照样写 UNKNOWN。
找不到出处的条目，出处写 UNKNOWN，内容照样保留（PRD-G）。
agent 自己推出来、输入里没有明说的内容，不算条目，不进表。
聊天里只有用户说过、或者对着 agent 的某条建议明确同意的，才是条目（ARD-O）。笼统的一句「好主意」不算同意其中每一条。
没被同意的建议不进表，在表下面用一行列出来，用户想要就自己说。
理由也一样：用户说了它是理由才写；两句话挨在一起不算，写 UNKNOWN。

**DSGN-C 分类规则。** 每个条目按下表归到一种文档类型。类型和 ID 前缀见 `skills/spec-organize/SPEC-STANDARD.md`；ID 前缀在 spec 里的出处是 SDD document-standard 的 [DSGN-F](../../../../spec-driven-development/features/document-standard/design/document-standard-design.md#dsgn-f--编号以及怎么改已有正文)。

| 条目是什么 | 去向 | ID 前缀 |
|---|---|---|
| 需求：用户要系统做什么、不做什么 | PRD | PRD- |
| 带理由的决定：选了什么、为什么、否了什么 | decision-history | ARD- |
| 行为或约定：系统怎么表现、接口长什么样、数据模型、方法名、错误码 | design | DSGN- |
| 实现步骤：先做什么后做什么、谁依赖谁 | impl-plan | IMPL- |
| 测试用例：给定什么输入、期望什么结果 | test-plan | TST- |
| 还没答案的问题 | design 的 Open Questions | QUES- |

一个决定没有说理由时，仍归 decision-history，理由写 UNKNOWN。
需求和行为难分时这样看：不管怎么做都要满足的需要或限制，归 PRD；某个部件具体做成什么样、怎么动作（形状、尺寸、方向），归 design。
一个条目归不进任何一行，或同时像两行时，标"待定"，在分拣表里请用户选（DSGN-H）。

**DSGN-D 目标 feature。** 先找条目属于哪个已有的 `docs/features/<f>/`。
没有合适的 feature 时，spec-ingest 不建新目录；它提议一个暂定名，写进分拣表，到 DSGN-H 一起确认（SDD 的 ARD-CH）。
确认前，分拣表放在 `docs/state/spec-ingest-<暂定名>/` 下，不提交；地图已搬进 tracker（SDD 的 ARD-CT，ARD-J）。
仓库里还没有 `docs/features/` 时走同一条路：人确认名字后，由 spec-write 建第一个 feature 目录；人不想在这个仓库放 spec 就停（ARD-M）。

**DSGN-E 新文档还是改旧文档：由 spec-write 定。** spec-ingest 只定文档类型和目标 feature，不定写进哪个文件（ARD-I）。
新建还是改旧、哪份是权威文档、冲突怎么办，都由 spec-write 按它的第 3、4 步决定（PRD-B）。
所以 spec-write 的 SKILL.md 不用改。

**DSGN-F 交给 spec-write 的内容。** 按 skill-factory 的 DSGN-BG 在原会话加载目标。交接物就是分拣表，每行一个条目，列为：
条目编号（I-1、I-2 这样的临时号，不是永久 ID）、原文、出处、文档类型、目标 feature。没有目标文件和动作列（ARD-I）。
同一天已经有一张表时，命令给新表的文件名加 `-2`、`-3`，不盖掉旧的。
另附三项：目标 feature 名（或暂定名）、输入清单、本次的 UNKNOWN 清单。
永久 ID（PRD-A 这类）由 spec-write 按现有文档的下一个空字母分配，spec-ingest 不分配。
spec-write 照常遵守每次编辑的大小上限，见 SDD 的 [PRD-C](../../../../spec-driven-development/prd/spec-driven-development-prd.md)；表很长时，它分多次编辑（SDD 的 ARD-CE）。

**DSGN-G 不访谈，不设计接缝。** spec-ingest 不向用户追问新内容，只整理输入里已有的东西（PRD-D、ARD-F）。
to-spec 第 2 步的"测试接缝确认"去掉（ARD-G）：设计接缝是新的设计工作，不是分拣。
输入里已有的接缝或测试说法，按 DSGN-C 分到 design 的 Testing Decisions 或 test-plan。

**DSGN-H 写入前确认一次。** spec-ingest 把分拣表给用户看，只问一次：分得对不对，feature 名字对不对。
用户可以改某行的去向、删行、裁定"待定"的行。确认后才交给 spec-write（ARD-F）。
用户不确认，spec-ingest 就停在这里，什么都不写。

**DSGN-I 报告。** 交接完成后，spec-ingest 向用户报告：
各文档类型分到几条；spec-write 新建和改了哪些文档；UNKNOWN 清单；新开的 QUES；被拒绝的输入及原因。
它不建 tracker 上的 issue（ARD-H）。要建工单，用户接着跑 [spec-ticket](../../spec-ticket/design/spec-ticket-design.md)。

**DSGN-J 名字和替换 to-spec。** skill 名为 spec-ingest（PRD-E）。
`skills/to-spec/` 已在 commit `5370f61` 删掉；同一个改动里改指了 `grep -rln 'to-spec\|to-tickets'` 找到的每个文件，改前改后各查一次（PRD-F、ARD-K）。
顺序：本 spec、spec-review、用户审阅、SKILL.md、删旧并改指（ARD-E）。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 `skills/spec-ingest/SKILL.md` 画成。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

### 1. 检查输入

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：这个 skill 被调用；<br/>每个输入都走一遍第 1 步"])
  s1["1. 检查输入"]
  kind{"输入是什么？"}
  chatFrom{"用户说了从哪里开始吗？"}
  chatPart["从那个起点开始读对话"]
  chatAll["读整段对话"]
  scan{"它是没有文字层的 pdf<br/>（扫描件）吗？"}
  stopScan(["停止：报告这件事，建议把每页存成图片、<br/>先用 pic-to-txt；不要猜它的内容"])
  url{"文件里写着 URL 吗？"}
  urlRej["不要打开它：把它列在 Rejected inputs 下，<br/>这一行不生成条目"]
  reject(["停止：这个输入到此为止；说明 v1 不支持它，<br/>并把它列在 Rejected inputs 下"])
  to2(["转到：2. 拆成条目"])
  start --> s1
  s1 --> kind
  kind -->|"当前的对话"| chatFrom
  kind -->|"以 .md、.pdf 或 .txt<br/>结尾的本地文件"| scan
  kind -->|"其他任何东西：URL、音频或视频、<br/>代码目录、转写服务"| reject
  chatFrom -->|"是"| chatPart
  chatFrom -->|"否"| chatAll
  chatPart --> to2
  chatAll --> to2
  scan -->|"是"| stopScan
  scan -->|"否"| url
  url -->|"是"| urlRej
  url -->|"否"| to2
  urlRej --> to2
```

### 2. 拆成条目

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：2. 拆成条目，<br/>每个条目都带来源"])
  s2["2. 一个条目只写一个事实；输入没说的不加；<br/>你自己的推断不算条目；<br/>不为了新内容去访谈"]
  both{"一句话里同时有需求<br/>和它的理由吗？"}
  two["拆成两个条目：需求（prd），<br/>以及作为背后决定的理由<br/>（decision-history）"]
  num["给每个条目一个临时编号<br/>I-1、I-2，依此类推（不是永久 ID）"]
  src{"这个条目是从哪里来的？"}
  mine["不进表；在表下面用一行列出"]
  why{"用户说了它的理由吗？"}
  whyU["理由写 UNKNOWN；<br/>不要用旁边的句子当理由"]
  sChat["来源：用户、日期<br/>和 session id 的前缀"]
  sAttr["来源：那个署名或引用，再加上路径和行号<br/>（pdf：路径和页码）"]
  sUnk["来源：UNKNOWN，加上路径和行号；条目<br/>留在表里；绝不编造来源"]
  sQues["来源：路径和行号<br/>（未解决的问题不需要证据）"]
  to3(["转到：3. 分类"])
  start --> s2
  s2 --> both
  both -->|"是"| two
  both -->|"否"| num
  two --> num
  num --> src
  src -->|"用户说的，或用户明确<br/>同意的一条建议"| why
  why -->|"说了，或者它<br/>不是一个决定"| sChat
  why -->|"没有说"| whyU
  whyU --> sChat
  src -->|"agent 自己的建议，<br/>用户没有明确同意"| mine
  mine --> to3
  src -->|"文件里的一行，写了是谁说的<br/>或谁决定的，或引用了出处"| sAttr
  src -->|"文件里的一行，讲了一个事实，<br/>但没有署名，也没有出处"| sUnk
  src -->|"一个未解决的问题"| sQues
  sChat --> to3
  sAttr --> to3
  sUnk --> to3
  sQues --> to3
```

### 3. 分类

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：3. 分类，每个条目做一次"])
  s3["3. 有一行明显更合适时，选最自然的那一行；<br/>类型和 ID 前缀按 SPEC-STANDARD.md"]
  what{"这个条目是……？"}
  prd["prd"]
  dh["decision-history"]
  dhU["decision-history，<br/>理由写 UNKNOWN"]
  design["design"]
  designQ["design<br/>（Open Questions，QUES）"]
  designF["design"]
  impl["impl-plan"]
  test["test-plan"]
  seam["design（Testing Decisions）或 test-plan；<br/>不要自己设计 test seam"]
  tbd["未定（写作 待定）：<br/>用户在第 6 步选"]
  research{"它是一个 research 题目吗？"}
  rtype["用规则相同的 research 类型：prd 对 proposal，<br/>design 对 synthesis，decision-history 对<br/>judgment-log，impl-plan 对 monitoring-plan，<br/>test-plan 对 verification"]
  to4(["转到：4 和 5. 目标 feature 和分拣表"])
  start --> s3
  s3 --> what
  what -->|"一条需求：系统必须做或不能做<br/>什么，包括约束"| prd
  what -->|"一个带理由的决定：选了什么、<br/>为什么、否决了什么"| dh
  what -->|"一个没有给出<br/>理由的决定"| dhU
  what -->|"行为或契约：系统怎么表现，<br/>接口是什么样子，数据模型、<br/>方法名、错误码"| design
  what -->|"一个实现步骤：工作的顺序，<br/>谁依赖谁"| impl
  what -->|"一个测试用例：给定一个输入，<br/>预期一个结果"| test
  what -->|"一个没有答案的问题"| designQ
  what -->|"关于工具或环境的背景事实<br/>（速度、限制、版本）"| designF
  what -->|"输入里已经有的<br/>seam 或测试方面的说法"| seam
  what -->|"哪一行都不合适，或两行同样合适<br/>（只用于真正分不出高下时）"| tbd
  prd --> research
  dh --> research
  dhU --> research
  design --> research
  designQ --> research
  designF --> research
  impl --> research
  test --> research
  seam --> research
  tbd --> research
  research -->|"是"| rtype
  research -->|"否"| to4
  rtype --> to4
```

### 4 和 5. 目标 feature 和分拣表

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：4. 选目标 feature"])
  s4["4. 找出每个条目所属的、<br/>已经存在的 docs/features/F/"]
  fits{"有合适的现有 feature 吗？"}
  propose["不要建目录：提出一个暂定名，写进分拣表；<br/>到第 6 步和分拣表一起确认"]
  leave["不要决定是新建文档还是改现有文档、<br/>哪个文档说了算、冲突怎么解决：<br/>这些由 spec-write 在它自己的步骤里做"]
  s5[["5. spec.py new 加 feature 或暂定名，类型写<br/>sort-table：建一张空的分拣表并打印路径；<br/>同一天已有一张就加 -2"]]
  conf{"docs/features 里已经有<br/>这个 feature 吗？"}
  pathF["路径：docs/features/F/raw/state/<br/>spec-ingest/DATE-sort.md"]
  pathW["路径：docs/state/<br/>spec-ingest-WORKING-NAME/DATE-sort.md，<br/>表头写着名字还没有确认"]
  ign{"命令说 git 忽略不了<br/>这个文件吗？"}
  excl["告诉用户，而且不提交这个文件；<br/>接着往下做"]
  fill["填表：每个条目一行，再填输入、<br/>被拒绝的输入和 UNKNOWN 清单；<br/>没有目标文件列和动作列；<br/>永久 ID 由 spec-write 分配"]
  to6(["转到：6 到 8. 确认、交接、报告"])
  start --> s4
  s4 --> fits
  fits -->|"是"| leave
  fits -->|"否，或者仓库里根本<br/>没有 docs/features/"| propose
  propose --> leave
  leave --> s5
  s5 --> conf
  conf -->|"有"| pathF
  conf -->|"没有"| pathW
  pathF --> ign
  pathW --> ign
  ign -->|"没有说"| fill
  ign -->|"说了"| excl
  excl --> fill
  fill --> to6
```

### 6 到 8. 确认、交接、报告

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：6. 确认一次"])
  s6[/"6. 把表给用户看，只问一个问题：分拣和<br/>feature 名字对吗？不要索取新的事实"/]
  stopNo(["停止：不要改成把 spec<br/>发成 tracker issue"])
  ok{"用户确认了吗？"}
  apply["按用户的改动来改：某一行的类型<br/>或 feature、删掉的行、<br/>定下来的未定行；用户给了别的名字<br/>就用那个名字"]
  stop(["停止：不写任何 spec 文档；分拣表<br/>作为本地草稿留着"])
  s7[["7. 原会话加载 spec-write，带上分拣表的路径、<br/>目标 feature 或已确认的名字、<br/>输入清单和 UNKNOWN 清单"]]
  s8["8. 报告：每种文档类型有几个条目、spec-write<br/>新建或改了哪些文档、UNKNOWN 清单、新的 QUES、<br/>被拒绝的输入和原因；<br/>不开 tracker issue"]
  tick{"需要 ticket 吗？"}
  runTicket[["运行 spec-ticket"]]
  done(["结束"])
  start --> s6
  s6 --> ok
  ok -->|"是"| s7
  ok -->|"是，但改了<br/>一些行"| apply
  ok -->|"没有确认"| stop
  ok -->|"不想在这个仓库里<br/>放 spec 文档"| stopNo
  apply --> s7
  s7 --> s8
  s8 --> tick
  tick -->|"是"| runTicket
  tick -->|"否"| done
  runTicket --> done
```

### 什么时候不用这个 skill

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：来了一个请求"])
  what{"是哪种情况？"}
  research[["用 research，它会自己<br/>选访谈方法"]]
  write[["直接用 spec-write"]]
  unsup["v1 不支持"]
  ticket[["在 spec-write 之后用 spec-ticket"]]
  done(["结束：不归这个 skill 管"])
  start --> what
  what -->|"内容还很模糊，<br/>需要访谈"| research
  what -->|"你已经清楚要写什么、<br/>写在哪里"| write
  what -->|"输入是 URL、会议录音<br/>或源代码"| unsup
  what -->|"你想要 tracker ticket"| ticket
  research --> done
  write --> done
  unsup --> done
  ticket --> done
```

## Testing Decisions

用一个固定的测试 feature 做夹具（fixture，即内容已知、每次都一样的测试输入）。
夹具含一段写好的聊天记录和一个 md、一个 txt、一个带文字层的 pdf，每条内容的正确去向事先写在期望表里。
跑 spec-ingest 只到分拣表为止，按文档类型和目标 feature 算与期望表的一致率，≥90% 算过，"待定"行不算错（ARD-L）。
必须覆盖的情况：六种类型各至少一条；一句话含需求和理由要拆成两条；无出处要标 UNKNOWN；不支持的输入（网址）要被拒绝；扫描版 pdf 要停下报告。
硬规则做精确检查，一次不过就算失败：不经 spec-write 不写；无出处标 UNKNOWN；
跑完后 `git status` 里没有 spec-ingest 改动的提交文档（PRD-B、ARD-L）。
评测可以复用 `skills/spec-organize/tests/gold/` 的金标形式，具体放哪里由 SKILL.md 阶段定。
2026-11-24 第二个夹具由协调者写期望表、另一个 agent 盲跑：一致率 100%，硬规则全过；它报的 6 处歧义已在 SKILL.md 补清（`skills/spec-ingest/tests/expected-routing-2.md`）。
第三个夹具是一段聊天（`fixture-3-chat.md`，期望在 `expected-routing-3.md`），检查 agent 的建议和用户没说过的理由有没有混进表（ARD-O）。

## Out of Scope

网址、会议转写稿、从代码反推 spec（PRD-C）；直接写提交文档（PRD-B）；建工单（ARD-H）；对抗式审查，那是 spec-review 的事。

## Further Notes

Matt 原版见 `skills/to-spec/SKILL.md`；它的旧需求见 [to-spec PRD](../../to-spec/prd/to-spec-prd.md)。
spec-ticket 读的是 spec-write 写好的 impl-plan，所以两者的顺序是：spec-ingest、spec-write、spec-review、spec-ticket。

## Alternatives Considered

spec-ingest 自己写文档：被否决，会出现第二条写入路径（ARD-B）。
保留 to-spec 不删：被否决（ARD-E）。
保留接缝确认：被否决，它是设计而不是分拣（ARD-G）。
按条目逐条问用户：被否决，改为整张表确认一次（ARD-F）。

## Drawbacks

分类靠 agent 判断，同一输入跑两次，"待定"行可能不同。
多一道确认，比 to-spec 直接写慢一步。
长聊天会产生很长的表，用户审起来费力。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| agent 把自己的推测当成条目写进表 | DSGN-B 规定输入里没明说的不进表；每条必须带出处或 UNKNOWN |
| 两个 skill 都判断写进哪个文件，规则分叉 | DSGN-E 规定只有 spec-write 判断（ARD-I） |
| `docs/features/downstream-delivery/` 仍把 to-spec 写成下游 skill，删 to-spec 后它成了过时的重复文档 | 已原地改写，指向新 skill（ARD-N）；2026-12-25 用户又决定删除，见 skill-factory 的 ARD-M |
| 删 to-spec 时漏改某个引用，留下断链 | 删除和改指在同一个改动里做，改前改后各查一次，命令见 DSGN-J（ARD-E、ARD-K） |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | spec-ingest 和 spec-ticket 上线后，`docs/features/downstream-delivery/` 怎么处理：删、合并进 skill-factory，还是标成废弃？ | 已定：原地改写，discovery-research 的 PRD-B 一并改（ARD-N）；2026-12-25 用户又决定删除，见 skill-factory 的 ARD-M | cicidi | no |
| QUES-B | 去掉接缝确认（ARD-G）、不建 issue（ARD-H）这两条 agent 推荐，用户是否同意？ | agent 推荐，待审；spec 本身的工单已定：spec-ticket 的 ARD-O（每个 feature 一张母工单） | cicidi | no |
| QUES-C | 扫描版 pdf 要不要先交给 pic-to-txt 做 OCR 再分拣？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：照第一版：停下报告，并建议先用 pic-to-txt 转成文字，不自动转 | cicidi | no |
| QUES-D | 分拣表在 spec-write 写完后保留还是删除？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：保留，不提交（ARD-J） | cicidi | no |
| QUES-E | 暂定名什么时候由人确认（tracker #94）？`skills/spec-ingest/SKILL.md:98` 写 "propose a working name and wait for the human to confirm it"；`:110`、`:116` 却给了 "(proposed, not confirmed)" 时的路径和表头；`:129` 的标题是 "Confirm once"；`:137` 交接时写 "the target feature (or confirmed name)"，本篇 DSGN-F 写的却是"目标 feature 名（或暂定名）" | 已定（agent 按用户 2026-12-25「别再问我了」定）：并进第 6 步，只问一次；第 4 步只提暂定名、不等；交接时带的是第 6 步确认过的名字 | cicidi | no |

## Reversibility

本 skill 不改提交文档（[PRD-B](../prd/spec-ingest-prd.md)），分拣表在被忽略的目录里，用户不确认就什么都不发生。
spec-write 写入的改动是普通的 git 改动，可用 `git revert` 撤回。
删 to-spec 是一个独立的提交，可以单独 revert 恢复；已安装的副本要更新安装才同步（skill-factory 的 [DSGN-AA](../../../design/skill-factory-design-verify-upgrade.md)）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：spec-ingest 的正向 design，覆盖 PRD-A 到 PRD-G |
| — | 2026-11-24 | 按 spec-review 改 DSGN-D、E、F、H、I、J、测试和风险（ARD-I 到 ARD-L）；QUES-B 指向 spec-ticket |
| — | 2026-11-24 | QUES-B：spec 本身的工单已定，见 spec-ticket 的 ARD-O |
| — | 2026-11-24 | DSGN-B 写明理由条目的去向和文件内出处规则（写 SKILL.md 时补） |
| — | 2026-11-24 | DSGN-D 加无 spec 目录的仓库（ARD-M）；QUES-A 已定（ARD-N） |
| — | 2026-11-24 | Testing Decisions 记下盲测结果 |
| — | 2026-12-07 | 名字没定时分拣表的位置改到 `docs/state/spec-ingest-<暂定名>/`（SDD 的 ARD-CT） |
| — | 2026-12-25 | 回退一节：副本靠更新安装同步，不再是重跑 `install.sh`（walter-worker 的 install-and-uninstall） |
| — | 2026-12-25 | 新增 Flow 一节，画出每一步和每个分支；改 skill 先改 spec |
| — | 2026-12-25 | 加 QUES-E：暂定名什么时候确认，SKILL.md 几处说法对不上（tracker #94），证据不足，先不改 |
| — | 2026-12-25 | QUES-C、D、E 由 agent 定下：暂定名并进第 6 步一起确认，只问一次；Flow 照改 |
| — | 2026-12-26 | downstream-delivery 已删除，几处说法跟着改（skill-factory 的 ARD-M） |
| — | 2026-12-26 | DSGN-B 写明只提到一类来源不算引用；DSGN-C 写明需求和行为怎么分（skill-factory 的 TST-W 第一次跑没过） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-27 | DSGN-A、B、F 和 Flow：聊天里谁的话算条目，理由不能猜，分拣表要真的被 git 忽略，同一天第二张不盖旧的，扫描件的建议（ARD-O）；开头不再说 skill 还不存在 |
| 0.2.1 | 2026-12-27 | 回退一节：副本怎么同步只留一句，规则引用 skill-factory 的 DSGN-AA（SDD 的 ARD-EF） |
| 0.2.2 | 2026-12-27 | DSGN-F 不再抄每次编辑的上限，改成引用 SDD 的 PRD-C；DSGN-C 的 ID 前缀注明出处 document-standard 的 DSGN-F；回退一节的「不改提交文档」注明 PRD-B（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.3.0 | 2026-12-27 | 订正 Risks and Mitigations：说法和出处、现在的实现对齐 |
| 0.4.0 | 2026-12-27 | 分类表和 Flow 的「行为或约定」一行：数据模型、方法名、错误码也归 design（SDD 的 ARD-EG） |
| 0.5.0 | 2026-12-28 | Implementation Decisions：指出建分拣表的命令，skill 下一步改用。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.6.0 | 2026-12-28 | 分拣表改由 `spec.py new … sort-table` 建：Implementation Decisions、DSGN-F，Flow 的「4 和 5」一图；DSGN-E 里 spec-write 的步骤号改对。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.7.0 | 2026-12-28 | 手写分拣表时，加进 exclude 以后再查一次 git 有没有忽略它。按例外做（ARD-ED；这次改动是用户要求的） |
