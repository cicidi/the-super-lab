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

规则的准确说法只写一处，在同一个目录的英文文件 [SPEC-STANDARD.md](SPEC-STANDARD.md)；skill 用的那一份由脚本从它复制。本篇讲每一组规则管什么、为什么这样定、放弃了什么，要查准确的条件和取值时点进去看；本篇里「例如」后面的只是例子，不是全部。两边说法不一样时，以 `SPEC-STANDARD.md` 为准（[ARD-EL](../../../decision-history/spec-driven-development-decision-history.md#ard-el)）。

相关文档：

- 写 spec 分几个阶段，见 [pipeline design](../../pipeline/design/pipeline-design.md)。
- 怎么测试，见 parent 的 [test-plan](../../../test-plan/spec-driven-development-test-plan.md)。被测的是 spec-write、spec-review 和 wayfinder 三个 skill；`SPEC-STANDARD.md` 的 MUST 收进 MUST 清单，由测试逐条检查。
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
| DSGN-P | 照本篇的格式写文件、编号、链接、版本号、状态和决定的脚本 |

## Problem Statement

feature 文档一多，如果没有统一标准，会出现四类问题：

- 两份文档说法不一致时，不知道以哪份为准，AI 就会悄悄改掉其中一份。
- 文档放得到处都是，找不到。
- 分不清一份文档是「过时了」还是「写错了」。
- 同一个事实写在好几处，改了一处，其他几处还是旧的。

## Solution

用一份契约规定所有文档共同遵守的格式，再用几条补充规则处理语义和流程上的问题。每条讲什么，见开头的编号表：

- **契约（DSGN-A，包含 DSGN-B 到 DSGN-F）**：大多数 MUST 规则属于这一组，准确说法在 `SPEC-STANDARD.md`；其中格式类的由脚本自动检查。
- **补充规则（DSGN-G 到 DSGN-L）**：这些多数要靠 spec-review 判断。
- **质量门槛（DSGN-M）**：把上面的规则分成 MUST 和 NICE。

## User Stories

- 作为写 spec 的人，我想知道文档放在哪、叫什么、最长多少行、哪份说了算。
- 作为审 spec 的人，我希望格式规则能由脚本检查；内容上的问题只报告，不被悄悄改掉。
- 作为 AI，我希望 frontmatter、编号、Change Log 的规则写得明确，不用猜。

## Implementation Decisions

- 规则写在本目录的 `SPEC-STANDARD.md`，`tools/build_spec_skills.py` 把它原样复制成 `skills/spec-organize/SPEC-STANDARD.md`，两份不一样时检查失败（[ARD-EL](../../../decision-history/spec-driven-development-decision-history.md#ard-el)）。没有人改 skill 里的那一份。改了一条规则，在本篇的 Change Log 加一行，因为 `SPEC-STANDARD.md` 自己没有 Change Log。
- 另外两份标准文件还是手写的摘要：`SPEC-PRESENTATION.md` 摘要本篇的表达规则（例如可读性和插图），`SPEC-HTML-STANDARD.md` 摘要 reader design。spec-write 和 spec-review 读这三份（[ARD-CH](../../../decision-history/spec-driven-development-decision-history.md#ard-ch) 重述 ARD-BX）。这两份和 design 不一致时，先改 design，再改摘要；`SPEC-PRESENTATION.md` 和 `SPEC-STANDARD.md` 说法不一样时，以 `SPEC-STANDARD.md` 为准。
- 格式类的 MUST 由检查脚本执行；内容类的问题由 spec-review 报告。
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

**文件名规则。** 提交的文档放在它那种类型的目录里，文件名以 `<f>-<type>` 开头。例外有两种：`raw/` 下的草稿，和辅助文件，也就是被正式文档引用、自己没有 `type` 的 .md 文件。入口文件和分篇怎么命名、辅助文件的准确条件，见 SPEC-STANDARD.md 的 [Path & filename](SPEC-STANDARD.md#path--filename-must)。不单独建 `reference/` 类型，外部资料放在辅助文件或 `raw/` 里。

六种类型各写什么；第七种 `report` 是 2026-12-12 加的（DSGN-O）。研究类题目另有五种类型，见 SPEC-STANDARD.md 的 [Research topics](SPEC-STANDARD.md#research-topics-must-ard-cm-ard-co)，理由和例子见 [research-standard design](../../research-standard/design/research-standard-design.md)：

| 类型 | 写什么 |
|---|---|
| `prd` | 做什么、为什么 |
| `design` | 怎么做 |
| `impl-plan` | 任务和先后顺序 |
| `test-plan` | 怎么验证 |
| `decision-history` | 所有决定 |
| `how-to` | 怎么使用、怎么运维 |
| `report` | 一件已经发生的事的起因、经过、结果 |

前六种都要提交到 git，都可以拆分篇，有分篇时要有入口文件（[ARD-BQ](../../../decision-history/spec-driven-development-decision-history.md#ard-bq)）；`report` 见 [DSGN-O](#dsgn-o--report-怎么写)。prd、design、test-plan、how-to 的分篇用名词，说明这篇讲哪个方面；impl-plan 和 decision-history 的分篇用「序号加阶段或时期」，因为它们有先后顺序（[ARD-G](../../../decision-history/spec-driven-development-decision-history.md#ard-g)）。

**行数。** 超过上限就算失败，例如 design 最多 1,000 行。这时先压缩和删减（[DSGN-I](#dsgn-i--内容的四个优先级)）；仍然超过，就按业务、领域这样的边界拆成分篇，不按行数切。各类型的上限和建议行数、哪些行不计入，见 SPEC-STANDARD.md 的 [Size](SPEC-STANDARD.md#size-must)。流程图代码不计入，所以流程图可以直接画在 design 里（[ARD-DH](../../../decision-history/spec-driven-development-decision-history.md#ard-dh)）；未决问题表的行也不计入（[ARD-DJ](../../../decision-history/spec-driven-development-decision-history.md#ard-dj)）。decision-history 不设上限（[ARD-E](../../../decision-history/spec-driven-development-decision-history.md#ard-e)），因此不删条目，只能拆分篇。为了凑行数删掉 L1，本身就是错误（[DSGN-I](#dsgn-i--内容的四个优先级)）。

**`raw/` 目录。** `raw/` 放本地草稿，不提交。它有六个子目录，例如 `research/` 放调研，`review/` 放审查记录。各放什么、文件怎么命名，旧项目里的草稿和本地工单放在哪，见 SPEC-STANDARD.md 的 [Path & filename](SPEC-STANDARD.md#path--filename-must)。本地工单放在仓库外面，位置是另一个仓库 walter-worker 定的（它的 install-and-uninstall 这个 feature 的 DSGN-E，不是本篇的 DSGN-E）。草稿可以作为依据，即使其他读者打不开（[ARD-BW](../../../decision-history/spec-driven-development-decision-history.md#ard-bw)）；但它不是权威出处，权威的是写进正式文档的那句结论。SDD 的进度放在私有 tracker，不放 `raw/state/`（parent ARD-CT）。

#### DSGN-C — 不能提交的文件

不提交的有四类：`raw/` 里的草稿；`report`，用户明说要提交的那一份除外（DSGN-O）；feature 的名字没定时的草稿 `docs/state/`（里面的旧地图怎么处理，见 pipeline design 的 [PIPE-H-H](../../pipeline/design/pipeline-design-tracker.md#pipe-h-h--旧的本地地图)）；旧的本地工单 `.scratch/`。这些路径写进 `.gitignore`；提交了其中的文件就算失败。准确的路径和例外，见 SPEC-STANDARD.md 的 [Path & filename](SPEC-STANDARD.md#path--filename-must)。

本地翻译副本，也就是 `<name>.<lang>.md` 这样的译文，也不提交；它的开头写明以 `<name>.md` 为准，规则在同一节（[ARD-AU](../../../decision-history/spec-driven-development-decision-history.md#ard-au)）。

#### DSGN-D — INDEX 和 book

`docs/features/` 里已提交的文档是唯一的真相来源。INDEX 和 book 都是从它们派生出来的，不用 DSGN-E 的 frontmatter 和 Change Log，也不能在里面写新的决定。

| | INDEX | book |
|---|---|---|
| 回答什么问题 | 文档在哪：路径、类型、feature 结构 | 文档讲了什么：短摘要，帮人和 AI 决定要不要打开原文 |
| 粒度 | 一行一个链接加标题，可以带一句说明 | 每篇或每组文档一段摘要，链回原文 |

**`docs/INDEX.md` 是什么。** 它是所有 feature 文档的地图：每个 feature 下有哪些 PRD、design、计划，各在什么路径。人、AI、脚本找文档时，先查 INDEX，再打开 `docs/features/` 里的原文。INDEX 不是 design，在 INDEX 里改标题或链接不等于改需求，INDEX 里也不写设计结论。

**INDEX 怎么维护：**

- 由脚本 `spec.py index` 更新（[DSGN-P](#dsgn-p--写固定格式的脚本)）：它补上新文档，去掉已删除的，把标题换成文档自己的一级标题。这三样不要手工改，要改标题就改文档。文档的顺序、分组的标题和另外写的说明，脚本不动，可以手工改。
- 任何已提交的文档新建、移动、改名、删除之后，都要更新 INDEX，并且和那次文档改动一起提交。
- 只列已提交的文档，包括 sub-feature 的文档；不列 `raw/` 和 `.scratch/`。
- 按 feature 分块，块内按类型排序：prd、design、impl-plan、test-plan、decision-history。链接写成相对 `docs/` 的路径。
- 孤立文档（磁盘上有、INDEX 里没列）和死链都不允许，见 SPEC-STANDARD.md 的 [INDEX / book](SPEC-STANDARD.md#index--book-must)。

**`docs/book/` 是什么。** 它是从 feature 文档组装出来的摘要层，用短说明写清每份 PRD、design、计划覆盖什么、结论是什么、去哪里读全文，主要帮 AI 检索和挑选要读的文档。人和 AI 先扫 book，再打开原文。这一层摘要现在还没有，`docs/book/` 下的文档页面只有 `docs/book/html/` 里的网页；还要不要做没有定，见 [QUES-K](#open-questions)。book 不是真相来源，不是全文拷贝，也不能和原文各自手工维护同一个事实。

**book 写什么：**

- 每条摘要都链到对应的原文路径。
- 写这篇的范围和主要结论或状态，不展开 L1 的全文。
- 新增或修改决定时，只改 feature 文档和 decision-history，然后重新生成 book；不能只在 book 里改说法。

**book 什么时候更新：**

- 改了 `docs/features/` 下已提交的 markdown，commit 之前重新生成 book（网页）和 INDEX，规则见 SPEC-STANDARD.md 的 [INDEX / book](SPEC-STANDARD.md#index--book-must)（[ARD-CF](../../../decision-history/spec-driven-development-decision-history.md#ard-cf)）。由钩子还是手动去跑，属于实现，但都在 commit 之前做完，让提交的网页和 markdown 一致。这样 AI 在 GitHub 上不会读到新 spec 配旧网页。
- draft 和 final 一样：改了就重新生成，不再有 draft 例外（ARD-CF）。

**其他：**

- book 在 `docs/book/` 下，不用 DSGN-E 的 frontmatter。检查只看链接是否有效、摘要指向的文件是否存在。
- HTML 页面在 `docs/book/html/`，目录结构和 `docs/features/` 一样。HTML 也不是真相来源（[ARD-BF](../../../decision-history/spec-driven-development-decision-history.md#ard-bf)）。
- 网站用 `/spec-publish` 部署到本机，不发布到 GitHub Pages（ARD-DA）。网站的导航怎么排属于实现，但不能和 feature 目录、INDEX 矛盾。

另外两个不算 feature 文档的文件，同样不用 frontmatter，检查只看链接：`CONTEXT.md`（领域术语表）和 `README.md`（仓库说明）。

#### DSGN-E — 格式

**frontmatter。** 每篇已提交的文档开头都有。每篇都要写的是 `feature`、`type` 和 `state`，例如 `state: draft`；定稿的还要写日期。其余字段可选。全部字段和取值，见 SPEC-STANDARD.md 的 [Frontmatter](SPEC-STANDARD.md#frontmatter-must)。表示文档健康状况的字段叫 `health`，不叫 `status`（[ARD-D](../../../decision-history/spec-driven-development-decision-history.md#ard-d)）。研究类题目的 `type` 取值和必需章节见 SPEC-STANDARD.md 的 [Research topics](SPEC-STANDARD.md#research-topics-must-ard-cm-ard-co)，理由见 research-standard design 的 [DSGN-B](../../research-standard/design/research-standard-design.md#dsgn-b--文档类型目录文件名行数上限)、[DSGN-D](../../research-standard/design/research-standard-design.md#dsgn-d--每种文档的必需章节)。

**必需章节。** 每种文档有固定的 `##` 章节。标题照写英文原文，不翻译、不编号、不改名；可以另外加章节。例如 design 要有 Problem Statement、Solution、Open Questions 这几节，Drawbacks 可省。必需的章节不适用时，保留标题，写一句原因或一个链接。完整的清单见 SPEC-STANDARD.md 的 [Required sections](SPEC-STANDARD.md#required-sections-must)。几条规则的来由：

- Problem Statement 下面作者原话的小标题可以保留编号（[ARD-BS](../../../decision-history/spec-driven-development-decision-history.md#ard-bs)）。
- design 拆成多篇时，必需章节只要求写在入口文件（[ARD-AV](../../../decision-history/spec-driven-development-decision-history.md#ard-av)）。
- 可省的章节没有自己的内容时，连标题一起不写，新旧文档一样（ARD-EB）。有代码要测、又没有 test-plan 时，Testing Decisions 不能省（[ARD-DY](../../../decision-history/spec-driven-development-decision-history.md#ard-dy)）。
- Open Questions 没有问题时也保留表头，因为 `ww lead`（walter-worker 的命令，开工前读这张表）要读它。
- `report` 可以不写 Change Log，因为它只讲一件事。
- how-to 暂不做机械检查。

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

**impl-plan 正文。** 每个任务写明依赖谁（`**Depends on:**`）、挡住谁（`**Blocks:**`）和完成标准（`Verify:`）。依赖和挡住要对得上：A 写了挡住 B，B 就要写依赖 A。被挡住的任务排在后面，例如先改数据库，再改用到它的接口（[ARD-AT](../../../decision-history/spec-driven-development-decision-history.md#ard-at)）。规则见 SPEC-STANDARD.md 的 [impl-plan tasks](SPEC-STANDARD.md#impl-plan-tasks-must)，由 spec-write 执行。

**任务状态。** 每个新写的或动到的任务，标题下第一行是状态（[ARD-CY](../../../decision-history/spec-driven-development-decision-history.md#ard-cy)）。写法见 SPEC-STANDARD.md 的 [impl-plan tasks](SPEC-STANDARD.md#impl-plan-tasks-must)，例如 `Status: done 2026-12-13 (PR #81)`，由 spec-write 和 implement（照 spec 写代码的 skill）执行。加了这一行，就把正文里旧的「现状：」改掉，不留两个说法。

**测试结果。** 每个新写的或动到的用例有结果，真的跑过才写通过或失败（[ARD-CY](../../../decision-history/spec-driven-development-decision-history.md#ard-cy)）。写法见 SPEC-STANDARD.md 的 [test-plan results](SPEC-STANDARD.md#test-plan-results-must)，例如 `pass 2026-12-13`，由 implement 和 auto-tdd（先写测试再写代码的 skill）执行。

**引用代码。** 写「某文件第几行」时，同时写明是哪个 commit，见 SPEC-STANDARD.md 的 [第 3 章](SPEC-STANDARD.md#chapter-3--evidence-citation-reference-commit)（[ARD-AQ](../../../decision-history/spec-driven-development-decision-history.md#ard-aq)）。

**未决问题清单。** 每个 feature 只有一份，放在入口 design 的 `## Open Questions` 一节，其他文档链过去，不抄一份（[ARD-AO](../../../decision-history/spec-driven-development-decision-history.md#ard-ao)、[ARD-AG](../../../decision-history/spec-driven-development-decision-history.md#ard-ag)、[ARD-BC](../../../decision-history/spec-driven-development-decision-history.md#ard-bc)）。写法见 SPEC-STANDARD.md 的 [Open questions](SPEC-STANDARD.md#open-questions-must)。

这张表不放在 design 的分篇、同目录的辅助文件或别的类型的文档里。原因：spec-ticket（把 impl-plan 的任务开成 ticket 的 skill）开 ticket 前先看有没有 `Blocking` 写 `yes` 的未决问题，它只读入口文件，别处的表它看不到（parent PRD 的 [PRD-T](../../../prd/spec-driven-development-prd.md)，[ARD-DJ](../../../decision-history/spec-driven-development-decision-history.md#ard-dj)，由 `open_questions` 检查）。

**做完的留在正文。** 来源：parent PRD 的 PRD-AI（[ARD-EH](../../../decision-history/spec-driven-development-decision-history.md#ard-eh)）。一个条目做完了、定了或者决定不做了，它留在原处，后面的状态标记说明它已经完成，读的人看到标记就可以跳过。它不因为做完了就被删掉或搬走。条目有四类：任务、用例、问题和决定。各用已有的标记，不另造一套。例如定了的问题，回答以「已定」开头，像 `已定（用户 2026-12-25）：不分档`；被推翻的决定划掉，并链到新决定。四类的完整写法见 SPEC-STANDARD.md 的 [Finished items stay](SPEC-STANDARD.md#finished-items-stay-must-ard-eh)。由 spec-write 执行，由 spec-review 检查。

**可读性。** 来源：parent PRD 的 PRD-M。一个本科水平的程序员，只读这一篇和术语表，就要能读懂（[ARD-BO](../../../decision-history/spec-driven-development-decision-history.md#ard-bo)，由 parent test-plan 的 TST-V 检查）。例如：写完整的句子，关键词串和 `A → B → 失败` 这样的箭头链都不算句子；每个术语和缩写第一次出现时解释，或者链到术语表。全部要求见 SPEC-STANDARD.md 的 [Readability](SPEC-STANDARD.md#readability-must)。几条规则的来由：

- 整套 spec 只有一份术语表，在 [parent design 的附录](../../../design/spec-driven-development-design.md#glossary)；新术语加到那里。没有 parent 的 feature 不必有术语表。自己起的名字和照搬的行话，每一篇各解释一次（[ARD-DZ](../../../decision-history/spec-driven-development-decision-history.md#ard-dz)；不分新旧，ARD-EB）。
- 这套文档一律叫 spec，不用它的中文译名（第一个字是「规」，第二个字是「格」）（parent PRD 的 PRD-AC，[ARD-DN](../../../decision-history/spec-driven-development-decision-history.md#ard-dn)），由检查脚本 `wording` 检查；网页由 markdown 生成，所以只查 markdown。
- 脚本或 skill 会读取的关键字，中文和英文都算对（parent PRD 的 PRD-AD，[ARD-EA](../../../decision-history/spec-driven-development-decision-history.md#ard-ea)），对照表见 SPEC-STANDARD.md 的 [Keywords](SPEC-STANDARD.md#keywords-must-ard-ea)。有两处不能换：未决问题表的 `Blocking` 表头只能用英文，因为 `ww lead` 只认它；研究类文档的标签、「子问题归属」表和交接模板只用中文，因为读它们的脚本或 skill 还按中文写。

**精简。** 来源：parent PRD 的 PRD-AE（[ARD-DY](../../../decision-history/spec-driven-development-decision-history.md#ard-dy)）。新旧文字都管（[ARD-EB](../../../decision-history/spec-driven-development-decision-history.md#ard-eb)）。一句话去掉以后，维护的人做法不会变，就不写；流程图不算冗余（[ARD-EE](../../../decision-history/spec-driven-development-decision-history.md#ard-ee)）。哪些不能为了省字而不写，例如理由、放弃的方案，还有做完的条目和它的标记，见 SPEC-STANDARD.md 的 [Concise](SPEC-STANDARD.md#concise-must-ard-dy-ard-eb-ard-ee)。由 spec-write 执行，由 spec-review 检查。

**引用。** 来源：parent PRD 的 PRD-AG（[ARD-EF](../../../decision-history/spec-driven-development-decision-history.md#ard-ef)）。一句话写在它的出处，别处用编号和链接引用它。例如 `[ARD-EB](../decision-history/<f>-decision-history.md#ard-eb)`。怎么写、旁边能留什么、哪些重复照旧允许，见 SPEC-STANDARD.md 的 [Citing instead of repeating](SPEC-STANDARD.md#citing-instead-of-repeating-must)。由 spec-write 执行，由 spec-review 检查；`REF` 编号、链接和「spec 不链到 skill」由 `refs` 检查。为什么这样定：

- 准确比省字重要：读的人或 AI 会不会弄错，比少写几个字要紧。所以引用旁边可以留一句话，说这条规则管什么；这句话最多带出处的一个值，写得和出处一样，例如写「超过三个月」，不写「过了期限」。
- 引用写在用到这条规则的那篇文档里，因为只打开这一篇的读者看不到别处的引用。
- spec 和 skill 不互相引用：两边以后不在一处，被引用的文件不在了，整条规则就拿不到。两边都要用整个文件时，写在 spec 里，由脚本复制进 skill，`SPEC-STANDARD.md` 就是这样（[ARD-EL](../../../decision-history/spec-driven-development-decision-history.md#ard-el)）。所有 skill 共用的规则写在 `CONVENTIONS.md`（skill-factory/ARD-R）。

**插图。** 图里不写正文没有的事实，也不和正文矛盾，见 SPEC-STANDARD.md 的 [Figures](SPEC-STANDARD.md#figures-must-ard-ca)（[ARD-CA](../../../decision-history/spec-driven-development-decision-history.md#ard-ca)）。design 的 `## Flow` 一节例外：那里的 Mermaid 流程图就是正文（parent PRD 的 [PRD-S](../../../prd/spec-driven-development-prd.md)，[ARD-DI](../../../decision-history/spec-driven-development-decision-history.md#ard-di)）。

**Decision Log。** decision-history 里的决定表，表头是 `ID | Date | Decision`，最新的决定写在最上面；不设 Status 和 Supersedes 两列。可以另加的一列，见 SPEC-STANDARD.md 的 [Decision history](SPEC-STANDARD.md#decision-history-must)（[ARD-AX](../../../decision-history/spec-driven-development-decision-history.md#ard-ax)）。

**Change Log。** 每篇文档的最后一节，只往末尾追加，见 SPEC-STANDARD.md 的 [Name collisions, merging, Change Log, plans](SPEC-STANDARD.md#name-collisions-merging-change-log-plans-must)。

**版本号。** 一篇文档一个号，就是 Change Log 最后一行的号，写三段（parent PRD 的 PRD-AA，[ARD-DN](../../../decision-history/spec-driven-development-decision-history.md#ard-dn)）。升哪一段看改动的性质：要求变了、只增加、还是意思不变。例如删掉一条需求升第一段，新增一条升第二段，改错字升第三段；还没定稿时怎么升，见 SPEC-STANDARD.md 的 [Name collisions, merging, Change Log, plans](SPEC-STANDARD.md#name-collisions-merging-change-log-plans-must)。该升哪一段，脚本判断不了，由写的人判断，spec-review 复查。parent PRD 的 frontmatter 里的 `version` 是另一个号，每次 build 自动加 1（[ARD-CK](../../../decision-history/spec-driven-development-decision-history.md#ard-ck)）。

**受保护的段落。** 夹在 `<!-- PROTECTED -->` 和 `<!-- END PROTECTED -->` 两行注释之间的文字，任何工具都不能改，见 SPEC-STANDARD.md 的 [Edits to existing prose](SPEC-STANDARD.md#edits-to-existing-prose-must)。

#### DSGN-F — 编号，以及怎么改已有正文

**编号。** 需要被引用的条目都用「前缀加字母」编号，例如需求 `PRD-A`、design 的规则小节 `DSGN-AA`、决定 `ARD-B`、测试用例 `TST-C`。编号只用字母，`PRD-1` 这样的数字编号不行。编号在同一个 feature 的同一种文档里唯一；引用别的 feature 的编号要带上它的名字，例如 `skill-factory/ARD-R`。各类文档的前缀和字母的顺序，见 SPEC-STANDARD.md 的 [IDs](SPEC-STANDARD.md#ids-must)。研究类题目的前缀见 SPEC-STANDARD.md 的 [Research topics](SPEC-STANDARD.md#research-topics-must-ard-cm-ard-co) 和 research-standard design 的 [DSGN-E](../../research-standard/design/research-standard-design.md#dsgn-e--编号规则)。几条规则的来由：

- 编号一旦写进文档就不变，用过的也不再给别的条目用。只有避不开时才改，例如修正不合规的编号，并且记一条 ARD；这时留新旧编号对照表和旧锚点，旧链接才不会失效（[ARD-AP](../../../decision-history/spec-driven-development-decision-history.md#ard-ap)）。
- 没有编号、被别处引用的一段话用 `REF` 编号。它在整个 `docs/features/` 里唯一，所以引用时不带 feature（ARD-EF）。
- parent 的整体设计（HLD）里讲架构的章节不需要编号，只有可以被引用的规则小节才要（[ARD-AC](../../../decision-history/spec-driven-development-decision-history.md#ard-ac)）。

**改已有正文。** 正文只写现行规则：一句话不再成立，就直接改写，并链到改变它的 ARD，不用删除线留着旧句；旧版本从 git 历史里找。删除线只用在 decision-history 和研究类题目的两种文件里，见 SPEC-STANDARD.md 的 [Edits to existing prose](SPEC-STANDARD.md#edits-to-existing-prose-must)（[ARD-BM](../../../decision-history/spec-driven-development-decision-history.md#ard-bm)、[ARD-AS](../../../decision-history/spec-driven-development-decision-history.md#ard-as)）。由 spec-write 执行。

AI 每次改动的大小上限不归本篇管，见 parent design 的 [DSGN-A](../../../design/spec-driven-development-design.md#dsgn-a)。

---

### DSGN-G — 冲突时以谁为准

不设一个「全局唯一的真相来源」，而是按关注点分：每类事实认一份文档为准。两份文档不一致时，按「发现、报告、问人」处理：不悄悄改掉其中一份，也不默认 design 一定比代码对。

哪一类事实以哪份文件为准，见 SPEC-STANDARD.md 的 [Conflicts](SPEC-STANDARD.md#conflicts-must) 的表。例如数据库结构以 migration 或 schema 文件为准。

design 管「想要怎样」，写到 [DSGN-H](#dsgn-h--design-写什么不写什么) 那一层；代码管「现在怎样」和内部结构。已有机器可读的接口定义或 schema 文件时怎么写，见 [DSGN-H](#dsgn-h--design-写什么不写什么) 的「已有定义文件时」；也可以从那份文件自动生成。测试是验证手段，不能代替需求。文档变成 `final` 后只做维护性修改；人同意的例外除外（parent 的 ARD-ED）。

---

### DSGN-H — design 写什么、不写什么

design 写系统的行为、约定、约束和边界，写到不读代码也能看懂这个设计为止，再细的留给代码（parent PRD 的 PRD-AH，[ARD-EG](../../../decision-history/spec-driven-development-decision-history.md#ard-eg)）。例如接口和数据模型可以写，伪代码不写。可以写哪六样、什么不写、怎么判断、管哪几种文档，见 SPEC-STANDARD.md 的 [第 2 章](SPEC-STANDARD.md#chapter-2--what-to-write-what-to-skip-how-to-say-it)。

**已有定义文件时。** 仓库里已经有机器可读的接口定义或 schema 文件时（例如 OpenAPI 文件、migration），每个字段的完整定义以那份文件为准（[DSGN-G](#dsgn-g--冲突时以谁为准)）；design 仍然写到上面这一层，链到那份文件，不整份抄。

**写了就跟着改。** design 里写了的名字是设计的一部分。它改了，design 在同一个 PR 里改（parent PRD 的 PRD-R）。

**AI 读文档的顺序：** 全局规则、领域 design、架构、接口约定、例子和测试、代码。如果回答一个很窄的问题也要读完整篇 design，说明 design 的边界划得不对，应该重新拆分。

行数和拆分见 [DSGN-B](#dsgn-b--文档类型目录文件名行数上限拆分)，编号见 [DSGN-F](#dsgn-f--编号以及怎么改已有正文)。

---

### DSGN-I — 内容的四个优先级

内容分四级：L1 是决定性内容，例如行为、约束和不在范围内的事项；L2 是理由；L3 是放弃的方案；L4 是参考资料，例如摘抄和原始输出。文档需要变短时，按 L4、L3、L2 的顺序删减或压缩，L1 永远不删（[ARD-H](../../../decision-history/spec-driven-development-decision-history.md#ard-h)）。每一级包括什么，见 SPEC-STANDARD.md 的 [Levels of content](SPEC-STANDARD.md#levels-of-content-must-ard-h)。删减后仍然超过上限，就拆分篇，见 [DSGN-B](#dsgn-b--文档类型目录文件名行数上限拆分)。做完的条目和它的标记不在删减之列，见 [DSGN-E](#dsgn-e--格式) 的「做完的留在正文」。

---

### DSGN-J — decision-history 怎么写

**它是什么。** decision-history 是所有决定的索引加正文：Decision Log 一行一条，Evidence Appendix 每条一节（格式见 [DSGN-E](#dsgn-e--格式)）。它不是 PRD 或 design 的摘要。

**怎么写。** 每条决定在 Evidence Appendix 里都有一节，标题里的编号和表里那一行相同；里面写原因，考虑过别的做法的，写出放弃了哪些、为什么。新说法用新编号，写在 Log 最上面。Log 的写法和怎么拆分篇，见 SPEC-STANDARD.md 的 [Decision history](SPEC-STANDARD.md#decision-history-must)。被推翻的旧行只划掉，不删；旧决定的大部分不再成立时划掉整行，并在新决定里重述仍然有效的部分，例如 [ARD-CH](../../../decision-history/spec-driven-development-decision-history.md#ard-ch)；只改一两句时不划掉，在旧决定的附录加一行（[ARD-CR](../../../decision-history/spec-driven-development-decision-history.md#ard-cr)）。

**决定之间的依赖。** 新决定写明它靠哪几条决定才成立，例如 `**Depends on:** ARD-X, ARD-Y`；被依赖的决定变了，检查脚本 `decision_deps` 点名依赖它的每一条，由人选保留、改或作废（parent PRD 的 PRD-AB，[ARD-DO](../../../decision-history/spec-driven-development-decision-history.md#ard-do)）。全部只是提醒，不挡住提交。跟着这次改动一起新写的决定不点名，因为写的时候已经知道改了什么。写法见 SPEC-STANDARD.md 的 [Decision history](SPEC-STANDARD.md#decision-history-must) 里以 Dependencies 开头的一段。

**复议。** 复议，就是 AI 认为一条已经带理由定下的事定错了，请人再定一次（parent PRD 的 PRD-AF，[ARD-EC](../../../decision-history/spec-driven-development-decision-history.md#ard-ec)）。AI 要写出哪里错了和证据；只是想换一种做法，不算。人答保留的，在那条决定的附录加一行 `**Challenged.**`；以后同一个理由不再提，有新证据才可以再提。答改的，写一条新决定。写法见 SPEC-STANDARD.md 的 [Decision history](SPEC-STANDARD.md#decision-history-must) 里以 Challenge 开头的一段。

**什么时候加一条。** 规则的出处是 [parent design 的 DSGN-B](../../../design/spec-driven-development-design.md#dsgn-b)，`SPEC-STANDARD.md` 重复它；要改就先改那里。另外，改名、撞名这类流程要求记录的事（DSGN-K）也要加一条。

---

### DSGN-K — 名字撞车时怎么处理

新建 feature 或文件时，先和已有的名字比一比。例如 `auth` 和 `auth-service` 就算撞车，因为一个名字的词都在另一个里。处理看情况：属于同一块业务的，合并成一个 feature；业务不同但容易混淆的，两边都改名，并记进 decision-history；同一个 feature 里的两个文件撞名，给分篇换一个更准确的名词，或者给 feature 改名。什么算撞车，完整的条件见 SPEC-STANDARD.md 的 [Name collisions, merging, Change Log, plans](SPEC-STANDARD.md#name-collisions-merging-change-log-plans-must)。改名本身就是一个决定：要更新所有指向它的链接，不能悄悄改。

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

`SPEC-STANDARD.md` 里，标题写了 MUST 的一节，每条都是门槛；标题没写 MUST 的章节里，带 MUST 标记的那一行也是，例如第 3 章的「结论要有依据，查不到写 `UNKNOWN`」。做不到就算失败；标了 NICE 的除外。NICE 做不到只提醒，清单见 SPEC-STANDARD.md 的 [NICE rules](SPEC-STANDARD.md#nice-rules-reminders-not-failures--ard-bn)（[ARD-BN](../../../decision-history/spec-driven-development-decision-history.md#ard-bn)）。MUST 逐条收进 `must_registry.yaml`，由 parent test-plan 的 TST-A 检查有没有漏。

### DSGN-O — report 怎么写

`report` 讲一件已经发生的事的起因、经过和结果，例如一次线上问题的调查（[ARD-CU](../../../decision-history/spec-driven-development-decision-history.md#ard-cu)）。
一件事一个报告文件，一个文件就完整。它默认只留本地，用户明说要提交的那一份才提交。文件名、怎么提交、怎么看本地那一份的网页，见 SPEC-STANDARD.md 的 [Path & filename](SPEC-STANDARD.md#path--filename-must)。
它和研究类的 `synthesis` 不同：`synthesis` 回答一个课题的研究问题，要和 proposal、judgment-log 配套。
`report` 有自己的一套必需章节，例如 Summary（问题、影响和结论）、Timeline（事情的经过，放一张时序图）和 Unknowns（没能确定的事）。有哪几节、各写什么，见 SPEC-STANDARD.md 的 [Required sections](SPEC-STANDARD.md#required-sections-must) 的表和最后一段；值班（on-call）的问题怎么放，见 SPEC-STANDARD.md 的 [Committed types](SPEC-STANDARD.md#committed-types)。
Timeline 的图用 Mermaid 画：实线表示查到的，虚线表示推断的。用户定的方向是所有文档的图尽量都用 Mermaid（ARD-CU）；`report` 先照做，已有的 SVG 图怎么迁见 QUES-E。
建议行数和上限是 agent 定的，见 QUES-F。

### DSGN-P — 写固定格式的脚本

来源：parent PRD 的 [PRD-AJ](../../../prd/spec-driven-development-prd.md)，决定是 [ARD-EM](../../../decision-history/spec-driven-development-decision-history.md#ard-em)。

`tools/spec.py` 写 spec 里格式固定的部分：文件、编号、链接、版本号、状态标记和决定。写成什么样，由 [SPEC-STANDARD.md](SPEC-STANDARD.md) 规定；那里的格式改了，脚本在同一个 PR 里跟着改。
脚本的用法写在本篇，不写在某个 skill 的契约里，因为几个 skill 都要写这些格式，而格式就是本篇定的。
检查格式的是另一组脚本，见 spec-checks 的 [DSGN-C](../../spec-checks/design/spec-checks-design-rules.md#dsgn-c--spec-检查器)。

**怎么调用。** 在要写的那个仓库里运行 `python3 ${CLAUDE_PLUGIN_ROOT}/tools/spec.py <命令>`。它处理当前目录所在的仓库，不是脚本自己所在的仓库。它需要 Python 3 和 git，不需要 `gh`、`ww` 或 PyYAML。

| 命令 | 做什么 |
|---|---|
| `new <feature> <类型> [--part <名词>] [--topic <名字>] [--dry-run] [--clash-accepted]` | 按模板建一篇文档，没填的地方写 `UNKNOWN`；仓库有 `docs/INDEX.md` 时一起更新。建分篇时，打印要放进入口文件的链接。名字和已有的太像就拒绝，用户说两个都要时才加 `--clash-accepted`。`--topic` 是 `report` 文件名里的名字；`--dry-run` 只打印路径 |
| `new <feature> sort-table` | 建 spec-ingest 的分拣表（把材料拆成一条一条，每条标好该写进哪种文档的哪个 feature） |
| `new <feature> review --topic <名字> [--full]` | 建 spec-review 的报告。parent feature 和 skill 的契约用完整审查的格式，其他的用快速的；`--full` 表示用户要完整审查 |
| `index [--check]` | 更新 `docs/INDEX.md`，没有这个文件就新建（[DSGN-D](#dsgn-d--index-和-book)）。`--check` 只列出差别，不写文件 |
| `id <feature> <前缀>` | 打印下一个从没用过的编号。现在的文件、git 历史、本地分支和已经取回的远程分支都算 |
| `cite <来源文件> <编号>` | 打印可以直接粘贴进来源文件的链接。别的 feature 的编号写成 `<feature>/<编号>` |
| `cite <来源文件> <文件>:<行号>` | 同上，用于没有编号的一段话。它先给那一段加一个 `REF` 编号，并提醒那一篇的 Change Log 要加一行 |
| `log <文件> --major、--minor 或 --patch "<改了什么>" [--exception]` | 加一行 Change Log，版本号由脚本算，没有 Version 列就补上。`--exception` 表示这次改动超过上限，而且用户同意过 |
| `mark <文件> <编号> <状态> [文字]` | 写任务的状态、用例的结果、问题的答案，或者一条决定的复核和复议，日期自动填。问题写成已定时，Blocking 同时改成 `no` |
| `decide <feature> --title … --reason … --rejected … --depends-on … [--supersedes 或 --changes <旧决定>]` | 取下一个编号，写表里的一行和附录的一条。`--supersedes` 划掉旧决定并链到新的；`--changes` 在旧决定末尾加一行「后来的修改」，新决定里「改了哪一句」写成 `UNKNOWN`，要接着补上。最后列出要请用户复核的决定，和还链到旧决定的地方 |

`mark` 认的状态如下。状态里有空格时加引号，例如 `mark <文件> IMPL-A "in progress" <还剩什么>`。

| 条目 | 状态和后面的文字 |
|---|---|
| 任务 `IMPL-*` | `todo`；`in progress [还剩什么]`；`done <提交或 PR>`；`dropped <ARD>` |
| 用例 `TST-*` | `not run [为什么]`；`pass [说明]`；`fail <原因>`；`n/a <原因>` |
| 问题 `QUES-*` | `decided <答案>` |
| 决定 `ARD-*` | 复核：`keep`、`change` 或 `drop`，后面写变了的那条决定和用户的原因。复议：`challenged "<被指出的错误>" "<用户保留它的原因>"`，两段都加引号 |

原来的中文标签保留，新写的值用英文。`decide` 在附录里写的标签也是英文（`**Reason.**`、`**Rejected.**`、`**Depends on:**`）。

**它不决定的事。** feature 叫什么名字、要不要记一条决定、原因和放弃的方案是什么、这次改动算哪一种，都由人或模型给出。缺了就拒绝，不代填。

**直接拒绝、文件不动的情况。** 除了上面说的，还有这几种：

- 名字不是一个 feature 的名字，例如空的、含 `*` 或 `..`。
- feature 的目录还不存在：名字要先由用户确认。例外是分拣表，它先放在 `docs/state/` 下。
- 文档里有普通换行以外的换行符，例如 Windows 的换行。写回去会改动整个文件，所以先由人换掉。
- Open Questions 的表不是标准的五列。
- `--depends-on` 写了已经划掉的决定。
- `cite` 指的那一段自己有编号，或者在 `raw/` 下面。

**退出码。** 0 是做完了，或者没有要做的；1 是拒绝，并说明原因和怎么修，`index --check` 发现差别时也是 1；2 是命令写错了。

**限制。**

- 交给 `log`、`mark` 和 `decide` 的文字，一次合起来最多 10 行、200 字符，和手工改一样（parent design 的 [DSGN-A](../../../design/spec-driven-development-design.md#dsgn-a)）。原因长时先写短句，再用 Edit 分几次补。
- 没有取回到本机的分支，`id` 看不到，所以两个分支仍可能取到同一个编号。
- `mark` 换掉整个旧标记，并把旧的打印出来；决定的复核和复议不换旧的，在那一条末尾加一行。它不检查测试是不是真的跑过，也不检查提交存不存在。
- 分拣表和审查报告不提交。git 没有忽略它们时，脚本在本机的 `.git/info/exclude` 里加两行，不改 `.gitignore`。
- walter-worker 的 dashboard 会数到这里写的标记，因为它直接读文件。但它不会因此知道会话在做哪个 feature：那是从 Edit 和 Write 工具、提交和 `AGENTS.local.md`（旧名字 `CLAUDE.local.md`）得知的。这一点是读代码得出的，没有在运行着的 dashboard 上试。

**为什么 INDEX 只更新、不重建。** 有的仓库按书的顺序手工排过 INDEX，还写了说明，重建会把这些冲掉。代价是手写的标题会换成文档的一级标题，所以一个仓库第一次运行 `index` 时，单独做成一个提交。

## Testing Decisions

测试见 parent 的 [test-plan](../../../test-plan/spec-driven-development-test-plan.md)。`SPEC-STANDARD.md` 所有的 MUST，由 parent test-plan 的 TST-A 扫描收进 `must_registry.yaml`：格式类的由 Python 脚本判断，其余由判分模型判断。

## Out of Scope

- 写 spec 的阶段怎么安排，见 pipeline design。
- 一次性把所有旧文档迁移到新标准（[ARD-CK](../../../decision-history/spec-driven-development-decision-history.md#ard-ck)，重述 ARD-AF）。不合规的旧文档只报告，逐步改到合规即可。
- 把决定之间的依赖画成决策树图。这是以后的一步，要用的数据就是 DSGN-J 的依赖行。
- 检查规则在 CI 或 skill 里具体怎么实现（拆几个文件、写什么 prompt、用什么 hook）。
- 把「自动发现文档和代码不一致」做成产品。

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
| 标准和检查脚本慢慢对不上 | 出处比对脚本 `registry_provenance` 检查 `SPEC-STANDARD.md` 里每个标了 MUST 的小节都有规则进了 MUST 清单（Sub-problem ownership 一节除外，它的出处是 pipeline design）；`build_spec_skills.py --check` 检查 skill 里的那一份和它一样 |
| 检查脚本有漏洞，不合规的文档也能通过 | 每个检查都配有必须报错的反例（parent test-plan 的 TST-B）；发现漏洞，在 parent impl-plan 里新开一个任务 |

## Open Questions

本表是 document-standard 这个 feature 唯一的未决问题清单（[ARD-AO](../../../decision-history/spec-driven-development-decision-history.md#ard-ao)）。

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 所有工具是否都支持 sub-feature 目录和 sub-feature 下的 `raw/` | 已定（agent 按用户 2026-12-25「别再问我了」定）：本仓库的工具都支持：`tools/run_sdd_mechanical.sh` 每次都在带 sub-feature 的真实目录上跑并通过。仓库以外的工具没有核实，是 UNKNOWN | AI 查完人决定 | no |
| QUES-B | 行数上限要不要按 feature 的规模分档 | 已定（agent 按用户 2026-12-25「别再问我了」定）：不分档，太长就拆篇 | 人决定 | no |
| QUES-C | 行数上限的具体数字（800、1,000、600，见 `SPEC-STANDARD.md` 的 [Size](SPEC-STANDARD.md#size-must)）是否合适 | 已定（agent 按用户 2026-12-25「别再问我了」定）：沿用现值 | 人决定 | no |
| QUES-D | `raw/` 的六个子目录够不够用 | 已定（agent 按用户 2026-12-25「别再问我了」定）：够用，不加 | 人决定 | no |
| QUES-E | 图（Mermaid）在 reader 里怎么渲染，要不要统一 | 用户 2026-12-12：尽量都用 Mermaid，HTML 和 artifact 都要能渲染。方向已定，`report` 先照做；2026-12-25 起 design 的 `## Flow` 一节也用 Mermaid 流程图（ARD-DH、ARD-DI）。没定的是：已有的 SVG 图要不要转、什么时候转，“只能用静态 SVG”那条规则的文字何时改 | 人决定 | no |
| QUES-F | `report` 的建议行数和上限是多少（DSGN-O）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：建议 100 到 400 行，上限 800 行，照现状 | 人决定 | no |
| QUES-G | `report` 默认只留本地，具体怎么做到：忽略规则怎么写，网站怎么跳过，明说要提交的那一份怎么提交（DSGN-O）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：照现状，2026-12-14 已做 | AI 查完人决定 | no |
| QUES-H | `report` 的章节要不要按常见的事故复盘写法调整，比如单列 Impact、给 Prevention 加负责人（DSGN-O）？ | 推迟：等用户的报告样例到了再定（spec-review 2026-12-12）。留着：要用户的报告样例 | 人决定 | no |
| QUES-I | 流程图代码不计入行数上限（ARD-DH）以后，一篇文档里的流程图行数要不要另设上限？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不另设上限；图太大时按步骤拆成几张 | 人决定 | no |
| QUES-J | 每次改动不超过 10 行、200 字符的上限（parent DSGN-A），对流程图代码也适用吗？加一步常常要改几行，一行可能超过 200 字符 | 已定（agent 按用户 2026-12-25「别再问我了」定）：流程图代码不受这个上限管，改一张流程图算一次改动；parent DSGN-A、`SPEC-STANDARD.md` 和 spec-write 已写明 | 人决定 | no |
| QUES-K | DSGN-D 说 `docs/book/` 是一层短摘要，但现在没有这一层，只有 `docs/book/html/` 下的网页。这层摘要还要不要？ | 没定。`SPEC-STANDARD.md` 没有写这一层（ARD-EL） | 人决定 | no |
| QUES-L | `SPEC-STANDARD.md` 说 `auth` 和 `auth-service` 算撞名，检查脚本 `collision` 却放过「一个名字后面再加一段」的名字。改规则还是改脚本？ | 没定。先照规则由人看 | 人决定 | no |

## Reversibility

- 必需章节可以撤回：同时改 `SPEC-STANDARD.md` 和 `sections.py` 两处，再运行 build，旧文档补上章节即可，没有数据要迁移。
- 给必需章节改名属于新规则：旧文档还用旧名字，检查必需章节的脚本 `sections.py` 会报错，所以要同一批修改所有文档。
- MUST 和 NICE 的划分可以调整：改 `SPEC-STANDARD.md` 和 ARD-BN，再同步检查脚本。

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
| 0.14.1 | 2026-12-27 | 按 parent 的 ARD-EK 删减，规则没有变：Solution、Implementation Decisions、DSGN-C、DSGN-G 和 Testing Decisions 里本篇或 decision-history 已经写过的话去掉，或改成引用；DSGN-B 去掉检查脚本逐行认流程图的说法，留下怎样的流程图不计入行数；整节去掉 Further Notes（2026-11-07 那批规则挪到哪里的记录，和一个已经不成立的旧目录例子）。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.15.0 | 2026-12-28 | 规则的准确说法改为只写在同目录的 `SPEC-STANDARD.md`，skill 里的那一份由脚本复制（parent 的 ARD-EL）。DSGN-B 到 DSGN-O 里的条件、取值和对照表换成指向它的链接，编号、标题、来源、理由和解释用的表留着；原来只写在本篇的规则先补进了 `SPEC-STANDARD.md`。DSGN-D 的「一起推送」订正为「一起提交」（ARD-CF）。新增 QUES-K、QUES-L。对照审查后，补回漏掉的条件（例如没写 feature 名的编号指本篇所在的 feature），各条加上例子；发现检查脚本的漏洞改为新开任务，因为 IMPL-P 已经做完。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.16.0 | 2026-12-28 | 新增 DSGN-P：`tools/spec.py` 的命令、状态的写法、退出码和限制（parent 的 PRD-AJ、ARD-EM）。DSGN-D：INDEX 由 `spec.py index` 更新，不是整个重新生成。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.16.1 | 2026-12-28 | 改掉读起来别扭或指代不清的句子，意思没有变 |
| 0.17.0 | 2026-12-28 | `SPEC-STANDARD.md` 的 Research topics 一节成为研究类规则唯一的出处，补上原来只在 research-standard design 里的规则，13 条进 MUST 清单；本篇指向它的几处跟着改（ARD-EL、IMPL-BP）。那一节另外写明：判断的另外四个标签可以用短的说法；还没有 `VER-*` 时，Verification Log（verification 文档里放验证结果的一节）写一句说明；`MON-*` 的三行不写成列表；哪些格式不作规定。有一次修改超过上限（ARD-ED）：依据是用户 2026-12-27 要求标准只留一份，这一次修改没有单独问过用户 |
| 0.17.1 | 2026-12-28 | 解释 TST-V 报出来的词，意思没有变 |
| 0.18.0 | 2026-12-28 | 项目的文件改用新名字 `AGENTS.local.md` 和 `AGENTS.md`（skill-factory 的 DSGN-BV、issue #138） |
