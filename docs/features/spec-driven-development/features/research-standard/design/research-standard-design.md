---
feature: research-standard
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-12
---

# Research Standard — 研究类题目的文档标准

本篇讲研究类题目的 feature 文档怎么写、为什么这样定：用哪几种文档、叫什么名字、必须有哪些章节、编号怎么起、证据放在哪里、一条预测怎样从写下到验证。需求见 [research-standard PRD](../prd/research-standard-prd.md)，决定见 parent decision-history 的 [ARD-CM](../../../decision-history/spec-driven-development-decision-history.md#ard-cm)。2026-11-27 的六处补充见同一篇的 [ARD-CO](../../../decision-history/spec-driven-development-decision-history.md#ard-co)。

规则的准确说法只写一处，在 document-standard 的英文文件 SPEC-STANDARD.md 的 [Research topics](../../document-standard/design/SPEC-STANDARD.md#research-topics-must-ard-cm-ard-co) 一节。本篇讲每一组规则管什么、为什么这样定、放弃了什么，要查准确的条件和取值时点进去看；本篇里「例如」后面的只是例子，不是全部。两边说法不一样时，以那一节为准（[ARD-EL](../../../decision-history/spec-driven-development-decision-history.md#ard-el)）。

那一节和本篇只写研究类题目和软件题目不同的地方。没有写到的规则，一律按 [document-standard design](../../document-standard/design/document-standard-design.md)、[pipeline design](../../pipeline/design/pipeline-design.md) 和 [parent design](../../../design/spec-driven-development-design.md) 里对应类型的规则执行（对应关系见 DSGN-C）。这三篇和研究类的规则冲突时，研究类题目以研究类的规则为准。本篇不规定检查脚本和 skill 怎么实现。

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

synthesis 是研究的核心文档，其他文档为它提供材料：proposal 定问题，evidence 提供事实，judgment-log 记录每一步判断，monitoring-plan 写预测之后要盯什么、什么时候行动，verification 记录到期验证的结果，以及验证之后改了哪些判断和结论。

synthesis 和 judgment-log 都会写到结论，所以要分清以谁为准（PRD-D）：按研究问题给出的答案以 synthesis 为准，单条判断和预测以 judgment-log 为准。两处说法不一致时，不自己挑一个，而是报告出来并问人。准确的说法见 SPEC-STANDARD.md 的 [Sections of a study](../../document-standard/design/SPEC-STANDARD.md#sections-of-a-study)。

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

一个题目算不算研究类，由人在确认 feature 名字的时候决定（pipeline design 的 Map 阶段）。定下来以后，整个 feature 的名字和编号都用研究类的，不和软件的混用；研究里如果还要写一个工具，工具另建一个 feature。准确的条件见 SPEC-STANDARD.md 的 [What counts as research](../../document-standard/design/SPEC-STANDARD.md#what-counts-as-research)。

非软件题目不一定是研究类。最后要去执行一件事的题目，例如盖 shed、订行程、买手机，仍然用软件的名字；parent 用来打分的 iPhone 购买案例也保持不变。

### DSGN-B — 文档类型、目录、文件名、行数上限

来源：PRD-A、PRD-B。

目录和文件名的规则和软件文档一样（document-standard 的 [DSGN-B](../../document-standard/design/document-standard-design.md#dsgn-b--文档类型目录文件名行数上限拆分)），只是类型名不同，例如 `docs/features/<f>/proposal/<f>-proposal.md`。分篇的名字分两种：proposal 和 synthesis 用名词，说明这一篇讲哪个方面；另外三种随时间变长，所以用「序号加时期」。五种文档的分篇文件名和行数上限，见 SPEC-STANDARD.md 的 [Types, files and ids](../../document-standard/design/SPEC-STANDARD.md#types-files-and-ids)。

证据写在辅助文件里，没有自己的 `type`。它放在 judgment-log 目录下，例如 `judgment-log/evidence-earnings.md`。辅助文件的行数上限和所在目录的类型相同，而 judgment-log 不设上限，所以证据文件也不设；太长时按主题拆开。

`raw/` 目录的规则不变：它放原始资料、草稿和整篇下载的文章，不提交。这两段的准确说法见 SPEC-STANDARD.md 的 [Evidence of a study](../../document-standard/design/SPEC-STANDARD.md#evidence-of-a-study)。

### DSGN-C — 和软件文档的对应关系

来源：PRD-A；ARD-CM。

研究类的规则没有写到的，按下表找到对应的软件类型，执行 document-standard 里那个类型的规则。例如 judgment-log 的删除线规则，就按 decision-history 的规则执行。

| 研究类型 | 对应的软件类型 | 内容上的差别 |
|---|---|---|
| `proposal` | `prd` | 需求换成研究问题 |
| `synthesis` | `design` | 写结论和推理过程，不写系统怎么做 |
| `judgment-log` | `decision-history` | 除了方向上的决定，还记每一个研究判断和预测 |
| `monitoring-plan` | `impl-plan` | 任务由日期或事件触发，不是开发任务 |
| `verification` | `test-plan` | 结果分成立、不成立、还看不出，不算通过或失败 |
| evidence 辅助文件 | 辅助文件 | 可以提交的证据清单 |

每种类型写什么，准确的说法在 SPEC-STANDARD.md 的 [Types, files and ids](../../document-standard/design/SPEC-STANDARD.md#types-files-and-ids)。

别处点名软件类型的规则，这样套用。准确的条件在右边链接的那一节：

| 原规则 | 研究类题目怎么做 |
|---|---|
| parent design 的 [DSGN-B](../../../design/spec-driven-development-design.md#dsgn-b)：AI 补写 spec 时要不要自己往 decision-history 加条目 | 改为 DSGN-D 的「确认」一项：AI 提出的判断可以先记成 `KJ-*`，不必先问，但要标 `待确认`（ARD-CO），见 [Judgments](../../document-standard/design/SPEC-STANDARD.md#judgments) |
| pipeline design 的 [PIPE-E-B](../../pipeline/design/pipeline-design.md)：PRD 要写清的五项 | 照样适用于 proposal，见 [Sections of a study](../../document-standard/design/SPEC-STANDARD.md#sections-of-a-study) |
| pipeline design 的 [PIPE-F](../../pipeline/design/pipeline-design.md#pipe-f--downstream下游)：test-plan 和 impl-plan 同时开始写 | 写下预测时，监测项和 verification 的日程同时写；验证结果到期后才写，见 [Predictions](../../document-standard/design/SPEC-STANDARD.md#predictions) |
| document-standard 的 DSGN-E：每个 `IMPL-*` 写依赖和挡住两行 | 不适用于 `MON-*`，见 [DSGN-D](#dsgn-d--每种文档的必需章节) |
| document-standard 的 DSGN-E：任务有状态，用例有结果标记（ARD-CY） | 不适用于 `MON-*` 和 `VER-*`，见 [test-plan results](../../document-standard/design/SPEC-STANDARD.md#test-plan-results-must) |
| document-standard 的 DSGN-J：决定写明依赖哪几条，被复议过的加一行 | 不适用于 judgment-log；对一条判断的反对意见，人采纳后写进它的反面证据和局限，见 [Decision history](../../document-standard/design/SPEC-STANDARD.md#decision-history-must) |
| parent design 的 DSGN-E：parent 要五篇齐全 | 改为本篇的 [DSGN-I](#dsgn-i--一个研究至少要有哪几篇) |
| document-standard 的 DSGN-I：内容分 L1 到 L4，L1 不能删 | 研究类的 L1 另有一份清单，例如研究问题和结论，见 [Types, files and ids](../../document-standard/design/SPEC-STANDARD.md#types-files-and-ids) |

### DSGN-D — 每种文档的必需章节

来源：PRD-C、PRD-D、PRD-E。

每种文档有固定的章节，例如 synthesis 要有 Method、Conclusions 和 Limitations。标题的写法、某一节不适用时怎么办、Change Log 放在哪里，都和软件文档一样（document-standard 的 [DSGN-E](../../document-standard/design/document-standard-design.md#dsgn-e--格式)）。五种文档各有哪几节、每一节写什么，见 SPEC-STANDARD.md 的 [Sections of a study](../../document-standard/design/SPEC-STANDARD.md#sections-of-a-study)。

- **proposal。** 写清研究什么、为什么、做到什么程度才算完成，以及不研究哪些问题。研究必须遵守的约束也写在这里，例如「不给买卖建议」。
- **synthesis。** 先写结论，读者只读第一节也知道答案；再写推理过程，每一步链到支持它的 `KJ-*`。结论按研究问题逐条回答，每个 `RQ-*` 都要有交代，还没有答案的也写明。它还写明本研究信哪些来源、怎样才算可以下判断，并主动写出结论在什么情况下不成立。Method 里有 pipeline design 的 [PIPE-L](../../pipeline/design/pipeline-design.md#pipe-l--子问题归属和证据) 规定的子问题归属表。
- **judgment-log。** 一条判断在表里占一行，另外在 Evidence Appendix 里逐项写清依据、反面证据、局限、信心高低、什么情况下推翻它，以及有没有人确认过。每项单独一行，行首写标签，例如 `- 依据：`。写法见 SPEC-STANDARD.md 的 [Judgments](../../document-standard/design/SPEC-STANDARD.md#judgments)。被推翻的判断和 decision-history 里的旧决定一样处理（document-standard 的 [DSGN-J](../../document-standard/design/document-standard-design.md#dsgn-j--decision-history-怎么写)）：划掉，并链到新判断。
- **monitoring-plan。** 一张按日期排序的总表，加上每个监测项一节，写明什么时候触发、和哪条判断有关、做完是什么样子。监测项不写 impl-plan 要求的依赖和挡住两行，因为它们按日期或事件触发，互相不挡。盯的是 sub-feature 的预测时，写法见 [DSGN-G](#dsgn-g--一条预测从写下到验证)。
- **verification。** 写什么时候验证哪一条、验证的结果，以及验证之后改了哪条判断、synthesis 的哪一节。

**确认这一项（PRD-H，ARD-CO）。** 每条判断都写明有没有人确认过：人确认过的写谁和哪一天，例如 `用户 2026-11-27`；AI 写下、人还没确认的写 `待确认`。这样读者一眼就能分清哪些是人认可的，哪些只是 AI 的看法。信心高低是 AI 评的、人没看过的，也算 `待确认`。只要还有没确认的判断，judgment-log 和 synthesis 都不能定稿。准确的条件见 SPEC-STANDARD.md 的 [Judgments](../../document-standard/design/SPEC-STANDARD.md#judgments)。

**预测多写两行（PRD-I，ARD-CO）。** 一条判断是预测时，另外写两行：`- 到期日：` 写哪天到期，`- 什么结果算错：` 写什么结果算预测错了。判错条件要写成到期时能查到的事实，例如「11 月底的收盘价低于 9 月底」或「监管机构正式发出传票」；「需求偏软」「监管压力明显加大」这类说法，到时候还要靠人判断，写了也没法核对。日期怎么写、判错条件里的日期有什么限制，见 SPEC-STANDARD.md 的 [Predictions](../../document-standard/design/SPEC-STANDARD.md#predictions)。标签要照写，因为检查脚本靠这两行认出一条判断是预测；两行都没写，脚本就把它当成普通判断。

### DSGN-E — 编号规则

来源：PRD-A。

研究类文档的编号换了前缀，别的规则和软件文档一样（document-standard 的 [DSGN-F](../../document-standard/design/document-standard-design.md#dsgn-f--编号以及怎么改已有正文)）。例如 `RQ-A` 是 proposal 的一个研究问题，`SYN-B` 是 synthesis 的一个推理小节，`KJ-C` 是一条判断，`MON-A` 是一个监测项，`VER-A` 是一次验证的记录，`EV-AB` 是一条证据；未解决的问题仍用 `QUES-A`。全部前缀见 SPEC-STANDARD.md 的 [Types, files and ids](../../document-standard/design/SPEC-STANDARD.md#types-files-and-ids)。

证据条目很多时，一个字母用完了就用两个字母，例如 `EV-AA`、`EV-AB`。证据可以分在几个文件里，但 `EV-*` 在整个 feature 内不重复。

### DSGN-F — 证据怎么记

来源：PRD-B。

证据写成一张表，每条证据一行，例如写明出处、网址、哪天看到的，再用自己的话写一两句摘要。有哪几列、各写什么，以及下面几条规则的准确条件，都在 SPEC-STANDARD.md 的 [Evidence of a study](../../document-standard/design/SPEC-STANDARD.md#evidence-of-a-study)。其中三条规则：

- 只写摘要和短摘录，不放整篇原文：原文可能有版权，仓库还可能是公开的。
- 每条证据都要能找到出处，否则不能作为证据；每条判断都要有证据，找不到时写 `UNKNOWN`，不猜（见 [Judgments](../../document-standard/design/SPEC-STANDARD.md#judgments)）。
- 证据只记事实，判断写在 judgment-log 里。

**来源级别（PRD-J，ARD-CO）。** 每条证据标明它是第一手的 `原文`、别人复述的 `转述`，还是很多人一起编辑的 `百科`。例如公司公告是原文，搜索结果里的摘要是转述，维基百科是百科；媒体自己的报道也算原文。这一列只记来源属于哪一种，不评价内容对不对。

**哪条判断用了哪条证据，以 judgment-log 为准（ARD-CO）。** 唯一作数的地方是每条 `KJ-*` 的「依据」。evidence 表里「支持的判断」一列可以不写；写了只是方便查找，一条判断被取代以后，这一列不用跟着改。

spec 网站的证据页在证据表最后加一列「引用它的判断」，由 `tools/build_sdd_site.py` 建站时从每条 `KJ-*` 的「依据」算出来，每个编号都链到那条判断；没有判断引用时写「—」。

「依据」写范围时（例如「EV-C 到 EV-F」），中间的每条证据都算被引用。划掉的证据照样列出引用它的判断；已经划掉的判断也列出，后面注明「已被取代」。markdown 原文不改。

**证据错了怎么改（PRD-J，ARD-CO）。** 发现一条证据和原文不一致时，不改写它的摘要，而是划掉摘要，写明被哪一条取代，再加一行新证据，这样看得出改过什么。错别字和失效的网址可以直接改。所以 evidence 文件和 judgment-log 一样可以用删除线，研究的其他文档仍然不用（document-standard 的 [DSGN-F](../../document-standard/design/document-standard-design.md#dsgn-f--编号以及怎么改已有正文)）。划掉的证据不能再作还有效的判断的依据，准确的说法见 SPEC-STANDARD.md 的同一节。

### DSGN-G — 一条预测从写下到验证

来源：PRD-E。

一条预测只写在一个地方：judgment-log 里的一条 `KJ-*`。其他文档都链到它，不重复写预测内容。到期日以这条 `KJ-*` 为准，monitoring-plan 和 verification 里的日期只是方便查找的索引。

一条预测走四步，每一步的准确要求见 SPEC-STANDARD.md 的 [Predictions](../../document-standard/design/SPEC-STANDARD.md#predictions)：

1. **写下预测。** 在 judgment-log 加一条 `KJ-*`，写明预测什么、哪天到期、什么结果算错（[DSGN-D](#dsgn-d--每种文档的必需章节)）。
2. **安排监测。** 在 monitoring-plan 加一条 `MON-*` 指向它，否则到期时没有人会想起来。研究作为 sub-feature 放在另一个研究下面时，它的预测可以由 parent 研究的 monitoring-plan 来盯，例如写成「demo-study 的 KJ-B」。
3. **到期验证。** 每次继续这个研究时，先看有没有到期的监测项；有就验证，在 verification 加一条 `VER-*`，结果由人确认。结果可以是「还看不出」，这时再安排下一次核对。
4. **改回结论。** 预测不成立时，写一条新判断取代旧的，改写 synthesis 里受影响的段落，并记下改了什么。

例子：9 月写下 `KJ-C`「11 月英伟达股价会跌；如果 11 月底的收盘价高于 9 月底，就算预测错了」，到期日写 12 月 1 日，理由写在它的 Evidence Appendix 里。同时加 `MON-A`，触发日期是 12 月 1 日，关联写 `KJ-C`。12 月 1 日写 `VER-A`，结果是不成立。于是写 `KJ-H` 取代 `KJ-C`，把 `KJ-C` 那一行划掉并链到 `KJ-H`，改写 synthesis 的对应段落，并在 Follow-up 里记下改了什么。

### DSGN-H — 外部 skill 负责什么

来源：PRD-F。

| 工作 | 谁负责 |
|---|---|
| 收集资料、分级来源、找反面证据 | academic-research-skills 这个 plugin（一次安装一组 skill 的插件）里的 deep-research skill |
| 挑战结论：有没有只挑有利的证据、有没有别的解释、有没有逻辑谬误 | 同一个 plugin 的 devil's advocate（专门唱反调、挑毛病的角色） |
| 把结果写成研究类的文档 | spec-write |
| 检查格式、前后是否一致、结论有没有依据 | spec-review；它不判断研究结论对不对 |

这个 plugin 的许可证是 CC BY-NC 4.0：署名后可以非商业使用，禁止商用。它以 plugin 的方式安装，不复制进本仓库（ARD-CM）。

2026-12-12 起，这个 plugin 只用于个人课题，因为学术调研和工作里的调研是两回事（parent [ARD-CV](../../../decision-history/spec-driven-development-decision-history.md#ard-cv)）。没有标明是个人课题的，按工作课题处理。不用这个 plugin 时，收集资料和挑战结论由人或别的工具做，并在 synthesis 里写明用了什么。准确的说法见 SPEC-STANDARD.md 的 [Who does what, and where results of a review go](../../document-standard/design/SPEC-STANDARD.md#who-does-what-and-where-results-of-a-review-go)。spec-write 在哪种情况下都照同样的规则写文档。

**审查的结果写在哪里（PRD-J，ARD-CO）。** 审查内容的报告，例如 devil's advocate 挑战结论的报告，只留在本地的 `raw/review/`。人采纳的内容直接写进对应的判断，新找到的事实加进 evidence 文件。这样正文只写现在的说法，不会混进「2026-11-26 核对：」这样带日期的批注；哪天改了什么，看 Change Log。还在等人决定的建议留在报告里，同时在 synthesis 的 Open Questions 记一条。准确的说法见 SPEC-STANDARD.md 的[同一节](../../document-standard/design/SPEC-STANDARD.md#who-does-what-and-where-results-of-a-review-go)。

### DSGN-I — 一个研究至少要有哪几篇

来源：PRD-D、PRD-E。

每个研究都要有 proposal、synthesis 和 judgment-log。其余的看内容：例如没有预测的研究，不需要 verification。每种文档什么时候必须有，见 SPEC-STANDARD.md 的 [Types, files and ids](../../document-standard/design/SPEC-STANDARD.md#types-files-and-ids)。

顶层的研究类 feature 只按那里的表检查齐备，不按 parent design 的 DSGN-E 要求五篇都在。研究作为 sub-feature 放在另一个研究下面时，和 parent design 的 DSGN-E 一样：只检查已有的文档。

## Testing Decisions

本篇是 sub-feature，按 parent design 的 DSGN-D 不单独写 test-plan。检查脚本查这些：类型、目录、文件名、行数、必需章节、编号、固定的表头和行、一个 feature 只用一套名字、proposal、synthesis 和 judgment-log 在不在，还有条目之间对不对得上，例如每个 `RQ-*` 在 Conclusions 里出现、每条 `KJ-*` 链到 `EV-*` 或写 `UNKNOWN`、每条预测有 `MON-*` 指向它。用例是 parent test-plan 的 [TST-AB](../../../test-plan/spec-driven-development-test-plan.md#tst-ab--研究类文档的检查) 和 [TST-AD](../../../test-plan/spec-driven-development-test-plan.md#tst-ad--研究类文档的六条补充规则)，证据页的「引用它的判断」一列由 [TST-AX](../../../test-plan/spec-driven-development-test-plan.md#tst-ax--证据页列出引用它的判断) 测。规则里标了 MUST 的，和 `SPEC-STANDARD.md` 的其他规则一起收进 MUST 清单（parent test-plan 的 [TST-A](../../../test-plan/spec-driven-development-test-plan.md#tst-a--生成-must-清单)）。其中「审查的结果写在哪里」一条，脚本只查 `raw/` 里的报告有没有被提交。

一条预测过了到期日、verification 里还没有哪一条提到它时，脚本给一个提醒，不算失败。

下面这些规则脚本查不了：

| 规则 | 怎么检查 |
|---|---|
| DSGN-D 的判错条件能不能客观核对、里面的日期有没有晚于到期日；一条预测两行都没写；依据没有写成 `- 依据：` 一行时还引用着划掉的证据；DSGN-H 的正文不写带日期的批注、人采纳的内容写进对应的判断 | Unverified: 脚本读不懂句子的意思（要靠 spec-review 人工判断） |
| DSGN-D 的判断六项是不是都写了，`EV-*` 是不是写在「依据」里 | Unverified: 脚本只要求有「确认」一行；`EV-*` 或 `UNKNOWN` 写在别的项里，脚本也算有依据（要靠 spec-review 人工判断） |
| DSGN-F 的「依据」写成范围时，中间有没有缺了的编号 | Unverified: 脚本只查范围两头的编号在不在，中间已有的证据只查有没有被划掉（要靠 spec-review 人工判断） |
| DSGN-F 的不放整篇原文、证据只记事实 | Unverified: 脚本分不清摘要和原文（要靠 spec-review 人工判断） |
| DSGN-G 的预测闭环：verification 里提到这条预测的地方是不是真的写了验证结果、预测不成立时有没有新 `KJ-*` | Unverified: 脚本只看编号有没有出现，读不出结果（要靠 spec-review 人工判断） |
| DSGN-I 的 verification 和 evidence 文件：该有的时候有没有 | Unverified: 有预测而没有 verification 时，脚本只在预测过期后提醒；判断引用的 `EV-*` 找不到时会报（其余要靠 spec-review 人工判断） |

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
- 预测到期后验证得对不对、证据是不是整篇原文，检查脚本查不了，只能靠人和 spec-review。

## Risks and Mitigations

| 风险 | 应对 |
|---|---|
| synthesis 和 judgment-log 说法不一致 | 判断改了以后，按 DSGN-G 第 4 步同时改写 synthesis |
| 预测到期没人回来验证 | monitoring-plan 的 Schedule 按日期排序，到期项写进 verification 的 Verification Schedule |
| evidence 里混进整篇原文 | 只写摘要和短摘录（DSGN-F） |

## Open Questions

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 检查脚本和 build 脚本怎么支持研究类文档？ | 已解决（2026-11-26）：用一张类型对应表让现有检查认识研究类文档，软件文档的检查结果不变；见 parent impl-plan 的 IMPL-AC 和 parent test-plan 的 TST-AB | AI 查完人决定 | no |
| QUES-B | 本仓库的 skill 安装脚本运行时，要不要一起装 academic-research-skills plugin？ | 已解决：用户 2026-11-26 决定不一起装，plugin 由使用者自己安装 | 人决定 | no |
| QUES-C | `~/project/stock` 里的英伟达研究要不要改成新名字？ | 已解决：skill 改完后用户 2026-11-26 要求迁移，已迁到新名字（stock 仓库的 `feat/research-names` 分支） | 人决定 | no |
| QUES-D | ARD-AE 要不要因为 ARD-CM 划掉？ | 已解决：用户 2026-11-26 确认不划掉；ARD-CM 里写明对研究类题目改了 ARD-AE 的哪一部分 | 人决定 | no |
| QUES-E | stock 仓库里已有的研究，什么时候补上 ARD-CO 的新字段（确认、来源级别、预测的两行）？ | 还没定。补上之前，检查脚本会对它报问题 | 人决定 | no |

## Reversibility

在还没有研究用新名字写文档之前，可以完全撤回。本篇只新增规则，不改软件文档的任何规则。撤回时删除本 sub-feature 和 `SPEC-STANDARD.md` 的 Research topics 一节，重新扫描 MUST 清单，在 parent decision-history 写一条新 ARD 划掉 ARD-CM 和 ARD-CO，删掉 parent design 术语表里的「待确认」「来源级别」两行，把 pipeline design 的 PIPE-K 改回原句，并删掉 parent design、document-standard design 和 INDEX 里指向本篇的那几行。已经用新名字写的研究，要另外改回软件的名字。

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
| 0.2.3 | 2026-12-27 | 按 SDD 的 ARD-EK 删减，规则没有变：去掉 User Stories 和 Implementation Decisions（本篇别处都写过）；DSGN-B 的表去掉能从类型名推出的目录和入口文件名；Testing Decisions 里脚本查的规则由逐行的表合成一段，查不了的三行留着。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.2.4 | 2026-12-28 | 改掉读起来别扭或指代不清的句子，意思没有变 |
| 0.3.0 | 2026-12-28 | 规则的准确说法搬到 `SPEC-STANDARD.md` 的 Research topics 一节，本篇留理由、例子和对应关系（ARD-EL）；DSGN-C 加两行；Testing Decisions 订正脚本查什么、查不了什么。那一节另外写明：判断的另外四个标签可以用短的说法；还没有 `VER-*` 时 Verification Log 写一句说明；`MON-*` 的三行不写成列表；哪些格式不作规定。有一次修改超过上限（ARD-ED）：依据是用户 2026-12-27 要求标准只留一份，这一次修改没有单独问过用户 |
