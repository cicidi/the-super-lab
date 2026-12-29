---
feature: spec-driven-development
type: design
state: draft
final_date: 2026-10-30
health: active
owner: cicidi
last_verified: 2026-11-24
---

# Spec-Driven Development — 整体设计

这是 SDD 的整体设计（也叫 HLD，high-level design，只讲整体结构，不讲细节）。需求写在 [PRD](../prd/spec-driven-development-prd.md)。细节写在哪一篇，见下面的[目录结构](#目录结构)。

本文第一次出现的缩写和术语，都在文末的[附录：术语表](#glossary)里解释。

## Problem Statement

要解决的问题见 PRD 的 [Problem Statement](../prd/spec-driven-development-prd.md#problem-statement)，本文不重复。

## Solution

用五篇文档加三个 skill 来解决：

- **五篇文档**：PRD 说清楚问题，decision-history 记下方向，design 写技术方案，这三篇反复打磨。稳定之后，impl-plan 和 test-plan 各自从 design 总结出来，两篇互不依赖。
- **三个 skill**：spec-write 负责写和改文档，spec-review 负责检查文档、给出修改建议，wayfinder 负责进度记录（[ARD-AJ](../decision-history/spec-driven-development-decision-history.md#ard-aj)、[ARD-CH](../decision-history/spec-driven-development-decision-history.md#ard-ch)）。

## Design

文档之间的关系如下。上半部分是三篇文档互相打磨的循环，下半部分是从 design 写出的两篇：

![SDD 文档循环与下游](spec-driven-development-design-fig-artifact-loop.svg)

每个阶段具体怎么走，见 [pipeline design](../features/pipeline/design/pipeline-design.md)。

### 目录结构

所有文档放在 `docs/features/` 下面。parent 和 peer feature 各占一个目录；sub-feature 放在它所属的 feature 的 `features/` 下面，例如 `docs/features/spec-driven-development/features/pipeline/`。

**peer 还是 sub-feature：** 一项工作如果可以单独写 PRD、单独交付，就放在 `docs/features/` 下面做 peer feature，不要放进 `spec-driven-development/features/` 里面。

| Feature | 类型 | 写什么 | 详细设计 |
|---|---|---|---|
| spec-driven-development | parent | 总体需求、整体设计、决定记录、impl-plan、test-plan | 本文与 [PRD](../prd/spec-driven-development-prd.md) |
| spec-driven-development 的分篇 | parent | 几个 SDD skill 怎么分工 | [skill 契约](spec-driven-development-design-skill-contracts.md) |
| skill-factory | peer | 生产和管理 skill | `docs/features/skill-factory/design/` |
| skill-factory 下的 spec-write、spec-review | skill-factory 的 sub-feature | spec-write 和 spec-review 各自的输入、输出和流程 | [spec-write design](../../skill-factory/features/spec-write/design/spec-write-design.md)、[spec-review design](../../skill-factory/features/spec-review/design/spec-review-design.md) |
| pipeline | sub-feature | 写 spec 分几个阶段、每个阶段用哪个 skill | [pipeline design](../features/pipeline/design/pipeline-design.md) |
| document-standard | sub-feature | 文档放哪、叫什么、写哪些章节、编号怎么起 | [document-standard design](../features/document-standard/design/document-standard-design.md) |
| document-standard 的分篇 | sub-feature | 给人读的 HTML 页面 | [reader design](../features/document-standard/design/document-standard-design-spec-reader-html.md) |
| research-standard | sub-feature | 研究类题目的文档标准 | [research-standard design](../features/research-standard/design/research-standard-design.md) |
| spec-cleanup | sub-feature | 定期清理没人引用的旧调研和原始材料 | [spec-cleanup design](../features/spec-cleanup/design/spec-cleanup-design.md) |
| spec-checks | sub-feature | 检查脚本、提交和推送前的闸门、评测工具、git 钩子和 CI | [spec-checks design](../features/spec-checks/design/spec-checks-design.md) |

### 子问题归属

PRD-L 要求每个子问题写明由谁处理。本 feature 的子问题如下：

| 子问题 | 归属 | 依据 |
|---|---|---|
| 已有的不合规文档要不要迁移 | 人决定 | [ARD-CK](../decision-history/spec-driven-development-decision-history.md#ard-ck)（重述 ARD-AF） |
| wayfinder-import 是不是 sub-feature | 人决定 | [ARD-T](../decision-history/spec-driven-development-decision-history.md#ard-t) |
| 跑分结果和报告要不要提交 | AI 查完人决定 | [ARD-CJ](../decision-history/spec-driven-development-decision-history.md#ard-cj) |
| 四个非软件例子要不要建 gold | 人决定 | [ARD-CJ](../decision-history/spec-driven-development-decision-history.md#ard-cj) |
| 用哪个案例来打分 | 人决定 | [ARD-BL](../decision-history/spec-driven-development-decision-history.md#ard-bl) |
| 哪些规则是 MUST、哪些是 NICE | AI 查完人决定 | [ARD-BN](../decision-history/spec-driven-development-decision-history.md#ard-bn) |

还没决定的问题见 [Open Questions](#open-questions)。

## Implementation Decisions

<a id="4-ai-文档编辑约束sdd-全-pipeline"></a><a id="dsgn-a"></a>

### DSGN-A — AI 每次改文档的上限

来源：PRD-C。

适用于 AI 对 `docs/` 下 markdown 文档的每一次修改：

| 规则 | 说明 |
|---|---|
| 单次上限 | 两条都要满足：不超过 10 行，并且不超过 200 字符；只管修改已有文件，新建文件不算（[ARD-CE](../decision-history/spec-driven-development-decision-history.md#ard-ce)）。Mermaid 流程图代码不受这个上限管，改一张图算一次改动（document-standard 的 QUES-J） |
| 超出时 | 拆成多次改。AI 认为需要一次大改时（例如拆开反而看不清）申请例外：说明改哪里、大约多少行、为什么不拆；人同意后一次改完，在被改文档 Change Log 的那一行写明是例外（ARD-ED） |
| 和文档标准的关系 | 行数上限、路径、frontmatter 见 document-standard 的 [DSGN-B](../features/document-standard/design/document-standard-design.md#dsgn-b--文档类型目录文件名行数上限拆分) 和 [DSGN-E](../features/document-standard/design/document-standard-design.md#dsgn-e--格式) |
| 怎么验证 | 测试无法检查单次改动的大小，所以这一条不作为 test-plan 的通过条件（PRD-I） |

这条规则写在 spec-write 的正文里，靠 skill 执行，不靠测试。

<a id="5-decision-history--何时写agent-写-spec-时注意"></a><a id="dsgn-b"></a>

### DSGN-B — 什么时候写 decision-history

decision-history 只记已经对外生效、或者已经逼着现实改变的方向。它不是 design 写作过程中的思考日记。

| 应该记 | 不应该记 |
|---|---|
| 别人做的决定（评审、结对、利益相关方的意见），团队需要看到 | 还只在自己脑子里、没写进 design、也没改代码的试探 |
| 自己的重大转向，并且已经改了、或者必须改已有代码（接口、路径、改名、改变以哪一方为准、不兼容的行为变化） | 「想过又改主意」的每一步；design 里改一句话就能说清的事 |
| 流程要求记录的改名、撞名、推翻旧决定（见 document-standard 的 [DSGN-J](../features/document-standard/design/document-standard-design.md#dsgn-j--decision-history-怎么写)、[DSGN-K](../features/document-standard/design/document-standard-design.md#dsgn-k--名字撞车时怎么处理)） | 只是补充 design 正文、还没定下来的理由 |

没提交的草稿和 `raw/design/` 不能代替 decision-history。要把草稿里的结论正式写进文档时，按上表判断要不要记。AI 补写 feature spec 时，默认不自动往 decision-history 里加条目；拿不准就问人。

<a id="6-agent-规范落地claudemd-skill"></a><a id="dsgn-c"></a><a id="dsgn-c--规范要同时写进-claudemd-和-skill"></a>

### DSGN-C — 规范要同时写进 AGENTS.md 和 skill

DSGN-A（改动上限）、DSGN-B（什么时候记决定）以及各篇文档的职责，要让 AI 在任何会话里都记得，不能只写在本仓库的 skill 正文里（PRD-H：复用已有的机制）。

| 渠道 | 作用 |
|---|---|
| `~/.claude/CLAUDE.md`，以及项目里的 `AGENTS.md`、`AGENTS.local.md` | 跨会话、跨 feature 的默认 AI 行为 |
| spec-write、spec-review、wayfinder 三个 skill | 具体任务的操作步骤；规则来自三份标准文件 |

项目里写哪个文件：有 `AGENTS.local.md` 就写它，没有就写 `AGENTS.md`，两个都没有就问用户要不要新建（[ARD-CG](../decision-history/spec-driven-development-decision-history.md#ard-cg)）。记录当前 feature 是哪个时例外：一律写在 `AGENTS.local.md`，没有就新建（ARD-DB）。没有迁移的项目里两个文件用旧名字，见 skill-factory 的 [DSGN-BV](../../skill-factory/design/skill-factory-design.md)。

实现 SDD 或文档标准时，计划里必须同时包含 skill 的修改和 CLAUDE 层的条目，两边写的是同一套规范。规则的细节写在 sub-feature 的 design 里，本文只定「两个渠道都要写」这条原则。

## Testing Decisions

<a id="7-deliverable-与测试"></a><a id="dsgn-d"></a>

### DSGN-D — 交付物和测试放在哪

来源：PRD-B（用一组 skill 引导 AI 写 spec）、PRD-P（交付物是三个 skill）。

| 项 | 约定 |
|---|---|
| 交付物 | spec-write、spec-review 和 wayfinder（[ARD-CH](../decision-history/spec-driven-development-decision-history.md#ard-ch)） |
| spec-write、spec-review 读的标准文件 | `skills/spec-organize/SPEC-STANDARD.md`、`skills/spec-html-standard/SPEC-PRESENTATION.md` 和 `skills/spec-html-standard/SPEC-HTML-STANDARD.md`（[ARD-AJ](../decision-history/spec-driven-development-decision-history.md#ard-aj)、[ARD-CH](../decision-history/spec-driven-development-decision-history.md#ard-ch)）；第一份是脚本从 spec 复制的（[ARD-EL](../decision-history/spec-driven-development-decision-history.md#ard-el)） |
| 测试放在哪 | 每个 skill 的测试放在 `skills/<skill>/tests/`；跨 skill 的检查器、gold、报告放在 `skills/spec-organize/tests/`（[ARD-Q](../decision-history/spec-driven-development-decision-history.md#ard-q)） |
| 脚本和 git 钩子 | 在 `tools/` 下，随 plugin 安装；在哪个仓库里运行，就检查、生成哪个仓库的文档（[ARD-DU](../decision-history/spec-driven-development-decision-history.md#ard-du)）。检查、建站和钩子见 [spec-checks design](../features/spec-checks/design/spec-checks-design.md)；写文件、编号、版本号和状态的 `spec.py` 见 document-standard 的 [DSGN-P](../features/document-standard/design/document-standard-design.md#dsgn-p--写固定格式的脚本)；认领、开工单和交接的 `sdd_tracker.py` 见 [spec-ticket design](../../skill-factory/features/spec-ticket/design/spec-ticket-design.md) 的 DSGN-P（PRD-AJ，[ARD-EM](../decision-history/spec-driven-development-decision-history.md#ard-em)） |
| 打分用的 gold | iPhone 购买案例 `skills/spec-organize/tests/gold/v1/`；本套 spec 是写法样板，由 spec-review 审查，不用来打分（[ARD-BL](../decision-history/spec-driven-development-decision-history.md#ard-bl)） |
| test-plan | parent 一份：[test-plan](../test-plan/spec-driven-development-test-plan.md)。sub-feature 一般不另写；spec-cleanup 有自己的脚本，所以有自己的 impl-plan 和 test-plan（ARD-CW）；spec-checks 是整个目录移进来的，也带着自己的 impl-plan 和 test-plan（[ARD-DL](../decision-history/spec-driven-development-decision-history.md#ard-dl)） |
| reader HTML | `docs/book/html/` 下，目录结构和 `docs/features/` 一样（[ARD-BF](../decision-history/spec-driven-development-decision-history.md#ard-bf)）；规范见 [reader design](../features/document-standard/design/document-standard-design-spec-reader-html.md) |

## Out of Scope

不在范围内的事项见 [PRD 的 Out of Scope](../prd/spec-driven-development-prd.md#out-of-scope)，本文不重复。

## Further Notes

<a id="8-parent-vs-sub-feature--review-齐备度"></a><a id="dsgn-e"></a>

### DSGN-E — parent 和 sub-feature 的文档齐备要求

- **parent**（`docs/features/spec-driven-development/` 这一层，不含 `features/` 下的 sub-feature）：spec-review 要确认五篇都在：prd、design、decision-history、impl-plan、test-plan。how-to 可选。缺任何一篇，记为严重度 3 及以上的问题（MUST）。
- **sub-feature**（`features/<sub>/`）：不要求五篇都有，可以只有 design。review 只检查已有的文档，不能因为缺了没计划写的类型而判失败。
- **研究类 feature**：齐备要求见 `SPEC-STANDARD.md` 的 [Types, files and ids](../features/document-standard/design/SPEC-STANDARD.md#types-files-and-ids)，不按上面的五篇检查；理由见 [research-standard design](../features/research-standard/design/research-standard-design.md) 的 DSGN-I。

### 旧编号对照

2026-11-20 起，本文的规则小节从「§数字」改成 DSGN 编号（[ARD-AP](../decision-history/spec-driven-development-decision-history.md#ard-ap)、[ARD-BZ](../decision-history/spec-driven-development-decision-history.md#ard-bz)）：

| 旧 | 新 |
|---|---|
| §4 | DSGN-A |
| §5 | DSGN-B |
| §6 | DSGN-C |
| §7 | DSGN-D |
| §8 | DSGN-E |

本文的 DSGN 编号只在 spec-driven-development 这个 feature 内有效。document-standard 也有 DSGN-A 到 DSGN-P，那是另一套；从别的文档引用时，写成「parent design 的 DSGN-E」或「document-standard 的 DSGN-B」（document-standard 的 [DSGN-F](../features/document-standard/design/document-standard-design.md#dsgn-f--编号以及怎么改已有正文)）。

## Alternatives Considered

- **一个 skill 同时负责写和审**：放弃。自己审自己写的东西，容易看不出问题（[ARD-AJ](../decision-history/spec-driven-development-decision-history.md#ard-aj)）。
- **一篇大文档装下所有内容**：放弃。很快会超过行数上限，而且「要什么」「为什么」「怎么做」混在一起，改一处要翻全篇。
- **保留 spec-pipeline 作为统一入口**：放弃。四个入口让使用者不知道该从哪个开始；现在从 spec-write 开始，审查可以单独叫，进度归 wayfinder（[ARD-CH](../decision-history/spec-driven-development-decision-history.md#ard-ch)、[ARD-AJ](../decision-history/spec-driven-development-decision-history.md#ard-aj)、[ARD-EI](../decision-history/spec-driven-development-decision-history.md#ard-ei)）。

## Drawbacks

- 五篇文档对小问题来说太重。sub-feature 可以只写 design（DSGN-E），能缓解一部分。
- decision-history 只增不减，越来越长。
- wayfinder 按 SDD 改写后和上游 mattpocock/skills 分叉，上游更新要手工合并（[ARD-CH](../decision-history/spec-driven-development-decision-history.md#ard-ch)）。
- 审查和可读性判断都依赖 LLM，同样的输入两次结果可能不同。所以生成 gold 跑 3 次，复核跑 5 次（[ARD-CJ](../decision-history/spec-driven-development-decision-history.md#ard-cj)）。

## Risks and Mitigations

| 风险 | 后果 | 应对 |
|---|---|---|
| 规则越加越多 | 作者把句子压成关键词，文档变得像给机器读的 | 规则分 MUST 和 NICE，只有 MUST 算失败（[ARD-BN](../decision-history/spec-driven-development-decision-history.md#ard-bn)）；可读性作为通过条件（[ARD-BO](../decision-history/spec-driven-development-decision-history.md#ard-bo)） |
| skill 正文和 spec 不一致 | AI 按 skill 做，结果违反 spec | 先改 spec，再改 skill，见 skill 契约（规定每个 skill 做什么、不做什么的分篇）的 [REF-APG](spec-driven-development-design-skill-contracts.md#ref-apg) |
| 靠改 gold 来提高分数 | 分数变高，质量没变 | 打分用固定的 iPhone 案例，gold 有版本号，只在同一版本内比较（[ARD-BL](../decision-history/spec-driven-development-decision-history.md#ard-bl)、[ARD-S](../decision-history/spec-driven-development-decision-history.md#ard-s)） |
| 检查脚本没跟上规则 | 机械检查报 0 个问题，但文档其实不合规 | 规则改动后，同一批更新检查脚本和 MUST 清单（TST-M）；没接进 MUST 清单的检查脚本，`must_registry_coverage.py` 会报出来 |

## Open Questions

本表是 spec-driven-development 这个 feature（parent 这一层）唯一的未决问题清单，其他文档链到这里（[ARD-AO](../decision-history/spec-driven-development-decision-history.md#ard-ao)）。`Blocking` 表示这个问题不解决，就不能进入下游阶段（[ARD-AG](../decision-history/spec-driven-development-decision-history.md#ard-ag)）。

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 交付的 skill 要读的标准文件和检查脚本，放在 spec-organize 和 spec-html-standard 目录，这两个目录不算交付物。只把三个交付的 skill 装进别的项目时，怎么把这些文件一起带过去？（[ARD-C](../decision-history/spec-driven-development-decision-history.md#ard-c) 要求 skill 能独立带走） | 已定（agent 按用户 2026-12-25「别再问我了」定）：整个仓库作为一个 plugin 安装（skill-factory 的 ARD-I），标准文件和检查脚本跟着一起装，不支持单独复制某个 skill 目录。装好的脚本能检查别的仓库、给它建站（[ARD-DU](../decision-history/spec-driven-development-decision-history.md#ard-du)） | 人决定 | no |
| QUES-B | 产品级成功指标怎么量、基线是多少（PRD-G） | 延后（[ARD-N](../decision-history/spec-driven-development-decision-history.md#ard-n)）。留着：ARD-N 已写明延后，基线数字没有人统计过 | 人决定 | no |
| QUES-C | 以后新增的可替换工具，例如 Map 阶段的访谈辅助工具，要不要写进 skill 契约表 | 已定（agent 按用户 2026-12-25「别再问我了」定）：SDD 自己真的调用了某个工具时才写进契约表，不预先列 | 人决定 | no |
| QUES-D | 用 SDD 写出的每份 spec，要不要都带一个「Agent Loop」节（讲 AI 怎样反复运行、自己改进的一节），写明目标与约束、什么事件触发 AI 重跑、用什么指标自动评估 | 已定（agent 按用户 2026-12-25「别再问我了」定）：不加这一节；等有真实需要再提 | 人决定 | no |
| QUES-E | 有 `CLAUDE.local.md` 就只写它（[ARD-CG](../decision-history/spec-driven-development-decision-history.md#ard-cg)），但它不提交，别人克隆仓库拿不到 DSGN-C 的规则。要不要另外在提交的文件里留一份？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不另外留一份，沿用 ARD-CG | 人决定 | no |
| QUES-F | build 号印在每个页面上（ARD-CN），所以重建一次，提交了的网页全部变化；两个都重建过的分支合并时每一页都冲突。要不要改？ | 已定：用户 2026-12-13 选了只留在 `build-version.txt` 和首页（[ARD-CX](../decision-history/spec-driven-development-decision-history.md#ard-cx)） | 人决定 | no |
| QUES-G | spec-organize 的 Lint 修不修死链（tracker #94）？它的 `SKILL.md` 当时有两处说法对不上 | 已定（agent 按用户 2026-12-25「别再问我了」定）：Lint 只报告死链，由 spec-write 改链接，因为目标要由写文档的人判断 | cicidi | no |
| QUES-H | spec-review 验收时，SHOULD 或 NICE 标准不过算 REJECTED 还是 ACCEPTED（tracker #94）？它的 `SKILL.md` 当时有两处说法对不上 | 已定：用户 2026-12-25 选了所有 MUST 都过就 ACCEPTED，没过的 SHOULD、NICE 列在报告里（[ARD-DK](../decision-history/spec-driven-development-decision-history.md#ard-dk)） | cicidi | no |

## Reversibility

- 所有文档都是 git 里的 markdown，任何修改都可以用 git 撤回。
- 决定不删除，所以随时能看到当初为什么这样定。推翻一条决定时怎么记，见 document-standard 的 [DSGN-J](../features/document-standard/design/document-standard-design.md#dsgn-j--decision-history-怎么写)。
- skill 的修改同样可以用 git 撤回。因为 skill 必须和 spec 一致，撤回 skill 时要一起撤回对应的 spec 修改。

<a id="glossary"></a>

## 附录：术语表

本表是整套 SDD 文档唯一的术语表。其他文档第一次用到这些词时，链到这里。

### 方法和流程

| 术语 | 意思 |
|---|---|
| SDD | spec-driven development：先把问题写成 spec，再让 AI 按 spec 去做 |
| LLM | 大语言模型（large language model），例如 Claude、GPT、DeepSeek |
| 阶段 | 写 spec 的四步：Create（立项）、Map（摸底）、Converge（收敛）、Downstream（写下游文档）。详见 pipeline design |
| 上游、下游 | 上游指 PRD、decision-history、design 这三篇；下游指从 design 总结出来的 impl-plan 和 test-plan |
| 子问题归属表 | 一篇 design 里的表：每个子问题由谁处理、写在哪里（pipeline design 的 PIPE-L） |
| 阶段编排 | 决定什么时候进入哪个阶段、调用哪个 skill 的流程控制 |
| 进度回顾（recap） | AI 生成给人看的小结：做了什么、现在在哪个阶段、还剩什么、建议下一步 |
| 例外（exception，旧称 restructure） | 一次超过改动上限的修改；AI 申请，人同意后才做，见 [DSGN-A](#dsgn-a) |
| 出处 | 在「引用」这条规则里：一句话被写下的那一处；别处不再写一遍，只引用它（document-standard 的 DSGN-E，ARD-EF）。别处说的「出处」是通常的意思：一个说法从哪里来 |
| 引用 | 写出处的编号，后面带一个相对路径的链接，代替把那句话再写一遍（ARD-EF）。这是 document-standard 的 DSGN-E「引用」里的意思；给一个结论列出证据，不是这里说的引用 |
| `REF` 编号 | 给没有编号、又要被别处引用的一段话起的编号：`REF` 加三个随便取的大写字母，例如 `REF-KQT`（document-standard 的 DSGN-F） |
| 复议 | AI 有证据认为一条已经定下的事定错了，请人再定一次；写法见 document-standard 的 DSGN-J（ARD-EC） |

### 文档类型

| 术语 | 意思 |
|---|---|
| spec | 写清楚「要做什么、为什么、怎么做、怎么验证」的一组文档。本套方法里，spec 指一个 feature 的全部五篇文档 |
| feature spec | 一个 feature 下面所有已提交的文档：PRD、design、impl-plan、test-plan、decision-history，可能还有 how-to |
| PRD | Product Requirements Document，需求文档：要做什么、为什么做 |
| design | 设计文档：怎么做。放在 `design/` 目录，文件名是 `<feature>-design.md` |
| HLD | High-Level Design，整体设计：只讲整体结构，不讲细节。本文就是 SDD 的 HLD |
| 分篇（part）、入口文件 | 任何类型的文档太长时都可以拆成几篇（ARD-BQ）。`<feature>-design.md` 是入口文件，其他叫分篇，文件名是 `<feature>-design-<名词>.md`，名词说明这篇讲哪个方面（aspect） |
| decision-history | 决定记录：每条决定一行，最新的在最上面 |
| ARD | decision-history 里一条决定的编号前缀，例如 `ARD-A`。借自业界常用的 ADR（Architecture Decision Record，架构决策记录），本套方法里写作 ARD |
| impl-plan | Implementation plan，实现计划：先做什么、后做什么 |
| test-plan | 测试计划：怎么验证做对了 |
| how-to | 操作手册：需要人去操作结果时才写，可选 |
| proposal | 研究计划书：研究类题目的需求文档，相当于 PRD |
| synthesis | 综合报告：研究类题目的结论和推理过程，相当于 design |
| judgment-log | 判断记录：研究类题目的每条判断和预测，相当于 decision-history |
| monitoring-plan | 监测计划：预测之后盯什么、哪天行动，相当于 impl-plan |
| verification | 验证记录：预测到期后的核对结果，相当于 test-plan |
| 辅助文件 | 被正式文档引用、没有自己 `type` 的文件；研究类题目用它记证据，叫 evidence 文件 |
| 待确认 | 研究类题目里，AI 写下、人还没确认的判断的标记；确认后改成确认的人和日期（ARD-CO） |
| 来源级别 | evidence 表的一列，写这条证据是原文、转述还是百科（ARD-CO） |
| plugin | 一次安装一组 skill 的插件 |
| Change Log | 每篇文档最后一节，记录这篇文档每次改了什么，只往末尾追加 |
| Evidence Appendix（证据附录） | decision-history 和 report 里的一节，写每条决定或结论的理由和依据 |
| Traceability（对照表） | test-plan 里的一张表：每条需求由哪些测试用例验证 |
| 版本号（`MAJOR.MINOR.PATCH`） | Change Log 里 Version 一列的三段号：依次表示要求变了、只增加、意思不变（ARD-DN） |
| 依赖（`Depends on`）、依赖复核（`Dependency review`） | 决定附录里的两行：这条决定靠哪几条决定才成立；那几条变了以后，这一条是保留、改还是作废（ARD-DO） |
| frontmatter | 文档开头两行 `---` 之间的字段，例如 `feature`、`type`、`state` |
| `raw/` | 每个 feature 下的本地草稿目录，放调研笔记、讨论记录、进度快照。不提交到 git，也不算权威 |
| INDEX | `docs/INDEX.md`，列出所有文档在哪里的目录页 |
| book | `docs/book/`，从文档自动组装出来的摘要和 HTML 页面，方便人和 AI 先浏览再打开原文 |
| reader | 给人读的 HTML 汇编页，内容来自 markdown，排版更好读 |

### feature 的组织

| 术语 | 意思 |
|---|---|
| feature | 一项可以单独写需求、单独交付的工作，对应 `docs/features/<feature>/` 一个目录 |
| parent、sub-feature | 一个大 feature（parent）下面可以有几个小的 sub-feature，放在 `<parent>/features/<sub>/` |
| peer feature | 和本 feature 平级、各自独立的另一个 feature，例如 skill-factory |
| initiative | 一组相关 feature 组成的大目标。本仓库里 spec-driven-development 既是 initiative，也是 parent feature |
| bounded context | 一块业务边界：边界内的词意思一致。拆分文档时按它来拆，而不是按行数机械切 |

### 编号

| 前缀 | 用在 | 例子 |
|---|---|---|
| PRD- | PRD 里的需求 | PRD-A |
| DSGN- | design 里的规则小节 | DSGN-B |
| PIPE- | pipeline design 里的规则小节 | PIPE-E |
| ARD- | decision-history 里的决定 | ARD-BH |
| IMPL- | impl-plan 里的任务 | IMPL-A |
| TST- | test-plan 里的测试用例 | TST-C |
| QUES- | 未决问题清单里的问题 | QUES-A |
| RQ- | proposal 里的研究问题（Research Question） | RQ-A |
| SYN- | synthesis 里的推理小节 | SYN-B |
| KJ- | judgment-log 里的判断（Key Judgment，关键判断） | KJ-C |
| MON- | monitoring-plan 里的监测项 | MON-A |
| VER- | verification 里的验证记录 | VER-A |
| EV- | evidence 文件里的证据条目 | EV-AB |

编号怎么起、能不能改、在多大范围里唯一，见 document-standard 的 [DSGN-F](../features/document-standard/design/document-standard-design.md#dsgn-f--编号以及怎么改已有正文)。

### 规则的强弱

| 术语 | 意思 |
|---|---|
| MUST | 必须做到；做不到就算失败 |
| NICE | 最好做到；做不到只是提醒，不算失败 |
| SHOULD、MAY | SHOULD（应该）等同 NICE，做不到不算失败；MAY（可以）表示允许这样做，不是规则 |
| L1–L4 | 内容的四个优先级。L1 是决定性内容，例如需求、约束、未决问题，永远不删；L2 是理由；L3 是放弃的方案；L4 是参考资料。按什么顺序删减，见 document-standard 的 [DSGN-I](../features/document-standard/design/document-standard-design.md#dsgn-i--内容的四个优先级) |
| 按关注点分权威 | 不同的事实认不同的文档为准，例如想要的行为以 design 为准，当前实现以代码为准。完整的表和冲突时怎么办，见 document-standard 的 [DSGN-G](../features/document-standard/design/document-standard-design.md#dsgn-g--冲突时以谁为准) |
| UNKNOWN | 查不到的事实这样写，不许猜 |
| Unverified | 目前无法测试的项，标出原因，不作为通过条件 |
| 严重度 | spec-review 给每个问题打的分，1 到 5。只讨论 3 及以上的问题 |

### skill 和工具

| 术语 | 意思 |
|---|---|
| SVG | 一种用文字描述的矢量图片格式，浏览器能直接显示，放大不会模糊 |
| diagram-design | 一个画图的 skill，按固定的配色和字体画出 SVG 插图（ARD-CA）。它不随 SDD 一起交付；没有安装时，spec-write 不新画图，只保留已有插图 |
| GitHub Pages | GitHub 提供的静态网站托管；本项目不再发布到这里，GitHub Actions（GitHub 上的自动化脚本）只生成和检查网站（ARD-DA） |
| skill | 一份写给 AI 的操作说明（`SKILL.md`），告诉它遇到某类任务时按什么步骤做 |
| spec bundle | 整套 SDD spec 作为一个整体；它的版本号印进 skill，用来看出 skill 出自哪一版 spec，见 [ARD-CK](../decision-history/spec-driven-development-decision-history.md#ard-ck) |
| spec-write | 交付的 skill 之一：新建或修改 spec 文档 |
| spec-review | 交付的 skill 之一：检查 spec 文档，只给修改建议，不直接改 |
| spec-organize | 早期的主 skill，现在不是交付物；里面放着标准文件、检查脚本和测试 |
| spec-pipeline | 早期的编排 skill，现在不是入口，只剩一页指路；阶段的步骤写在 pipeline design，由 wayfinder、spec-write 和 spec-ticket 执行 |
| SPEC-STANDARD.md | 文档标准的规则：路径、章节、编号、证据等。写在 document-standard 的 `design/` 目录，skill 里的是脚本复制的副本；理由在 document-standard design |
| SPEC-PRESENTATION.md | 表达规则的摘要：什么时候用表格、怎么排标题、怎么画图 |
| SPEC-HTML-STANDARD.md | 生成 HTML 页面的规则摘要，完整规则在 reader design |
| Organize、Lint、Consolidate、Sync 模式 | spec-organize 的几种工作方式：整理、扫描并修格式、合并文档、找文档和代码的不一致。详见 document-standard design 的 DSGN-L |
| `skill create`、`skill edit` | 新建和修改 `SKILL.md` 的两个已有 skill 命令 |
| Artifact 工具 | Claude 自带的网页发布工具：把一个 HTML 页面发布成网上的一个地址 |
| 触发词 | skill 描述里写的关键词；用户说到这些词时，AI 就知道该用这个 skill |
| MkDocs | 一种把 markdown 生成网站的工具 |
| CI | 持续集成（continuous integration）：代码推送后，服务器自动跑检查和测试 |
| hook、git hook、pre-push hook | 在某个时刻自动运行的脚本。git hook 在 git 提交或推送时运行；pre-push hook 在推送之前运行 |
| Mermaid | 一种用文字描述流程图、由浏览器画出来的格式 |
| 检查脚本（checker） | `tools/run_spec_checks.py` 等 Python 脚本，自动检查路径、章节、编号这类机械规则 |
| MUST 清单（registry） | `must_registry.yaml`，列出所有 MUST 规则以及每条由谁来检查（脚本或 LLM） |
| AGENTS.md、AGENTS.local.md、CLAUDE 层 | AI 每次会话都会读的说明文件，合起来叫 CLAUDE 层，旧名字是 `CLAUDE.md` 和 `CLAUDE.local.md`。`AGENTS.local.md` 只在本地，不提交 |
| wayfinder、research | 已有的 skill：wayfinder 规划路线；research 做追问式访谈和调研（原来的 grill-with-docs 已并入 research）。wayfinder 还负责进度记录，是交付物（ARD-CH） |
| 交付物 | SDD 要交给用户安装的东西：spec-write、spec-review、wayfinder 三个 skill |
| 地图（map） | wayfinder 给 feature 建的进度记录：私有 tracker 里带 `wayfinder:map` 标签的 issue，记阶段、已做的决定、还没想清的事。什么时候建，见 [ARD-CT](../decision-history/spec-driven-development-decision-history.md#ard-ct) |
| brief | 地图里一个待解决的问题，是地图 issue 的子 issue；解决后关闭，结论的要点记进地图 |
| 交接清单（handoff） | 停下前写在总 issue 下的一条评论：做了什么、还剩什么、下一步做什么（pipeline design 的 PIPE-H-E） |
| 总 issue、母工单 | 总 issue 是一个 feature 在 tracker 里的唯一入口：有地图时是地图，否则是母工单，也就是一个只放链接、指向 spec 目录的 issue（ARD-DC） |
| 检出（checkout）、hook | 检出是仓库的主目录，或用 `git worktree` 另建的工作目录；hook 是 Claude Code 在固定时机自动运行的脚本，和 git 钩子不同 |
| tracker | 记录待办事项的地方。SDD 用所有项目共用的私有 GitHub 仓库 `cicidi/agent-job-tracker`，只用它的 issue（ARD-CT） |
| 工作目录（worktree）、会话（session） | 工作目录是检出某个分支的目录；会话是一次和 AI 的对话。一个 feature 有多个分支，一个分支有多个会话 |
| 子 issue（sub-issue）、blocked-by | GitHub 自带的两种关系：子 issue 挂在一个上级 issue 下面；A blocked-by B 表示 B 关闭前 A 不能开始 |
| wayfinder-import | 把 wayfinder 的规划结果导入成 spec 的一项工作；曾经是 SDD 的 sub-feature，已移出（ARD-T） |
| walter-worker dashboard | walter-worker 带的本机网页，有 skill 开关的 Flags 页，也列出每个项目的 spec 网站 |
| 硬上限 | 一篇文档最多能有多少行；超过就必须拆成分篇（document-standard 的 DSGN-B） |
| ACCEPTED、REJECTED、SIGNED | spec-review 验收时写的结论：整份通过、整份不通过、这一条标准已核对通过（ARD-DK） |
| 机械闸门 | 脚本 `tools/run_sdd_mechanical.sh`：依次跑所有不调用模型的检查和测试，有一步失败就停下 |
| walter-worker | 作者的另一个项目（github.com/cicidi/walter-worker），放着一组 skill 和安装脚本；它的 feature create 命令用来新建 feature 目录 |
| BMAD、GSD | 网上公开的两套 AI 开发流程。BMAD 按角色分工，自带大量模板；GSD 较轻，侧重管理交给 AI 的上下文。SDD 两个都不引入，只在已有 skill 上加规则（PRD-A） |

### 评测

| 术语 | 意思 |
|---|---|
| eval（评测） | 用固定的输入跑 skill，再按规则给产出打分 |
| gold | 评测用的「标准答案」案例。打分用的 gold 是 iPhone 购买案例 |
| gold 案例、gold 版本 | 一个 gold 案例包括需求 `requirement.md` 和背景资料 `context.md`；每次修改标注，版本号加一 |
| context 包 | 模拟「人」的资料。评测时 AI 追问问题，只能从这里找答案 |
| exemplar（范例） | 被认可的一份优秀产出 |
| annotations（标注） | 对产出的好坏标注：`GOOD-*` 是应该做到的，`BAD-*` 是不该犯的错 |
| judge（判分模型） | 用来打分的 LLM，目前是 Claude Haiku（`claude-haiku-5-5`，ARD-DG） |
| 分数 1 | MUST 合规分：通过的 MUST 条数除以 MUST 清单的总条数，必须满分 |
| 分数 2 | 和 gold 比的分数：按标注加减分，只在同一个 gold 版本内比较，不能比上一次低。算法见 test-plan 的 [Scoring](../test-plan/spec-driven-development-test-plan.md#scoring) |
| 语料、指纹 | 语料是判分模型要读的全部文件；指纹是由语料内容算出的一串字符，内容一改它就变 |
| 结论文件 | 判分结果的 YAML 文件：每条 MUST 规则通过没有，和判分时的指纹。指纹和现在的对不上，结论就过期了 |
| 可读性运行 | 运行 `tools/run_readability.py`：让模型扮演读者，看能不能读懂一篇文档（TST-V） |
| claude_audit | 复核结果文件里的一栏：判分模型判为没通过或有分歧的条目，Claude 在这里写同意还是不同意，以及理由（ARD-CJ） |
| 复核 | 同一个判分模型独立裁决 5 次，至少 4 次一致才算定论；没通过的条目再由 Claude 核对（ARD-CJ）。和 Python 检查脚本是两回事 |
| 基线 | 只装被测 skill、不加任何辅助 skill 的评测配置（`eval.yaml` 里 `grill.skills: []`） |
| 对照运行 | 同一 gold 版本的上一次评测运行，用来判断这次有没有退步 |
| run_id | 一次评测运行的名字，是一个 UTC 时间，见 test-plan 的 [Test Assets](../test-plan/spec-driven-development-test-plan.md#test-assets) |
| fixture | 测试用的小样例文件。反例（neg）故意违反规则，检查脚本必须报错；正例（pos）合规，检查脚本不能误报 |
| mock MCP | 假的工具服务器。AI 调用它只会打印调用记录，不会真的下单或订票。MCP（Model Context Protocol）是 AI 调用外部工具的一种协议 |
| oracle | 判断对错的依据。本套测试的 oracle 是三份标准文件 |

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-10-31 | 收窄为 HLD only；peer/sub review 表 |
| — | 2026-11-03 | §4 AI 编辑约束 |
| — | 2026-11-03 | 术语 feature spec 合称；技术设计目录 `design/`；循环图改为 design |
| — | 2026-11-03 | §5 decision-history 何时写；§6 CLAUDE.md + skill 双通道 |
| — | 2026-11-03 | §7 Deliverable 与测试；skill 名 spec-organize / spec-review / spec-write |
| — | 2026-11-03 | 移除 wayfinder-import sub-feature（§2.2、§3.2） |
| — | 2026-11-03 | §8 parent review 须五篇齐备；sub-feature 不要求 |
| — | 2026-11-03 | §7 增加 spec-pipeline deliverable 与 pipeline design 指针 |
| — | 2026-11-03 | §7 Spec reader HTML；parent impl-plan 路径 |
| — | 2026-11-03 | §7 reader 规范 → **spec-html-standard**（无 spec-reader skill） |
| — | 2026-11-04 | §4：spec-write 已有正文；人不读 skill，靠 test plan 验收 |
| — | 2026-11-04 | §4：单次编辑大小测试验不了，不作为 test plan 的通过条件 |
| — | 2026-11-04 | 补齐 design 八章节；§7 增加 skill-contracts aspect design 指针 |
| — | 2026-11-04 | Intro 允许 aspect design；§7 Standard 引用 ARD-AB |
| — | 2026-11-04 | Out of Scope 收窄多人 decision 条款 |
| — | 2026-11-07 | Solution 与 §7 Deliverable 改为 spec-write、spec-review 与两份标准（ARD-AJ） |
| — | 2026-11-07 | §7 reader 改到 docs/book/html/（ARD-BF） |
| — | 2026-11-18 | §7 Deliverable 只留 spec-write 与 spec-review（ARD-BH） |
| — | 2026-11-20 | 补齐 Alternatives Considered、Drawbacks、Risks and Mitigations、Open Questions、Reversibility 五个必需章节；规则小节 §4–§8 改为 DSGN-A–E 并留对照表；新增全套唯一的术语表附录；User Stories 和 Out of Scope 改为链到 PRD，不再重复；gold 改为 iPhone 案例（ARD-BL）；全文改写为完整句子（ARD-BK） |
| — | 2026-11-20 | 第 1 轮审查后：DSGN-A 改为两条都要满足（ARD-BP）；DSGN-D 写明来源 PRD-B、PRD-P；DSGN-A 到 DSGN-E 上方保留旧锚点（ARD-AP）；术语表补上 SDD、LLM、阶段、上下游、阶段编排、进度回顾、大改、walter-worker、BMAD、GSD、分数 1、分数 2、复核、基线、run_id；SHOULD 改为等同 NICE |
| — | 2026-11-20 | 第 2 轮审查后：标准文件改为三份（ARD-BX）；DSGN-A 到 DSGN-E 加短锚点 `dsgn-a` 到 `dsgn-e`；对照表链到 ARD-BZ；术语表改正 ARD 的来历，补上 SPEC-HTML-STANDARD、spec-organize 的几种模式、skill create、触发词、MkDocs、Mermaid、wayfinder-import |
| — | 2026-11-20 | 第 3 轮审查后：交付物改链 ARD-BX；术语表补上 CI、hook；QUES-C 的「map 工具」改为 Map 阶段的辅助工具 |
| — | 2026-11-24 | 术语表补上 spec bundle；子问题归属的迁移一行改链 ARD-CC（ARD-AF 已划掉） |
| — | 2026-11-24 | 术语表补上 SVG、diagram-design、GitHub Pages |
| — | 2026-11-24 | 术语表写明 diagram-design 不随 SDD 交付，未安装时不新画图 |
| — | 2026-11-24 | DSGN-C：CLAUDE 层写哪个文件（ARD-CG） |
| — | 2026-11-24 | 第 8 轮审查后：三个交付 skill（ARD-CH）；复核 5 次（ARD-CJ）；DSGN-A 加新建文件例外（ARD-CE）；术语表加地图目录、brief、交付物、claude_audit，改写 BMAD、GSD；新增 QUES-E；Drawbacks 加 wayfinder 分叉 |
| — | 2026-11-24 | 第 9 轮审查后：链到已划掉 ARD 的地方改链；QUES-A 改为三个交付 skill |
| — | 2026-11-24 | 第 10 轮审查后：分数 2 最高分写对；QUES-D、QUES-E 按编号排 |
| — | 2026-11-24 | 第 14 轮审查后：放弃 spec-pipeline 的理由跟上 ARD-CH |
| — | 2026-11-24 | 第 15 轮审查后：DSGN-E 的 parent 五篇齐全标 MUST |
| — | 2026-11-24 | 第 17 轮审查后：风险表的欠账改由 IMPL-Z 负责 |
| — | 2026-11-24 | 第 20 轮审查后：风险表写明 IMPL-Z 已完成 |
| — | 2026-11-24 | 第 23 轮审查后：术语表加「对照运行」 |
| — | 2026-11-25 | 第 25 轮审查后：术语表「分篇」改为任何类型都能拆 |
| — | 2026-11-26 | 新增 sub-feature research-standard（ARD-CM） |
| — | 2026-11-26 | 审查后：DSGN-E 加研究类 feature 的齐备要求；术语表加研究类的文档名和编号前缀 |
| — | 2026-11-27 | 术语表加「待确认」「来源级别」（ARD-CO） |
| — | 2026-12-07 | 术语表：地图和 brief 改成 tracker 里的 issue，加交接清单（ARD-CT） |
| — | 2026-12-14 | 术语表：加总 issue、检出和 hook（ARD-DB、ARD-DC） |
| — | 2026-12-12 | 术语表：grill-with-docs 并入 research（find-unknowns 的 IMPL-E） |
| — | 2026-12-13 | 新增 QUES-F：每页印 build 号使分支合并时所有网页冲突 |
| — | 2026-12-13 | QUES-F 已定：build 号只留在首页（ARD-CX） |
| — | 2026-12-13 | 术语表：GitHub Pages 不再使用（ARD-DA） |
| — | 2026-12-12 | 新增 sub-feature spec-cleanup（ARD-CW） |
| — | 2026-12-16 | 术语表：判分模型改为 Claude Haiku（ARD-DG） |
| — | 2026-12-25 | 新增 QUES-G：spec-organize 的 Lint 修不修死链，SKILL.md 两处说法对不上（tracker #94）；新增 QUES-H：spec-review 的 REJECTED 和 ACCEPTED 条件对不上 |
| — | 2026-12-25 | QUES-H 已定：验收时 MUST 全过就通过（ARD-DK） |
| — | 2026-12-25 | QUES-A、C、D、E、G 由 agent 定下（用户说「别再问我了」）；QUES-B 仍延后 |
| — | 2026-12-26 | 开头的表加 spec-checks，以及 spec-write、spec-review 各自的 spec（ARD-DL） |
| — | 2026-12-26 | DSGN-D 加脚本和钩子一行；QUES-A 写明装好的脚本能用在别的仓库（ARD-DU） |
| — | 2026-12-26 | 术语表加「版本号」和「依赖、依赖复核」（ARD-DN、ARD-DO） |
| — | 2026-12-26 | feature 表和目录加上 spec-checks；术语表加 TST-V 查出的词，例如机械闸门、语料、硬上限 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-26 | 未决问题表改用英文表头和取值（ARD-DX） |
| 0.3.0 | 2026-12-26 | Drawbacks：design 的必需章节减到 5 个（ARD-DY） |
| 0.4.0 | 2026-12-27 | DSGN-A：超出上限时申请例外（ARD-ED）；术语表：例外、复议（ARD-EC） |
| 0.5.0 | 2026-12-27 | 术语表：出处、引用、`REF` 编号（ARD-EF） |
| 0.5.1 | 2026-12-27 | DSGN-A、DSGN-B 里「见某条」的编号带上链接；旧编号对照注明 document-standard 的 DSGN-F；Reversibility 和术语表「编号」下面那一段不再抄规则，改成引用 document-standard 的 DSGN-J、DSGN-F（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.6.0 | 2026-12-27 | 订正 旧编号对照、Open Questions、Risks and Mitigations、DSGN-D：说法和出处、现在的实现对齐 |
| 0.7.0 | 2026-12-27 | Alternatives Considered「保留 spec-pipeline 作为统一入口」一条：现在从 spec-write 开始，审查可以单独叫（ARD-EI） |
| 0.8.0 | 2026-12-27 | 命令和文件夹改用现在的名字 `ww`、`~/.ww`（walter-worker 的 ARD-Q） |
| 0.8.1 | 2026-12-27 | 按 ARD-EK 删减，规则没有变：开头的内容表和目录树并进「目录结构」的一张表；Problem Statement、Solution、User Stories 和「整体结构」里的重复合成一处；旧编号对照去掉旧小节的名字；风险表里一行和术语表里抄的规则改成引用出处，风险表另一行去掉已完成的任务；QUES-A、QUES-F、QUES-G、QUES-H 去掉当时的经过；术语表里 `run_id` 的格式写错了（写成日期加分支名），改成 UTC 时间并引用 test-plan。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.8.2 | 2026-12-28 | 标准文件一行和术语表：`SPEC-STANDARD.md` 是规则的出处，skill 里的是副本（ARD-EL） |
| 0.9.0 | 2026-12-28 | DSGN-D 的「脚本和 git 钩子」一行：哪个脚本写在哪一篇（ARD-EM） |
| 0.9.1 | 2026-12-28 | 术语表：spec-pipeline 现在只剩一页指路（ARD-EM）。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.9.2 | 2026-12-28 | 改掉读起来别扭或指代不清的句子，意思没有变 |
| 0.9.3 | 2026-12-28 | DSGN-E：研究类 feature 的齐备要求链到 `SPEC-STANDARD.md`（IMPL-BP） |
| 0.9.4 | 2026-12-28 | 解释 TST-V 报出来的词，意思没有变 |
| 0.10.0 | 2026-12-28 | 项目的文件改用新名字 `AGENTS.local.md` 和 `AGENTS.md`（skill-factory 的 DSGN-BV、issue #138） |
