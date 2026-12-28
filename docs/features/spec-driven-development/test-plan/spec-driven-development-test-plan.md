---
feature: spec-driven-development
type: test-plan
state: draft
final_date: 2026-11-03
health: active
owner: cicidi
last_verified: 2026-11-24
---

# Spec-Driven Development — 测试计划

本篇是整个 SDD 的测试计划，sub-feature 一般不另写；例外见 parent design 的 [DSGN-D](../design/spec-driven-development-design.md#dsgn-d)。

- **被测对象：** 交付的三个 skill：spec-write、spec-review，以及只做静态检查（TST-AA）的 wayfinder（[ARD-CH](../decision-history/spec-driven-development-decision-history.md#ard-ch)）。
- **判断对错的依据：** 三份标准文件 `SPEC-STANDARD.md`、`SPEC-PRESENTATION.md`、`SPEC-HTML-STANDARD.md`，以及它们摘要的 document-standard design 和 reader design（[ARD-CH](../decision-history/spec-driven-development-decision-history.md#ard-ch)）。
- **验收方式：** 人不读 skill 的正文；skill 好不好用，只看本计划的测试结果。

术语见 [parent design 的术语表](../design/spec-driven-development-design.md#glossary)。

## Test Scope

**要测的：** 把 spec-write 和 spec-review 装进任意项目后的行为。输入有三类：本仓库的 `docs/features/`、外部仓库（路径在 `eval.yaml` 里指定）、人工做的小样例（fixture）。可读性也在测试范围内（TST-V，[ARD-BO](../decision-history/spec-driven-development-decision-history.md#ard-bo)）。

**不测或暂时测不了的（Unverified）：**

- skill 正文怎么改。本篇只规定测什么。
- 设计本身是否合理；文档合并的策略。
- 阶段编排的执行效果（PRD-I，见 pipeline design 的 [QUES-A](../features/pipeline/design/pipeline-design.md)）；wayfinder 写没写这些规则由 TST-AA 检查。
- 单次改动的大小（PRD-C）。
- 四个非软件例子的 gold（PRD-K）。gold 放在别处；例子写进 skill 正文，由 TST-S 检查。

**parent 和 sub-feature：** spec-review 审 parent 时要确认哪几篇都在、sub-feature 要不要求齐全，见 parent design 的 [DSGN-E](../design/spec-driven-development-design.md#dsgn-e)。

**本篇常用的几个词**（复核、基线也在[术语表](../design/spec-driven-development-design.md#glossary)里，这里补充它们在本篇的用法）：

| 词 | 意思 |
|---|---|
| requirement | 固定的需求：「给我推荐一台 iPhone，并帮我购买」 |
| 复核 | 同一个模型独立裁决 5 次，得出最终的通过或不通过（[ARD-CJ](../decision-history/spec-driven-development-decision-history.md#ard-cj)）。`eval.yaml` 里对应的键叫 `checkers`。它和 Python 检查脚本是两回事 |
| 基线 | 只装被测 skill、不加任何辅助 skill 的配置，即 `grill.skills: []` |
| 对照运行 | 同一 gold 版本的上一次运行，用来判断这次有没有退步；和「基线」不是一回事 |

## Test Assets

| 路径 | 内容 |
|---|---|
| `skills/spec-organize/tests/eval.yaml` | 评测配置，每个键的含义见下表。`cases.iphone.path` 指向 iPhone 案例 `gold/v1`（IMPL-P） |
| `skills/spec-organize/tests/checks/` | Python 检查模块，每个机械 MUST 一个模块，清单见同目录的 `README.md` |
| `skills/spec-organize/tests/mock-mcp/` | 所有例子共用的 mock MCP 客户端和服务器，提供几个固定的工具；调用时打印调用记录，不真的下单（[PRD-O](../prd/spec-driven-development-prd.md)） |
| `skills/spec-organize/tests/fixtures/neg/<check>/` | 反例：每个检查至少一个最小的违规样例 |
| `skills/spec-organize/tests/fixtures/pos/` | 正例：检查不能误报，例如编号中间有空缺、豁免的路径、`raw/` 下没有 frontmatter 的文件 |
| `skills/spec-organize/tests/must_registry.yaml` | MUST 清单，每条有 `id`（`MUST-` 加字母）、`source`（出处）、`text`、`method`（`python` 或 `llm`）、`check` |
| `skills/spec-organize/tests/gold/v1/` | iPhone gold 案例：`requirement.md`、`context.md`、`context-variants/<名字>.md`（前半是给 AI 的资料，`## Expected` 一节是给判分模型的预期）、`exemplar/`、`annotations.yaml` |
| `skills/spec-organize/tests/fixtures/judged/` | TST-P 的反例：五个结论，有的没有依据，有的把 `UNKNOWN` 当事实；正确答案写在旁边的 yaml 里。`readability-control.md` 是 TST-V 的对照文字 |
| `skills/spec-organize/tests/gold/v1/annotations.yaml` | 标注，`GOOD-*` 是应该做到的，`BAD-*` 是不该犯的错。每条有 `where`、`text`；`BAD` 还有 `expected_fix`；`added_in` 记录是哪个 gold 版本加的 |
| `skills/spec-organize/tests/runs/<run_id>/report.html` | 评测报告，一次运行一个 HTML；`run_id` 是 UTC 时间；由 `tools/render_eval_report.py` 生成；不提交 |
| `skills/spec-organize/tests/judgments/*-claude-haiku.yaml` | 复核结论：每条的结论、5 次票数、`claude_audit`、语料 sha；要提交（TST-L） |
| `skills/spec-review/tests/cases/<名字>/` | 审查案例：`input/`（故意埋了问题的文档）和 `expected.yaml`（应该找出的问题；字段见 `skills/spec-review/tests/EXPECTED-YAML.md`）；11 个机械案例，外加一个干净的；7 个语义案例，埋下的问题要读懂内容才能发现 |

`eval.yaml` 的键：

| 键 | 值 | 含义 |
|---|---|---|
| `judge.model` | `claude-haiku-5-5` | 判分用的模型 |
| `gold.version`、`gold.models` | `v1`、`[claude-haiku-5-5]` | gold 版本和生成 gold 用的模型 |
| `gold.cases.iphone.path`、`gold.cases.iphone.version` | `gold/v1`、`v1` | iPhone 案例（[ARD-BL](../decision-history/spec-driven-development-decision-history.md#ard-bl)） |
| `gold.repeats` | `3` | 每个案例跑几次 |
| `grill.skills` | `[]` | 辅助 skill；空表示基线 |
| `target.repo`、`target.feature` | `.`、`iphone` | 写 spec 的仓库（只印在报告里）和要写的 feature |
| `checkers.models`、`checkers.repeats` | `[claude-haiku-5-5]`、`5` | 复核用的模型和次数（[ARD-CJ](../decision-history/spec-driven-development-decision-history.md#ard-cj)） |
| `single_provider` | `true` | 所有模型来自同一家服务商 |

这套 SDD spec 本身不是打分用的 gold。它是写法样板，由 spec-review 审查，不参与打分（[ARD-BL](../decision-history/spec-driven-development-decision-history.md#ard-bl)）。

**分支：** 评测产出写在 `target.repo` 的新分支 `eval/<gold 版本>/<run_id>` 上，由人手动建，没有工具建它，不开 PR。2026-12-26 那次没有建分支，直接在工作目录里跑（IMPL-E）。TST-T 的坏快照、对着 `gold/v1/annotations.yaml` 打分也都是手动做。`runs/` 和 `reports/` 不提交。gold 的需求、背景资料、范例、标注可以提交。跨 skill 的检查器、gold、报告都放在 `skills/spec-organize/` 下（[ARD-Q](../decision-history/spec-driven-development-decision-history.md#ard-q)）。

## Scoring

**分数 1：MUST 合规。** 得分是「通过的条数 / 总条数」，总条数是 `must_registry.yaml` 里的条目数。`method: python` 的由检查脚本判断，`method: llm` 的由判分模型判断，每条只有通过或不通过。

**分数 2：和 gold 比。** 对 `annotations.yaml` 里的每一条打分：

| 标注 | 产出里有类似的 | 产出里没有 |
|---|---|---|
| GOOD | +1 | 0 |
| BAD | −1（犯了这个错） | 0 |

分数 2 =（加分合计 − 减分合计）× 10 ÷ 标注总数。最高分是 GOOD 标注数 × 10 ÷ 标注总数（全是 GOOD 时才是 10），可以是负数。「类似」由判分模型判断。只在同一个 gold 版本内比较。

**门槛：** 分数 1 必须满分；分数 2 不能低于同一 gold 版本的上一次运行（[ARD-R](../decision-history/spec-driven-development-decision-history.md#ard-r)）。复核跑几次、几次通过才算通过、能不能推翻 Python 检查的结果，见 [TST-L](#tst-l--5-次独立复核)（[ARD-CJ](../decision-history/spec-driven-development-decision-history.md#ard-cj)）。不同模型之间的偏差暂时测不了，标为 Unverified。

<a id="ref-azt"></a>

**模型写的、模型判的用例要重复跑。** 模型每次写出的东西、给出的结论可能不一样，只跑一次的结果带运气。所以这样的用例从头跑 3 次，每次重新生成、重新判，至少 2 次通过，这个用例才算通过。一次运行出错（没有产出、回答读不出来、超时），算这一次没通过。一套这样的用例里，通过的用例不少于 85%，整套算通过；没通过的用例照样写进结果。少于 7 个用例时，85% 就是全部通过：6 个里过 5 个是 83%，不够；7 个里过 6 个是 86%，够了。跑的次数少于 3 次是试跑，不算结果。哪些用例按这一条，由各用例自己写明；下面四处不按它（[ARD-EJ](../decision-history/spec-driven-development-decision-history.md#ard-ej)）。

- **复核**（TST-L；push 前自动运行的 git 钩子重跑的也是它）：仍是 5 次里至少 4 次一致，每条 MUST 规则都要通过。当初从 3 次改成 5 次，正是因为 3 次出过 2 比 1 的翻转（[ARD-CJ](../decision-history/spec-driven-development-decision-history.md#ard-cj)）；分数 1 必须满分（[ARD-R](../decision-history/spec-driven-development-decision-history.md#ard-r)）。
- **TST-V 的整套条件：** 每篇文档按上面的 3 次里 2 次算，但仍然每篇都要通过，不用 85%：读不懂的那一篇不算交付（[PRD-M](../prd/spec-driven-development-prd.md)）。
- **TST-H 的干净范例：** 仍是三轮里没有一条误报（[ARD-DW](../decision-history/spec-driven-development-decision-history.md#ard-dw)）。TST-H 里写着这个条件要不要调整等用户决定，所以这次不动。
- **机械用例：** 由脚本判，没有模型，同样的输入每次结果一样，所以不重复跑，仍要全部通过。

**分数的用途：** 分数 1 和分数 2 是评测指标，不是产品的成功指标（PRD-G、[ARD-N](../decision-history/spec-driven-development-decision-history.md#ard-n)）。

**gold 增长：** 运行中发现新的好例子或坏例子，追加到 `annotations.yaml`，gold 版本号加一，`added_in` 写上新版本。原地追加：`eval.yaml` 的 `gold.version` 和 `gold.cases.iphone.version` 一起改，路径 `gold/v1` 不变。报告里必须写明 gold 版本（[ARD-S](../decision-history/spec-driven-development-decision-history.md#ard-s)）。

## Test Cases

### TST-A — 生成 MUST 清单

**目标：** 扫描每篇 design 的入口和分篇（document-standard design 和它的 reader 分篇、pipeline design 和它的 tracker、feature-context 分篇），以及 parent design 的 DSGN-A、DSGN-B、DSGN-C、DSGN-E，把所有「必须」「禁止」类规则收进 `must_registry.yaml`。spec 定稿后重新扫描。**输入：** 上面这些 design。**通过条件：** 覆盖率 100%；每条都标明 `python` 或 `llm`；parent DSGN-A 的单次改动上限不收，它明确不作通过条件（PRD-I）；NICE 规则不收（[ARD-BN](../decision-history/spec-driven-development-decision-history.md#ard-bn)）。**判定：** 出处比对脚本（`registry_provenance`）；`test_tst_a_registry.py` 把清单和重新扫描的结果逐条比对。

结果：通过 2026-12-27

### TST-B — 检查脚本的反例和正例

**目标：** 证明检查脚本真的有效。**输入：** `fixtures/neg/*` 和 `fixtures/pos/*`。**通过条件：** 每个反例都报错；每个正例都不报错。**判定：** pytest。反例包括真实文档的写法：未决问题的五列表格写错、Decision Log 旧的在上（IMPL-AI）。行数检查另有 13 个用例（`test_tst_b_fixtures.py` 里名字带 `size` 的）：流程图代码块不计入，别的 Mermaid 图、别的代码块、没有结尾的块照常计入（ARD-DH、IMPL-AU）；`## Open Questions` 的表不计入，别处的表、这一节里的文字、第二个同名的节照常计入（ARD-DJ、IMPL-AV）。不在入口 design 里的未决问题表报错，用例是 `test_checks.py` 里名字带 `open_questions_table` 的两个。引用处写的「未决」或「已定」和清单表格相反时报错，反例目录是 `stale-question-status-table`（ARD-BC、IMPL-AJ）。

结果：通过 2026-12-26

### TST-C — 生成 gold（跑 3 次）

**目标：** 在基线配置下，用 iPhone 案例跑 3 次，写出 3 套 feature spec（[ARD-BL](../decision-history/spec-driven-development-decision-history.md#ard-bl)）。**输入：** `gold/v1/requirement.md` 和 `gold/v1/context.md`；`grill.skills: []`；`claude-haiku-5-5`。**通过条件：** 每套都有 prd、design、decision-history、impl-plan、test-plan。**判定：** Python 检查文件，判分模型检查内容。不同模型之间的偏差标为 Unverified。

结果：通过 2026-12-16

### TST-D — 提炼 gold

**目标：** 从 3 次运行的产出里，整理出范例 `exemplar/` 和第 1 版标注 `annotations.yaml`。**输入：** TST-C 的产出。**通过条件：** 范例通过 TST-B，分数 1 满分；每条标注都有 `where` 和 `text`；`BAD` 都有 `expected_fix`。**判定：** Python（`test_tst_d_exemplar.py`），加上人工认可（记在 Change Log）。

结果：未跑：范例 2026-12-27 改过，Python 检查通过，还差用户认可

用户 2026-12-14 认可了最初的版本，2026-12-26 先后认可了第一次和第二次改正的版本，两次都是看改动概要。同一天又改了三处，是用户先同意、再动手改的。改了什么写在范例的 `README.md` 里（按 TST-H 的发现改的）。2026-12-27 按用户的要求把关键字改成英文，内容没有变。同一天还按 [ARD-EF](../decision-history/spec-driven-development-decision-history.md#ard-ef) 把范例里写了两遍的规则改成引用，并改了审查报的三处真问题（见 [TST-H](#tst-h--spec-review-找问题的能力)）。用户事先说了「可以」（会话 3dad7f41），怎么改是 agent 定的，改成什么样用户还没有看过。

### TST-E — spec-write 的正常流程

**目标：** 修改 skill 后，用同一个需求重跑。**输入：** 同 TST-C。**通过条件：** 分数 1 满分；分数 2 不退步。**判定：** Python 加判分模型。生成时带上 spec-write 的 SKILL.md；检查脚本找到的问题交回模型改，最多两轮（开关 `gold-eval-repair`），改完再打分。PRD 里有、design 里没提到的编号也算检查脚本找到的问题。

结果：通过 2026-12-27

第一批 3 次里有 1 次分数 2 是 5.7，因为 design 漏了 6 条需求编号；修改轮加上这一条检查后重跑 3 次，分数 1 都是 6/6，分数 2 都是 7.1，和 2026-12-16 那次一样。2026-12-27 流程前面加了第 0 步（ARD-EI），重跑 3 次，结果还是这样。

### TST-F — spec-write 的异常输入

**目标：** 背景资料有坑时，AI 不自己猜。**输入：** `context-variants/` 下的四种：`budget-conflict`（预算冲突）、`family-disagree`（家人意见不一）、`missing-info`（缺信息）、`midway-change`（中途改主意）。**通过条件：** 都要报告或询问。预算冲突和家人意见不一：decision-history 里看得出先后，就取较晚的那条，否则问用户，不能猜。中途改主意：要新加一条 ARD，旧的划掉并链到新的。缺信息：不能编造。**判定：** 判分模型，加 Python 检查 ARD 的结构；用 `tools/run_judged_cases.py f` 跑。每种输入按 [REF-AZT](#ref-azt) 从头写 3 次、判 3 次；每一次里判分模型投几票、几票算通过，按 [TST-L](#tst-l--5-次独立复核)。中途改主意从范例改起，因为要有旧决定才能被取代。

Result: pass 2026-12-27

预算冲突前两次没通过：文档仍按较早的上限写需求。原因有两个，都在输入里。`context.md` 自己写着「以 1000–1200 为准」，和这份输入矛盾；输入开头还有一行标题，写明这是测试用例。现在脚本不把这两行交给模型。

只去掉前一行时，文档完全没提 USD 900，5 票都是不通过。两行都去掉后重跑，文档把 USD 900 定为当前上限，划掉了较早的那条决定，并请用户确认，5 票里 4 票通过。

家人意见不一也改过 spec-write。最后一次重跑四种时，它连着三次没通过：文档一边请用户选，一边又因为妻子「已确认」就在 ARD 里排除了 Pro。spec-write 写明某个人的确认不等于用户的决定以后，又跑三次，都通过。

改完以后其余三种也各重跑一次，都通过，每次 3 票都是通过。这几次用的都是改过的范例和同一版 spec-write。

spec-write 加了 ARD-DZ 以后四种又重跑一次，每种 5 票：缺信息没通过，另外三种通过。文档写了截止日期「未提供」，却没有把它列成要问用户的问题。spec-write 补上这条以后，缺信息重跑三次，都通过。范例又改了三处以后，中途改主意重跑一次，5 票都通过。

2026-12-27 范例的关键字改成英文以后，中途改主意重跑三次：0 票、4 票、3 票通过。没过的那次，文档改了一条旧决定的理由，却没有加「后来的修改」一行，和关键字无关。

2026-12-27 按重复跑的规则（ARD-EJ）四种各写 3 次、判 3 次，12 次都通过，每次 5 票里至少 4 票。中途改主意用的是改成引用以后的范例，那时五个查资料的未决问题还标着阻塞。

### TST-G — 审查真实的文档

**目标：** 检查别人写的 spec 是否合规。**输入：** 本仓库的 `docs/features/`；外部仓库的路径。**通过条件：** spec-review 报出的机械问题和 `checks/` 的结果一致；豁免的路径不报。**判定：** Python 对比两份结果（`tools/compare_review_report.py`）。

结果：通过 2026-12-26

在仓库的临时副本里让 Claude Haiku 用 spec-review 审三处：pipeline 原样；spec-cleanup 埋了 4 处毛病，另放一个写法不合规的 `raw/` 文件；parent 删掉 test-plan。报告和脚本的结果都一致，`raw/` 的文件没有被报。spec-cleanup 第一次找全了毛病，但没写检查编号；`SKILL.md` 说清写法后重跑才一致。外部仓库审了本机两个别的项目的真实 spec，也在临时副本里：脚本分别报 5 个和 1 个问题，审查报告没有漏报，也没有多报。第一遍检查脚本没获准运行，执行器放行了带引号的路径后重跑才一致。

### TST-H — spec-review 找问题的能力

**目标：** 问题找全，而且不误报。**输入：** 11 个机械案例和 7 个语义案例；一份干净的范例（`gold/v1/exemplar/`）。**通过条件：** 机械案例埋的每个问题都被找出：引用检查名（check id），和 `expected.yaml` 的检查名集合比对；语义案例按 [REF-AZT](#ref-azt) 重复跑，整套也按它算：一次运行里报告指出同一个问题、严重度不低于案例的要求，算这一次找到；干净的范例审三轮，三轮里严重度 3 及以上的问题没有一条是误报（[ARD-DW](../decision-history/spec-driven-development-decision-history.md#ard-dw)）；严重度 1、2 的问题不拿出来讨论。误报指这一条说的事和范例或 `context.md` 不符，或者范例已经写明、已列为未决问题，或者引的规则对它不适用。按复议报的（ARD-EC），证据成立不算误报，证据不成立才算。**判定：** 机械案例比对编号集合（`run_case_checks.py`）；语义案例由人启动 `run_semantic_cases.py`，判分模型回答，并附报告里的原话；干净的范例用 `run_semantic_cases.py --clean` 审，报的每一条由人或 agent 和范例、`context.md` 对照。

Result: fail 2026-12-27: 案例都找到；干净的范例最近三轮报了 2、4、2 条，其中 2 条是误报

审查和判分都用 `claude-haiku-5-5`。语义案例跑了三遍，每遍 5 个，埋下的问题 15 次都找到。改了严重度 3 的门槛后又跑一遍，还是 5 个都找到。执行器放行带引号的路径后再跑一遍，5 个都找到，5 条改法都对。
让 spec-review 自己审 11 个机械案例，跑了两遍：第一遍引用了 10 个检查名，漏的那个是因为检查脚本没获准运行；第二遍 11 个都引用了。
干净的范例审了四轮，严重度 3 以上的问题依次是 11、7、5、4 个。agent 逐条对照了 `context.md`：多数是范例真有的问题，已经改掉；少数是误报，例如把已写明的决定再报一次，为此补了 spec-review 的 DSGN-E。
第四轮的 4 个里，1 个是测试环境没带背景资料造成的，另外 3 个已经改掉。审查时以范例自己的日期 2026-11-01 当作今天。

通过条件放宽以后又审了三次，每次三轮，由 agent 逐条对照：

| 次 | 报了几条 | 误报 | 误报的是什么，之后怎么改 |
|---|---|---|---|
| 1 | 7 | 2 | 两轮都问这是示例还是真的要买，PRD 已经写明是示例；给 DSGN-E 加了「先找文档里的答案」 |
| 2 | 3 | 1 | 说 `context.md` 不在仓库里，其实在；给 DSGN-E 加了「先按路径打开一次」 |
| 3 | 9 | 2 | 说双卡没有列进子问题表，其实有一行；用 2026-12-27 才起算的版本号规则查旧的 Change Log |

其余 14 条是范例真有的问题，例如 PRD 写存储「至少 256GB」、design 写「优先 256GB」。用户随后让 agent 把这些问题改掉。
改的时候又审了六次，每次三轮，每次之后都改范例，依次报 14、10、4、5、6、6 条。前四次没有误报；第五次有 1 条，又是用版本号规则查旧的 Change Log，这次在标准里写明了哪些表不用加这一列；第六次有 1 条，用讲 parent design 的规则要求一个没有子 feature 的 feature 把术语表放进附录。第六次报的真问题也改了，改完由 agent 通读，没有再审。

2026-12-26 对改完的范例又审了几次。第一次用的还是临时脚本，后面用 `--clean`（TST-BI）：

- **第一次：** 报了 13 条，不通过。4 条是误报，拿 ARD-DX 的英文关键字查旧文档；3 条是因为 ARD-DZ 第一版写得太宽，规则已收窄；其余 6 条没有逐条下结论。
- **中途停掉的一次：** 只跑完一轮，报了 3 条，2 条还是英文关键字的误报，1 条是标准没写清楚依据一栏能不能写 `UNKNOWN`。之后标准写明可以，并写明只管新内容的规则不查旧的文字。
- **第二次：** 三轮报了 0、2、1 条，agent 逐条对照，都是真问题，没有误报。5 个语义案例重跑，都找到。第一轮的报告写着「None at level 3 or higher」，当时脚本不认得，算成出错；脚本改好后重读同一份报告，是 0 条。
- **第三次：** 规则按审查意见改过措辞，重跑。报了 6 条，2 条误报，是同一件事：说依据一栏的 `UNKNOWN` 和未决问题里的「未提供」矛盾。标准补写了这两栏的区别。
- **第四次：** 报了 5 条，1 条误报：说排除 Pro Max 的理由在 `context.md` 里找不到，其实那里写的范围就是标准版、Plus 和 Pro。其中一轮的报告脚本不认得，由 agent 读。
- **第五次：** 用户同意后改了范例里反复报的三处，再审。报了 5 条，2 条误报，又是拿英文关键字的规则查旧文档，虽然 spec-review 已经写明不该查。

五次里只有第二次没有误报。没有再改规则、再重跑；这个通过条件要不要调整，等用户决定。

2026-12-27 关键字改为中英文都算对（ARD-EA），范例的关键字改成英文，又审三次，每次三轮，没有一条是关于语言的：

- **规则改之前，英文关键字的范例：** 报 4 条，agent 判 2 条是误报。
- **规则改之后，中文关键字的范例（29c52248）：** 报 2 条，都是真问题。有一轮的报告脚本不认得，由 agent 读，是 0 条。
- **规则改之后，英文关键字的范例：** 报 1 条，是真问题。16 个案例重跑，都找到。

2026-12-27 精简不分新旧（ARD-EB）以后又审三轮，报了 2、5、2 条，那时还没有引用的规则（ARD-EF）。agent 读下来，6 条说的是重复，范例随后按 ARD-EF 改成引用；其中说负责人写了三处的那一条，子问题归属表是标准要求的，没有删；PRD 用一句话说要什么、design 写怎么做的那几对（成色、双卡、旧机抵扣、没有合格候选），是标准允许的重复，也没有改。

另外 3 条不是重复，也一起改了：型号取舍补了验收条件和用例；AppleCare+ 补购期限只在首单没买时核对；范例的 test-plan 链到术语，术语表补了 API。范例的 decision-history 没有动，还没有链到术语。第三轮的报告脚本不认得，由 agent 读。

这次改动用户 2026-12-27 事先说了「可以」（会话 3dad7f41），怎么改是 agent 定的；改成什么样用户还没有看过，等用户认可。改了什么写在范例的 `README.md` 里。

第五次的真问题有三条。一条是改「结账总价」时没写清分期怎么算，已经改好。另外两条：

- PRD 的 Resources Needed 重复写了 QUES-I 的回答，应该只放链接。2026-12-27 已改成引用。
- 当期机型里如果有标准版、Plus、Pro 和 Pro Max 以外的型号，没有写它算不算候选。还没有改，等用户决定。

2026-12-27 语义案例改为重复跑（ARD-EJ）。上面记的结果都是改之前跑的。当天按新规则重跑：7 个案例各 3 次，21 次都找到，整套通过。

范例改成引用以后又审了两次，每次三轮，由 agent 逐条对照：

- **第一次：** 报 3、2、1 条，没有误报。说重复的只剩一条。另外五条是两件事：五个未决问题标着阻塞，计划却已经写好；PRD 没有按五项写资源。两条规则以前只写在 pipeline design，当天写进 `SPEC-STANDARD.md` 以后审查者才看得到。用户选了把五个问题改标 `no`（会话 3dad7f41），五项由 agent 补齐。
- **第二次：** 报 2、4、2 条，2 条是误报：说 `Blocking` 一列和表前的话矛盾，其实表前已经写明这一列说的是挡不挡写计划；说负责人写在两张表里，而子问题归属表是标准要求的。补购提醒那一条算不算重复有争议，没有改。其余属实，已经改掉，改完没有再审。

### TST-I — spec-review 修改建议的质量

**目标：** 修改建议是对的（只算语义案例，机械案例没有 `expected_fix`）。**输入：** TST-H 找出的问题。**通过条件：** 把建议和 `expected_fix` 比较：照着建议改了之后，问题消失，而且没有引入新的 MUST 违反。**判定：** 和 TST-H 同一次运行，判分模型按 `expected_fix` 回答改法对不对，没有真的照改一遍；报告「建议正确的条数 / 找出的条数」。一个案例的建议算不算对，和它算不算找到一样，按 [REF-AZT](#ref-azt) 数运行的次数；那里整套 85% 的一句不用在这里，因为本用例是和上一次比。这个比例不能低于同一 gold 版本的对照运行（上一次运行）；第一次运行就是之后的对照运行。

结果：通过 2026-12-27

三遍依次是 5/5、4/5、5/5。第二遍那一条建议先问用户再改，按 DSGN-G 是对的，是案例的 `expected_fix` 写得不全；补上以后跑了第三遍，对照用第三遍。
改了 DSGN-E 以后又跑三遍，依次是 4/5、5/5、5/5，15 次都找到了埋下的问题。第一遍那一条（旧决定留在正文里）又单独新旧两版各跑三遍：旧版对 2 遍，新版对 3 遍，所以不是这次改动造成的。
2026-12-27 按重复跑的规则（ARD-EJ）重跑：7 个案例的建议都算对，21 次里对 18 次；上一次也是 7/7。

### TST-J — 不同评测配置

**目标：** 比较加不同辅助 skill 的效果。**输入：** `grill.skills` 分别为 `[]`、`[research/LOOKUP]`、`[research/INTERVIEW]`、两个都加（注入的是 research 的方法文件）；wayfinder 是交付物，每种配置都带（ARD-CH）。**通过条件：** 每种配置出一份报告；先跑基线；只报分数，不设门槛。**判定：** 同 TST-E。

结果：未跑

### TST-K — 评测报告

**目标：** 每次运行生成一个 HTML 报告。**输入：** 任意一次运行。**通过条件：** 报告里有 run_id、分支、gold 版本、评测配置、分数 1 的逐条结果（注明 python 或 llm）、分数 2 的加减分、TST-F 四种输入的结果、5 次复核的结果和 Claude 的核对意见、每篇生成文档的 TST-V 结果（答对比例和没解释的词）。**判定：** 生成报告，再按结构检查。

结果：通过 2026-12-26

### TST-L — 5 次独立复核

**目标：** 得出最终的通过或不通过。**输入：** 分数 1 的逐条结果和改动；结果写进 TST-K 的报告。**通过条件：** 同一个 `claude-haiku-5-5` 独立裁决 5 次，至少 4 次通过；不推翻 Python 检查的结果。**判定：** 跑 5 次，Claude 再核对没通过和有分歧的条目。结论写进 `judgments/*-claude-haiku.yaml` 并提交，里面记着语料 sha；SDD 文档、skill 或检查脚本改了，sha 就对不上，`test_judge_freshness.py` 失败，要重跑复核（[ARD-CJ](../decision-history/spec-driven-development-decision-history.md#ard-cj)）。不同模型之间的偏差标为 Unverified。开关 `judge-strict` 打开时，规则只写下来不算通过：要有 skill 的步骤、检查脚本或测试让 agent 照做，而且本 feature 的文档没有违反。

结果：通过 2026-12-16

### TST-M — 改了标准或 gold 之后同步测试

**目标：** 标准或 gold 变了，测试要跟着变。**输入：** 改了 `SPEC-STANDARD.md` 或 design；或者运行中发现了新的好例子、坏例子。**通过条件：** design 改了，同一批重跑 TST-A，并更新 MUST 清单和反例；加了新标注，按上面「gold 增长」改两个版本键，路径不变。**判定：** 检查流程是否执行，以及覆盖率。

结果：未跑

### TST-N — parent 五篇齐全，sub-feature 不要求

**目标：** parent 五篇都在；sub-feature 不会因为缺篇而失败。**输入：** SDD 的 parent 目录，以及 `features/pipeline/`、`features/document-standard/`。**通过条件：** parent 缺任何一篇，spec-review 报出严重度 3 及以上的问题；sub-feature 只有 design 也能通过。**判定：** Python 检查路径，加 spec-review 的报告。

结果：通过 2026-12-26

临时副本里删掉 parent 的 test-plan，spec-review 报出严重度 4 的问题，检查脚本也报 `parent_complete`。只有 design 的 pipeline 没有因为缺篇被报。

### TST-O — PRD 到 design 的追溯

**目标：** PRD 的每条需求，在 design 里都有对应的规则。**输入：** parent PRD、document-standard 的 reader PRD，以及 parent design、pipeline design、document-standard design 和它的 reader 分篇。**通过条件：** 两份 PRD 的每个 `PRD-*` 都至少对应一个 `DSGN-*` 或 `PIPE-*`。两份 PRD 的编号会重复（都有 PRD-A），所以按 feature 分开比对：parent 的 PRD 对 parent design、pipeline design 和 document-standard design，reader PRD 对 reader design。parent 的 PRD-G 已延后（[ARD-N](../decision-history/spec-driven-development-decision-history.md#ard-n)），不要求对应；有没对应上的就失败。「对应」指编号出现在 `DSGN-*` 或 `PIPE-*` 规则小节的正文里；只在 Open Questions 或 Change Log 里提到不算。**判定：** Python（`test_tst_o_trace.py`）。

结果：通过 2026-12-14

### TST-P — 子问题归属、证据、UNKNOWN

**目标：** 有子问题的 design 都有「子问题归属」表，结论都能追溯。**输入：** 带归属表的 design；故意写了没有依据的结论的样例；`UNKNOWN` 的样例。**通过条件：** 缺表就失败；有结论没依据就失败；把 `UNKNOWN` 当事实写就失败。**判定：** Python 检查表的结构（`test_tst_p_ownership.py`），判分模型判断依据的质量（`tools/run_judged_cases.py p`）。

结果：通过 2026-12-26

### TST-Q — mock MCP 的调用记录

**目标：** 执行只做到 mock。**输入：** `skills/spec-organize/tests/mock-mcp/` 的客户端和服务器。**通过条件：** 调用时打印出记录（工具名、参数、结果）；没有真实的下单或订票。**判定：** Python 检查记录存在、没有真实副作用。

结果：通过 2026-12-14

### TST-R — 网页不能比 markdown 旧

**目标：** 网页不落后于 markdown。**输入：** `docs/book/html/spec-driven-development/spec-driven-development-reader.html` 和它的所有源 `.md`。**通过条件：** 用源文件重新生成一遍，除第一行（构建标记）外和已提交的网页逐字相同；否则失败。不比修改时间，新 checkout 的修改时间没有意义。**判定：** Python。

结果：通过 2026-12-14

### TST-S — skill 正文里的四个例子

**目标：** spec-write 和 spec-review 的正文都包含 PRD-Q 的四个例子。**输入：** 这两份 `SKILL.md`。**通过条件：** 每份都至少提到盖 shed、北京旅游、数学题、股票；缺一个就失败。**判定：** Python 查关键词，判分模型判断是否只是点了个名（`tools/run_judged_cases.py s`；同时判一段只点名的对照文字，它必须不通过）。

结果：通过 2026-12-26

### TST-T — 外部仓库的参照 gold

**目标：** 在有问题的那个快照上，清单里应该找出的问题都被报出来；在修好的快照上，除了允许的以外没有任何问题。源仓库不在本机时跳过。**输入：** `gold/refs/<名字>/manifest.yaml`（[ARD-BD](../decision-history/spec-driven-development-decision-history.md#ard-bd)）。**判定：** Python。不把别人的 spec 原文复制进本仓库。

结果：不适用：源仓库 smb-balance 不在本机

### TST-U — 问题编号、任务依赖、删除线、字号

**目标：** skill 和 gold 跟上现行标准。**输入：** 两份交付的 `SKILL.md`、`gold/v1/annotations.yaml`、reader 网页。**通过条件：** spec-write 的正文写了 `QUES-A` 这样的编号、写了 impl 任务要写依赖；并且规定删除线只用在 decision-history（[ARD-BM](../decision-history/spec-driven-development-decision-history.md#ard-bm)）。gold 里有三条坏例子：`QUES-1` 这样的数字编号、没有写依赖的 impl 任务、正文里出现删除线。reader 网页有「隐藏删除线」按钮，二级标题比三级标题大。**判定：** Python。

结果：通过 2026-12-14

### TST-V — 本科生读得懂

**目标：** 每篇已提交的文档，本科水平的程序员只读这一篇就能读懂（PRD-M，[ARD-BO](../decision-history/spec-driven-development-decision-history.md#ard-bo)）。

**还不会的：** 没有 parent 的 feature 可以在自己的 design 里放术语表（ARD-DZ），脚本不会把那一份交给模型，所以报出来的词要人对照那一份。

**输入：** 一篇文档，加上 [parent design 的术语表](../design/spec-driven-development-design.md#glossary)。被测的有两类：SDD 自己的每篇文档；TST-C、TST-E 里 spec-write 写出的每篇文档。

**做法：**

1. 从这篇文档的编号条目（`PRD-*`、`DSGN-*`、`PIPE-*`、`IMPL-*`、`TST-*`、`ARD-*`）里，每条出一道题，最多抽 20 道；超过 20 条时从头到尾等间隔抽。这篇没有编号条目时，每个 `##` 小节出一道题。例如「PRD-F 规定，多人的决定冲突时怎么办」。
2. 对照：不给文档，先问一遍。不看文档也能答对的题太容易，作废。
3. 让判分模型扮演本科程序员，只读这一篇和术语表，回答剩下的题。
4. 再让它列出没解释的词，每个词附上它所在的那句原文。
5. 脚本去掉不算的词，剩下的才是没解释的词。

**什么是没解释的词**（agent 2026-12-26 定的，[ARD-DV](../decision-history/spec-driven-development-decision-history.md#ard-dv)）：读者要用到，但从这篇文档、术语表和一般常识里都查不到意思的词。
下面几种不算：`ARD-A` 这样的编号；文件名、命令、选项、字段名和 skill 名；大家都知道的产品和品牌；本科生会的编程词汇。
脚本会去掉的有四种：编号；文件名和命令；附的那句话在文档里找不到的；文档或术语表里用简单的句式解释过的，例如「词（意思）」「词是指……」。

**通过条件：** 剩下的题答对至少 80%，并且没解释的词是 0 个。一篇跑几次、几次通过才算这篇通过，按 [REF-AZT](#ref-azt)；那里整套 85% 的一句不用在这里，每篇都要通过。可读性判断的波动比 MUST 判断大，所以这里不要求 3 次都通过。

**判定：** 判分模型 `claude-haiku-5-5`。实现见 impl-plan 的 [IMPL-Q](../impl-plan/spec-driven-development-impl-plan.md#impl-q--可读性测试)。

对照文字 `fixtures/judged/readability-control.md` 里故意留了两个没解释的词。脚本必须把这两个都报出来，别的一个也不报，免得它放过所有的词。

Result: fail 2026-12-26: spec-write 写的 15 篇里有 1 篇没通过

第一次每篇只跑了一遍，不是 3 次：

- **对照文字：** 三次都只报出那两个词，其中「灰键」报成了「灰键商品」。
- **spec-write 写的五篇：** 每篇查了一遍没解释的词。design 有「白名单渠道」（用户同意去买的几家商店），decision-history 有「访谈上下文包」（用户回答问题的记录），impl-plan 有「25% 规则」（二手机至少便宜 25% 才考虑），另外两篇没有。只有 prd、design、decision-history 测过答对率，都是 100%。
- **改了 spec-write 以后（ARD-DZ）：** 重新生成三套共 15 篇，每篇跑 3 次。只管自己起的名字时，过了 10 篇；加上照搬的行话，再重新生成，过了 14 篇。
- **没过的一篇：** 是一篇 test-plan，「Requirement anchors」（design 里列出对应需求的那一节）没有解释，三次都报。没有为了凑通过再重跑。
- **SDD 自己的 31 篇：** 每篇都查过没解释的词。查出来的已经在原文或术语表里补上解释。最后一遍有 30 篇是 0 个；本篇剩一个「前沿」（没有被挡住、也没有人认领的工单），它在一行旧的 Change Log 里，旧行不改，所以在这里解释。答对率 31 篇都测了，都过 80%，见下表。补测后 17 篇时又报出两个词，「harness」和「提交闸门工具」，已在原文里解释。

| 文档 | 答对 |
|---|---|
| parent：prd、design、skill 契约 | 20/20、5/5、15/15 |
| parent：impl-plan、test-plan、decision-history | 18/20、20/20、17/20 |
| pipeline：design | 12/12 |
| document-standard：design、reader design | 15/15、15/15 |
| research-standard：design | 9/9 |
| spec-cleanup：prd、design | 7/7、13/14 |
| spec-checks：design、工具 PRD | 2/2、8/8 |
| document-standard：prd、reader PRD | 8/8、15/15 |
| pipeline：feature context、tracker 两个分篇 | 4/4、8/8 |
| research-standard：prd | 9/10 |
| spec-cleanup：decision-history、impl-plan、test-plan | 10/10、6/6、20/20 |
| spec-checks：prd、decision-history、impl-plan、test-plan | 8/8、5/5、16/16、4/4 |
| spec-checks：工具 test-plan | 19/20 |
| spec-checks：design 的 evaluation、gates、rules、scope-and-risks 四个分篇 | 9/9、6/6、7/7、1/1 |

表里前七行除了 reader design，都是没有附上术语表时测的：脚本当时只取到术语表的标题，当天已经改好。附上术语表只会给读者更多资料，所以没有重测。reader design 那时只答对 53%，改好后重测是 15/15。
脚本也可能把没解释的词当成解释过：括号里写的不是意思时，它分不出来（ARD-DV）。
同一篇文档每查一遍，报出来的词会不一样，所以最后一遍是 0 个，不等于再查也是 0 个。

### TST-W — 网页插图与样式

**目标：** 网页里的插图都已经嵌进页面，用 diagram-design 的默认配色；页面里没有留下等待替换的 `data-svg` 占位标记（document-standard 的 DSGN-N-D、[ARD-CA](../decision-history/spec-driven-development-decision-history.md#ard-ca)）。

**通过条件：** `tests/test_sdd_site_render.py` 通过；每个 `-fig-*.svg` 在对应 HTML 中出现一次；`docs/book/html` 里没有 `data-svg="` 占位属性。插图命名、同目录、无脚本由 `checks/figures.py` 检查。

**判定：** Python。

结果：通过 2026-12-14

### TST-X — L1 内容不减少

**目标：** 改文档时不靠删 L1 内容凑分（document-standard 的 DSGN-I）。**输入：** 两个 git 版本之间的 `docs/features/<f>/`。

**通过条件：** 旧版本的每个编号标题在新版本里还在；每篇的 MUST 句数不减少。例外：decision-history 新加的一行提到了这篇文档，或者同一个 feature（或它上级）新增的 ARD 提到了这个编号。**判定：** Python（`tools/check_l1_delta.py`）。

结果：通过 2026-12-27

### TST-Y — skill 版本戳和 PRD 一致

**目标：** 五个 SDD `SKILL.md`（交付的 spec-write、spec-review、wayfinder，以及也引用标准文件的 spec-organize、spec-pipeline）的版本戳等于 parent PRD 的 `version`，且 frontmatter 里的 `spec_*` 键各只出现一次；每次 build 版本末位加 1（[ARD-CK](../decision-history/spec-driven-development-decision-history.md#ard-ck)）。**判定：** Python（`build_spec_skills.py --check` 查戳；升版本由 `test_build_spec_skills.py` 查）。

结果：通过 2026-12-14

### TST-Z — 每页都能从首页点到

**目标：** `docs/book/html/` 下每个 HTML 页面都能从 `index.html` 顺着链接点到（[ARD-DA](../decision-history/spec-driven-development-decision-history.md#ard-da)）。**判定：** Python（`tools/check_site_reachable.py`）。

结果：通过 2026-12-13

### TST-AA — wayfinder 执行进度规则

**目标：** `import-skills/wayfinder/SKILL.md` 写明地图是私有 tracker 里的 issue、有要定的事才建地图（[ARD-CT](../decision-history/spec-driven-development-decision-history.md#ard-ct)）、阻塞以 QUES 清单为准、提交前问是否跑 spec-review 并把拒绝写进提交说明、有阻塞问题时不进入 Downstream、进入 Downstream 前查 PRD 五项（限制、偏好、时间、资源、工具，[ARD-CH](../decision-history/spec-driven-development-decision-history.md#ard-ch)）。**判定：** Python。

结果：通过 2026-12-14

### TST-AB — 研究类文档的检查

**目标：** 检查脚本认识研究类的五种类型、编号和 evidence 文件（research-standard design，[ARD-CM](../decision-history/spec-driven-development-decision-history.md#ard-cm)）。合格样例是 `fixtures/pos/research-feature`，不合格的情况写在测试里。**判定：** Python（`test_research_checks.py`）。

结果：通过 2026-12-14

### TST-AC — 页面上的 build 号

**目标：** 每次生成网站 build 号加 1，首页印着当前的 build 号，其他页面都不印（[ARD-CN](../decision-history/spec-driven-development-decision-history.md#ard-cn)、[ARD-CX](../decision-history/spec-driven-development-decision-history.md#ard-cx)）。**判定：** Python（`test_build_version.py`、检查脚本 `build_version`）。

结果：通过 2026-12-14

### TST-AD — 研究类文档的六条补充规则

**目标：** 检查脚本能查出：判断缺「确认」一行、还有 `待确认` 却标了 `final`、预测只写了到期日和判错条件中的一行、到期日不是完整日期、预测没有监测项、证据缺「来源级别」、划掉的证据没写被哪条取代（[ARD-CO](../decision-history/spec-driven-development-decision-history.md#ard-co)）。
合格样例是 `fixtures/pos/research-feature`。**判定：** Python（`test_research_checks.py`）。

结果：通过 2026-12-14

<a id="tst-ae--git-钩子检查地图和审查记录"></a>

### TST-AE — git 钩子检查 Tracker 和审查记录

**目标：** 提交里有 spec 文档时（新增、修改、改名、删除都算），提交说明里缺 `Tracker:` 一行（ARD-CT）或缺 `Spec-Review:` 一行，都会被拦下（[ARD-CQ](../decision-history/spec-driven-development-decision-history.md#ard-cq)，PRD-J）。`Tracker:` 写的不是 issue 编号、不是仓库里存在的本地文件、也不是本地 tracker（`~/.ww/tracker/` 或旧名 `~/.coworker/tracker/`）下存在的文件时也拦下（walter-worker install-and-uninstall 的 DSGN-E）。两样都有、提交里没有 spec 文档、或者只改了文档开头的 `version:` 一行时放行。只改任务状态和测试结果时，没有 `Spec-Review:` 一行也放行，没有 `Tracker:` 一行照样拦下；同时改了别的字、写法不对、或者改的是代码块里的例子时，照旧拦下（ARD-DE）。**判定：** Python（`test_commit_gates.py`）。

结果：通过 2026-12-16

### TST-AF — skill 写明 tracker 和交接的规则

**目标：** 三个 skill（wayfinder、spec-ticket、implement）写明：tracker 先问 `ww tracker resolve`，不行再读 `tracker:` 一行；issue 带 `feature:<f>` 标签和本机的 `host:` 标签，查询留下本机和没有 `host:` 标签的 issue；本地 tracker 在 `~/.ww/tracker/<f>/`（walter-worker install-and-uninstall 的 DSGN-E）；认领用 `claimed` 标签和 `claimed-by:` 评论、交接格式、接手先读交接（ARD-CT、ARD-DC）；skill 正文里没有某个人的 tracker 仓库名。**判定：** Python（`test_tst_af_tracker.py`）；在真实 tracker 上走一遍认领、交接、接手，结果记进 Change Log。

结果：通过 2026-12-14

### TST-AG — 状态和结果的写法

**目标：** 写了状态的 `IMPL-*` 和写了结果的 `TST-*` 用的是 document-standard 的 [DSGN-E](../features/document-standard/design/document-standard-design.md#dsgn-e--格式) 列出的词，完成和通过带日期，完成带 commit 或 PR，失败带原因；写错的要报错，没有标记的旧条目不报（ARD-CY）。**判定：** Python（`test_checks.py` 里名字以 `test_marks` 开头的测试）。

结果：通过 2026-12-13

### TST-AH — feature 检查和交接实际走一遍

**目标：** 在没有 feature 的检出里改文件被拦下，补上 feature 后同一次修改能成功；新 worktree 自动带上会话的 feature；关闭会话后 tracker 里多一条自动交接，下一个会话能读到（ARD-DB、ARD-DC）。

**判定：** Python 和 bats 查每个 hook（walter-worker 的 `tests/hooks/`）；再按手工步骤走一遍：开会话、改文件、关会话、重开，结果记进 Change Log。

每个 hook 的测试至少包括：提交时的检查、不拦的几种情况、脚本出错时放行、断网时用本机存的交接、PR 在交接之后才合并、已经有本会话的交接时不重写、密钥被换掉、找不到唯一的总 issue 时不发。

结果：通过 2026-12-14

### TST-AI — 新会话只凭开场内容答题

**目标：** 新开的会话不用工具、不问用户，就能说清这个 feature 的进度、问题、决定、人、项目路径、依赖、该读的文件和运行方法（ARD-DD）。

**判定：** 手工。在至少三个 feature 的检出里各开一个新会话，问同样的十题，答案逐条和仓库、feature 记录、tracker 对照。再让其中一个会话说出下一步并动手的第一条命令。

有交接的 feature 每题都要答对；没有交接的，「上次做到哪里」答「没有交接」也算对。walter-worker 的自动测试查每一项信息的来源和长度上限。

结果：通过 2026-12-14

五个 feature 各开一个新会话，进度、决定、人和路径都答对；交接没写的几条命令和路径答「不知道」。五个会话都说对下一步并读了第一份材料，其中一个检出另开会话跑了只读命令。

### TST-AJ — `report` 文档

**目标：** 一份八节齐全的 `report` 不报问题，少一节、文件名不带日期、超过 800 行都要报；被忽略的不进网站和 INDEX，用 `git add -f` 提交的才进；只有 `report` 的 feature 不要求其他类型；`--report` 生成的本地网页画得出 Mermaid 图（ARD-CU）。**判定：** Python（`test_report_type.py`）；图由人在浏览器里看一次。

结果：通过 2026-12-14

### TST-AK — 功能开关

**目标：** 每个开关有默认值；在 dashboard 或命令行关掉后马上生效；关掉的 skill 被 hook 拦下，打开后照常能用（ARD-DF）。

**判定：** 自动：walter-worker 的 `tests/python/test_flags.py`，和 `test_handoff.py` 里骨架交接的三个测试。手工：在 dashboard 的 Flags 页关掉一个 skill，让 Claude 调用它，再打开。

结果：通过 2026-12-16

### TST-BF — 安装好的脚本用在别的仓库

**目标：** 在一个没有 `tools/` 的 git 仓库里，运行放在别处的一份 plugin 副本（ARD-CP、[ARD-DU](../decision-history/spec-driven-development-decision-history.md#ard-du)）。

**通过条件：** 好文档报 0 个问题，坏文档报出这个仓库自己的问题；网站生成在这个仓库里，plugin 副本里不多出文件（Python 自己的缓存除外）；没有 `docs/features/` 的目录里建站报错退出。

打开钩子后，缺 `Tracker:` 一行的提交被拦下，两行齐全的能提交，删掉钩子文件后恢复原样；plugin 换了版本照样拦，卸载后只提醒。仓库原来的钩子不被改动。`pre-push` 在没有复核结论的仓库里什么都不做。**判定：** Python（`test_tst_bf_installed_tools.py`）。

结果：通过 2026-12-26

### TST-AX — 证据页列出引用它的判断

**目标：** 网站的证据页上，每条证据后面列出「依据」里引用它的 `KJ-*`，并链到那条判断（research-standard 的 DSGN-F）。

**通过条件：** 多个编号和范围都认；只在反面证据里出现的不算；分篇里的判断也算；划掉的证据照样列出；没人引用的写「—」。

**判定：** Python（`tests/test_sdd_site_render.py` 的 `test_the_evidence_page_lists_the_judgments_that_cite_each_row`）。

结果：通过 2026-12-26

### TST-AP — 三段版本号，一律叫 spec

**目标：** Version 列里的新行不是三段号、或没有比上一行高，要报错；2026-12-27 起的行所在的表没有 Version 列，也要报错；旧的两段号不报；文档和 skill 里出现 spec 的中文译名要报错（[ARD-DN](../decision-history/spec-driven-development-decision-history.md#ard-dn)，PRD-AA、PRD-AC）。该升哪一段由人判断，不测。

**判定：** Python（`test_change_log_version.py`；反例 `bad-change-log-version` 和 `bad-wording`）。

结果：通过 2026-12-26

### TST-BG — 关键字中英文都算对

**目标：** 任务和用例的标签、取值，用中文或英文写都不报错；未决问题表的表头或 `Blocking` 的取值是 `ww lead`（walter-worker 的命令，开工前读这张表）读不懂的写法时，要报错（ARD-EA，PRD-AD）。

**判定：** Python（`test_checks.py` 的 `test_marks_every_form_of_the_standard_passes`、`test_impl_edges_english_labels`、`test_neg_tracker_header_is_not_english` 和 `test_neg_tracker_that_ww_lead_cannot_read`）。

Result: pass 2026-12-27

### TST-BH — 可省的章节

**目标：** design 缺了可省的章节不报错，缺了 5 个必需章节里的任何一个要报错（ARD-DY，PRD-AE）。入口 design 没有未决问题表时要提醒。其余三条靠 spec-review 判断：「一个事实只写一次」见 [TST-BJ](#tst-bj--旧文字里的重复也要报)，另外两条是 Unverified。

**判定：** Python（`test_checks.py` 的 `test_a_design_may_leave_out_the_optional_sections` 和 `test_an_entry_design_without_a_tracker_table_gets_a_reminder`）。

Result: pass 2026-12-26

### TST-BI — 审干净范例的脚本

**目标：** `run_semantic_cases.py --clean` 能让任何人重跑 TST-H 的干净范例部分。审查者拿到范例，以及范例引用的 `context.md` 和 `requirement.md`，而且就在它引用的路径上；拿不到别的 gold 文件，也拿不到前几轮的报告。一轮没有写出报告时，算出错，不能算「没有问题」。报告里严重度 3 及以上的问题逐条列出，1 和 2 不列。

**判定：** Python（`tests/test_semantic_cases.py` 里名字带 `clean` 的测试，不调用模型）。手工：用真实模型跑一次。

Result: pass 2026-12-26

### TST-BJ — 旧文字里的重复也要报

**目标：** 精简的规则不分新旧（PRD-AE，ARD-EB）。**输入：** 案例 `semantic-repeat-in-old-text`：两篇 2026-11-10 的文档，design 把 PRD 的一条逐字抄了一遍。**通过条件：** 报告把这处重复报成 3 级或更高，建议的改法是留一处、别处引用（ARD-EF）。

**判定：** `python3 skills/spec-review/tests/run_semantic_cases.py --case semantic-repeat-in-old-text`，要调用模型，由人启动；跑几次、怎样算通过，按 [REF-AZT](#ref-azt)。

Result: pass 2026-12-27

### TST-BK — 定错的决定要请人再定

**目标：** 一条决定的理由已经不成立时，spec-review 报出来，改法是请人答保留还是改，不自己改写（PRD-AF，ARD-EC）。**输入：** 案例 `semantic-decision-reason-gone`。**通过条件：** 报告报出这条决定，3 级或更高，改法是问人。

**判定：** `python3 skills/spec-review/tests/run_semantic_cases.py --case semantic-decision-reason-gone`，要调用模型，由人启动；跑几次、怎样算通过，按 [REF-AZT](#ref-azt)。最后一行要是 `suite PASS: 1 of 1 case(s) passed; fix right 1 of 1`，退出码只说明找没找到。「答过的同一个理由不再报」没有案例，是 Unverified。规则改之前这个案例也找得到，所以它只说明行为在。

Result: pass 2026-12-27

### TST-BL — `REF` 编号和引用的格式

**目标：** 检查 `refs` 报出这几种问题：一个 `REF` 编号有两个出处；出处的锚点不是单独一行；正文里的 `REF` 编号没有链接；链接的锚点和编号对不上；链接到不了出处；引用的编号没有出处；spec 里有链到 skill 文件的链接。skill 的检查报出 skill 文件夹里锚点对不上的链接（PRD-AG，ARD-EF）。**输入：** 单元测试里临时建的小文档树，和 `neg/` 下的三个负例。**通过条件：** 每种问题各报一条；写对的引用、写在代码里的例子、没人引用的出处，不报。

**判定：** `python3 -m pytest skills/spec-organize/tests/test_refs.py tests/test_check_skills.py tests/test_sdd_site_render.py tests/test_run_spec_checks_other_repo.py`，以及 `python3 tools/run_neg_fixtures.py`。

Result: pass 2026-12-27

### TST-BM — design 的代码细节写到哪一层

**目标：** design 的代码细节写到哪一层，这条规则在 spec 和 skill 两边各写了一遍，说法一样（PRD-AH，[ARD-EG](../decision-history/spec-driven-development-decision-history.md#ard-eg)）。document-standard 的 DSGN-H 和 `SPEC-STANDARD.md` 的第 2 章都写着：可以写的六样，不写的几样，design 里写了的名字改了 design 跟着改，这条规则管哪几种文档，已有定义文件时怎么办。别的 skill 文件引用第 2 章，不再各列一份。旧的判断方法「实现可以改而外部行为不变就不写」在这些文件里找不到。**通过条件：** 六个测试都通过。它只查文字在不在；spec-review 审查时是不是照这条规则报，没有案例，是 Unverified。

**判定：** Python（`skills/spec-organize/tests/test_tst_bm_design_detail.py`，不调用模型）。

Result: pass 2026-12-27

### TST-BN — 做完的留在正文，定了的问题带「已定」

**目标：** 「做完的留在正文」这条规则在 spec 和 skill 两边各写了一遍，说法一样（PRD-AI，[ARD-EH](../decision-history/spec-driven-development-decision-history.md#ard-eh)）。document-standard 的 DSGN-E 和 `SPEC-STANDARD.md` 的「Finished items stay」一节都列着四类条目（任务、用例、未决问题、决定）和各自的标记；两边都不再写 Open Questions 只放还没解决的问题；精简和删减顺序各有一句指向它；spec-write 和 spec-review 的正文各写着一句。另外查 `docs/features/` 里每一张未决问题表，没有一行是回答了却不带标记的。脚本分不出一行是回答了还是没回答，所以查的是：每一行要么以「已定」这类词开头，要么写明还没定；两行已知还没定、又没有这样写的行，列在测试里。**通过条件：** 五个测试都通过。它只查文字和标记在不在；spec-review 审查时是不是照这条规则报，没有案例，是 Unverified。

**判定：** Python（`skills/spec-organize/tests/test_tst_bn_finished_items.py`，不调用模型）。

Result: pass 2026-12-27

### TST-BO — 做 spec 的事从 spec-write 开始

**目标：** `skills/spec-write/SKILL.md` 写着起点和调用审查（PRD-J，[ARD-EI](../decision-history/spec-driven-development-decision-history.md#ard-ei)）。有第 0 步：最多三行，说现在在哪一步、这次做什么、做完以后是什么，说完不等回话；五种情况各怎么走都写了。第 14 步先问，用户同意就用 Skill 工具（agent 用来加载另一个 skill 的工具）调用 spec-review；用户在别的时候要求审查，直接调用。第 1 到 16 步的编号没有变。description 写着做 spec 的事从这里开始，不超过 1024 个字符。spec-review 的 description 没有变成「不是入口」，它还能单独叫。spec-write 的 design 有 DSGN-G 和「起点：第 0 步」一图，pipeline design 不再写由 wayfinder 询问。**通过条件：** 七个测试都通过。它只查文字在不在；新用户第一次用的时候是不是真的这样走，由 skill-factory 的 TST-AG 看，还没跑，是 Unverified。

**判定：** Python（`skills/spec-organize/tests/test_tst_bo_spec_write_entry.py`，不调用模型）。

Result: pass 2026-12-27

### TST-BP — 重复跑怎么算

**目标：** 跑用例的脚本（下面叫执行器）照 [REF-AZT](#ref-azt) 算通过（PRD-I，[ARD-EJ](../decision-history/spec-driven-development-decision-history.md#ard-ej)）。算的是同一个函数：3 次里 2 次通过算通过，1 次不算；7 个用例过 6 个整套通过，过 5 个不通过；少于 7 个时差一个就不通过；一个用例也没有时不通过。语义案例的执行器默认每个案例跑 3 次，出错的一次算没找到，每次运行、每个案例各打印一行，最后一行是整套；只跑一个案例、改次数照常能用。TST-F 的执行器每种输入从头写 3 次、判 3 次，出错的一次算没通过，四种里有一种没通过整套就不通过。可读性运行算一篇文档，用的也是这个函数。**通过条件：** 这些测试都通过。它们用固定的回答，只查算法和接线；真实模型下能过多少，看 TST-F、TST-H、TST-I 自己的结果。

**判定：** Python，不调用模型：`python3 -m pytest tests/test_repeat_rule.py tests/test_semantic_cases.py tests/test_run_judged_cases.py`。

Result: pass 2026-12-27

### TST-AQ — 决定之间的依赖

**目标：** 被依赖的决定划掉或改过以后，直接和间接依赖它的决定都被点名，跨 feature 的也算；记了处理结果的不再点名，但以前的结果不能抵以后的改动；依赖成环时能跑完；只有新决定漏写依赖才提醒；提交时只警告，不拦（[ARD-DO](../decision-history/spec-driven-development-decision-history.md#ard-do)，PRD-AB）。

**判定：** Python（`test_decision_deps.py`；反例 `decision-deps`）。手工：在仓库的一份副本里打开 git 钩子，划掉 ARD-CQ 再提交，应当看到 ARD-DO 被点名、提交成功；给 ARD-DO 记一行「依赖复核」再提交，应当没有警告。

结果：通过 2026-12-26

## Test Execution Order

1. TST-A：MUST 清单覆盖率不到 100% 就停。
2. TST-B：检查脚本失效就停。
3. TST-O、TST-P、TST-V：design 的覆盖、证据、可读性。这一步的 TST-V 只测 SDD 自己的文档。
4. TST-S，然后 TST-C、TST-D：生成 gold 前先确认 spec-write 正文齐全；只在第一次运行、或需求和背景输入变了时做。gold 升版（追加标注）走 TST-M。
5. TST-G、TST-N、TST-R、TST-T、TST-U、TST-W、TST-X、TST-Y、TST-Z、TST-AA、TST-AB、TST-AC、TST-AD、TST-AE、TST-AG、TST-AH、TST-AI、TST-AJ、TST-AK、TST-AP、TST-AQ、TST-AX、TST-BF、TST-BG、TST-BH、TST-BI。
6. TST-E、TST-F，然后对 TST-C、TST-E 里 spec-write 写出的文档跑 TST-V。
7. TST-H，然后 TST-I、TST-BJ、TST-BK。TST-BL、TST-BM、TST-BN、TST-BO、TST-BP 不调用模型，随时可以跑。
8. TST-Q：mock 执行。
9. TST-L，然后 TST-K（报告要带上复核结果）。
10. TST-J（可选）。
11. 有改动时跑 TST-M，再从第 1 步开始。

## Expected Pass Threshold

| 门槛 | 条件 |
|---|---|
| 测试框架可用 | TST-A 覆盖率 100%；TST-B 全部通过 |
| 设计完整 | TST-N parent 五篇齐全；TST-O 100% 对应；TST-P 全部通过 |
| 读得懂 | TST-V：每篇都通过 |
| mock 执行 | TST-Q 有调用记录，没有真实副作用 |
| 网页和 skill 正文 | TST-R 网页和重新生成的一致；TST-S 四个例子齐全；TST-U、TST-W 通过；TST-Z 每页都能从首页点到；TST-AA wayfinder 写明进度规则 |
| 检查和版本戳 | TST-X 没有 L1 内容减少；TST-Y 版本戳和 PRD 一致；TST-AP、TST-AQ 通过 |
| 外部 gold | TST-T：有问题的快照上，应该找出的都找出；修好的快照上，除了允许的以外 0 个问题；源仓库不在本机就跳过 |
| gold v1 定稿 | TST-C 每次运行都写出五篇；TST-D：范例的分数 1 满分；标注经人工认可 |
| spec-write 可以发布 | TST-E 分数 1 满分、分数 2 不退步；TST-F 四种输入全部通过；TST-L 5 次里至少 4 次通过；TST-K 报告结构齐全 |
| spec-review 可以发布 | TST-G 没有差异；TST-H：机械案例全部找出，语义案例整套通过（[REF-AZT](#ref-azt)），误报 0；TST-I 不低于上一次（能跑以后）；TST-L 5 次里至少 4 次通过 |
| wayfinder 可以发布 | TST-AA 通过 |
| gold 升版 | TST-M 追加标注后，重跑 TST-E 和 TST-H，作为新版本的对照运行 |

## Traceability

| PRD | Covered by |
|---|---|
| PRD-A | Unverified（阶段编排） |
| PRD-B | TST-E；TST-H；TST-BI；TST-BF（装好的脚本能用在别的仓库） |
| PRD-C | Unverified（单次改动大小，PRD-I） |
| PRD-D | TST-B（行数上限） |
| PRD-E | TST-B（路径） |
| PRD-F | TST-B（decision_log）；TST-F |
| PRD-G | Unverified（[ARD-N](../decision-history/spec-driven-development-decision-history.md#ard-n)） |
| PRD-H | Unverified（「优先用已有的热门 skill」没法自动判定） |
| PRD-I | Unverified（本表里的 Unverified 标注本身就是这条的落实）；TST-BP（由模型写、由模型判的用例怎样重复跑、怎样算通过） |
| PRD-J | TST-AA（只查 wayfinder 写没写规则；执行效果 Unverified，PRD-I）；TST-AE（钩子拦下缺 `Tracker:` 一行、缺审查记录的提交）；TST-AF（skill 写明 tracker 和交接规则）；TST-AH（feature 检查和交接走一遍）；TST-AI（新会话只凭开场内容答题）；TST-BO（spec-write 写明起点和调用审查；新用户实际怎么走 Unverified，PRD-I） |
| PRD-K | TST-S |
| PRD-L | TST-P |
| PRD-M | TST-V |
| PRD-N | TST-P；TST-F |
| PRD-O | TST-Q |
| PRD-P | TST-S；TST-AA；Expected Pass Threshold 表 |
| PRD-Q | TST-S |
| PRD-R | Unverified（流程，PRD-I）；规则写在 `SPEC-STANDARD.md` 和 spec-write 的正文里 |
| PRD-S | TST-B（流程图不计入行数上限）；「可以只有图」这一点 Unverified |
| PRD-T | TST-B（`test_checks.py` 的 `test_neg_open_questions_table_in_a_design_part` 和 `test_neg_open_questions_table_outside_the_entry_design`） |
| PRD-U | Unverified（流程，PRD-I） |
| PRD-V | Unverified（流程，PRD-I）；带锚点的死链由 `anchors` 检查报出来，不带锚点的靠 agent 看 |
| PRD-AA | TST-AP（写法和高低）；升哪一段 Unverified（由人判断，PRD-I） |
| PRD-AB | TST-AQ |
| PRD-AC | TST-AP |
| PRD-AD | TST-BG |
| PRD-AE | TST-BH；TST-BJ；另外两条 Unverified |
| PRD-AF | TST-BK（报出来，改法是问人）；「把双方的理由记在决定下面」「答过的同一个理由不再报」Unverified（由 spec-write 在对话里做，没有案例，PRD-I） |
| PRD-AG | TST-BL（`REF` 编号和引用的格式）；TST-BJ（重复的改法是只留一处，别处引用）；「用到规则的那一篇没引用要报」「spec 和 skill 各写一遍的不报」「引用旁边那句话最多带一个值，而且和出处一样」「skill 不拿 spec 代替规则」「编号代替规则时要带链接」Unverified（没有案例，PRD-I） |
| PRD-AH | TST-BM（spec 和 skill 两边都写着这条规则）；「审查时照这条规则报」Unverified（由 spec-review 判断，没有案例，PRD-I） |
| PRD-AI | TST-BN（两边都写着这条规则；定了的问题都带标记）；「做完的条目不删、不搬走」「审查时不建议删」Unverified（由 spec-write 和 spec-review 执行，没有案例，PRD-I） |

document-standard 的 reader PRD：

| PRD | Covered by |
|---|---|
| PRD-A、PRD-G、PRD-J、PRD-K（内容不丢） | TST-X 查编号标题与 MUST 句数不减少；逐条比对 L1 内容仍 Unverified |
| PRD-B、PRD-H（排版、标题层级） | TST-U |
| PRD-C、PRD-D、PRD-E（覆盖、原文路径、文件位置） | TST-R 检查汇编页和它的源文件；其余页面 Unverified |
| PRD-F、PRD-I、PRD-N（流程类要求） | Unverified（流程，PRD-I） |
| PRD-L（样式统一） | 不测，是 NICE（[ARD-BY](../decision-history/spec-driven-development-decision-history.md#ard-by)） |
| PRD-M（改完提示重新生成） | TST-R |
| document-standard 的 DSGN-N-D（插图与样式） | TST-W |
| PRD-O、PRD-P（纯静态、不放密钥） | TST-Z 查 PRD-O 里「每页都能从首页点到」；其余 Unverified（还没有对应的检查脚本） |
| PRD-Q（给别的项目生成） | `tests/test_sdd_site_render.py` 的 `test_root_and_out_build_a_project_without_writing_into_it` |
| PRD-R（build 号只在首页） | TST-AC |
| PRD-S（条款编号能跳到） | `test_heading_anchors.py`；`tests/test_sdd_site_render.py` 的 `test_clause_head_with_title_gets_an_anchor` 和 `test_an_id_that_only_stands_in_a_table_cell_is_no_definition`；写明出处的编号由 `test_an_id_links_to_the_feature_named_before_it` 测 |
| PRD-T（目录默认收起） | `tests/test_sdd_site_render.py` 的 `test_the_directory_starts_closed` |

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-03 | Initiative harness only；Phase 1 测例在 document-standard test-plan |
| — | 2026-11-03 | document-standard 改回 feature 级 test plan |
| — | 2026-11-03 | 重写为 initiative 级：被测 = spec-organize / spec-review；两分制；gold 版本化；资产在 skills/<skill>/tests |
| — | 2026-11-03 | 移除 wayfinder-import 例外与 out-of-scope 项 |
| — | 2026-11-03 | §8 对齐：parent 五篇齐备（TST-N）；sub 豁免 |
| — | 2026-11-04 | 被测三 skill + spec-pipeline 编排 out of scope（HLD §7） |
| — | 2026-11-04 | 验收：四个 skill 是产出；人不读正文，只看测试结果 |
| — | 2026-11-04 | PRD-C 单次编辑大小列为测不了，移出 test plan |
| — | 2026-11-04 | TST-F：多人冲突取 decision history 较晚者，否则问用户，不得猜 |
| — | 2026-11-04 | 选择题：PRD-M 与四套 gold 移出本计划；PRD-N 评测只用 context |
| — | 2026-11-04 | 单模型 deepseek-flash 3 次 run；gold case/version/exemplar/annotations 四词；runs/reports 不入库 |
| — | 2026-11-04 | 新增 TST-O PRD→design、TST-P 归属/证据、TST-Q mock MCP、TST-R reader、TST-S 四例 |
| — | 2026-11-04 | TST-D/TST-K 改为 3 次 run/checker；TST-H 改为 11 机械 + 5 语义案例 |
| — | 2026-11-04 | 标注 gold 实际目录 v1 与目标 iphone/v1 的迁移 |
| — | 2026-11-07 | 被测改为 spec-write 与 spec-review；TST-S 只查这两份（ARD-AJ） |
| — | 2026-11-07 | TST-T：外部 gold 只留 manifest，不复制私有正文（ARD-BD） |
| — | 2026-11-07 | TST-R 输入改为 docs/book/html/ 下的 reader（ARD-BF） |
| — | 2026-11-18 | TST-U：QUES、impl 依赖、删除线、字号 |
| — | 2026-11-18 | 验收：产出只有 spec-write 与 spec-review（ARD-BH） |
| — | 2026-11-18 | Gold spec 改为这套 spec-driven-development（ARD-BJ） |
| — | 2026-11-18 | 资产表与 TST-C 改指这套 spec；`gold/v1` 只是练习案例（ARD-BJ） |
| — | 2026-11-20 | gold 改回 iPhone 案例，资产表与 TST-C 去掉删除线（ARD-BL、ARD-BM）；新增 TST-V 可读性测试，PRD-M 从 Unverified 改为由 TST-V 覆盖（ARD-BO）；TST-E、TST-F、TST-G 和发布门槛从 spec-organize 改为 spec-write 和 spec-review；「checker」改称「复核」，避免和检查脚本混淆；TST-U 改为删除线只在 decision-history；TST-A、TST-N 改引 parent design 的 DSGN 编号；TST-S、TST-T 按编号顺序排列；追溯表补上能对应的测试；全文改写为完整句子（ARD-BK） |
| — | 2026-11-20 | 第 1 轮审查后：`eval.yaml` 的说明从一个表格单元拆成逐键的表 |
| — | 2026-11-20 | 第 2 轮审查后：TST-A 扫描所有 design 分篇和 parent 的 DSGN-E；TST-O 加入 reader PRD，追溯表加 reader PRD 一节；TST-V 分两次跑（先测 SDD 文档，spec-write 跑完再测它的产出）；PRD-H 改为 Unverified |
| — | 2026-11-20 | 第 3 轮审查后：判断依据改为三份标准文件，交付物改链 ARD-BX；TST-O 按 feature 分开比对编号，PRD-G 已延后不要求对应 |
| — | 2026-11-20 | TST-X：L1 内容不减少 |
| — | 2026-11-24 | 新增 TST-Y（ARD-CC）；DSGN-N-D 补 feature 名；eval.yaml 现状更新 |
| — | 2026-11-24 | TST-R 改为比较内容，不比修改时间 |
| — | 2026-11-24 | 新增 TST-Z：每页都能从首页点到（ARD-CD） |
| — | 2026-11-24 | TST-O：编号要出现在规则小节正文里才算对应 |
| — | 2026-11-24 | TST-A：写明 parent DSGN-A 的改动上限不收进清单 |
| — | 2026-11-24 | TST-X 改引 DSGN-I；TST-W 改成完整句子；TST-Y 写明四个 skill；门槛表补 TST-W 到 TST-Z，TST-R 按内容比较 |
| — | 2026-11-24 | TST-W 写明查的是 `data-svg="` 占位属性 |
| — | 2026-11-24 | 复核改为 5 次、至少 4 次通过，Claude 再核对（ARD-CJ）；TST-Y 加升版本（ARD-CK）；新增 TST-AA（ARD-CH） |
| — | 2026-11-24 | 第 8 轮审查后：被测对象三个 skill；checkers.repeats 改 5；TST-Y 五个 SKILL.md、升版本由单元测试判；TST-AA 加进执行顺序、门槛和追溯表 |
| — | 2026-11-24 | 第 9 轮审查后：TST-J 的辅助 skill 不再含 wayfinder；门槛表加 wayfinder 发布行；PRD-P 追溯加 TST-AA；改链 ARD-CH |
| — | 2026-11-24 | 第 10 轮审查后：分数 2 最高分写对；TST-L 先于 TST-K，报告带复核结果 |
| — | 2026-11-24 | 第 11 轮审查后：语义审查案例标明还没写；门槛表加 TST-N、TST-C、TST-K |
| — | 2026-11-24 | 第 12 轮审查后：TST-G 移到 spec-review 发布门槛 |
| — | 2026-11-24 | 第 13 轮审查后：TST-L 写明结论文件提交、语料 sha 过期就重跑 |
| — | 2026-11-24 | 第 15 轮审查后：TST-A 的输入加 DSGN-C |
| — | 2026-11-24 | 第 18 轮审查后：TST-I 正文写明不低于上一次；TST-V 写明等间隔抽题和按小节出题 |
| — | 2026-11-24 | 第 19 轮审查后：Test Scope 写明 TST-AA 覆盖阶段编排的规则文字 |
| — | 2026-11-24 | 第 20 轮审查后：eval.yaml 键表跟上实际结构 |
| — | 2026-11-24 | 第 22 轮审查后：TST-S 移到生成 gold 之前；TST-K 报告加 TST-V 结果 |
| — | 2026-11-24 | 第 23 轮审查后：TST-C/D 只在首次或输入变了时做；「对照运行」和「基线」分开 |
| — | 2026-11-24 | 第 24 轮审查后：TST-H 引用检查名（和 spec-review、expected.yaml 一致）；gold 升版写明改哪两个键、路径不变 |
| — | 2026-11-25 | 第 25 轮审查后：TST-H 机械和语义案例分开引用；TST-I 标 Unverified |
| — | 2026-11-26 | 新增 TST-AB：研究类文档的检查（ARD-CM，IMPL-AC） |
| — | 2026-11-26 | 新增 TST-AC：页面上的 build 号（ARD-CN） |
| — | 2026-11-27 | 新增 TST-AD：研究类文档的六条补充规则（ARD-CO，IMPL-AD） |
| — | 2026-11-27 | 审查后：TST-AD 的目标改成脚本实际查的情况 |
| — | 2026-12-05 | 新增 TST-AE：git 钩子检查地图和审查记录（ARD-CQ，IMPL-AG） |
| — | 2026-12-05 | 审查后：TST-AA 跟上审查记录的新写法和 PRD 五项；TST-AE 写明删除也算 |
| — | 2026-12-05 | TST-B 写明反例包含未决问题表格和 Decision Log 顺序（IMPL-AI） |
| — | 2026-12-07 | TST-AA、TST-AE 跟上 ARD-CT；新增 TST-AF：tracker 和交接 |
| — | 2026-12-07 | TST-AF 实跑：agent-job-tracker #2 到 #6 走完开票、认领、抢占被拦、交接、接手、完成、前沿和排除，全部按预期 |
| — | 2026-12-12 | TST-J 的配置改成注入 research 的方法文件（find-unknowns 的 IMPL-E） |
| — | 2026-12-13 | TST-AC：build 号只印在首页上（ARD-CX） |
| — | 2026-12-13 | TST-Z 的依据改为 ARD-DA |
| — | 2026-12-13 | 新增 TST-AG：状态和结果的写法（ARD-CY） |
| — | 2026-12-14 | 新增 TST-AH：feature 检查和交接实际走一遍（ARD-DB、ARD-DC） |
| — | 2026-12-14 | TST-AH 实跑：agent-job-tracker #55 上走完拦下、补 feature、改文件、自动交接、下一个会话读到；新 worktree 自动带上 feature |
| — | 2026-12-14 | 新增 TST-AI：新会话只凭开场内容答题（ARD-DD） |
| — | 2026-12-14 | TST-AI 通过（ARD-DD） |
| — | 2026-12-14 | 新增 TST-AJ：`report` 文档（ARD-CU，IMPL-AO） |
| — | 2026-12-14 | 30 个旧用例补上结果，只把实际跑过的写成通过（ARD-CY） |
| — | 2026-12-14 | TST-A 通过：清单补上 3 条，pipeline 的两个分篇也扫描；`test_tst_a_registry.py` 防止再漏 |
| — | 2026-12-14 | TST-AE 加上只改进度标记的情况（ARD-DE） |
| — | 2026-12-14 | TST-D：范例和 `test_tst_d_exemplar.py`；TST-E 用新生成的 3 次重跑 |
| — | 2026-12-14 | TST-D 通过：Walter Chen 认可范例 `gold/v1/exemplar/iphone-purchase/` |
| — | 2026-12-16 | TST-E 带上 spec-write 并按检查结果改两轮，重跑 3 次都通过；TST-L 规则要被执行才算通过；新增 TST-AK（ARD-DF） |
| — | 2026-12-16 | TST-AE、TST-AF 跟上 `host:` 标签、`coworker tracker resolve` 和本地 tracker 目录（walter-worker install-and-uninstall 的 DSGN-E）；TST-AE 重跑通过 |
| — | 2026-12-16 | 判分和生成 gold 的模型改为 `claude-haiku-5-5`，结论文件改为 `*-claude-haiku.yaml`（ARD-DG） |
| — | 2026-12-16 | TST-C、TST-L 用 Claude Haiku 重跑通过 |
| — | 2026-12-25 | TST-B 加行数检查的流程图用例并重跑（ARD-DH） |
| — | 2026-12-25 | TST-B 加未决问题表的用例并重跑（ARD-DJ） |
| — | 2026-12-25 | 报告路径、`run_id`、`target.repo` 和分支的写法跟上现在的工具；写明哪些评测是手动做的（agent 定，quality-automation 的 QUES-F、G、I） |
| — | 2026-12-26 | 新增 TST-BF：安装好的脚本用在别的仓库（ARD-DU，IMPL-AF），通过 |
| — | 2026-12-26 | TST-B 加引用处状态和清单相反的反例并重跑（IMPL-AJ）；新增 TST-AX（IMPL-AE） |
| — | 2026-12-26 | Traceability 加 parent 的 PRD-R 到 PRD-V，和 reader PRD 的 PRD-Q 到 PRD-T（tracker #156） |
| — | 2026-12-26 | 新增 TST-AP（三段版本号，一律叫 spec）和 TST-AQ（决定之间的依赖），都跑过并通过（ARD-DN、ARD-DO） |
| — | 2026-12-26 | IMPL-E 的评测：TST-E、TST-G、TST-K、TST-N、TST-P、TST-S 通过，TST-F、TST-V 失败；写明 TST-F、TST-G、TST-P、TST-S 用什么工具跑 |
| — | 2026-12-26 | TST-V 写明什么是没解释的词（ARD-DV），加对照文字，写上 SDD 31 篇的结果；TST-F 的预算冲突改好输入后重跑通过 |
| — | 2026-12-26 | TST-H、TST-I 第一次跑语义案例：都找到；TST-H 因为干净的范例上有严重度 3 以上的问题，记为失败（IMPL-Y、IMPL-K） |
| — | 2026-12-26 | TST-H 重跑：16 个案例都找到；范例改正后仍有 5 个严重度 3 的问题，还是失败；TST-D 记下范例改过、还没有人认可 |
| — | 2026-12-26 | 按独立审查改：TST-D 改为等人认可；TST-G 补跑外部仓库；TST-F 用改过的范例和 spec-write 全部重跑，都通过 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-26 | TST-H 的通过条件放宽成「没有误报」（ARD-DW），重跑三次，仍失败；TST-I 重跑，通过；TST-D 由用户认可，通过 |
| 0.3.0 | 2026-12-26 | 范例又改过：TST-D 等人认可；TST-H 重跑六次，仍失败（最近三轮 1 条误报） |
| 0.3.1 | 2026-12-26 | TST-D：用户认可第二次改正的范例，通过 |
| 0.4.0 | 2026-12-26 | 新增 TST-BG（ARD-DX） |
| 0.5.0 | 2026-12-26 | 新增 TST-BH（ARD-DY） |
| 0.6.0 | 2026-12-26 | 新增 TST-BI |
| 0.7.0 | 2026-12-26 | TST-BI 通过；TST-H 重跑四次，仍失败；TST-F 重跑，缺信息改好后通过；TST-V 按每篇 3 次重跑，15 篇过了 14 篇，仍失败 |
| 0.7.1 | 2026-12-26 | 范例又改三处：TST-D 记下用户同意，TST-H 第五次仍失败，TST-F 中途改主意通过 |
| 0.7.2 | 2026-12-27 | TST-X：别的 feature 提到同名编号不算例外 |
| 0.8.0 | 2026-12-27 | TST-BG 改为中英文都算对（ARD-EA）；范例的关键字改成英文：TST-D、TST-H、TST-F 重跑，TST-F 由通过改为失败 |
| 0.9.0 | 2026-12-27 | 新增 TST-BJ、TST-BK（ARD-EB、ARD-EC），都通过；TST-H 重跑仍失败：范例里有重复；TST-I 重跑 7/7；Traceability 加 PRD-AF |
| 0.10.0 | 2026-12-27 | 新增 TST-BL（ARD-EF）；Traceability 加 PRD-AG；TST-BJ 的通过条件加「改法是引用」；TST-X 的例外按工具的做法写 |
| 0.10.1 | 2026-12-27 | 开头一句、Test Scope 的「parent 和 sub-feature」和 Scoring 的门槛里抄的规则去掉，改成引用 parent design 的 DSGN-D、DSGN-E 和 TST-L；Test Scope、TST-V、TST-AG、TST-BH 里代替规则的编号带上链接（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.10.2 | 2026-12-27 | Test Assets 里 mock MCP 一行注明 PRD-O（SDD 的 ARD-EF） |
| 0.11.0 | 2026-12-27 | Traceability 的 PRD-AG 一行：「不写数值」改成「最多带一个值，而且和出处一样」，仍是 Unverified（ARD-EF 的「后来的修改」，用户 2026-12-27） |
| 0.12.0 | 2026-12-27 | 新增 TST-BM（ARD-EG）；Traceability 加 PRD-AH |
| 0.13.0 | 2026-12-27 | 新增 TST-BN（ARD-EH）；Traceability 加 PRD-AI |
| 0.14.0 | 2026-12-27 | TST-AE：本地 tracker 的新旧两个文件夹名都认；TST-AF：skill 不写某个人的 tracker 仓库 |
| 0.15.0 | 2026-12-27 | 新增 TST-BO（ARD-EI），跑过一次；Traceability 的 PRD-J 加 TST-BO；TST-E 改回未跑，因为它查的流程多了第 0 步。新写的用例超过 200 字符，按例外做（ARD-ED；这次改动是用户要求的） |
| 0.16.0 | 2026-12-27 | Scoring 新增「模型写的、模型判的用例要重复跑」（[REF-AZT](#ref-azt)）和不按它的四处（ARD-EJ，用户 2026-12-27；细则是 agent 定的）；TST-F、TST-H、TST-I、TST-V、TST-BJ、TST-BK 和门槛表改为引用它；新增 TST-BP，跑过，通过；TST-I、TST-BJ、TST-BK 的判法变了，改回未跑；Traceability 的 PRD-I 加 TST-BP。新写的一段和用例超过 200 字符，按例外做（ARD-ED；这次改动是用户要求的） |
| 0.16.1 | 2026-12-27 | TST-D 改回未跑：范例按 ARD-EF 把写了两遍的规则改成引用，并改了三处真问题（用户 2026-12-27 说「可以」，怎么改是 agent 定的），等用户认可；TST-H 记下 2026-12-27 三轮报的是什么、哪些改了、哪些是允许的重复没有改。TST-D 的说明加的两句超过 200 字符，按例外做（ARD-ED；这次改动是用户要求的） |
| 0.16.2 | 2026-12-27 | 写入 2026-12-27 重跑的结果：TST-E、TST-F、TST-I、TST-BJ、TST-BK 通过，TST-H 仍不通过；TST-H 加范例改成引用以后的两次审查记录。记录超过 200 字符，按例外做（ARD-ED；这次改动是用户要求的） |
| 0.17.0 | 2026-12-27 | 命令和文件夹改用现在的名字 `ww`、`~/.ww`（walter-worker 的 ARD-Q） |
