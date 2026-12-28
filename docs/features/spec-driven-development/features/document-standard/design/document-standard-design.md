---
feature: document-standard
type: design
state: draft
final_date: 2026-10-30
health: active
owner: cicidi
last_verified: 2026-12-27
---

# Document Standard — 文档标准

本篇规定 `docs/features/` 下的 feature 文档怎么写：有哪几种文档、放在哪、叫什么名字、最长多少行、开头写什么、必须有哪些章节、编号怎么起、出现矛盾以谁为准。本篇不规定 skill 怎么拆文件、怎么加载这些规则，那属于实现。

相关文档：

- 写 spec 分几个阶段，见 [pipeline design](../../pipeline/design/pipeline-design.md)。
- 怎么测试，见 parent 的 [test-plan](../../../test-plan/spec-driven-development-test-plan.md)。被测的是 spec-write、spec-review 和 wayfinder 三个 skill；本篇的每条 MUST 都收进 MUST 清单，由测试逐条检查。
- 术语和缩写，见 [parent design 的术语表](../../../design/spec-driven-development-design.md#glossary)。

本篇的规则小节用 DSGN 编号，只在 document-standard 这个 feature 内有效：

| 编号 | 讲什么 |
|---|---|
| DSGN-A | 文档契约总览，包含下面的 DSGN-B 到 DSGN-F |
| DSGN-B | 文档类型、目录、文件名、行数上限、怎么拆分 |
| DSGN-C | 哪些文件不能提交 |
| DSGN-D | INDEX 和 book 这两层派生内容 |
| DSGN-E | frontmatter、必需章节、Decision Log 和 Change Log 的格式 |
| DSGN-F | 编号规则，以及怎么改已有正文 |
| DSGN-G | 冲突时以谁为准（按关注点分权威） |
| DSGN-H | design 文档写什么、不写什么 |
| DSGN-I | 内容的四个优先级（L1 到 L4） |
| DSGN-J | decision-history 怎么写 |
| DSGN-K | 名字撞车时怎么处理 |
| DSGN-L | 检查和整理文档的几种模式 |
| DSGN-M | 质量门槛：哪些是 MUST，哪些是 NICE |
| DSGN-O | `report` 怎么写。DSGN-N 在分篇「给人读的 HTML 页面」里 |
| DSGN-N | 给人读的 reader HTML，见[分篇](document-standard-design-spec-reader-html.md) |

## Problem Statement

feature 文档一多，如果没有统一标准，会出现四类问题：

- 两份文档说法不一致时，不知道以哪份为准，AI 就会悄悄改掉其中一份。
- 文档放得到处都是，找不到。
- 分不清一份文档是「过时了」还是「写错了」。
- 同一个事实写在好几处，改了一处，其他几处还是旧的。

## Solution

用一份契约规定所有文档共同遵守的格式，再用几条补充规则处理语义和流程上的问题：

- **契约（DSGN-A，包含 DSGN-B 到 DSGN-F）**：类型、路径、行数、不能提交的文件、INDEX 和 book、frontmatter、章节、编号。大多数 MUST 规则在这里，脚本可以自动检查。
- **补充规则（DSGN-G 到 DSGN-L）**：冲突以谁为准、design 写什么、内容优先级、决定怎么记、撞名怎么办、检查模式。这些多数要靠 spec-review 判断。
- **质量门槛（DSGN-M）**：把上面的规则分成 MUST 和 NICE。

## User Stories

- 作为写 spec 的人，我想知道文档放在哪、叫什么、最长多少行、哪份说了算。
- 作为审 spec 的人，我希望格式规则能由脚本检查；内容上的问题只报告，不被悄悄改掉。
- 作为 AI，我希望 frontmatter、编号、Change Log 的规则写得明确，不用猜。

## Implementation Decisions

- 本篇的规则会摘要写进 `SPEC-STANDARD.md` 和 `SPEC-PRESENTATION.md`；reader design 的规则摘要写进 `SPEC-HTML-STANDARD.md`。spec-write 和 spec-review 读的是这三份摘要（[ARD-CH](../../../decision-history/spec-driven-development-decision-history.md#ard-ch) 重述 ARD-BX）。摘要和本篇不一致时，先改本篇，再改摘要。
- 格式类的 MUST 由检查脚本执行；内容类的问题由 spec-review 报告。
- how-to 暂不做机械检查；其他类型按 [DSGN-E](#dsgn-e--格式) 的必需章节表检查。
- 已有的不合规文档不迁移，只报告（[ARD-CK](../../../decision-history/spec-driven-development-decision-history.md#ard-ck)，重述 ARD-AF）。
- 本篇是一份纯标准，「子问题归属表」不适用（pipeline design 的 PIPE-L 允许这样注明）。还没定的事项和它们的负责人见 [Open Questions](#open-questions)。

## Design

### DSGN-A — Document Contract

文档契约由下面五条组成：DSGN-B 规定类型和路径，DSGN-C 规定哪些不能提交，DSGN-D 规定 INDEX 和 book，DSGN-E 规定格式，DSGN-F 规定编号。

#### DSGN-B — 文档类型、目录、文件名、行数上限、拆分

来源：parent PRD 的 PRD-D（行数上限）和 PRD-E（目录、文件名、目录之间的关系）。

`<f>` 表示 feature 的名字，用小写字母和连字符（例如 `spec-driven-development`），并且要和文件名里的 feature 部分一致。

feature 有两种放法：

| 放法 | 根目录 | frontmatter 里的 `feature` 写什么 |
|---|---|---|
| 普通 feature | `docs/features/<f>/` | `<f>` |
| sub-feature | `docs/features/<parent>/features/<sub>/` | `<sub>`，也就是 sub-feature 自己的名字 |

sub-feature 的例子（parent 是 `spec-driven-development`，sub-feature 是 `document-standard`）：

- 入口 design：`.../document-standard/design/document-standard-design.md`
- design 分篇：`.../document-standard/design/document-standard-design-<名词>.md`
- 调研笔记：`.../document-standard/raw/research/<主题>.md`
- 进度快照：`.../document-standard/raw/state/state-<YYYY-MM-DD>.md`
- 同级的另一个 sub-feature：`.../pipeline/design/pipeline-design.md`

**文件名规则（MUST）。** 提交的文档必须放在对应类型的目录里，文件名以 `<f>-<type>` 开头。有两种例外：`raw/` 下的文件；被某篇文档引用的辅助文件，它放在 `docs/features/<f>/<type>/<来源名>.md`，行数上限和它所在的类型相同。不允许单独建一个 `reference/` 类型；外部资料放在辅助文件里，或者放进 `raw/`。

六种类型，每种放在哪、叫什么；第七种 `report` 是 2026-12-12 加的（DSGN-O）。研究类题目另有五种类型，见 [research-standard design](../../research-standard/design/research-standard-design.md)：

| 类型 | 写什么 | 目录 | 入口文件名 | 分篇文件名 |
|---|---|---|---|---|
| `prd` | 做什么、为什么 | `docs/features/<f>/prd/` | `<f>-prd.md` | `<f>-prd-<名词>.md` |
| `design` | 怎么做 | `docs/features/<f>/design/` | `<f>-design.md` | `<f>-design-<名词>.md` |
| `impl-plan` | 任务和先后顺序 | `docs/features/<f>/impl-plan/` | `<f>-impl-plan.md` | `<f>-impl-plan-<两位序号>-<阶段>.md` |
| `test-plan` | 怎么验证 | `docs/features/<f>/test-plan/` | `<f>-test-plan.md` | `<f>-test-plan-<范围>.md` |
| `decision-history` | 所有决定 | `docs/features/<f>/decision-history/` | `<f>-decision-history.md` | `<f>-decision-history-<两位序号>-<时期>.md` |
| `how-to` | 怎么使用、怎么运维 | `docs/features/<f>/how-to/` | `<f>-how-to.md` | `<f>-how-to-<场景>.md` |
| `report` | 一件已经发生的事的起因、经过、结果 | `docs/features/<f>/report/` | `<f>-report-<日期>-<简称>.md` | 没有入口文件，一件事一个文件 |

前六种都要提交到 git，都可以拆分篇；`report` 见 [DSGN-O](#dsgn-o--report-怎么写)。有分篇时，必须有入口文件 `<f>-<type>.md`，入口文件链到各分篇（MUST，[ARD-BQ](../../../decision-history/spec-driven-development-decision-history.md#ard-bq)）。分篇的命名规则：prd、design、test-plan、how-to 用名词，说明这篇讲哪个方面；impl-plan 和 decision-history 用「序号加阶段或时期」，因为它们有先后顺序（[ARD-G](../../../decision-history/spec-driven-development-decision-history.md#ard-g)）。

**行数（MUST）。** parent PRD 的 PRD-D 规定，除 decision-history 外，任何文档不超过 1,000 行；流程图代码不计入，见表下面。各类型的具体数字：

| 类型 | 建议行数 | 上限（MUST） |
|---|---|---|
| `prd` | 150–400 | 800 |
| `design` | 200–500；整体架构类 500–900 | 1,000 |
| `impl-plan` | 100–500 | 1,000 |
| `test-plan` | 200–600 | 800 |
| `decision-history` | 不设 | 不设（[ARD-E](../../../decision-history/spec-driven-development-decision-history.md#ard-e)） |
| `how-to` | 100–350 | 600 |
| `report` | 100–400 | 800 |
| `raw/` 下的文件 | 最好不超过 2,000 | 不设 |

上限包括 frontmatter 和 Change Log。Mermaid 流程图代码块里的行不计入，所以流程图可以直接画在 design 里；别的 Mermaid 图照常计入（[ARD-DH](../../../decision-history/spec-driven-development-decision-history.md#ard-dh)）。`## Open Questions` 一节里表格的行也不计入（[ARD-DJ](../../../decision-history/spec-driven-development-decision-history.md#ard-dj)）。超过上限就算失败，处理方法是：

流程图代码块这样认：开头一行正好是三个反引号加 `mermaid`，结尾一行是三个反引号；块里第一条既不是空行、也不以 `%%` 开头的行，以 `flowchart` 或 `graph` 开头。以 `%%` 开头的行是 Mermaid 的注释或配置。符合的整块连同开头和结尾两行都不计入。别的写法都照常计入：别的 Mermaid 图，写在别的代码块里当例子的流程图，没有结尾一行的块。


1. 先按 [DSGN-I](#dsgn-i--内容的四个优先级) 删减。为了凑行数删掉 L1，本身就是错误。decision-history 不删条目，只能拆分篇。
2. 删减后仍然超过，就拆成分篇。按业务边界、领域、负责人、生命周期或时间段来拆，不要按行数机械地切。
3. 入口文件必须链到各分篇（ARD-BQ）。拆分时如果名字撞车，见 [DSGN-K](#dsgn-k--名字撞车时怎么处理)。

**`raw/` 目录。** `raw/` 放本地草稿，在 `.gitignore` 里用 `docs/features/**/raw/` 排除；两个星号表示任意层级，sub-feature 下的 `raw/` 也被排除。这里的文件不需要 frontmatter、Change Log，也不进 INDEX（[DSGN-C](#dsgn-c--不能提交的文件)）。草稿里的结论要正式写进文档时，在正式文档里写结论并链到草稿。草稿可以作为依据，即使其他读者打不开（[ARD-BW](../../../decision-history/spec-driven-development-decision-history.md#ard-bw)）；但它不是权威出处，权威的是写进正式文档的那句结论。

| 子目录 | 放什么 | 文件名 |
|---|---|---|
| `raw/research/` | 调研的原始输出 | `<主题>.md` |
| `raw/review/` | AI 临时做的审查记录 | `<YYYY-MM-DD>-<审查者>-<对象>.md` |
| `raw/design/` | 还没写进正式 design 的草稿 | `<YYYY-MM-DD>-<对象>.md` |
| `raw/evidence/` | 证据、工具输出 | `<YYYY-MM-DD>-<简称>.md` |
| `raw/discussion/` | 讨论记录（可选） | `<主题>.md` |
| `raw/state/` | 进度快照，用来在长对话被压缩后恢复上下文 | `state-<YYYY-MM-DD>.md`（最多 400 行）；SDD 的进度放在私有 tracker，不放这里（parent ARD-CT） |

旧项目里直接放在 feature 根目录的 `state/`、`research/`、`discussion/`，挪进 `raw/`。本地的工单放在仓库外的 `~/.ww/tracker/<feature>/`（walter-worker install-and-uninstall 的 DSGN-E）。

#### DSGN-C — 不能提交的文件

| 路径 | 说明 |
|---|---|
| `docs/features/<f>/raw/**` | 整个草稿目录，包括 `raw/state/` |
| `docs/features/<f>/report/**` | 默认不提交；用户明说要提交的那一份除外（DSGN-O） |
| `docs/state/` | 名字没定时的草稿；ARD-CT 之前的旧地图搬进 tracker 后可删（parent ARD-CT） |
| `.scratch/<feature>/` | 旧的工单等临时文件（现在放 `~/.ww/tracker/`）。它不在 `docs/features/` 下，但同样不能提交 |

这些路径必须写进 `.gitignore` 或用等效的办法排除。误提交算违反 DSGN-M 的 MUST。这些文件不需要 frontmatter、Change Log，也不进 INDEX。

**本地翻译副本（MUST）。** `<name>.<lang>.md` 这样的翻译副本只放在本地，不提交。副本开头写明以 `<name>.md` 为准；副本里的标题可以翻译（[ARD-AU](../../../decision-history/spec-driven-development-decision-history.md#ard-au)）。

#### DSGN-D — INDEX 和 book

`docs/features/` 里已提交的文档是唯一的真相来源。INDEX 和 book 都是从它们派生出来的，不用 DSGN-E 的 frontmatter 和 Change Log，也不能在里面写新的决定。

| | INDEX | book |
|---|---|---|
| 回答什么问题 | 文档在哪：路径、类型、feature 结构 | 文档讲了什么：短摘要，帮人和 AI 决定要不要打开原文 |
| 粒度 | 一行一个链接加标题，可以带一句说明 | 每篇或每组文档一段摘要，链回原文 |

**`docs/INDEX.md` 是什么。** 它是所有 feature 文档的地图：每个 feature 下有哪些 PRD、design、计划，各在什么路径。人、AI、脚本找文档时，先查 INDEX，再打开 `docs/features/` 里的原文。INDEX 不是 design，在 INDEX 里改标题或链接不等于改需求，INDEX 里也不写设计结论。

**INDEX 怎么维护：**

- 整个文件由脚本重新生成。要改内容就改生成脚本或模板，不要长期手工一行行改。
- 任何已提交的文档新建、移动、改名、删除之后，都要重新生成 INDEX，并且和那次文档改动一起推送。
- 只列已提交的文档，包括 sub-feature 的文档；不列 `raw/` 和 `.scratch/`。
- 按 feature 分块，块内按类型排序：prd、design、impl-plan、test-plan、decision-history。链接写成相对 `docs/` 的路径。
- 质量要求（MUST）：磁盘上有、INDEX 里没列的，叫孤立文档；INDEX 里列了、磁盘上没有的，叫死链。两种都不允许。

**`docs/book/` 是什么。** 它是从 feature 文档组装出来的摘要层，用短说明写清每份 PRD、design、计划覆盖什么、结论是什么、去哪里读全文，主要帮 AI 检索和挑选要读的文档。人和 AI 先扫 book，再打开原文。book 不是真相来源，不是全文拷贝，也不能和原文各自手工维护同一个事实。

**book 写什么：**

- 每条摘要都链到对应的原文路径。
- 写这篇的范围和主要结论或状态，不展开 L1 的全文。
- 新增或修改决定时，只改 feature 文档和 decision-history，然后重新生成 book；不能只在 book 里改说法。

**book 什么时候更新：**

- 改了 `docs/features/` 下已提交的 markdown，commit 前必须重新生成 book（网页）和 INDEX（[ARD-CF](../../../decision-history/spec-driven-development-decision-history.md#ard-cf)）。具体用 pre-push hook、CI 还是手动，属于实现。本标准只要求远端能看到的文档和 book、INDEX 保持同步，避免 AI 在 GitHub 上读到新 spec，摘要却还是旧的。
- draft 和 final 一样：改了就重新生成，不再有 draft 例外（ARD-CF）。

**其他：**

- book 在 `docs/book/` 下，不用 DSGN-E 的 frontmatter。检查只看链接是否有效、摘要指向的文件是否存在。
- HTML 页面在 `docs/book/html/`，目录结构和 `docs/features/` 一样。HTML 也不是真相来源（[ARD-BF](../../../decision-history/spec-driven-development-decision-history.md#ard-bf)）。
- 网站用 `/spec-publish` 部署到本机，不发布到 GitHub Pages（ARD-DA）。网站的导航怎么排属于实现，但不能和 feature 目录、INDEX 矛盾。

另外两个不算 feature 文档的文件，同样不用 frontmatter，检查只看链接：`CONTEXT.md`（领域术语表）和 `README.md`（仓库说明）。

#### DSGN-E — 格式

**frontmatter（MUST）。** 每篇已提交的文档开头都有：

```yaml
---
feature: <feature-name>
type: prd | design | impl-plan | test-plan | decision-history | how-to | report
state: draft | final
final_date: YYYY-MM-DD   # state 是 final 时必填
---
```

可选字段：`spec_id`、`version`、`health`（`active`、`stale` 或 `deprecated`）、`owner`、`last_verified`、`audience`（`internal` 或 `external`，[ARD-AL](../../../decision-history/spec-driven-development-decision-history.md#ard-al)）。表示文档健康状况的字段叫 `health`，不叫 `status`（[ARD-D](../../../decision-history/spec-driven-development-decision-history.md#ard-d)）。研究类题目的 `type` 取值和必需章节见 research-standard design 的 [DSGN-B](../../research-standard/design/research-standard-design.md#dsgn-b--文档类型目录文件名行数上限)、[DSGN-D](../../research-standard/design/research-standard-design.md#dsgn-d--每种文档的必需章节)。

**必需章节（MUST）。** 每种文档必须有下面这些 `##` 章节，标了「可省」的除外。标题用英文原文，不翻译、不编号、不改名；必需的不删；可以另外加章节。比如把 Overview 写成 `## 1. 概述` 就违反规则。其他章节只有写有序步骤时才编号；例外是 Problem Statement 下面作者原话的小标题可以保留编号（[ARD-BS](../../../decision-history/spec-driven-development-decision-history.md#ard-bs)）。

| 类型 | 必需章节 |
|---|---|
| `prd` | Overview, Goals and Success Metrics, Functional Requirements, Out of Scope, Resources Needed。可省：User Stories |
| `design` | Problem Statement, Solution, Design, Out of Scope, Open Questions。可省：User Stories, Implementation Decisions, Testing Decisions, Further Notes, Alternatives Considered, Drawbacks, Risks and Mitigations, Reversibility |
| `impl-plan` | Global Constraints, Acceptance Criteria，以及每个任务一节 `## IMPL-*` |
| `test-plan` | Test Cases, Test Execution Order, Expected Pass Threshold |
| `decision-history` | Decision Log, Evidence Appendix |
| `how-to` | Overview, Prerequisites, Steps, Verification |
| `report` | Summary, Timeline, Hypotheses, Root Cause, Fix, Prevention, Unknowns, Evidence Appendix |

- how-to 暂不做机械检查，其他六种按本表检查。`report` 可以不写 Change Log，因为它只讲一件事。
- design 拆成多篇时，必需章节只要求写在入口文件；分篇在开头链回入口，只写自己那部分（[ARD-AV](../../../decision-history/spec-driven-development-decision-history.md#ard-av)）。
- 可省的章节没有自己的内容时，连标题一起不写，新旧文档一样（ARD-EB）。有代码要测、又没有 test-plan 时，Testing Decisions 不能省（[ARD-DY](../../../decision-history/spec-driven-development-decision-history.md#ard-dy)）。必需章节不适用时，保留标题，写一句原因或一个链接。
- Open Questions 没有问题时也保留表头，因为 `ww lead` 要读这张表；入口 design 没有表时，检查脚本会提醒（NICE）。

**几个章节的意思。** 这几个章节借鉴自 Kubernetes 的设计提案模板（KEP）和 Rust 的 RFC 模板：

| 章节 | 写什么 |
|---|---|
| Alternatives Considered | 考虑过但放弃的方案，以及放弃的原因 |
| Drawbacks | 选定的方案本身有什么缺点 |
| Risks and Mitigations | 用起来可能出什么问题，怎么应对。和 Drawbacks 分开写 |
| Open Questions | 本 feature 的问题，每个都有负责人；定了的也留在表里，见下面的「做完的留在正文」 |
| Reversibility | 怎么撤回、怎么回到原来的状态（对应 KEP 的升级降级） |
| Acceptance Criteria | 做到什么程度算完成（对应 KEP 的 Graduation Criteria） |
| Resources Needed | 需要哪些资源（对应 KEP 的 Infrastructure Needed） |

KEP 里的版本偏移、发布签核、运维就绪问卷不采用：它们是为集群运维设计的，不适合非软件问题（parent PRD 的 [PRD-Q](../../../prd/spec-driven-development-prd.md) 要求方法通用）。

**impl-plan 正文（MUST，由 spec-write 执行）。** 每个 `IMPL-*` 写明三件事：依赖哪个任务、挡住了哪个任务、完成标准。依赖和挡住各写一行 `**Depends on:**`、`**Blocks:**`，没有就写 `none`；完成标准写在 `Verify:` 一行（中文写法见「可读性」的中英文对照表，[ARD-EA](../../../decision-history/spec-driven-development-decision-history.md#ard-ea)）。依赖和挡住要两头对得上：A 写了挡住 B，B 就要写依赖 A。最后的执行顺序把被挡住的任务排在后面，例如先改数据库，再改用到它的接口。优先级高又没被挡住的先做；互不相挡的可以同时做。先做只读的部分，再做会写入的部分；对方的接口还没上线时，写明用什么 mock 代替（[ARD-AT](../../../decision-history/spec-driven-development-decision-history.md#ard-at)）。

**任务状态（MUST，由 spec-write 和 implement 执行）。** 每个新写的或动到的 `IMPL-*`，标题下第一行是状态：`Status: todo`、`Status: in progress`，或 `Status: done 2026-12-13 (PR #81)`（中文写法见「可读性」的中英文对照表，[ARD-EA](../../../decision-history/spec-driven-development-decision-history.md#ard-ea)）。完成要写日期，再写 commit 或 PR。只做了一部分，写 `in progress: 还差什么`；决定不做，写 `dropped 2026-12-13 (ARD-B)`。加了这一行，就把正文里旧的「现状：」改掉，不留两个说法（[ARD-CY](../../../decision-history/spec-driven-development-decision-history.md#ard-cy)）。

**测试结果（MUST，由 implement 和 auto-tdd 执行）。** 每个新写的或动到的 `TST-*` 有结果。用例表里，结果是最后一列，列名只能是 `Result` 或「结果」；预期的结果另起列名，例如「预期」。用例各自成节时，写成单独一行 `Result: …`。值是 `not run`、`pass 2026-12-13`、`fail 2026-12-13: 原因`，或 `n/a: 原因`（中文写法见「可读性」的中英文对照表，[ARD-EA](../../../decision-history/spec-driven-development-decision-history.md#ard-ea)）。结果按用例自己的通过条件判断，用例的全部测试都过了才写通过；跑分不写在这里。只有真的跑过才写通过或失败。用例的内容或它管的行为变了，结果改回 `not run`；以后跑失败了就写失败，对应的任务改回 `in progress`（[ARD-CY](../../../decision-history/spec-driven-development-decision-history.md#ard-cy)）。

**引用代码（MUST）。** 写「某文件第几行」时，同时写明是哪个 commit（[ARD-AQ](../../../decision-history/spec-driven-development-decision-history.md#ard-aq)）。

**未决问题清单（MUST）。** 每个 feature 只有一份未决问题清单，放在入口 design `<f>-design.md` 的 `## Open Questions` 一节（研究类 feature 放在入口 synthesis）；其他文档链过去，不抄一份。每个条目编号是 `QUES-` 加字母，写明问题、目前答案、负责人，以及是否阻塞（[ARD-AO](../../../decision-history/spec-driven-development-decision-history.md#ard-ao)、[ARD-AG](../../../decision-history/spec-driven-development-decision-history.md#ard-ag)）。在别处提到某个问题时，写的「未决」或「已决」要和清单一致（[ARD-BC](../../../decision-history/spec-driven-development-decision-history.md#ard-bc)）。

这张表不放在 design 的分篇、同目录的辅助文件或别的类型的文档里。原因：spec-ticket（把 impl-plan 的任务开成 ticket 的 skill）开 ticket 前先看有没有 `Blocking` 写 `yes` 的未决问题，它只读入口文件，别处的表它看不到（parent PRD 的 [PRD-T](../../../prd/spec-driven-development-prd.md)，[ARD-DJ](../../../decision-history/spec-driven-development-decision-history.md#ard-dj)，由 `open_questions` 检查）。

**做完的留在正文（MUST，由 spec-write 执行，由 spec-review 检查）。** 来源：parent PRD 的 PRD-AI（[ARD-EH](../../../decision-history/spec-driven-development-decision-history.md#ard-eh)）。一个条目做完了、定了或者决定不做了，它留在原处，后面的状态标记说明它已经完成，读的人看到标记就可以跳过。它不因为做完了就被删掉或搬走。条目是当初要做或要定的一件事，一共四类。每一类用它已有的标记，不另造一套：

| 条目 | 做完以后的标记 | 写在哪里 |
|---|---|---|
| `IMPL-*` 任务 | `Status: done 2026-12-13 (PR #81)`；不做的写 `dropped 2026-12-13 (ARD-B)` | 标题下第一行，见上面的「任务状态」 |
| `TST-*` 用例 | `pass 2026-12-13`；不适用的写 `n/a: 原因` | 它的结果，见上面的「测试结果」 |
| `QUES-*` 问题 | 回答以「已定」（英文 `decided`）开头，后面可以在括号里写谁定的和日期，再写答案：`已定（用户 2026-12-25）：不分档` | Answer so far 一格 |
| `ARD-*` 决定 | 被推翻的划掉并链到新决定；只改了一两句的加「后来的修改」一行 | 见 [DSGN-J](#dsgn-j--decision-history-怎么写) |

- 已有的以「已解决」开头的回答照旧算已定，不用改。
- 任务或用例里面的步骤、做法记录和运行记录不是条目，不另加标记。
- 文档超过行数上限时按 [DSGN-B](#dsgn-b--文档类型目录文件名行数上限拆分) 拆分篇，不靠删掉做完的条目来缩短。

**可读性（MUST）。** 来源：parent PRD 的 PRD-M。一个本科水平的程序员，只读这一篇和术语表，就要能读懂（[ARD-BO](../../../decision-history/spec-driven-development-decision-history.md#ard-bo)，由 parent test-plan 的 TST-V 检查）。具体要求：

- 写完整的句子。关键词串、`A → B → 失败` 这样的箭头链、塞满缩写的表格格子，都不算句子。
- 每个术语和缩写，第一次出现时解释，或者链到术语表。整套 spec 只有一份术语表，在 [parent design 的附录](../../../design/spec-driven-development-design.md#glossary)；新术语加到那里。没有 parent 的 feature 不必有术语表；也可以在自己的 design 里放一份，链过去就算解释了（[ARD-DZ](../../../decision-history/spec-driven-development-decision-history.md#ard-dz)）。
- 自己起的名字，例如给一条规则或一组东西起的短名，和从用户材料里照搬的行话，在每一篇用到它的文档里都要解释；第一次出现在表格、列表或图里时，在它前面写一句。parent 术语表里已有的不用再解释，别的文档解释过不算；这不算重复（ARD-DZ；不分新旧，ARD-EB）。
- 这套文档一律叫 spec，不用它的中文译名（第一个字是「规」，第二个字是「格」）（MUST，parent PRD 的 PRD-AC，[ARD-DN](../../../decision-history/spec-driven-development-decision-history.md#ard-dn)）。检查脚本 `wording` 查 `docs/features/` 和各个 skill 目录里的 markdown；网页由这些 markdown 生成。
- 正文可以中英文混合，只要读着通顺；英文术语同样要解释或收进术语表。Problem Statement 可以保留作者原话（[ARD-BS](../../../decision-history/spec-driven-development-decision-history.md#ard-bs)）。
- 必需章节的标题和编号用英文。
- 脚本或 skill 会读取的关键字，也就是表头、行首标签和它们的固定取值，中文和英文都算对，新旧文档一样（parent PRD 的 PRD-AD，[ARD-EA](../../../decision-history/spec-driven-development-decision-history.md#ard-ea)）。spec-write 新写时默认用英文；审查时不因为用了哪种语言报问题。有两处不能换：未决问题表的 `Blocking` 表头，只能用英文（MUST），因为 `ww lead`（walter-worker 的命令，开工前读这张表）只认它。研究类文档的标签、「子问题归属」表和交接模板只用中文，因为读它们的脚本或 skill 还按中文写。

  | 用在哪里 | 英文 | 中文 |
  |---|---|---|
  | 任务和用例的标签 | `Status`、`Depends on`、`Blocks`、`Verify`、`Result` | 状态、依赖、挡住、完成标准、结果 |
  | 任务的状态 | `todo`、`in progress`、`done`、`dropped` | 未开始、进行中、已完成、不做 |
  | 用例的结果 | `not run`、`pass`、`fail`、`n/a` | 未跑、通过、失败、不适用 |
  | 决定的依赖 | `Depends on`、`Dependency review`、`keep`、`change`、`drop` | 依赖、依赖复核、保留、改、作废 |
  | 决定的复议 | `Challenged`、`keep` | 复议、保留 |
  | 其他取值 | `none`、`yes`、`no` | 无、是、否 |
  | 未决问题表的表头 | `Question` | 问题 |

  冒号写在加粗的星号里面，例如 `**依赖：**`、`**Depends on:**`；`Verify` 后面用半角冒号。完成标准一行也可以写 `Done when:`。`**Challenged.**`（`**复议。**`）后面是句号。

**精简（MUST，由 spec-write 执行，由 spec-review 检查）。** 来源：parent PRD 的 PRD-AE（[ARD-DY](../../../decision-history/spec-driven-development-decision-history.md#ard-dy)）。新旧文字都管（[ARD-EB](../../../decision-history/spec-driven-development-decision-history.md#ard-eb)）：

- 一个事实只写一次，写在管它的那篇文档里，别处引用它，写法见下面的「引用」。design 写 skill 的行为和限制；命令、提示词原文和操作细节写在 `SKILL.md`。
- 一句话去掉以后，维护的人做法不会变，就不写。
- 流程图不算冗余：skill 的 `## Flow` 画出每一步和每个分支，不为省字而不画或少画（[ARD-EE](../../../decision-history/spec-driven-development-decision-history.md#ard-ee)）。
- 逐个想一遍：输入为空、全部失败、中途停下会怎样；没有规定的，写进 Open Questions。
- 不能为了省字而不写：L1 内容（DSGN-I）、理由和放弃的方案、出处和 `UNKNOWN`、术语的解释、别的规则要求写的「不适用」、做完的条目和它的标记（见上面的「做完的留在正文」）。

**引用（MUST，由 spec-write 执行，由 spec-review 检查；`REF` 编号、链接和「spec 不链到 skill」由 `refs` 检查）。** 来源：parent PRD 的 PRD-AG（[ARD-EF](../../../decision-history/spec-driven-development-decision-history.md#ard-ef)）。一句话写在它的出处，别处引用它：

- 出处那一条有编号的（需求、规则小节、决定、任务、用例、未决问题），写它的编号，后面带相对路径的链接，例如 `[ARD-EB](../decision-history/<f>-decision-history.md#ard-eb)`。出处有锚点的，链接带上锚点；没有的，链到文件。编号代替规则时（「见某条」「按某条」）要带链接；规则已经写全、后面括号里注明来源的编号，`Depends on`、`Blocks`、`Verify` 几行和 Change Log 里的编号，可以不带，网页会给它加链接。引用整个文件（例如一份证据）时直接链到文件，不用编号。
- 出处那段话没有编号的，给它一个 `REF` 编号（DSGN-F）。在这段话上面单独一行写锚点，锚点上下各空一行：`<a id="ref-kqt"></a>`。引用写成 `[REF-KQT](<相对路径>#ref-kqt)`。出处不显示编号。这段话到下一个空行为止。表格的一行、列表的一项、流程图的一个节点上面放不了锚点：引用它外面那个有编号的条目，或者先把这句话挪成单独一段。
- 引用旁边可以留一句话，说这条规则管什么，方便人读。每处引用的这句话最多带出处的一个值：一个数连同单位、一个日期、一个名字，或者一个门槛（带比较的数，例如「超过三个月」）。值写得和出处一样，不换成含糊的词（例如「过了期限」）。让这句话成立的条件可以用白话一起写，例如「超过三个月、又没有被引用的内容，定期清掉」。第二个值、例外和清单只写在出处；少了它们这句话会让人读错时，不留这句话，只引用。这一条和整条「引用」规则按一个原则定：准确比省字重要。读的人或 AI 会不会弄错，比少写几个字要紧。
- 引用写在用到这条规则的那篇文档里。只写在上一级的 README、INDEX 或别的文档里不算：只打开这一篇的读者看不到。这里说的规则，是这个 feature 或这篇文档特有的、改这篇文档的人要照着做的；文档标准的规则不用每篇都引用。
- 只在以后会放在一起的文件之间引用，用相对路径。`docs/features/` 里面的文档可以互相引用。spec 不链到 skill 的文件（指手写的 markdown 链接；用反引号写 skill 文件的路径、说明东西在哪，不算），skill 也不拿对 spec 的引用代替它要用的规则：两边以后不在一处，被引用的文件不在了，整条规则就拿不到。两边都要用的规则各写一遍，这不算重复。skill 里告诉维护的人 design 在哪的一行（`Spec:`、`Authoritative spec:`、`Contract authority:`），和写全了的规则后面括号里的 spec 编号，不算引用。同一个 skill 文件夹里的文件之间也是写一处，别处用相对链接引用；所有 skill 共用的规则写在 `CONVENTIONS.md`，skill 引用它（skill-factory/ARD-R）。写之前先想一下这两个文件以后会不会分开，会分开就不引用。
- 这几种重复照旧允许：Decision Log 的一行和它的附录，正文和它的 ARD，PRD 的一条需求和落实它的 design 小节（PRD 用一句话说要什么，数值和条件写在 design），每篇各解释一次的名字（见可读性），图和流程图里的字。别的规则要求的重复也允许。

**插图（MUST）。** 图里不写正文没有的事实，也不和正文矛盾；L1 内容不能只出现在图里。spec-review 发现时报严重度 3，并写出 SVG 文件名（[ARD-CA](../../../decision-history/spec-driven-development-decision-history.md#ard-ca)）。

design 的 `## Flow` 一节例外：那里的 Mermaid 流程图就是正文，可以只有图，图可以写正文没有重复的步骤和分支（parent PRD 的 [PRD-S](../../../prd/spec-driven-development-prd.md)，[ARD-DI](../../../decision-history/spec-driven-development-decision-history.md#ard-di)）。

**Decision Log（MUST）。** 表头是 `ID | Date | Decision`，可以加第四列 `Ready`；不能有 Status 列和 Supersedes 列（[ARD-AX](../../../decision-history/spec-driven-development-decision-history.md#ard-ax)）。最新的决定写在表的最上面。

**Change Log（MUST）。** 每篇文档的最后一节，只往末尾追加，不改旧行。

**版本号（MUST）。** 每篇文档的 Change Log 都有 Version 一列，新的一行写三段版本号 `MAJOR.MINOR.PATCH`，并且比上一行高（parent PRD 的 PRD-AA，[ARD-DN](../../../decision-history/spec-driven-development-decision-history.md#ard-dn)）。一篇文档一个号，就是最后一行的号。升哪一段看改动的性质：

| 升哪一段 | 什么时候 | 例子 |
|---|---|---|
| MAJOR | 已有的要求变了或没了，照旧版做出来的东西不再符合 | 改掉或删除一条需求；推翻一条决定 |
| MINOR | 只增加，旧的仍然成立 | 新增一条需求、一条 design 规则或一个测试用例 |
| PATCH | 意思不变 | 改错字和链接，把话说清楚，填测试结果 |

- 升 MAJOR 时后两段归零，升 MINOR 时 PATCH 归零。一次改动占了几类，按最高的一类升。
- 旧的两段号不改，`0.5` 当作 `0.5.0`；它的下一行就写三段。
- `0.y.z` 表示还没定稿，这时要求变了也只升 MINOR。`state` 改成 `final` 的那次修改记 `1.0.0`，从此要求变了就升 MAJOR。
- Change Log 的行全都早于 2026-12-27 时，可以没有这一列，下一次修改时再加。这条规则之前的行没有号，Version 一格写「—」；加上这一列的那次修改记 `0.1.0`（已定稿的记 `1.0.0`）。frontmatter 的 `version` 不是这个号：parent PRD 的那个是 skill 的版本，每次 build 自动加 1（[ARD-CK](../../../decision-history/spec-driven-development-decision-history.md#ard-ck)）。
- 检查脚本 `change_log` 查 2026-12-27 起的行，和所有写了三段号的行：写法对不对，有没有比上一行高；有这样的新行而没有 Version 列，也报错。该升哪一段，脚本判断不了，由写的人判断，spec-review 复查。

**其他：** 夹在 `<!-- PROTECTED -->` 和 `<!-- END PROTECTED -->` 两行注释之间的段落是受保护的，任何工具在任何模式下都不能改。什么时候重新生成 INDEX，见 [DSGN-D](#dsgn-d--index-和-book)。

#### DSGN-F — 编号，以及怎么改已有正文

需要被引用的条目都用「前缀加字母」编号，字母按 Excel 列号的顺序：`A` 到 `Z`，接着 `AA` 到 `AZ`，再 `BA`……可以在已有条目之间插入新编号。

| 文档类型 | 前缀 | 例子 |
|---|---|---|
| `prd` | `PRD` | `PRD-A`、`PRD-AA` |
| `design` | `DSGN`（pipeline design 用 `PIPE`） | `DSGN-A`、`PIPE-B` |
| `decision-history` | `ARD` | `ARD-A`、`ARD-AA` |
| `impl-plan` | `IMPL` | `IMPL-A` |
| `test-plan` | `TST` | `TST-A` |
| 未决问题 | `QUES` | `QUES-A` |
| 没有编号、被别处引用的一段话 | `REF` | `REF-KQT` |

研究类题目的前缀见 research-standard design 的 [DSGN-E](../../research-standard/design/research-standard-design.md#dsgn-e--编号规则)。

`REF` 后面是三个大写字母，随便取，不按顺序；它不属于哪一种文档类型，什么时候用见 [DSGN-E](#dsgn-e--格式) 的「引用」。出处只改措辞、意思没变的，`REF` 编号不变。

**编号永不改（MUST）。** 一个编号一旦写进文档（表格、标题、正文、外部链接），就永远不变：不改字母、不改前缀、不「修正拼写」、不重新编号、不把一个条目并进另一个。用过的编号即使条目已作废，也不再给别的条目用。说法变了，就起一个新编号，旧的按 [DSGN-J](#dsgn-j--decision-history-怎么写) 处理。

**迁移时留对照（MUST）。** 如果确实必须改编号（例如修正不合规的编号，要记一条 ARD），保留一张新旧编号对照表。标题改名时，把旧锚点留在新标题上方，旧链接才不会失效（[ARD-AP](../../../decision-history/spec-driven-development-decision-history.md#ard-ap)）。

**凡是要被引用的都要编号（MUST）。** 需求、design 的规则小节、实现任务、测试用例、延后或未决的问题，都必须用上表的格式。不能用纯数字（`0001`），也不能用 `PRD-1`、`FR-3`、`OQ-1`、`QUES-1`、`D1` 这类数字编号。一个规则小节下面的子条款，可以在后面再加一个字母，例如 `DSGN-N-A`，只在本篇内使用。

**编号的范围（MUST）。** 编号在「同一个 feature 的同一种文档」里唯一。引用别的 feature 的编号时写成 `<feature>/<编号>`，例如 `document-standard/DSGN-B`，或者在句子里写明是哪个 feature。不带 feature 的编号只在本 feature 内有意义。`REF` 编号是例外：它在整个 `docs/features/` 里唯一，引用时不带 feature。

**整体设计的例外。** parent 的整体设计（HLD）里讲架构的章节不需要编号，只有可以被引用的规则小节才要编号（[ARD-AC](../../../decision-history/spec-driven-development-decision-history.md#ard-ac)）。

**检查方法。** `ids.py` 检查文档里有没有 `PRD-1` 这类数字编号，有就报错。

**改已有正文（MUST，由 spec-write 执行）。** 正文只写现行规则：不再成立的句子直接改写，在新句后面链到推翻旧说法的 ARD。删除线只用在 decision-history，以及研究类题目的 judgment-log 和它目录下的 evidence 文件（parent ARD-CO）；正文的旧版本从 git 历史里找。错别字直接改（[ARD-BM](../../../decision-history/spec-driven-development-decision-history.md#ard-bm)、[ARD-AS](../../../decision-history/spec-driven-development-decision-history.md#ard-as)）。

AI 每次改动的大小上限不归本篇管，见 parent design 的 [DSGN-A](../../../design/spec-driven-development-design.md#dsgn-a)。

---

### DSGN-G — 冲突时以谁为准

不设一个「全局唯一的真相来源」，而是按关注点分：每类事实认一份文档为准。两份文档不一致时，按「发现、报告、问人」处理：不能悄悄改掉其中一份，也不能默认 design 一定比代码对。

| 关注点 | 以谁为准 |
|---|---|
| 想要的行为 | feature 的 design 文档 |
| 接口约定 | OpenAPI、protobuf、GraphQL、JSON Schema 等机器可读的定义文件 |
| 数据库结构 | migration 或 schema 文件 |
| 当前实现 | 代码 |
| 可执行的验证 | 测试 |

design 管「想要怎样」，写到 [DSGN-H](#dsgn-h--design-写什么不写什么) 那一层；代码管「现在怎样」和内部结构。已有机器可读的接口定义或 schema 文件时，不整份抄进 markdown，链过去或者自动生成。测试是验证手段，不能代替需求。文档变成 `final` 后只做维护性修改，不整篇重写；人同意的例外除外（parent 的 ARD-ED；2026-11-20 的整理当时记成了 parent 的 [ARD-BS](../../../decision-history/spec-driven-development-decision-history.md#ard-bs)，它重述了 ARD-BK）。

---

### DSGN-H — design 写什么、不写什么

**写：** 系统的行为、接口约定、不变量、约束、错误怎么处理、状态怎么变化、和外部怎么交互、架构边界（包括画图）。

**代码细节写到哪一层。** design 写到不读代码也能看懂这个设计为止，再细的留给代码（parent PRD 的 PRD-AH，[ARD-EG](../../../decision-history/spec-driven-development-decision-history.md#ard-eg)）。下面六样可以写：

- 接口（interface）：各部分之间的接口和对外的接口，写名字、输入和输出。
- 数据模型和 schema（数据的结构定义）：有哪些实体和字段，字段的类型，实体之间的关系，要守的约束。
- 方法名：只写接口上的方法，也就是别的部分会调用的那些，写名字、参数和返回什么。
- 错误码：有哪些，各在什么情况下出现，调用的一方怎么办。
- API 约定（API contract）：路径或命令，请求和响应的字段，状态码或退出码。
- 关键字：脚本或 skill 会读取的配置项的键、标签和固定取值。

**不写：** 类的层级结构、私有方法和内部辅助函数、局部变量、算法的正文（方法里面一步步怎么算）、伪代码、整段的代码、框架内部的细节。按 [DSGN-I](#dsgn-i--内容的四个优先级) 删减时，这些本来就不该出现。

**判断方法：** 把这一句去掉，读的人还能看懂各部分怎么分工、怎么互相调用、数据长什么样、出错时怎样，这一句就不写。只在一个部分里面用、别的部分看不到的名字，不写。

**管哪几种文档。** 这条规则管 design 和 PRD。impl-plan 可以点名要改的文件和函数，test-plan 写跑每个用例的测试函数名（parent 的 [ARD-CZ](../../../decision-history/spec-driven-development-decision-history.md#ard-cz)）；这两种也不贴整段代码。

**已有定义文件时。** 仓库里已经有机器可读的接口定义或 schema 文件时（例如 OpenAPI 文件、migration），每个字段的完整定义以那份文件为准（[DSGN-G](#dsgn-g--冲突时以谁为准)）。design 仍然写到上面这一层，链到那份文件，不整份抄。

**写了就跟着改。** design 里写了的名字（接口、接口上的方法、字段、错误码）是设计的一部分。它改了名字或意思，design 在同一个 PR 里改（parent PRD 的 PRD-R）。别的名字改了，不用改 spec。

**AI 读文档的顺序：** 全局规则、领域 design、架构、接口约定、例子和测试、代码。如果回答一个很窄的问题也要读完整篇 design，说明 design 的边界划得不对，应该重新拆分。

行数和拆分见 [DSGN-B](#dsgn-b--文档类型目录文件名行数上限拆分)，编号见 [DSGN-F](#dsgn-f--编号以及怎么改已有正文)。

---

### DSGN-I — 内容的四个优先级

文档需要变短时，按 L4、L3、L2 的顺序删减或压缩，L1 永远不删。删减后仍然超过上限，就按 [DSGN-B](#dsgn-b--文档类型目录文件名行数上限拆分) 拆分篇（[ARD-H](../../../decision-history/spec-driven-development-decision-history.md#ard-h)）。做完的条目和它的标记不在删减之列，见 [DSGN-E](#dsgn-e--格式) 的「做完的留在正文」。

| 级别 | 包括什么 | 删减时 |
|---|---|---|
| L1 决定性内容 | 行为、接口约定、数据模型、不变量、错误处理、安全规则、边界、不在范围内的事项、前提假设、兼容性约束、未决问题 | 永远不删 |
| L2 理由 | 为什么这样设计 | 可以压缩 |
| L3 放弃的方案 | 为什么不选另一种做法 | L4 之后删 |
| L4 参考资料 | 摘抄的资料、原始输出、例子 | 先删；已经在别处写过的事实，只能放链接 |

---

### DSGN-J — decision-history 怎么写

**它是什么。** decision-history 是所有决定的索引加正文：Decision Log 一行一条，Evidence Appendix 每条一节（格式见 [DSGN-E](#dsgn-e--格式)）。它不是 PRD 或 design 的摘要。

**顺序。** 新决定写在 Decision Log 的最上面，越往下越早。

**每条都有一节说明（MUST）。** 每条 ARD 在 Evidence Appendix 里有一节，写明原因；当时考虑过别的做法，就写出放弃了哪些、为什么。

**编号。** `ARD-` 加字母（DSGN-F），分配后不能改。表格里的编号和 `### ARD-A — …` 小节标题里的编号一致。

**推翻旧决定。** 旧行不删，用删除线划掉，后面链到新决定，例如：被划掉的旧说法，后面跟一个指向新决定的链接。新说法用一个新编号完整写一条，放在 Log 最上面。按 [DSGN-I](#dsgn-i--内容的四个优先级) 删减时，不删被划掉的文字。旧决定的大部分或者全部不再成立时，划掉整行，并在新决定里重述仍然有效的部分（例如 [ARD-CH](../../../decision-history/spec-driven-development-decision-history.md#ard-ch)）。新决定只改旧决定里的一两句、或者只加一个例外时，不划掉：新决定写明改了哪一句，旧决定的附录加一行指向新决定（[ARD-CR](../../../decision-history/spec-driven-development-decision-history.md#ard-cr)）。哪些文件可以用删除线，见 [DSGN-F](#dsgn-f--编号以及怎么改已有正文) 的「改已有正文」（[ARD-BM](../../../decision-history/spec-driven-development-decision-history.md#ard-bm)）。

**依赖哪些决定（NICE）。** 2026-12-27 起的新决定，在附录里写一行 `**Depends on:** ARD-X, ARD-Y`，列出它靠哪几条决定才成立；一条都没有就写 `none`（parent PRD 的 PRD-AB，[ARD-DO](../../../decision-history/spec-driven-development-decision-history.md#ard-do)）。依赖别的 feature 的决定，写成 `<feature>/ARD-X`。旧决定可以补这一行，不要求。脚本把这一行里的每个编号都当成依赖，所以不要在这一行写别的编号。

**被依赖的决定变了（NICE）。** 检查脚本 `decision_deps` 找出两种决定：被划掉的，和文字跟 git 里上一次提交不同的。它点名依赖它们的每一条决定，隔着几条的间接依赖也算。人对点名的每一条选保留、改或作废，记在那一条的附录里：

```markdown
**Dependency review:** ARD-X 2026-12-28 keep: <原因>
```

`keep` 是保留，另外两个词是 `change`（改）和 `drop`（作废）。

- 记了结果就不再点名。ARD-X 以后又变了，要再记一次。
- 选作废的，还要照上面的做法划掉整行。
- 选保留，说明这一条没有变，脚本就不再往下找依赖它的决定；选改或作废，继续点名它们。
- 只加了依赖或依赖复核这两种行，不算改过。跟着这次改动一起新写的决定不点名，因为写的时候已经知道改了什么。
- 全部只是提醒：`run_spec_checks.py` 把它们列成 NICE；提交里有 decision-history 时，`commit-msg` 钩子把它们打印成警告，提交照常通过。
- 研究类题目的 judgment-log 不写这两行。

**复议（MUST）。** 复议，就是 AI 认为一条已经带理由定下的事定错了，请人再定一次（parent PRD 的 PRD-AF，[ARD-EC](../../../decision-history/spec-driven-development-decision-history.md#ard-ec)）。AI 要写出哪里错了和证据；只是想换一种做法，不算。

人答保留时，在那条决定的附录里加一行，写明 AI 的理由和人保留的理由；这件事还没有 ARD 的，先补一条：

```markdown
**Challenged.** 2026-12-28: <AI 认为哪里错了>. keep: <人为什么保留>
```

中文写成 `**复议。**` 和「保留：」。记了以后，同一个理由不再提；有新的证据才可以再提。人答改时，照上面「推翻旧决定」的做法写一条新决定，原因里写明是复议提出来的。

只加了复议这一行，不算改过这条决定。研究类题目的 judgment-log 不写这一行；对判断的异议，照研究类的做法写进那条判断的反证和限制。

**拆分篇。** decision-history 不设行数上限，但也可以拆分篇。拆了之后编号在整个 feature 内唯一；新决定写在当前那篇的 Log 最上面；旧篇保留，篇与篇之间用链接连起来。

**什么时候加一条。** 规则只写在一处：[parent design 的 DSGN-B](../../../design/spec-driven-development-design.md#dsgn-b)。另外，改名、撞名这类流程要求记录的事（DSGN-K）也要加一条。

---

### DSGN-K — 名字撞车时怎么处理

新建 feature 或文件时，必须和已有的名字比一比。符合下面任何一条，就算撞车：

| 情况 | 例子 |
|---|---|
| 大小写、符号统一后相同 | `Payment` 和 `payment` |
| 一个名字包含另一个 | `auth` 和 `auth-service` |
| 单复数或常见缩写 | `doc` 和 `docs` |
| 只差两个字符以内 | `payment-api` 和 `payments-api` |

怎么处理：

- 属于同一块业务：合并成一个 feature，再按方面拆 design 分篇。
- 不同业务但容易混淆：两边都改名，并在 decision-history 里记一条。
- 同一个 feature 内的文件撞名：给分篇换一个更准确的名词，或者给 feature 改名。

改名本身就是一个决定：要更新所有指向它的链接，不能悄悄改。

---

### DSGN-L — 检查和整理文档的几种模式

| 模式 | 由谁执行 | 做什么 |
|---|---|---|
| Organize | spec-organize | 按顺序处理：确定 feature 和类型、检查撞名、路径和文件名、frontmatter 和章节、Change Log、INDEX |
| Lint | spec-organize | 扫描 `docs/features/`；格式类的 MUST 直接修；内容上的问题只报告；死链也只报告，由 spec-write 改（parent PRD 的 [PRD-V](../../../prd/spec-driven-development-prd.md)） |
| Consolidate | spec-organize | 先提出合并方案，人批准后再合并；所有决定都保留；`raw/` 里的旧内容要么被引用，要么删除 |
| Sync | spec-organize | 找出文档和代码不一致的地方，按 [DSGN-G](#dsgn-g--冲突时以谁为准) 判断以谁为准；内容冲突只报告 |
| Review | spec-review | 和 Lint 一样找问题（格式 MUST 加内容问题），但不改，只输出带严重度的修改建议 |

设计本身是否合理，由 Review 的内容审查负责，不属于本标准的 MUST。

---

### DSGN-M — 质量门槛

**MUST，做不到就算失败：**

- DSGN-A 契约全部满足，包括编号永不改、永不复用（DSGN-F）。
- 冲突不能悄悄处理（DSGN-G）。
- 不删 L1（DSGN-I）。
- 合并文档时不丢任何决定。
- 不能提交的路径没有被提交（DSGN-C）。
- INDEX 没有孤立文档和死链；文档里的链接和锚点都能打开（[ARD-AP](../../../decision-history/spec-driven-development-decision-history.md#ard-ap)）。指向 `raw/` 的链接不算死链（[ARD-BW](../../../decision-history/spec-driven-development-decision-history.md#ard-bw)）。
- 推送 `docs/features/` 的改动时，INDEX 和 book 已经同步。
- 新名字已经检查过撞车（DSGN-K）。
- 正文改动遵守 DSGN-F 的「改已有正文」规则。
- 结论有依据，查不到写 `UNKNOWN`（pipeline design 的 PIPE-L）。
- DSGN-E 里所有标了 MUST 的条目都满足，例如：impl-plan 的任务写明依赖、挡住和完成标准；引用代码写明 commit；每个 feature 只有一份未决问题清单；文档能让本科程序员读懂。
- 本地翻译副本不提交（DSGN-C）；改编号时留对照表和旧锚点（DSGN-F）；每条 ARD 都有说明（DSGN-J）。
- 图不写正文没有的事实，也不和正文矛盾（DSGN-E 的「插图」）。

**NICE，做不到只提醒（[ARD-BN](../../../decision-history/spec-driven-development-decision-history.md#ard-bn)；下面的 ARD 都在 parent 的 decision-history 里）：**

- 标题层级不跳级；术语和 `CONTEXT.md` 一致；`last_verified` 不要太旧；文档边界划得合理。
- 每节写明哪份文档对这些事实有权威（ARD-AL 的后半句）。
- 步骤编号只表示位置（ARD-AM）。
- 决定的就绪程度可以写在条目里，同一行可以原地修订，未决事项按负责人分组（ARD-AN）。
- 新决定写明依赖哪些决定；被依赖的决定变了，记下保留、改还是作废（DSGN-J，ARD-DO）。
- 不变量写成表格，不写成口号（ARD-AR）。
- 写成「§N」的链接落在第 N 节或它的上下级；同一篇里的步骤范围不重叠（ARD-AZ）。
- 手工维护的 HTML 更新记录，覆盖 markdown Change Log 里的每个日期（ARD-BA）。
- 问题清单里写的总数和各状态的数量，等于实际行数（ARD-BB）。
- 图的步骤数和所在章节一致；一张图不超过 9 个节点、12 条边；用 diagram-design 默认的字体和配色（ARD-CA）。

### DSGN-O — report 怎么写

`report` 讲一件已经发生的事的起因、经过和结果，例如一次线上问题的调查（[ARD-CU](../../../decision-history/spec-driven-development-decision-history.md#ard-cu)）。
一件事一个报告文件，文件名是 `<f>-report-<日期>-<简称>.md`，同一个 feature 可以有多份。一个文件就完整，不要求同一个 feature 有 PRD 和 design。
`report` 默认只留本地：不提交，也不进提交到 git 的网站；用户明说要提交的那一份才提交。
做法：`.gitignore` 忽略 `docs/features/**/report/`，要提交的那一份用 `git add -f`；网站和 INDEX 只收提交了的。只有 `report` 的 feature 不要求有其他类型。
想看本地那一份的网页，运行 `python3 tools/build_sdd_site.py --report <文件>`，它在旁边生成 `<文件名>.page.html`，图会画出来；别的仓库里的报告也可以。
它和研究类的 `synthesis` 不同：`synthesis` 回答一个课题的研究问题，要和 proposal、judgment-log 配套。
Summary 写问题、持续时间、影响、结论和把握程度。
Timeline 下放一张 sequence diagram，用 Mermaid 围栏块来画；本地的 HTML 和 artifact 都要能把它渲染出来。 用户定的方向是所有文档的图尽量都用 Mermaid（ARD-CU）；`report` 先照做，已有的 SVG 图怎么迁见 QUES-E。实线表示查到的，虚线表示推断的，箭头的编号和证据表里的编号对应。
Hypotheses 是一张假设表，假设编号 `HYP-A`，每行标已确认、已排除或未验证。Evidence Appendix 里证据编号 `EV-A`，写法和研究类的证据编号一致。
Unknowns 列出没能确定的事和已经查过的来源。
值班（on-call）时，每个问题是 `on-call` 这个 feature 下的一个子 feature，各有一份 report。值班的 feature 目录可以整个不提交，由仓库的主人决定。
`report` 的建议行数和上限见 [DSGN-B](#dsgn-b--文档类型目录文件名行数上限拆分) 的行数表（agent 定，见 QUES-F）。日志原文只摘要用到的几行，全文留在 `raw/evidence/`。

## Testing Decisions

测试见 parent 的 [test-plan](../../../test-plan/spec-driven-development-test-plan.md)。被测的是 spec-write、spec-review 和 wayfinder 三个 skill，不是本篇。本篇所有的 MUST 和禁止事项，由 parent test-plan 的 TST-A 扫描收进 `must_registry.yaml`：格式类的由 Python 脚本判断，其余由判分模型判断。

## Out of Scope

- 写 spec 的阶段怎么安排，见 pipeline design。
- 一次性把所有旧文档迁移到新标准。旧文档逐步改到合规即可。
- 把决定之间的依赖画成决策树图。这是以后的一步，要用的数据就是 DSGN-J 的依赖行。
- 检查规则在 CI 或 skill 里具体怎么实现（拆几个文件、写什么 prompt、用什么 hook）。
- 把「自动发现文档和代码不一致」做成产品。

## Further Notes

**历史上不合规的例子。** 例如 `skill-factory/design/` 等。将来要迁移时，按 [DSGN-M](#dsgn-m--质量门槛) 逐项处理。

**2026-11-07 加入的规则在哪里。** 这些规则来自 ARD-AM 到 ARD-BE。其中的 MUST 已经写进对应小节的正文：翻译副本在 DSGN-C；引用代码、impl-plan 正文、未决问题清单在 DSGN-E；对照表和旧锚点在 DSGN-F。其余的是 NICE，列在 DSGN-M。

## Alternatives Considered

- **只用一种 `spec` 类型装下所有内容：** 放弃。文档会越来越大，也没法按关注点分开写（DSGN-B）。
- **按 initiative 而不是按 feature 组织目录：** 放弃。和已有的 `docs/features/` 目录结构冲突。
- **frontmatter 用 `status` 而不是 `health`：** 放弃（[ARD-D](../../../decision-history/spec-driven-development-decision-history.md#ard-d)）。
- **所有规则都是 MUST：** 放弃。纯格式规则太多，作者只好把文档写得像给机器读的（[ARD-BN](../../../decision-history/spec-driven-development-decision-history.md#ard-bn)）。

## Drawbacks

- 文档类型偏多，小 feature 也要写全。sub-feature 可以不写全五篇（parent design 的 DSGN-E），能缓解一些。
- 可省的章节漏写时，脚本分不出是忘了还是没内容。spec-write 会报告省了哪几节，由人看一眼。
- 机械检查只能检查结构，检查不了内容写得好不好。

## Risks and Mitigations

| 风险 | 应对 |
|---|---|
| 规则越来越多，人和 AI 都开始跳过检查 | 规则分 MUST 和 NICE，只有 MUST 算失败（[ARD-BN](../../../decision-history/spec-driven-development-decision-history.md#ard-bn)）；MUST 由 `must_registry.yaml` 和 `run_spec_checks.py` 强制检查 |
| 标准和检查脚本慢慢对不上 | `SPEC-STANDARD.md` 和本篇同一批修改；出处比对脚本 `registry_provenance` 检查 MUST 清单里每条规则是否真的出自本篇的规则小节 |
| 检查脚本有漏洞，不合规的文档也能通过 | 每个检查都配有必须报错的反例（parent test-plan 的 TST-B）；发现漏洞记进 parent impl-plan 的 IMPL-P |

## Open Questions

本表是 document-standard 这个 feature 唯一的未决问题清单（[ARD-AO](../../../decision-history/spec-driven-development-decision-history.md#ard-ao)）。

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 所有工具是否都支持 sub-feature 目录和 sub-feature 下的 `raw/` | 已定（agent 按用户 2026-12-25「别再问我了」定）：本仓库的工具都支持：`tools/run_sdd_mechanical.sh` 每次都在带 sub-feature 的真实目录上跑并通过。仓库以外的工具没有核实，是 UNKNOWN | AI 查完人决定 | no |
| QUES-B | 行数上限要不要按 feature 的规模分档 | 已定（agent 按用户 2026-12-25「别再问我了」定）：不分档，太长就拆篇 | 人决定 | no |
| QUES-C | DSGN-B 的具体数字（800、1,000、600）是否合适 | 已定（agent 按用户 2026-12-25「别再问我了」定）：沿用现值 | 人决定 | no |
| QUES-D | `raw/` 的六个子目录够不够用 | 已定（agent 按用户 2026-12-25「别再问我了」定）：够用，不加 | 人决定 | no |
| QUES-E | 图（Mermaid）在 reader 里怎么渲染，要不要统一 | 用户 2026-12-12：尽量都用 Mermaid，HTML 和 artifact 都要能渲染。方向已定，`report` 先照做；2026-12-25 起 design 的 `## Flow` 一节也用 Mermaid 流程图（ARD-DH、ARD-DI）。没定的是：已有的 SVG 图要不要转、什么时候转，“只能用静态 SVG”那条规则的文字何时改 | 人决定 | no |
| QUES-F | `report` 的建议行数和上限是多少（DSGN-O）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：建议 100 到 400 行，上限 800 行，照现状 | 人决定 | no |
| QUES-G | `report` 默认只留本地，具体怎么做到：忽略规则怎么写，网站怎么跳过，明说要提交的那一份怎么提交（DSGN-O）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：照现状，2026-12-14 已做 | AI 查完人决定 | no |
| QUES-H | `report` 的章节要不要按常见的事故复盘写法调整，比如单列 Impact、给 Prevention 加负责人（DSGN-O）？ | 推迟：等用户的报告样例到了再定（spec-review 2026-12-12）。留着：要用户的报告样例 | 人决定 | no |
| QUES-I | 流程图代码不计入行数上限（ARD-DH）以后，一篇文档里的流程图行数要不要另设上限？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不另设上限；图太大时按步骤拆成几张 | 人决定 | no |
| QUES-J | 每次改动不超过 10 行、200 字符的上限（parent DSGN-A），对流程图代码也适用吗？加一步常常要改几行，一行可能超过 200 字符 | 已定（agent 按用户 2026-12-25「别再问我了」定）：流程图代码不受这个上限管，改一张流程图算一次改动；parent DSGN-A、`SPEC-STANDARD.md` 和 spec-write 已写明 | 人决定 | no |

## Reversibility

- 必需章节可以撤回：同时改 DSGN-E、`SPEC-STANDARD.md` 和 `sections.py` 三处，旧文档补上章节即可，没有数据要迁移。
- 给必需章节改名属于新规则：旧文档还用旧名字，检查必需章节的脚本 `sections.py` 会报错，所以要同一批修改所有文档。
- MUST 和 NICE 的划分可以调整：改 DSGN-M 和 ARD-BN，再同步检查脚本。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-09-25 | Initial English spec + doc-organize adoption |
| — | 2026-10-31 | 中文重写；SDD sub 路径与小改动（Unverified） |
| — | 2026-11-03 | DSGN-A 契约表（含 sub/raw/size/split）；D2–D9 精简；state 在 `raw/state/` |
| — | 2026-11-03 | 全文去重精简（保留契约与非重复补充） |
| — | 2026-11-03 | Spec 独立化：去掉 doc-organize 倒推表述与 skill 文件映射；impl 出 scope |
| — | 2026-11-03 | DSGN-C Commit=no 不得入 git；D1-3 INDEX.md 与 docs/book 规范 |
| — | 2026-11-03 | DSGN-D 重写：INDEX / book 目的、读者、与 source of truth 关系 |
| — | 2026-11-03 | DSGN-D book：AI 摘要层、push 应更新；对齐 doc-organize「assembled from final」 |
| — | 2026-11-03 | AI edit 约束移至 parent HLD §4；本 spec 仅 pointer |
| — | 2026-11-03 | 术语：feature spec 合称；技术设计 type/folder 改为 `design`（原 `spec/`） |
| — | 2026-11-03 | D5：何时 append → parent HLD §5 |
| — | 2026-11-03 | 移除原 D4 Spec Health；D5–D9 重编号为 D4–D8 |
| — | 2026-11-03 | D5：decision-history 角色 / split / 何时 append 改写 |
| — | 2026-11-03 | D5/D1-4：字母 ID、倒序、supersede=strike+链；去 Supersedes 列 |
| — | 2026-11-03 | D1-5：PRD/DSGN/ARD/IMPL/TST 前缀 ID |
| — | 2026-11-03 | 前缀 `Design`→`DSGN`，`TEST`→`TST` |
| — | 2026-11-03 | D1-5：ID immutable；D8 MUST 引用 |
| — | 2026-11-03 | D1-5：凡有序号即前缀 ID；禁裸数字/伪前缀 |
| — | 2026-11-06 | Open Questions 的 ID 前缀为 `QUES`（`QUES-A`，禁止 `QUES-1` / `OQ-1`） |
| — | 2026-11-03 | 本篇 `D1`–`D8`/`D1-*` 重命名为 **DSGN-A**–**DSGN-M** |
| — | 2026-11-03 | Testing Decisions → `../test-plan/document-standard-test-plan.md` |
| — | 2026-11-03 | Feature 级 test plan（parent 仅 harness） |
| — | 2026-11-03 | Testing Decisions → parent test plan（被测 = skill）；DSGN-L 加 Review 行；doc-write → spec-write |
| — | 2026-11-03 | **DSGN-N** spec reader HTML → aspect design + `skills/spec-html-standard/` |
| — | 2026-11-04 | DSGN-E PRD 去掉 NFR；how-to 标未检查；DSGN-F ID 作用域、HLD 例外、标题检查 |
| — | 2026-11-04 | DSGN-E impl-plan 改为 IMPL-* tasks |
| — | 2026-11-04 | design 补 User Stories / Implementation Decisions 章节 |
| — | 2026-11-04 | decision-history 硬 cap 改为不设，与 ARD-E 一致 |
| — | 2026-11-04 | decision-history 去掉「宜 ≤600 行」，目标行数也不设 |
| — | 2026-11-06 | impl-plan 正文：依赖、挡住谁、Execution order |
| — | 2026-11-07 | 入口改为 spec-write 与 spec-review；标准见两份摘要（ARD-AJ） |
| — | 2026-11-07 | 开篇被测改为 spec-write / spec-review，与 test-plan 一致 |
| — | 2026-11-07 | Further Notes 写入 ARD-AM–BE 的 DSGN-C/E/F/G/H/J 规则 |
| — | 2026-11-07 | DSGN-D：book/html 镜像 features 树（ARD-BF） |
| — | 2026-11-18 | 改已有正文：删除线留旧句，旁边写新句和 ref |
| — | 2026-11-20 | 全文改写为完整句子；术语表改为链到 parent design；标题去掉「待 Review」；DSGN-B 大表拆成「路径」和「行数」两张；DSGN-F 改已有正文改为只写现行规则、删除线只在 decision-history（ARD-BM）；DSGN-M 分 MUST 与 NICE（ARD-BN）；Testing Decisions 被测改为 spec-write 与 spec-review；Open Questions 改为 QUES 清单；补写子问题归属不适用的说明（ARD-BK） |
| — | 2026-11-20 | 第 1 轮审查后：DSGN-E 加入可读性、未决问题清单、引用代码、impl 依赖两头对得上（ARD-BO、ARD-BS）；DSGN-C 加翻译副本、DSGN-F 加对照表和旧锚点、DSGN-J 加每条 ARD 都有说明，原来只在 Further Notes 里的规则移进正文；DSGN-B 六种文档都可拆分篇并需入口文件（ARD-BQ），写明辅助文件例外；跨 feature 的编号写明出处 |
| — | 2026-11-20 | 第 2 轮审查后：`.gitignore` 规则改为 `docs/features/**/raw/`；raw/ 草稿可作依据、指向 raw/ 的链接不算死链（ARD-BW）；DSGN-J 删去和 parent DSGN-B 重复的表，只留链接；DSGN-M 的条目改写成完整句子；PROTECTED、`sections.py`、`registry_provenance` 第一次出现时解释；指向 parent test-plan、impl-plan 的编号写明出处 |
| — | 2026-11-20 | 第 3 轮审查后：DSGN-A 写明三份摘要（ARD-BX）；DSGN-E 写明 Problem Statement 小标题可以保留编号（ARD-BS 重述 ARD-AW）；DSGN-J 写明只推翻一部分时也整行划掉；子问题归属表不适用的理由改为只引 PIPE-L |
| — | 2026-11-24 | DSGN-G：final 后经 ARD 授权的大改除外（parent ARD-BS）；不迁移旧文档改链 ARD-CC |
| — | 2026-11-24 | DSGN-E 加「插图（MUST）」，DSGN-M 门槛加一条（ARD-CA，与 SPEC-STANDARD 一致） |
| — | 2026-11-24 | raw/state 一行注明 SDD 用 wayfinder-map.md（parent ARD-CH） |
| — | 2026-11-24 | 第 8 轮审查后：被测对象三个 skill；本地目录表加 docs/state/；改链 ARD-CH、ARD-CK |
| — | 2026-11-24 | 第 9 轮审查后：链到已划掉 ARD 的地方改链 |
| — | 2026-11-24 | 第 11 轮审查后：DSGN-M 的图规则改为 ARD-CA 保留的部分 |
| — | 2026-11-24 | 第 15 轮审查后：DSGN-D 的 book 更新改为 commit 前必须重建，去掉 draft 例外（ARD-CF） |
| — | 2026-11-24 | 第 16 轮审查后：DSGN-M 不再写错 DSGN-E 的 MUST 条数 |
| — | 2026-11-24 | 第 17 轮审查后：QUES-A 写明 .gitignore 已改 |
| — | 2026-11-24 | 第 19 轮审查后：DSGN-E 的 impl-plan 规则写明依赖、挡住各一行，没有写「无」 |
| — | 2026-11-26 | DSGN-B、DSGN-E、DSGN-F、DSGN-J 各加一句，指向 research-standard design（ARD-CM） |
| — | 2026-11-27 | DSGN-F 的删除线规则加上研究类题目的例外（parent ARD-CO） |
| — | 2026-12-05 | DSGN-J：只改旧决定一两句时不划掉，旧决定的附录加一行指向新决定（parent ARD-CR） |
| — | 2026-12-07 | 本地目录表：地图搬进私有 tracker（parent ARD-CT） |
| — | 2026-12-12 | DSGN-A、DSGN-E 加第七种类型 `report`；新增 DSGN-O 和 QUES-F（parent ARD-CU） |
| — | 2026-12-12 | spec-review 后：report 一件事一个文件、默认只留本地、图用 Mermaid；加 QUES-G、QUES-H，QUES-E 更新；条款目录加 DSGN-O |
| — | 2026-12-12 | 复审后：DSGN-O 和 QUES-E 按用户原话写 Mermaid 的方向；QUES-F、QUES-G 标为挡住 IMPL-AO，QUES-G 写入 agent 的建议 |
| — | 2026-12-13 | DSGN-E 加任务状态和测试结果（parent ARD-CY、ARD-CZ） |
| — | 2026-12-14 | `report` 能用了：行数、忽略规则、网页和检查都写进 DSGN-B、DSGN-C、DSGN-O；QUES-F、QUES-G 按 agent 的建议先做，不再阻塞 |
| — | 2026-12-16 | DSGN-B、DSGN-C：本地工单从 `.scratch/` 搬到仓库外的 `~/.coworker/tracker/`（walter-worker install-and-uninstall 的 DSGN-E） |
| — | 2026-12-25 | DSGN-B：Mermaid 流程图代码块不计入行数上限（parent ARD-DH）；插图规则加 Flow 一节的例外（parent ARD-DI）；新增 QUES-I、QUES-J |
| — | 2026-12-25 | DSGN-B：`## Open Questions` 的表不计入行数上限；('', 'DSGN-E')：未决问题清单放入口 design，不放分篇和别的文件（parent ARD-DJ） |
| — | 2026-12-25 | QUES-A、B、C、D、F、G、I、J 由 agent 定下；QUES-H 等报告样例 |
| — | 2026-12-26 | DSGN-E、DSGN-L 写明对应的 parent PRD 条款；Lint 对死链只报告；DSGN-D 改成网站部署到本机（ARD-DA） |
| — | 2026-12-26 | DSGN-E 加三段版本号和「一律叫 spec」；DSGN-J 加决定之间的依赖和依赖复核（parent ARD-DN、ARD-DO） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-26 | DSGN-E：写明只有旧行的 Change Log 可以没有 Version 列；检查脚本原来就这样做 |
| 0.2.0 | 2026-12-26 | DSGN-E：脚本读取的关键字用英文；未决问题表改用英文表头（parent ARD-DX） |
| 0.3.0 | 2026-12-26 | DSGN-E：design 的 8 个章节和 prd 的 User Stories 改为可省；新增「精简」（parent ARD-DY） |
| 0.4.0 | 2026-12-26 | DSGN-E：自己起的名字和照搬的行话，每篇各解释一次；没有 parent 的 feature 不必有术语表（parent ARD-DZ） |
| 0.5.0 | 2026-12-27 | DSGN-E：关键字中英文都算对，加对照表（parent ARD-EA） |
| 0.6.0 | 2026-12-27 | DSGN-E：精简和「各解释一次」不分新旧（parent ARD-EB）；DSGN-J：新增复议（parent ARD-EC）；DSGN-G：大改按例外（parent ARD-ED） |
| 0.7.0 | 2026-12-27 | DSGN-E「精简」：流程图都画全；三个问题每篇都要想（parent ARD-EE） |
| 0.8.0 | 2026-12-27 | DSGN-E：新增「引用」，精简一条跟着改；DSGN-F：加 `REF` 编号；DSGN-I：L4 一行的「引用」改成「摘抄的资料」（parent ARD-EF）。用户说这次是大规模改动，按例外做（parent ARD-ED） |
| 0.8.1 | 2026-12-27 | Implementation Decisions、DSGN-B、DSGN-E、DSGN-F、DSGN-J、DSGN-O 里重复写的句子改成引用本篇的 DSGN-B、DSGN-D、DSGN-E、DSGN-F、DSGN-I 和 parent design 的 DSGN-A；指向 research-standard 的 DSGN-B、DSGN-D、DSGN-E 的三处加上链接（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.8.2 | 2026-12-27 | DSGN-F、DSGN-H、DSGN-I、DSGN-J 和 Further Notes 里「见某条」「按某条」的编号带上链接；DSGN-B 的 `raw/` 目录一段注明 DSGN-C（SDD 的 ARD-EF） |
| 0.9.0 | 2026-12-27 | 订正 DSGN-B、DSGN-F、DSGN-L、DSGN-I：说法和出处、现在的实现对齐 |
| 0.10.0 | 2026-12-27 | DSGN-E「引用」：旁边那句话可以带出处的一个值，写得和出处一样；原则是准确比省字重要（用户 2026-12-27，parent ARD-EF 的「后来的修改」） |
| 0.11.0 | 2026-12-27 | DSGN-H：代码细节写到不读代码也能看懂设计为止，可以写六样，判断方法换了，写了的名字改了 design 跟着改；DSGN-G 跟着改一句；DSGN-I 的 L1 加数据模型（parent 的 ARD-EG，用户 2026-12-27）。新写的几段超过一次改动的上限，按例外做（ARD-ED；这次改动是用户要求的） |
| 0.12.0 | 2026-12-27 | DSGN-E：新增「做完的留在正文」，四类条目各用已有的标记；Open Questions 一行改成定了的问题也留在表里；「精简」不能省的内容和 DSGN-I 的删减顺序各加一句（parent 的 ARD-EH，用户 2026-12-27）。新写的一段超过一次改动的上限，按例外做（ARD-ED；这次改动是用户要求的） |
| 0.13.0 | 2026-12-27 | DSGN-E「引用」：所有 skill 共用的规则写在 `CONVENTIONS.md`，skill 引用它（skill-factory/ARD-R，用户 2026-12-27） |
| 0.14.0 | 2026-12-27 | 命令和文件夹改用现在的名字 `ww`、`~/.ww`（walter-worker 的 ARD-Q） |
