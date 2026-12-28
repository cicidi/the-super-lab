---
feature: research-standard
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-12
---

# Research Standard — 研究类题目的文档标准

本篇规定研究类题目的 feature 文档怎么写：用哪几种文档、叫什么名字、必须有哪些章节、编号怎么起、证据放在哪里、一条预测怎样从写下到验证。需求见 [research-standard PRD](../prd/research-standard-prd.md)，决定见 parent decision-history 的 [ARD-CM](../../../decision-history/spec-driven-development-decision-history.md#ard-cm)。2026-11-27 的六处补充见同一篇的 [ARD-CO](../../../decision-history/spec-driven-development-decision-history.md#ard-co)。

本篇只写研究类题目和软件题目不同的地方。本篇没有写到的规则，一律按 [document-standard design](../../document-standard/design/document-standard-design.md)、[pipeline design](../../pipeline/design/pipeline-design.md) 和 [parent design](../../../design/spec-driven-development-design.md) 里对应类型的规则执行（对应关系见 DSGN-C）。这三篇和本篇冲突时，研究类题目以本篇为准。本篇不规定检查脚本和 skill 怎么实现。

本篇里的 PRD 编号指 research-standard PRD 的需求；ARD 编号都在 parent decision-history 里。

术语和缩写见 [parent design 的术语表](../../../design/spec-driven-development-design.md#glossary)。本篇的 DSGN 编号只在 research-standard 内有效：

| 编号 | 讲什么 |
|---|---|
| DSGN-A | 什么题目算研究类题目 |
| DSGN-B | 文档类型、目录、文件名、行数上限 |
| DSGN-C | 和软件文档的对应关系 |
| DSGN-D | 每种文档的必需章节 |
| DSGN-E | 编号规则 |
| DSGN-F | 证据怎么记 |
| DSGN-G | 一条预测从写下到验证 |
| DSGN-H | 外部 skill 负责什么 |
| DSGN-I | 一个研究至少要有哪几篇 |

## Problem Statement

研究类题目套用软件的文档名时，遇到三个问题。

### 1. 名字看不出角色

prd、design、impl-plan、test-plan、decision-history 是写软件的说法。作者在 `~/project/stock` 写过一份英伟达股票研究（下文叫英伟达研究）。在那份研究里，impl-plan 写的其实是「下次该查什么、哪天回来核对」，test-plan 写的其实是「预言到期对照」。读者要读完正文才知道每篇在干什么（PRD-A）。

### 2. 证据没有可以提交的位置

按 document-standard 的 DSGN-B，调研资料放在不提交的 `raw/` 里。研究最核心的东西是证据，比如财报数字、股价、政策时间表；它们留在本地，换一台机器或过一年就找不到了。英伟达研究只好把这些数据写进 decision-history 的分篇，把「事件」当成「决定」来记（PRD-B）。

### 3. 预测写下以后没有规则要求回来核对

软件的 test-plan 要求马上判断通过还是不通过。研究里的预测要等几个月才知道结果，而且预测错了也有价值。现在没有规则说明预测写在哪里、到期谁来核对、错了以后改什么（PRD-E）。

## Solution

研究类题目保留五篇文档的分工，换成研究行业的名字和编号，再加一个可以提交的证据文件。名字取自学术研究和情报分析：

| 研究里的角色 | 文档名 | 编号 | 名字的出处 |
|---|---|---|---|
| 研究什么、为什么、做到什么程度、范围 | `proposal`（研究计划书） | `RQ-` | 学术开题报告；RQ 是 Research Question（研究问题） |
| 综合推理和结论 | `synthesis`（综合报告） | `SYN-` | 学术研究的综合分析 |
| 一条条判断 | `judgment-log`（判断记录） | `KJ-` | 情报分析；KJ 是 Key Judgment（关键判断），美国国家情报评估使用这个说法 |
| 预测之后要盯什么、什么时候行动 | `monitoring-plan`（监测计划） | `MON-` | 情报分析的预警指标 |
| 到期验证 | `verification`（验证记录） | `VER-` | 预测研究的事后验证 |
| 证据 | evidence 辅助文件 | `EV-` | 学术和情报通用 |

synthesis 是研究的核心文档。按研究问题给出的答案以 synthesis 为准；单条判断和预测以 judgment-log 为准。两处说法不一致时，不自己挑一个，而是报告出来并问人（PRD-D）。其他文档为它提供材料：proposal 定问题，evidence 提供事实，judgment-log 记录每一步判断，monitoring-plan 和 verification 负责预测的闭环。

## User Stories

见 [research-standard PRD](../prd/research-standard-prd.md#user-stories)。

## Implementation Decisions

- 不新增一个专门标明「研究类还是软件类」的配置字段。一篇文档属于哪一类，看它 frontmatter 里的 `type` 就知道，因为两套类型名不重复（ARD-CM）。
- 研究的决定和判断都记在本研究自己的 judgment-log 里，不写进 decision-history。
- 检查脚本和 skill 怎么实现不在本篇范围内。按本篇修改 spec-write、spec-review 和检查脚本的工作，记在 parent impl-plan 的 IMPL-AC 和 IMPL-AD。

## Design

### DSGN-A — 什么题目算研究类题目

来源：PRD-G。

一个题目最后交付的是对问题的认识和判断，而不是一个做出来、能控制的系统，就算研究类题目。常见的有五种：

| 种类 | 核心问题 | 例子 |
|---|---|---|
| 探索 | 这个领域有什么？ | 现在有哪些 spec 驱动开发的工具 |
| 解释 | 为什么会这样？ | 英伟达股价 11 月为什么大跌 |
| 预测 | 接下来会怎样？ | 2027 年大型科技公司的 AI 投入会不会放缓 |
| 评估 | 哪个更好？ | 几个开源框架里选哪一个 |
| 学习 | 怎样弄懂它？ | 看懂一道著名的数学题 |

一个题目算不算研究类，由人在确认 feature 名字的时候决定（pipeline design 的 Map 阶段）。定为研究类以后，必须用本篇的名字和编号（MUST）。一个 feature 只能用一套名字：要么全用研究类的名字，要么全用软件的名字。一个研究里如果还要写一个工具，把工具单独建成另一个 feature。

非软件题目不一定是研究类。最后要去执行一件事的题目，例如盖 shed、订行程、买手机，仍然用软件的五个名字；parent 用来打分的 iPhone 购买案例也保持不变。

### DSGN-B — 文档类型、目录、文件名、行数上限

来源：PRD-A、PRD-B。

目录和文件名的规则和 document-standard 的 [DSGN-B](../../document-standard/design/document-standard-design.md#dsgn-b--文档类型目录文件名行数上限拆分) 一样，只是类型名不同：

| 类型 | 目录 | 入口文件名 | 分篇文件名 | 行数上限（MUST） |
|---|---|---|---|---|
| `proposal` | `docs/features/<f>/proposal/` | `<f>-proposal.md` | `<f>-proposal-<名词>.md` | 800 |
| `synthesis` | `docs/features/<f>/synthesis/` | `<f>-synthesis.md` | `<f>-synthesis-<名词>.md` | 1,000 |
| `judgment-log` | `docs/features/<f>/judgment-log/` | `<f>-judgment-log.md` | `<f>-judgment-log-<两位序号>-<时期>.md` | 不设，只拆分篇 |
| `monitoring-plan` | `docs/features/<f>/monitoring-plan/` | `<f>-monitoring-plan.md` | `<f>-monitoring-plan-<两位序号>-<时期>.md` | 1,000 |
| `verification` | `docs/features/<f>/verification/` | `<f>-verification.md` | `<f>-verification-<两位序号>-<时期>.md` | 800 |

evidence 是辅助文件，没有自己的 `type`。它放在 judgment-log 目录里，文件名是 `evidence-<主题>.md`，例如 `judgment-log/evidence-earnings.md`。按 document-standard 的 DSGN-B，辅助文件的行数上限和所在目录的类型相同，所以 evidence 也不设上限，太长时按主题拆成几个文件。

`raw/` 目录的规则不变（document-standard 的 [DSGN-B](../../document-standard/design/document-standard-design.md#dsgn-b--文档类型目录文件名行数上限拆分)）：原始资料、草稿、整篇下载的文章都放在 `raw/`，不提交。

### DSGN-C — 和软件文档的对应关系

来源：PRD-A；ARD-CM。

本篇没有写到的规则，按下表找到对应的软件类型，执行 document-standard 里那个类型的规则。例如 judgment-log 的删除线规则，就按 decision-history 的规则执行。

| 研究类型 | 对应的软件类型 | 内容上的差别 |
|---|---|---|
| `proposal` | `prd` | 需求换成研究问题 |
| `synthesis` | `design` | 写结论和推理过程，不写系统怎么做 |
| `judgment-log` | `decision-history` | 除了方向上的决定，还记每一个研究判断和预测 |
| `monitoring-plan` | `impl-plan` | 任务由日期或事件触发，不是开发任务 |
| `verification` | `test-plan` | 结果分成立、不成立、还看不出，不算通过或失败 |
| evidence 辅助文件 | 辅助文件 | 可以提交的证据清单 |

别的文档里点名软件类型的规则，这样套用：

| 原规则 | 研究类题目怎么做 |
|---|---|
| parent design 的 [DSGN-B](../../../design/spec-driven-development-design.md#dsgn-b)：AI 补写 spec 时要不要自己往 decision-history 加条目 | 改为 DSGN-D 的「确认」一项：AI 提出的判断可以先记成 `KJ-*`，但要标 `待确认`（ARD-CO） |
| pipeline design 的 [PIPE-E-B](../../pipeline/design/pipeline-design.md)：PRD 要写清的五项 | 照样适用于 proposal |
| pipeline design 的 [PIPE-F](../../pipeline/design/pipeline-design.md#pipe-f--downstream下游)：test-plan 和 impl-plan 同时开始写 | 写下预测时，同时写 monitoring-plan 的监测项和 verification 的 Verification Schedule；Verification Log 到期后才写 |
| document-standard 的 DSGN-E：每个 `IMPL-*` 写依赖和挡住两行 | 不适用于 `MON-*`，见 [DSGN-D](#dsgn-d--每种文档的必需章节) |
| parent design 的 DSGN-E：parent 要五篇齐全 | 改为本篇的 DSGN-I |
| document-standard 的 DSGN-I：内容分 L1 到 L4，L1 不能删 | 研究类的 L1 是：研究问题、约束、结论、`KJ-*` 行，以及被 `KJ-*` 引用的 `EV-*` 行 |

### DSGN-D — 每种文档的必需章节

来源：PRD-C、PRD-D、PRD-E。

每种文档的必需章节见下表。标题的写法、某一节不适用时怎么办、Change Log 放在哪里，都按 document-standard 的 [DSGN-E](../../document-standard/design/document-standard-design.md#dsgn-e--格式)（MUST）。

| 类型 | 必需章节 |
|---|---|
| `proposal` | Overview, Research Questions, Goals and Success Metrics, Constraints, Out of Scope, Resources Needed |
| `synthesis` | Summary, Background, Method, Analysis, Conclusions, Limitations, Open Questions |
| `judgment-log` | Judgment Log, Evidence Appendix |
| `monitoring-plan` | Schedule，以及每个监测项一个 `## MON-*` 小节 |
| `verification` | Verification Schedule, Verification Log, Follow-up |

各章节写什么：

- **proposal。** Overview 写研究什么、为什么研究。Research Questions 用表格列出研究问题，每个问题一个 `RQ-*` 编号。Goals and Success Metrics 写研究要做到什么程度才算完成。Constraints 写研究必须遵守的约束，例如「不给买卖建议」。Out of Scope 写明哪些问题不研究。
- **synthesis。** Summary 先写结论，读者只读这一节也知道答案。Background 写研究开始时的情况。Method 写本研究用的方法：信哪些来源、证据怎么标注、怎样才算可以下判断；Method 里还要有 pipeline design 的 [PIPE-L](../../pipeline/design/pipeline-design.md#pipe-l--子问题归属和证据) 规定的子问题归属表。Analysis 一步步写推理过程，每一步链到支持它的 `KJ-*`，用 `SYN-*` 小节编号。Conclusions 按 proposal 的研究问题逐条回答，每条写明对应的 `RQ-*`；每个 `RQ-*` 至少在 Conclusions 里出现一次（MUST），还没有答案的写「还没有结论」。别的文档要指向某条结论时，写它的 `RQ-*`。Limitations 主动写出结论在什么情况下不成立。
- **judgment-log。** Judgment Log 是一张表，列是 `ID | Date | Judgment`，最新的在最上面。Evidence Appendix 给每条 `KJ-*` 写六项：依据（链到 `EV-*`）、反面证据、局限、信心高低、什么情况下推翻这条判断、确认。每项单独一行，行首写标签，例如 `- 依据：`、`- 确认：`。被推翻的判断按 decision-history 的规则（document-standard 的 [DSGN-J](../../document-standard/design/document-standard-design.md#dsgn-j--decision-history-怎么写)）划掉并链到新判断。
- **monitoring-plan。** Schedule 是一张按日期排序的总表。每个 `## MON-*` 小节写三行：`**触发：**` 写日期或事件，`**关联：**` 写对应的 `KJ-*`，`**完成标准：**` 写做完是什么样子。监测项和预测无关时，`**关联：**` 写「无」；盯的是 sub-feature 的预测时，写法见 [DSGN-G](#dsgn-g--一条预测从写下到验证)。`MON-*` 不写 impl-plan 要求的依赖和挡住两行，因为监测项按日期或事件触发，互相不挡。
- **verification。** Verification Schedule 列出什么时候验证哪一条。Verification Log 记录验证结果，每条一个 `VER-*`。Follow-up 写验证之后改了哪条判断、synthesis 的哪一节。

**确认这一项怎么写（MUST，PRD-H，ARD-CO）。** 每条 `KJ-*` 的 Evidence Appendix 里有一行 `- 确认：`。人确认过的，写确认的人和日期，例如 `用户 2026-11-27`。AI 写下、人还没确认的，写 `待确认`。

信心高低如果是 AI 评的，人没看过，这条判断也算 `待确认`。只要 judgment-log 里还有一条判断写着 `待确认`，这篇 judgment-log 和同一个 feature 的 synthesis 都不能把 `state` 写成 `final`（定稿）（MUST）。

**预测多写两行（MUST，PRD-I，ARD-CO）。** 一条 `KJ-*` 是预测时，Evidence Appendix 里另写两行。`- 到期日：` 写完整的日期，例如 `2026-12-31`。`- 什么结果算错：` 写一个到期时能客观核对的结果。检查脚本靠这两行认出一条判断是预测。

判错条件里提到的日期不能晚于到期日。「需求偏软」「监管压力明显加大」这类到时候还要靠人判断的说法不算，要换成能查到的事实，例如「11 月底的收盘价低于 9 月底」「监管机构正式发出传票」。

### DSGN-E — 编号规则

来源：PRD-A。

研究类文档用下面的编号前缀。编号的其他规则和 document-standard 的 [DSGN-F](../../document-standard/design/document-standard-design.md#dsgn-f--编号以及怎么改已有正文) 一样。

| 前缀 | 用在哪里 | 例子 |
|---|---|---|
| `RQ-` | proposal 的研究问题 | `RQ-A` |
| `SYN-` | synthesis 的推理小节 | `SYN-B` |
| `KJ-` | judgment-log 的判断 | `KJ-C` |
| `MON-` | monitoring-plan 的监测项 | `MON-A` |
| `VER-` | verification 的验证记录 | `VER-A` |
| `EV-` | evidence 辅助文件的证据条目 | `EV-AB` |
| `QUES-` | 未解决的问题，和软件文档相同 | `QUES-A` |

证据条目很多时，字母用完了就用两个字母，例如 `EV-AA`、`EV-AB`。`EV-*` 在整个 feature 内不重复，不论它写在哪个 evidence 文件里。

### DSGN-F — 证据怎么记

来源：PRD-B。

evidence 辅助文件是一张表，每条证据一行：

| 列 | 写什么 |
|---|---|
| ID | `EV-*` |
| 来源 | 出处的名字，例如公司财报、某家媒体 |
| 来源级别 | 只写 `原文`、`转述`、`百科` 三个词中的一个，含义见下面的说明 |
| 网址 | 这条证据所在页面的链接；只有本地文件时写 `raw/` 路径 |
| 抓取日期 | 哪天看到的这份资料 |
| 摘要 | 用自己的话写一两句，说明它证明了什么；需要原话时附一句短摘录 |
| 支持的判断 | 可以不写。写了只是方便查找，不作数，见下面的说明 |

规则（MUST）：

- 只写摘要和短摘录，不放整篇原文。原文可能有版权，仓库还可能是公开的。
- 每条证据都有网址或 `raw/` 路径。两者都没有，就不能作为证据。
- 每条 `KJ-*` 至少链到一条 `EV-*`；找不到证据时写 `UNKNOWN`，不猜。
- 证据只记事实，不写判断。判断写在 judgment-log 里。

**来源级别（MUST，PRD-J，ARD-CO）。** `原文` 指第一手来源：你亲自打开读过的页面，而且是说这件事的一方自己发布的，例如公司公告、政府文件、数据接口、媒体自己的报道。`转述` 指第二手来源：页面是别人在复述，包括聚合网站和搜索结果里的摘要。

`百科` 指维基百科这类很多人一起编辑的汇编。这一列只记来源属于哪一种，不评价内容对不对。

**哪条判断用了哪条证据，以 judgment-log 为准（ARD-CO）。** 每条 `KJ-*` 的「依据」列出它用到的 `EV-*`，这是唯一作数的地方。evidence 表的「支持的判断」一列可以不写；一条判断被取代以后，这一列不用跟着改。

spec 网站的证据页在证据表最后加一列「引用它的判断」，由 `tools/build_sdd_site.py` 建站时从每条 `KJ-*` 的「依据」算出来，每个编号都链到那条判断；没有判断引用时写「—」。

「依据」写范围时（例如「EV-C 到 EV-F」），中间的每条证据都算被引用，两头都要写完整编号。划掉的证据照样列出引用它的判断；已经划掉的判断也列出，后面注明「已被取代」。markdown 原文不改。

**证据错了怎么改（MUST，PRD-J，ARD-CO）。** 发现一条证据和原文不一致时，不改写它的摘要。用删除线把这一行的摘要划掉，在同一格写「已被 `EV-*` 取代」，再加一行新证据。错别字和失效的网址可以直接改。

evidence 文件放在 judgment-log 目录里，和 judgment-log 一样可以用删除线；其他文档仍按 document-standard 的 [DSGN-F](../../document-standard/design/document-standard-design.md#dsgn-f--编号以及怎么改已有正文)「改已有正文」不用。划掉的证据不能再写进还有效（没被划掉）的判断的「依据」。

### DSGN-G — 一条预测从写下到验证

来源：PRD-E。

一条预测只写在一个地方：judgment-log 里的一条 `KJ-*`。其他文档都链到它，不重复写预测内容。到期日以这条 `KJ-*` 为准；monitoring-plan 和 verification 里的日期只是方便查找的索引。

1. **写下预测。** 在 judgment-log 加一条 `KJ-*`，写明哪天做的预测、预测什么、到哪天能知道结果、什么结果算预测错了。到期日和判错条件按 [DSGN-D](#dsgn-d--每种文档的必需章节) 的两行固定写法。Evidence Appendix 照常写依据和反面证据。
2. **安排监测。** 在 monitoring-plan 加一条 `MON-*`，`**触发：**` 写到期日或触发事件，`**关联：**` 链到那条 `KJ-*`。每条预测都要有一条 `MON-*` 指向它（MUST）。研究作为 sub-feature 放在另一个研究下面时（DSGN-I），它的预测可以由 parent 研究的 monitoring-plan 来盯。这时 `**关联：**` 写 sub-feature 的目录名加编号，例如「demo-study 的 KJ-B」。
3. **到期验证。** 研究者或 AI 每次继续这个研究时，先看 monitoring-plan 的 Schedule 有没有到期的项。有就做验证：在 verification 加一条 `VER-*`，写验证日期、对照了哪条 `KJ-*`、结果是成立、不成立还是还看不出。结果由人确认。还看不出时，新加一条 `MON-*`，写下一次核对的日期。
4. **改回结论。** 预测不成立时，在 judgment-log 加一条新的 `KJ-*` 取代旧的，旧行划掉并链到新行；然后改写 synthesis 里受影响的段落，正文只写现在成立的结论。改了什么写进 verification 的 Follow-up。

例子：9 月写下 `KJ-C`「11 月英伟达股价会跌；如果 11 月底的收盘价高于 9 月底，就算预测错了」，理由写在它的 Evidence Appendix 里。同时加 `MON-A`，触发日期是 12 月 1 日，关联写 `KJ-C`。12 月 1 日写 `VER-A`，结果是不成立。于是写 `KJ-H` 取代 `KJ-C`，把 `KJ-C` 那一行划掉并链到 `KJ-H`，改写 synthesis 的对应段落，并在 Follow-up 里记下改了什么。

### DSGN-H — 外部 skill 负责什么

来源：PRD-F。

| 工作 | 谁负责 |
|---|---|
| 收集资料、分级来源、找反面证据 | academic-research-skills 这个 plugin（一次安装一组 skill 的插件）里的 deep-research skill |
| 挑战结论：有没有只挑有利的证据、有没有别的解释、有没有逻辑谬误 | 同一个 plugin 的 devil's advocate（专门唱反调、挑毛病的角色） |
| 把结果写成本篇规定的文档 | spec-write |
| 检查格式、前后是否一致、结论有没有依据 | spec-review；它不判断研究结论对不对 |

这个 plugin 的许可证是 CC BY-NC 4.0：署名后可以非商业使用，禁止商用。它以 plugin 的方式安装，不复制进本仓库（ARD-CM）。

2026-12-12 起，这个 plugin 只用于个人课题；工作课题不用它，没有标明是个人课题时按工作课题处理（parent ARD-CV）。

没有安装这个 plugin 或是工作课题时，spec-write 照样按本篇写文档；收集资料和挑战结论由人或别的工具完成，并在 synthesis 的 Method 里写明用的是什么。

**审查的结果写在哪里（MUST，PRD-J，ARD-CO）。** devil's advocate 挑战结论的报告和其他审查内容的报告，放在 `raw/review/`，不提交。人采纳的内容，直接写进对应判断的「反面证据」和「局限」；新找到的事实加进 evidence 文件。

正文只写现在的说法，不写「2026-11-26 核对：」这样带日期的批注；哪天改了什么，写进 Change Log。还在等人决定的建议留在报告里，同时在 synthesis 的 Open Questions 记一条。

### DSGN-I — 一个研究至少要有哪几篇

来源：PRD-D、PRD-E。

| 文档 | 什么时候必须有 |
|---|---|
| proposal | 每个研究都要有 |
| synthesis | 每个研究都要有 |
| judgment-log | 每个研究都要有 |
| evidence 辅助文件 | 只要有判断引用证据，就要有 |
| monitoring-plan | 有预测或有按日期安排的后续工作时才要 |
| verification | 有预测时才要 |

顶层的研究类 feature 只按上表检查齐备，不按 parent design 的 DSGN-E 要求五篇都在。研究作为 sub-feature 放在另一个研究下面时，和 parent design 的 DSGN-E 一样：只检查已有的文档。

## Testing Decisions

本篇是 sub-feature，按 parent design 的 DSGN-D 不单独写 test-plan。检查研究类文档的测试用例是 parent test-plan 的 TST-AB 和 TST-AD；证据页的「引用它的判断」一列由 TST-AX 测。

| 规则 | 怎么检查 |
|---|---|
| DSGN-B 的类型、目录、文件名、行数上限 | 检查脚本 |
| DSGN-D 的必需章节、Judgment Log 的表头、`MON-*` 的三行 | 检查脚本 |
| DSGN-D 的 Judgment Log 最新的在最上面、每条没划掉的 `KJ-*` 在 Evidence Appendix 有一节 | 检查脚本 |
| DSGN-D 的每个 `RQ-*` 在 Conclusions 里出现 | 检查脚本 |
| DSGN-E 的编号用字母、`EV-*` 在 feature 内不重复 | 检查脚本 |
| DSGN-F 的每条 `KJ-*` 链到 `EV-*` 或写 `UNKNOWN`、每条证据有网址或 `raw/` 路径 | 检查脚本 |
| DSGN-A 的一个 feature 只用一套名字；DSGN-I 的三篇必须有 | 检查脚本 |
| DSGN-D 的「确认」一行；还有 `待确认` 时 `state` 不是 `final` | 检查脚本 |
| DSGN-D 的预测两行、到期日是完整的日期；DSGN-G 的每条预测有 `MON-*` 指向它 | 检查脚本 |
| DSGN-F 的「来源级别」一列只有三个值；划掉的证据写明被哪条取代，并且没有判断还在引用它 | 检查脚本 |
| DSGN-D 的判错条件能不能客观核对；一条预测两行都没写；依据没有写成 `- 依据：` 一行时还引用着划掉的证据；DSGN-H 的正文不写带日期的批注 | Unverified: 脚本读不懂句子的意思（要靠 spec-review 人工判断） |
| DSGN-F 的不放整篇原文、证据只记事实 | Unverified: 脚本分不清摘要和原文（要靠 spec-review 人工判断） |
| DSGN-G 的预测闭环：到期有 `VER-*`、预测不成立时有新 `KJ-*` | Unverified: 脚本不知道今天的日期和预测的到期日（要靠 spec-review 人工判断） |

## Out of Scope

- 检查脚本、spec-write 和 spec-review 的实现细节。
- 已有研究补上 ARD-CO 的新字段（QUES-E）。
- 把 plugin 接进本仓库的 skill 安装脚本（QUES-B）。
- 怎么做研究的方法细节，那由外部 skill 负责（DSGN-H）。

## Further Notes

子问题归属：本篇是纯标准，不适用 pipeline design 的 PIPE-L 子问题归属表。研究类 feature 自己的 synthesis 要在 Method 里写这张表（DSGN-D）。

## Alternatives Considered

- 沿用 prd、design 这些软件名字：读者看不出角色，用户认为不专业（ARD-CM）。
- 新建一个独立的「档位」配置：多一个要维护的字段，而类型名本身已经能区分。
- 证据只放在 `raw/`：换机器或过一段时间就找不到，判断失去依据。
- 证据放整篇原文：有版权问题。
- 把 academic-research-skills 复制进本仓库：它禁止商用，而且更新频繁，副本很快过时。

## Drawbacks

- 同一套分工有两套名字，第一次读的人要先看 DSGN-C 的对应表。
- 预测有没有到期验证、证据是不是整篇原文，检查脚本查不了，只能靠人和 spec-review。

## Risks and Mitigations

| 风险 | 应对 |
|---|---|
| synthesis 和 judgment-log 说法不一致 | 判断改了以后，按 DSGN-G 第 4 步同时改写 synthesis |
| 预测到期没人回来验证 | monitoring-plan 的 Schedule 按日期排序，到期项写进 verification 的 Verification Schedule |
| evidence 里混进整篇原文 | DSGN-F 规定只写摘要和短摘录 |

## Open Questions

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 检查脚本和 build 脚本怎么支持研究类文档？ | 已解决（2026-11-26）：用一张类型对应表让现有检查认识研究类文档，软件文档的检查结果不变；见 parent impl-plan 的 IMPL-AC 和 parent test-plan 的 TST-AB | AI 查完人决定 | no |
| QUES-B | 本仓库的 skill 安装脚本运行时，要不要一起装 academic-research-skills plugin？ | 已解决：用户 2026-11-26 决定不一起装，plugin 由使用者自己安装 | 人决定 | no |
| QUES-C | `~/project/stock` 里的英伟达研究要不要改成新名字？ | 已解决：skill 改完后用户 2026-11-26 要求迁移，已迁到新名字（stock 仓库的 `feat/research-names` 分支） | 人决定 | no |
| QUES-D | ARD-AE 要不要因为 ARD-CM 划掉？ | 已解决：用户 2026-11-26 确认不划掉；ARD-CM 里写明对研究类题目改了 ARD-AE 的哪一部分 | 人决定 | no |
| QUES-E | stock 仓库里已有的研究，什么时候补上 ARD-CO 的新字段（确认、来源级别、预测的两行）？ | 还没定。补上之前，检查脚本会对它报问题 | 人决定 | no |

## Reversibility

在还没有研究用新名字写文档之前，可以完全撤回。本篇只新增规则，不改软件文档的任何规则。撤回时删除本 sub-feature，在 parent decision-history 写一条新 ARD 划掉 ARD-CM 和 ARD-CO，删掉 parent design 术语表里的「待确认」「来源级别」两行，把 pipeline design 的 PIPE-K 改回原句，并删掉 parent design、document-standard design 和 INDEX 里指向本篇的那几行。已经用新名字写的研究，要另外改回软件的名字。

## Change Log

| 版本 | 日期 | 改了什么 |
|------|---|---|
| — | 2026-11-26 | 新建：研究类题目的文档名、编号、必需章节、证据和预测闭环（ARD-CM） |
| — | 2026-11-26 | 检查脚本已支持研究类文档：Testing Decisions 写明每条规则怎么检查，QUES-A 已解决（IMPL-AC、TST-AB） |
| — | 2026-11-27 | 六处补充（ARD-CO）：判断的「确认」、预测的两行、证据的「来源级别」和更正办法、「支持的判断」一列可以不写、审查报告放哪里；QUES-C 已解决，新增 QUES-E |
| — | 2026-11-27 | 审查后：写清六项各占一行、脚本怎么认出预测、来源级别的定义、sub-feature 预测的关联写法；改正过期的 IMPL、TST 指向和撤回办法 |
| — | 2026-12-05 | Testing Decisions 加一行：Judgment Log 的顺序和附录条目由脚本检查（parent IMPL-AI） |
| — | 2026-12-12 | 分工表后加一句：academic-research-skills 只用于个人课题（parent ARD-CV） |
| — | 2026-12-26 | DSGN-F：网站的证据页列出引用每条证据的判断（parent IMPL-AE） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-26 | 未决问题表改用英文表头和取值（parent ARD-DX） |
| 0.2.1 | 2026-12-27 | DSGN-B、DSGN-C、DSGN-D、DSGN-E、DSGN-F 里照抄别处规则的句子改成引用 document-standard 的 DSGN-B、DSGN-E、DSGN-F、DSGN-J，pipeline 的 PIPE-E-B、PIPE-F、PIPE-L 和 parent design 的 DSGN-B（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.2.2 | 2026-12-27 | DSGN-C、DSGN-D、DSGN-G 里指向本篇 DSGN-D、DSGN-G 的编号带上链接（SDD 的 ARD-EF） |
