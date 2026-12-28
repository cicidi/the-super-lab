---
feature: spec-checks
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-25
---

# Spec Checks — 设计分篇：评测

本篇是[设计入口](spec-checks-design.md)的一个分篇。
它讲评测 spec skill 的那些工具：用语言模型生成样例 spec、给它们打分、请模型判断脚本查不了的规则、测可读性，再生成一份报告。
另外三个分篇是[spec 检查](spec-checks-design-rules.md)、[闸门](spec-checks-design-gates.md)和[范围和风险](spec-checks-design-scope-and-risks.md)。

本篇每一句讲行为的话，都是 2026-12-25 按 commit `660a6b1` 的代码核对的；写着「2026-12-25 运行」的输出是当天实际跑出来的。
评测什么、怎么打分，spec-driven-development 这个 feature（下面叫 SDD）已经规定了：评测用的文件、`eval.yaml` 每个键的含义、两个分数，以及用例 TST-C 到 TST-L、TST-T 到 TST-V，都在 [SDD 的 test-plan](../../../test-plan/spec-driven-development-test-plan.md) 里；gold（打分用的参照案例）、范例、标注这些词在 [SDD 的术语表](../../../design/spec-driven-development-design.md#glossary)里。
这些本篇都不重复，只写每个工具怎么运行、把什么发给模型、写什么文件、怎么结束。

本篇用到四个词：

- **判分模型**：给出结论的语言模型。现在是 Claude Haiku，模型名 `claude-haiku-5-5`，写在 `tools/claude_cli.py` 里（[SDD 的 ARD-DG](../../../decision-history/spec-driven-development-decision-history.md#ard-dg)）。
- **`claude` 命令行**（下面叫 CLI）：Claude Code 的命令行程序。工具不直接连网络，而是启动 `claude -p`。工具自己不读任何 API 密钥，只把运行时的环境变量原样交给这个命令行；命令行用哪个凭据，见 [DSGN-Q](#dsgn-q--每一处调用模型的地方)。
- **复核结论文件**：一个已提交的 YAML 文件，记着判分模型对每条规则的结论，以及它看到的那份文字的指纹。
- **语料和指纹**：语料是发给判分模型看的全部文字；指纹（代码里叫 `corpus_sha`）是这份文字的 SHA-256 摘要的前 16 个字符，文字变一个字它就变。

## Design

### DSGN-J — 评测用的文件，以及谁读配置

评测用的文件在 `skills/spec-organize/tests/` 下，SDD 的 test-plan 在 Test Assets 一节列了它们。
有三件事别处没有写。

第一件：`eval.yaml` 描述了评测，但真正由它决定的很少。下表是哪个工具读哪个键。

| 工具 | 从 `eval.yaml` 读什么 | 别的从哪里来 |
|---|---|---|
| `tools/run_gold_eval.py` | 不读 | 模型名写死在 `tools/claude_cli.py`；跑几次来自 `--runs`（默认 3），附加的 skill 来自 `--grill`，修几轮来自 `--repairs` |
| `tools/judge_claude.py` | 不读；它把这个文件当作语料的一部分发给判分模型 | 模型名同上；默认跑 5 次，写死在工具里，`--runs` 可以改 |
| `tools/run_judged_cases.py` | 不读 | 模型名同上；投几票来自 `--votes`（默认 5），修几轮来自 `--repairs`；`f` 的每种输入跑几次来自 `--runs`（默认 3） |
| `tools/run_readability.py` | `judge.model` | 跑几次来自 `--runs`（默认 3） |
| `tools/render_eval_report.py` | `gold.version`、`gold.models`、`gold.repeats`、`grill.skills`、`checkers.models`、`checkers.repeats`、`target.feature`，只是为了印在报告里 | 分数来自打分工具 |
| `tools/check_eval_config.py` 和 `test_eval_config.py` | 整个文件，确认键和值都在 | 无 |

所以改文件里的 `gold.repeats`、`grill.skills` 或 `checkers.repeats`，变的是报告上印的字和配置测试接受的值，不是工具做的事。
文件里一句注释说环境变量 `SDD_EVAL_REPO` 可以覆盖 `target.repo`，但没有任何工具读这个变量（QUES-F）。

第二件：有两个标注文件。
`skills/spec-organize/tests/annotations.yaml` 有 10 条行为规则，6 条好的、4 条坏的；打分工具和判分脚本用的是这一个。
`skills/spec-organize/tests/gold/v1/annotations.yaml` 有 6 条关于 iPhone 案例的标注；读它的只有检查它格式的 `tools/test_gold_annotations.py`、确认它存在的 `tools/eval_preflight.py`，和确认每条标注字段齐全的测试 `test_tst_d_exemplar.py`。没有工具拿它打分（QUES-I）。

第三件：生成的 spec 有两个去处。
DSGN-K 的工具写到 `skills/spec-organize/tests/runs/<run_id>/gold/run<N>/`，打分和报告工具从那里读。
手册 `gold/v1/TST-C-RUNBOOK.md` 讲的是一套手工流程：由 agent（照说明做事的 AI 编程助手）走完访谈，产出留在 `gold/v1/runs/<模型>/` 下；没有工具读那个目录（QUES-G）。
两个目录都被 `.gitignore` 忽略（2026-12-25 用 `git check-ignore` 验证），PRD-L 说的「生成的产出不提交」就是这样做到的。

### DSGN-K — 生成 gold 运行

`tools/run_gold_eval.py` 请模型为 iPhone 购买案例写一套完整的五篇 spec。它调用模型。

| 方面 | 行为 |
|---|---|
| 对什么运行 | 没有路径参数。`--runs N` 是生成几套，`--run-id` 是输出目录的名字，`--grill a,b` 把点名的 skill 的正文加进提示；写 `名字/方法` 时只加那一个方法文件。`--repairs N` 是把检查结果交回模型改几轮。 |
| 需要什么 | Python 3、PyYAML，以及 PATH 里有已登录的 `claude` CLI。PyYAML 是间接需要的：工具在第一次模型调用之后才导入 `score_run`，后者又导入 `score_eval`，所以缺这个包时，它发出一次调用以后才报错。 |
| 发出什么 | 每套一次调用，另加最多 `--repairs` 次修改调用。每次带着：一段固定的指示、整份 `skills/spec-organize/SPEC-STANDARD.md`、整份 `skills/spec-write/SKILL.md`、`gold/v1/requirement.md`、`gold/v1/context.md`，以及每个 `--grill` 的正文。修改调用还带上一轮的回答和检查发现的问题。 |
| 没有 CLI 时 | 打印 `the claude CLI is not on PATH`，退出码 1，什么都不写（2026-12-25 在临时副本里验证）。 |
| 写什么 | 每套五个 markdown 文件，在 `skills/spec-organize/tests/runs/<run_id>/gold/run<N>/` 下。不给 `--run-id` 时，目录名是当时的 UTC 时间。 |
| 打印什么 | 每套一行：`run i/N: ok, R repair round(s)`，或者 `run i/N: missing [...], K finding(s), R repair round(s)`，写明模型漏了哪几篇、还剩几个问题。最后是 `wrote <目录>`。 |
| 退出码 | 每次调用都返回时是 0，即使漏了文档或还有问题。CLI 出错、超时或回答里没有 JSON 时，工具以 Python 报错结束，退出码不是 0；这是从代码推断的，工具里没有处理这些情况。 |
| 挡住什么 | 什么都不挡。没有钩子、闸门脚本或 workflow 调用它。 |

`--repairs` 的默认值是 2；本机功能开关 `gold-eval-repair` 关掉时是 0。
功能开关存在 `~/.ww/flags.json`（还没有搬家的机器上是 `~/.coworker/flags.json`，由 `tools/ww_folder.py` 判断），由 [SDD 的 ARD-DF](../../../decision-history/spec-driven-development-decision-history.md#ard-df) 规定；文件不在或没写某一项时，按那一项的默认值；这一项默认开着。
每轮修改用的是 `tools/score_run.py` 的六个逐文件检查（DSGN-N），再加一条：PRD 里有、design 里一次都没提到的需求编号。带上 spec-write 的正文，再交回模型改，这两件是 PRD-S。

这个工具不建 SDD 的 test-plan 说的那条 git 分支 `eval/<gold 版本>/<run_id>`，手册把这件事留给人做（QUES-I）；SDD 的 TST-F 那四种有坑的输入由 DSGN-Y 的工具跑。
`--grill` 怎么拼进提示，有测试 `tests/test_run_gold_eval_grill.py`，修改轮的那一条编号检查也在这个文件里测；机械闸门运行它。

### DSGN-L — 外部参照的检查

`tools/run_gold_ref.py` 检查同一台机器上另一个仓库里某份 spec 的一个快照。
SDD 决定本仓库只存一份清单（manifest）：一个小文件，写着那个仓库的位置和两个 commit（[SDD 的 ARD-BD](../../../decision-history/spec-driven-development-decision-history.md#ard-bd)）。清单在 `skills/spec-organize/tests/gold/refs/<名字>/manifest.yaml`。

工具的参数是清单的名字，不给时用工具里写的默认名字。
清单里 `source` 这个键指的目录不存在时，它打印一行以 `skip TST-T: source not on this machine` 开头的话，退出码 0；CI 里永远是这种情况，因为 CI 的机器上没有那个仓库。
目录存在时，它用 `git archive` 把 `gold_commit` 指的那个 commit 解到临时目录，对每个 markdown 文件运行[spec 检查分篇](spec-checks-design-rules.md)里的逐文件检查，打印 `<名字> <commit>: N outside allow`，后面跟着检查编号不在清单 `allow` 名单里的问题。
有这样的问题时退出码是 1。
它需要 PyYAML、git 和 tar，不调用模型，不留下任何文件。

清单里还有 `defect_commit` 和 `expect` 两个键，描述一个应该查出问题的快照。工具不读这两个键，所以 SDD 的 TST-T 里关于有问题快照的那一半没有被执行（QUES-I）。

### DSGN-M — 判分脚本

`tools/judge_claude.py` 问判分模型：对每一条脚本查不了的规则，这个仓库有没有做到。
投票规则（跑 5 次，至少 4 次一致才算定论）和 Claude 对每条没通过的结论的核对，属于 SDD（[SDD 的 ARD-CJ](../../../decision-history/spec-driven-development-decision-history.md#ard-cj)，以及那里 test-plan 的 TST-L）。
本条写其余的部分，它实现 PRD-J 和 PRD-K。

| 方面 | 行为 |
|---|---|
| 对什么运行 | `--target must` 判 MUST 清单里 `method: llm` 的规则。`--target gold` 判 `skills/spec-organize/tests/annotations.yaml` 里的标注，标着 `method: python` 的除外（ARD-G）。`--runs N` 是独立调用几次，默认 5；少于 5 次是试跑，只打印，不写结论文件。 |
| 需要什么 | Python 3、PyYAML，以及 PATH 里有已登录的 `claude` CLI。 |
| 发出什么 | 每次一个调用，带着要判的条目和下面说的整份语料。工具开头的说明写着一次大约 100 万个字符（2026-12-27 用 `corpus()` 量到 1,059,151 个），所以两个目标都判一遍是 10 次这样的调用。 |
| 没有 CLI 时 | 打印 `the claude CLI is not on PATH`，退出码 1，什么都不写（2026-12-25 在临时副本里验证，两个结论文件没有变）。 |
| 写什么 | `must` 目标写 `skills/spec-organize/tests/judgments/v1-claude-haiku.yaml`，`gold` 目标写同目录的 `annotations-v1-claude-haiku.yaml`。文件记着模型名、次数、目标、语料指纹，以及每一条的结论、每次的票、模型引的证据和它的把握。 |
| 打印什么 | 每次调用后在标准错误里打印 `run i/N done`；然后每条一行，有结论、编号、票和证据；最后是 `wrote <文件>  (P pass / Q not pass)`。 |
| 退出码 | 每条都通过时是 0；有任何一条不通过或有分歧时是 1。任何一次调用出错，工具在写文件之前就结束，所以不会存下半份结果；后一句是从代码的先后顺序推断的。 |
| 挡住什么 | push，当 pre-push 钩子运行它时（闸门分篇的 DSGN-T）。没有 workflow 调用它。 |

每次调用都从一个空的临时目录启动，不带工具、设置、插件和 MCP 服务器，所以运行者自己的 CLAUDE.md、钩子和 skill 改变不了结论（`tools/claude_cli.py` 开头的说明）。一次调用最多等 900 秒。

只统计问到的编号：模型自己多答的编号丢掉，问了却没答的编号按不通过计票（commit `a20cb99`，PRD-P）。
一次调用对一个编号只有一票：同一次回答里写了两遍而且说法不同，这一票算不通过。
提示里带着每一条的原文，MUST 规则还带着出处。回答里没有条目列表时，工具报一句话就停，不写结论文件（PRD-Q）。

语料由运行工具的那个工作目录里、磁盘上的文件拼成：

- `docs/features/spec-driven-development/` 下的每个 markdown 文件，`raw/` 和 `site/` 下的除外，再加上这些文件引用的每张插图里看得见的字；
- `docs/INDEX.md` 里提到 SDD 的行（spec-checks 的行除外）、spec-write 和 spec-review 两篇 design 的行，和这个文件的一级标题行；
- `skills/spec-organize/SPEC-STANDARD.md`、`skills/spec-html-standard/SPEC-HTML-STANDARD.md`，以及 spec-pipeline、spec-organize、spec-review、spec-ticket、spec-write 和 `import-skills/wayfinder` 的 `SKILL.md`；
- `tools/README-SDD.md` 列出的 Python 工具，但不包括生成网站的脚本和评测脚本自己（判分脚本里有一张八个文件名的排除名单）；
- 每个检查模块，以及 `skills/spec-organize/tests/` 下每个 `test_*.py`，`test_judge_freshness.py` 和 `test_tst_e_gold.py` 除外；
- `must_registry.yaml`、`eval.yaml` 和 `annotations.yaml`。

每个文件前面有一行文件头，写着路径和行数，这样判分模型能判断行数上限（PRD-P）。
`docs/INDEX.md` 的文件头下面另有一段说明：这里只是节选，别的 feature 和 spec-checks 的行没有列出，看不到这些文档的行不等于它们没有登记。加它是因为 2026-12-26 判分时，「INDEX 有没有漏登记」这一条有两票不通过，而脚本核对全部登记了（tracker #158）。加了以后仍有分歧，所以这一条改由脚本判（[ARD-G](../decision-history/spec-checks-decision-history.md#ard-g)）。
`docs/INDEX.md` 的文件头里写的是留下的那几行的行数，不是整个文件的行数。在 commit `660a6b1` 和更早的版本里这个数是整个文件的行数，那时 INDEX 加任何一行都会让结论过期；测试 `test_another_features_index_row_does_not_change_the_corpus` 守着现在的做法。

这些文件里任何一个有任何改动，哪怕只是检查模块里的一句注释，指纹都会变。
测试 `test_judge_freshness.py` 重新算一遍指纹，只要任何一个结论文件里记的指纹不一样就失败；过期的结论就是这样被发现的（PRD-K）。
这个测试只比指纹，不看结论本身，所以一份新鲜但记着「不通过」的文件也能让它通过；MUST 规则的「不通过」由机械闸门里的 `score_eval.py` 拦下（QUES-H、PRD-U）。
本 feature 在 SDD 目录下，但它的文档特意排除在语料外；skill-factory 下 spec-write 和 spec-review 的两篇 design 特意加进语料（SDD 的 ARD-DL）。其余 feature 的文档不在语料里，改它们不会让结论过期。
`docs/INDEX.md` 也是这样分的：上面列的那几行在语料里，改它们指纹会变；加、删、改别的 feature 的行，指纹不变（PRD-T）。测试 `test_judge_aggregate.py` 的 `test_another_features_index_row_does_not_change_the_corpus` 守着这一点。
`tools/README-SDD.md` 因此不只是一张索引：在那张表里加一行或删一行，语料就变了。

有一个本机开关会改提示，却不进指纹：`judge-strict`（存在 `~/.ww/flags.json`，默认关，PRD-R）。
关着时，提示要求「规则写在标准里，并且在相关的 skill 正文或 design 里有体现」就算通过；打开时，还要求有让 agent 真的去做的步骤、检查或测试，并且没有文档违反它。
结论文件不记录判分时开关是开还是关（QUES-M）。

工具重写结论文件时，一条的 `claude_audit`（Claude 的核对意见）只有在语料指纹、结论和票数分布都没变时才保留，否则清空。
按 commit `660a6b1`，两个文件都是 5 次调用的结果，模型名是 `claude-haiku-5-5`，指纹是 `7fb8e23c0fef5481`，46 条规则和 10 条标注全部记为通过。

因为工具读的是工作目录，没提交的文件会改变被判的内容。pre-push 钩子避开了这一点：它在被 push 的那个 commit 的一份干净检出里运行工具（闸门分篇的 [DSGN-T](spec-checks-design-gates.md#dsgn-t--pre-push-钩子)）。

### DSGN-N — 打分

两个工具算 SDD 的 test-plan（Scoring 一节）规定的两个分数。它们都不调用模型。

`tools/score_eval.py` 给本仓库的一个 feature 打分，默认是 `docs/features/spec-driven-development`。
分数 1：标为 `python` 的规则，它运行和 spec 检查器一样的检查；标为 `llm` 的规则，它读已提交的复核结论文件，没有结论的规则算不通过，打印成 `unjudged`。
分数 2：标注的结论文件存在时读它，不存在时退回到工具内置的 10 个判断。标着 `method: python` 的标注（现在只有 BAD-A）总是用内置判断，也就是检查 `index_book`，不看结论文件（ARD-G）。
两个结论文件只判过 SDD，所以给别的 feature 打分时不读它们。给的目录里没有 markdown 时，它报一句话，退出码 1。
它每条规则打印一行（`PASS` 或 `FAIL`、编号、细节），然后是 `score1 = P/T  gate=PASS` 或 `gate=FAIL`，再每条标注一行，最后是 `score2 = S/10`。
只有分数 1 满分时退出码才是 0。
6 条好的加 4 条坏的标注，公式能给出的最高分数 2 是 6.0。
`python` 规则查的是磁盘上的文件，不是某个 commit，所以分数 1 会随没提交的改动变。
它读结论文件时不比指纹，所以结论已经过期时，它照样按文件里记的结论打印 `gate=PASS`；结论新不新鲜只由测试 `test_judge_freshness.py` 管。
分数 2 只有给了 `--min-score2` 才影响退出码，仓库里没有任何地方传这个选项。
它需要 PyYAML，什么都不写。

`tools/score_run.py` 给一个生成出来的运行目录打分，目录是它唯一的参数。
生成的 spec 是独立的一套，所以它只用六个逐文件检查（`frontmatter`、`sections`、`change_log`、`decision_log`、`ids`、`size`）和 10 条标注里的 7 条。
六个检查只看有的文件，所以另加一项 `documents`：五种文档缺几种，就是几个问题。
它打印同样形式的行，只有这七项都没有问题时退出码才是 0。
不给参数，或者给的目录里没有 markdown 时，它打印一行用法或错误，退出码 1。
它导入 `score_eval`，所以也需要 PyYAML。

机械闸门调用 `score_eval.py`，不调用 `score_run.py`。
另外调用 `score_eval.py` 的是 `tools/verify_gates.py` 和测试 `test_score_eval.py`。
调用 `score_run.py` 的是 `tools/run_gold_eval.py`（用它的检查做修改轮）、`tools/render_eval_report.py`、测试 `test_tst_d_exemplar.py`，以及测试 `test_tst_e_gold.py`；最后这个测试给最新的一批生成结果打分，没有任何生成结果时跳过自己。

### DSGN-O — 可读性运行

`tools/run_readability.py` 测的是：一个只拿到这一篇文档的读者，能不能回答关于它的问题。
方法和通过条件是 SDD 的 [TST-V](../../../test-plan/spec-driven-development-test-plan.md#tst-v--本科生读得懂)；本条只写运行约定。

| 方面 | 行为 |
|---|---|
| 对什么运行 | 一个或多个 markdown 文件的路径。选项有 `--runs`（默认 3）、`--max-q`（默认 20）、`--out FILE.json`、`--dry-run`。 |
| 需要什么 | Python 3 和 PyYAML。不加 `--dry-run` 时还需要已登录的 `claude` CLI。 |
| 发出什么 | 每次运行最多六个调用，所以默认设置下每篇文档最多 18 个。调用里有文档的带编号条目、由它们出的题，并且有两次带着整篇文档和 SDD design 的术语表一节。 |
| 没有 CLI 时 | 打印 `the claude CLI is not on PATH (use --dry-run to test without a model)`，退出码 1（2026-12-25 在临时副本里验证）。 |
| 写什么 | 不写；给了 `--out` 时写一个 JSON 文件，里面是每次运行的数字。 |
| 打印什么 | 每篇文档一行：`PASS` 或 `FAIL`、路径、每次运行的答对比例、没解释的词。 |
| 退出码 | 每篇文档都通过时才是 0。 |
| 挡住什么 | 什么都不挡。没有钩子、闸门脚本或 workflow 调用它（QUES-E）。 |

模型名从 `eval.yaml` 的 `judge.model` 读，调用走的是判分脚本的同一条路。

模型列出的词，每个都要附上它所在的那句原文。脚本按 TST-V 的定义去掉不算的词，剩下的写进 `unexplained_terms`，去掉的连同原因写进 `dropped_terms`（SDD 的 ARD-DV）。
模型的回答里没有要的那份列表，或者题目比条目少时，这一次运行算不通过，原因写进 `flag`。只有 `true` 算答对。
脚本只认简单的句式，认不出的解释仍会报成没解释，要人看一眼。模型每次列的词不完全一样。

加 `--dry-run` 时，模型换成一个固定的替身：它总是答对，也不报没解释的词。
所以对一篇有带编号条目或有 `##` 小节的文档，试运行永远打印 `PASS`（2026-12-25 对本 feature 的 PRD 入口运行，打印 `PASS` 和三次 100%）。
它证明工具能跑，对文档本身什么都没说。

发出去的术语表永远是 SDD design 里的那一份。别的 feature 的文档如果用自己的术语表解释词，判的时候也只对照 SDD 的术语表。
给它什么文件它就发什么文件，没有任何检查确认这个文件适合发给模型服务。

### DSGN-P — 报告和准备检查

`tools/render_eval_report.py` 写一个 HTML 页面，把结果汇在一起。
它重新算 SDD 这个 feature 的两个分数，再加上 git 的分支和 commit、`eval.yaml` 里的配置、最新六批生成结果的分数、复核结论文件和里面的核对意见；文件存在时，还加上可读性结果（`readability.json`）和四种有坑输入的结果（`tstf.json`）。
它打印 `wrote <路径>`，退出码 0，不调用模型，需要 PyYAML；分支和 commit 是向 git 问来的，问不到时印 `unknown`。

页面默认写到 `skills/spec-organize/tests/runs/<run_id>/report.html`，`run_id` 是当时的 UTC 时间；`--out` 和 `--run-id` 可以改。
`tstf.json` 由 DSGN-Y 的工具写。
SDD 的 test-plan 给报告写的是另一个位置和另一种 `run_id`（QUES-G）。

有五个小工具确认评测可以开始。它们不调用模型，只读，五个都在机械闸门里跑；这是 PRD-L 的后半句。下表的输出是 2026-12-25 运行的。

| 工具 | 确认什么 | 通过时打印 |
|---|---|---|
| `tools/eval_preflight.py` | `eval.yaml`、SDD 的五篇 parent 文档和 `gold/v1/annotations.yaml` 都在 | `ok: gold spec is spec-driven-development` |
| `tools/check_eval_config.py` | `eval.yaml` 有五个顶层小节和预期的键名 | `ok: eval.yaml schema` |
| `tools/check_gold_run_scaffold.py` | `gold/v1/` 下的手册、运行模板和另外三个骨架文件都在 | `ok: gold v1 run scaffold` |
| `tools/check_eval_reports.py` | `reports/REPORT-SCHEMA.md` 在；`tools/eval_report_template.html` 和 `skills/spec-organize/tests/reports/` 下每个 HTML 文件都有八个 `eval-report:` 标记 | `ok: eval report template (N local report html checked)` |
| `tools/test_gold_annotations.py` | `gold/v1/annotations.yaml` 有预期的条目；spec-write、spec-review 和 reader 页面里有 SDD 的 TST-U 要求的文字。reader 指把 SDD 的全部 spec 拼成一个 HTML 页面的那一页 | `ok: 6 annotation(s); TST-U skill and reader` |

条件不成立时，每个工具都以 1 退出，并说出缺的是什么。
第六个工具 `tools/eval_next_steps.py` 先跑上面的 preflight，再给人打印一张清单；它不在闸门里。
有两处文字讲的是以前的做法：preflight 通过时说 gold 是 SDD 这套 spec，清单的第一步要求设三个模型。SDD 后来已经把 gold 定回 iPhone 案例（[SDD 的 ARD-BL](../../../decision-history/spec-driven-development-decision-history.md#ard-bl)），`eval.yaml` 的 `gold.models` 现在也只列一个模型。

### DSGN-Q — 每一处调用模型的地方

下表是 PRD-J 的完整名单。它是 2026-12-26 在工具、案例脚本、钩子和 workflow 里搜 `claude_cli` 和 `judge_claude` 得出的；同一次搜索确认没有任何工具自己读 API 密钥或自己发 HTTP 请求。

| 谁调用 | 什么时候 | 发出什么 | 没有 CLI 时 |
|---|---|---|---|
| `tools/judge_claude.py` | 人运行它时；或者 pre-push 钩子发现被 push 的 commit 的结论过期时 | DSGN-M 的语料：SDD 的文档、六个 skill 的正文、两份标准、工具和测试的源码、MUST 清单 | 报一句话退出，不写文件 |
| `tools/run_gold_eval.py` | 人运行它时 | 标准、spec-write 的正文、iPhone 案例的需求和背景资料、可选的 skill 正文 | 同上 |
| `tools/run_judged_cases.py` | 人运行它时 | DSGN-Y 写的几样：标准、spec-write 和 spec-review 的正文、iPhone 案例的资料和生成的文档、埋了问题的样例、SDD 的归属表和它引用的决定 | 同上 |
| `tools/run_readability.py`，不加 `--dry-run` | 人运行它时 | 命令行上点名的文档和 SDD 的术语表 | 同上 |
| `skills/spec-review/tests/run_semantic_cases.py` | 人运行它时 | 一个案例的输入（加 `--clean` 时是范例和它引用的两份资料）、本检出里 spec-review 要读的文件、写出的报告 | 同上 |
| `tools/git-hooks/pre-push` | push 之前，并且只在结论过期、被 push 的 commit 是当前检出的那个、PATH 里有 CLI 时 | 和判分脚本一样，两个目标各一遍 | 拦下 push，告诉用户自己跑判分脚本 |

表里前四个工具都经过 `tools/claude_cli.py` 这一个文件启动 `claude -p`。语义案例的执行器判报告时也经过它；审查那一步要用文件工具，所以自己启动 `claude -p`，并去掉名字以 `CLAUDE` 开头的环境变量。
这个文件把运行时的全部环境变量原样交给命令行，自己只可能多设一个限制输出长度的变量。
环境里同时有登录和密钥变量时，命令行用哪一个：UNKNOWN。这由 `claude` 命令行自己决定，仓库里的代码不管；要问 cicidi 运行这些工具的环境里有没有设密钥变量，以及希望用哪一个。
没有任何 CI workflow 调用模型：workflow 里没有密钥，机械闸门、skill 检查和网站检查都不用模型。
内容经 CLI 发给 Claude 的服务，这一句是从 CLI 的用途推断的，仓库里的代码只负责启动它。

发出去的内容适不适合发，没有工具检查。判分脚本发的内容是固定的，全部来自本仓库。可读性运行发的是用户点名的任何文件。

### DSGN-Y — 要靠模型判的三个用例，以及审查报告的对比

`tools/run_judged_cases.py` 跑 SDD 的 TST-F、TST-S 和 TST-P 里要靠模型判的部分，实现 PRD-J 和 PRD-L。它调用模型，票数规则和判分脚本一样（DSGN-M）。
`f` 的每种输入从头写 3 次、判 3 次，怎样算这种输入通过、怎样算四种整套通过，按 SDD 的 [REF-AZT](../../../test-plan/spec-driven-development-test-plan.md#ref-azt)；`s` 和 `p` 判的是固定的文字，没有重写这一步，只投票。
算通过的函数是 `tools/claude_cli.py` 里的 `repeat_verdict`，语义案例的执行器用的也是它。可读性运行只算一篇文档，用的是它里面算一个用例的 `case_passes`。

| 参数 | 做什么 | 防止误判的办法 |
|---|---|---|
| `f` | 对 `gold/v1/context-variants/` 下的四种有坑的输入（资料里有矛盾、缺信息或中途改主意）各写一套五篇文档，再请模型对照这种输入的预期来判 | 预期写在同一个文件的 `## Expected` 一节，只给判的那一方看。写文档的一方也看不到输入文件的标题，因为标题写明了这是测试；预算冲突那一种，还去掉 `context.md` 里和它矛盾的一行。脚本另外查 Decision Log（decision-history 里列出全部决定的表）的格式；中途改主意那一种，还要有一行划掉并指向新决定的 ARD |
| `s` | 判 spec-write 和 spec-review 的正文是用了四个例子，还是只点了名 | 同时判一段只点名的对照文字，它必须判为不通过 |
| `p` | 判每个结论有没有查得到的依据 | 样例 `fixtures/judged/conclusions.md` 里五个结论的正确答案写在旁边的 `conclusions.expected.yaml`；同时判 SDD design 的归属表每一行 |

中途改主意那一种，从范例 `gold/v1/exemplar/` 写好的文档改起，因为它测的是已有的决定怎么被取代。
结果写成 `runs/<run_id>/tstf.json`、`tsts.json` 或 `tstp.json`，不提交。`tstf.json` 里每种输入多一个 `runs`，是每次运行的结论。`s` 和 `p` 每一项都通过、`f` 整套通过时，退出码是 0，否则是 1。没有 CLI 时报一句话就停。

`tools/compare_review_report.py` 不调用模型。它把一份 spec-review 的报告和 `run_spec_checks.py` 的输出按「检查编号加文件名」对比，印出报告漏掉的和报告多出来的，两样都没有时退出码是 0。提醒（NICE 规则）两边都不算。这是 SDD 的 TST-G。

两个工具都由固定的回答来测，不调用模型：`tests/test_run_judged_cases.py` 和 `tests/test_compare_review_report.py`。

## Change Log

| Version | Date | Description |
|---|---|---|
| 0.1 | 2026-12-25 | 新建，DSGN-J 到 DSGN-Q |
| 0.2 | 2026-12-26 | DSGN-M：语料排除本 feature，加进 spec-write、spec-review 的 design（SDD 的 ARD-DL） |
| 0.3.0 | 2026-12-26 | DSGN-M：材料里写明 INDEX 是节选 |
| 0.3.1 | 2026-12-26 | DSGN-K、DSGN-M 写明对应的 PRD-P 到 PRD-T；机械闸门现在调用 `score_eval.py`，也跑 `tests/`，改掉相反的旧话 |
| 0.4.0 | 2026-12-26 | 新增 DSGN-Y：TST-F、TST-S、TST-P 的执行器和审查报告的对比；DSGN-K 的修改轮多查一条需求编号（SDD 的 IMPL-E） |
| 0.5.0 | 2026-12-26 | DSGN-O：没解释的词要附原文，脚本去掉不算的词（SDD 的 ARD-DV）；DSGN-Y：写文档的一方看不到输入的标题 |
| 0.6.0 | 2026-12-26 | DSGN-Q：名单加上语义案例的执行器（SDD 的 IMPL-Y） |
| 0.6.1 | 2026-12-26 | DSGN-Q：名单写明 `--clean` 发出什么（SDD 的 IMPL-BE） |
| 0.7.0 | 2026-12-27 | DSGN-M：一次调用一票，少于 5 次不写文件；DSGN-N：别的 feature 不读 SDD 的结论，空目录报错；DSGN-O：回答不全时算不通过 |
| 0.7.1 | 2026-12-27 | DSGN-M、DSGN-O：两处补上引用，闸门分篇的 DSGN-T 和 SDD 的 TST-V（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.8.0 | 2026-12-27 | DSGN-M、DSGN-N：标着 `method: python` 的标注由脚本判，不问模型（ARD-G） |
| 0.9.0 | 2026-12-27 | 订正 DSGN-M、DSGN-K、正文：说法和出处、现在的实现对齐 |
| 0.10.0 | 2026-12-27 | DSGN-N：`score_run.py` 多查一项，五种文档是否都在；以前只有一篇 PRD 的目录也得满分 |
| 0.11.0 | 2026-12-27 | DSGN-J、DSGN-Y：`run_judged_cases.py f` 的每种输入默认跑 3 次，怎样算通过引用 SDD 的 [REF-AZT](../../../test-plan/spec-driven-development-test-plan.md#ref-azt)；`tstf.json` 多一个 `runs`（SDD 的 ARD-EJ） |
| 0.12.0 | 2026-12-27 | 命令和文件夹改用现在的名字 `ww`、`~/.ww`（walter-worker 的 ARD-Q） |
