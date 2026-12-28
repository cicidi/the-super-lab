---
feature: spec-checks
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-25
---

# Spec Checks — 设计分篇：范围、共同做法和风险

本篇是[设计入口](spec-checks-design.md)的一个分篇。
它放的是和整个 feature 有关的内容：哪件事归哪个 feature 管、每个工具共同的做法、这些工具自己怎么被测试、缺点和风险。未决问题清单在[设计入口](spec-checks-design.md#open-questions)。
讲具体工具的三个分篇是[spec 检查](spec-checks-design-rules.md)、[评测](spec-checks-design-evaluation.md)和[闸门](spec-checks-design-gates.md)。

本篇每一句讲行为的话，都是 2026-12-25 按 commit `660a6b1` 的代码核对的。如果一句话是推断出来的，不是直接从代码读到的，句子里会写明「推断」。
SDD 指 spec-driven-development 这个 feature，也就是本仓库先写 spec 再开发的那套做法。
skill 指放在仓库里、教 AI 编程助手怎么做一类事的说明文件夹。

## Design

### DSGN-X — 哪件事归哪个 feature 管

这些工具是作为 SDD 的一部分做出来的，SDD 的文档已经规定了其中的大部分。
一件事只写在一个地方，所以本 feature 只写每个工具和每道闸门怎么运行、挡住什么，其余的都链到归属的 feature。下表是对照。

| 内容 | 归谁管 |
|---|---|
| spec 文档必须有什么：路径、章节、编号、行数 | SDD 的 [document-standard design](../../../features/document-standard/design/document-standard-design.md) |
| 测什么、怎样算通过、两个分数、评测用的文件、`eval.yaml` 的键 | [SDD 的 test-plan](../../../test-plan/spec-driven-development-test-plan.md) |
| 做出这些工具的任务 | [SDD 的 impl-plan](../../../impl-plan/spec-driven-development-impl-plan.md) |
| 测试和工具放在哪 | SDD design 的 [DSGN-D](../../../design/spec-driven-development-design.md#dsgn-d) |
| 改 spec 的提交要带的两行：`Tracker:` 写对应的工单，`Spec-Review:` 写审查报告的路径 | SDD：pipeline design 的 [PIPE-A-D](../../pipeline/design/pipeline-design.md)，[ARD-CQ](../../../decision-history/spec-driven-development-decision-history.md#ard-cq)、[ARD-CT](../../../decision-history/spec-driven-development-decision-history.md#ard-ct)、[ARD-DE](../../../decision-history/spec-driven-development-decision-history.md#ard-de) |
| 判分用哪个模型、怎么调用、投票规则、Claude 的核对 | SDD：[ARD-DG](../../../decision-history/spec-driven-development-decision-history.md#ard-dg)、[ARD-CJ](../../../decision-history/spec-driven-development-decision-history.md#ard-cj) |
| 功能开关 `judge-strict` 和 `gold-eval-repair` | SDD：[ARD-DF](../../../decision-history/spec-driven-development-decision-history.md#ard-df) |
| 生成和发布 spec 网站：`build_sdd_site.py`、`build_sdd_reader.py`、`build_version.py`、`validate_sdd_reader.py`、`check_site_reachable.py`、`spec-site.yml` | SDD：document-standard 的 reader 分篇（reader 指把 SDD 的全部 spec 拼成一个 HTML 页面的那一页），[ARD-DA](../../../decision-history/spec-driven-development-decision-history.md#ard-da)、[ARD-CN](../../../decision-history/spec-driven-development-decision-history.md#ard-cn) |
| 查网页是不是最新：`build_sdd_site.py --check` | 本 feature：spec 检查分篇的 [DSGN-Z](spec-checks-design-rules.md#dsgn-z--网页是不是最新) |
| 写 spec 里格式固定的部分：`tools/spec.py` | SDD：document-standard 的 [DSGN-P](../../document-standard/design/document-standard-design.md#dsgn-p--写固定格式的脚本) |
| tracker 上的固定步骤：`tools/sdd_tracker.py` | skill-factory 的子 feature [spec-ticket](../../../../skill-factory/features/spec-ticket/design/spec-ticket-design.md) 的 DSGN-P |
| 给 skill 盖版本戳、复制文档标准：`build_spec_skills.py`、`verify_sdd_skills_map.py` | SDD：[ARD-CK](../../../decision-history/spec-driven-development-decision-history.md#ard-ck)、[ARD-EL](../../../decision-history/spec-driven-development-decision-history.md#ard-el) |
| 清理旧 spec 文件的脚本和它的测试 `test_spec_cleanup.py` | SDD 的子 feature spec-cleanup |
| skill 文件的格式规则 | skill-factory 和它的子 feature skill-builder（[ARD-K](../../../../skill-factory/features/skill-builder/decision-history/skill-builder-decision-history.md#ard-k) 到 [ARD-N](../../../../skill-factory/features/skill-builder/decision-history/skill-builder-decision-history.md#ard-n)；skill-factory 的 [ARD-I](../../../../skill-factory/decision-history/skill-factory-decision-history.md#ard-i)、[ARD-J](../../../../skill-factory/decision-history/skill-factory-decision-history.md#ard-j)） |
| auto-tdd 这个 skill | skill-factory 的子 feature [auto-tdd](../../../../skill-factory/features/auto-tdd/design/auto-tdd-design.md) |
| bug 这个 skill | skill-factory 的子 feature [bug](../../../../skill-factory/features/bug/design/bug-design.md) |
| spec-review 这个 skill | skill-factory 的子 feature [spec-review](../../../../skill-factory/features/spec-review/design/spec-review-design.md) |
| `tools/check_spec_ticket_fixture.py` | skill-factory 的子 feature [spec-ticket](../../../../skill-factory/features/spec-ticket/design/spec-ticket-design.md) |
| 评测里用的 mock 工具服务器 | SDD 的 test-plan 的 [TST-Q](../../../test-plan/spec-driven-development-test-plan.md#tst-q--mock-mcp-的调用记录) |

PRD-B（改 spec 的提交带审查记录，也就是提交说明里的 `Spec-Review:` 一行）的规则由 SDD 规定，本 feature 贡献的是检查这条记录的钩子（闸门分篇的 [DSGN-S](spec-checks-design-gates.md#dsgn-s--提交时的两个钩子)）。
spec-review 的机械测试案例也由本 feature 的工具来跑（spec 检查分篇的 [DSGN-H](spec-checks-design-rules.md#dsgn-h--spec-review-案例的检查)）。

本 feature 该不该只写运行约定、把规则都留在 SDD，没有找到用户对这件事的决定，见 [QUES-N](spec-checks-design.md#open-questions)。

## Implementation Decisions

下面这些做法对三个分篇里的 Python 工具成立，例外在句子里点了名。它们是从代码读出来的；有决策记录的，在[决策记录](../decision-history/spec-checks-decision-history.md)里有链接。

每个工具是一个 Python 文件，放在 `tools/` 下；spec-review 案例的检查放在 `skills/spec-review/tests/` 下。
机械闸门和三个 git 钩子不在此列，它们是 shell 脚本。
工具从自己所在的位置找仓库，不从启动它的目录找，所以从哪里运行都行，而且永远作用在它所在的那个仓库上。
例外是要用在别的仓库上的那几个：spec 检查器、建站脚本、`check_site_reachable.py`、提交闸门工具（`check_commit_gates.py`，提交时查提交说明）和钩子、`compare_review_report.py --finish`、`spec.py` 和 `sdd_tracker.py`，它们默认作用在当前目录所在的仓库上（SDD 的 ARD-DU）。

Python 工具用退出码表示结果：0 是通过，1 是失败。
有两种例外：一部分工具还用 2，表示命令行写错，例如 `check_commit_gates.py`、`build_sdd_site.py`、`spec.py` 和 `sdd_tracker.py`；`tst_a_registry_stats.py` 只报告数字，退出码永远是 0。

工具依赖的东西很少。
全部需要 Python 3；CI 用 Python 3.12，没有文件写明最低版本：UNKNOWN，要问 cicidi 最低支持到哪个版本。
一部分工具还需要 PyYAML（读写 YAML 文件的 Python 包）；哪个需要，写在各分篇讲那个工具的条款里。
测试需要 pytest（Python 的测试运行器）。
调用模型都经过 `tools/claude_cli.py` 去启动 `claude` 命令行，不依赖任何厂商的库（SDD 的 ARD-DG）。
工具自己不读 API 密钥；命令行用哪个凭据，见评测分篇的 [DSGN-Q](spec-checks-design-evaluation.md#dsgn-q--每一处调用模型的地方)。

大多数工具只读。会写文件的名单很短，下表是全部；PRD-M 说的「名单」就是它。

| 谁写 | 写什么 |
|---|---|
| `judge_claude.py` | `skills/spec-organize/tests/judgments/` 下的两个复核结论文件，它们要提交 |
| `run_gold_eval.py` | `skills/spec-organize/tests/runs/` 下生成的 spec，被 git 忽略 |
| `run_judged_cases.py` | `skills/spec-organize/tests/runs/` 下生成的 spec 和结果，被 git 忽略 |
| `run_readability.py --out` | 给定路径上的一个 JSON 文件 |
| `run_semantic_cases.py --keep` | 审查报告的副本，写进用户给的目录 |
| `render_eval_report.py` | 一份 HTML 报告，默认在 `skills/spec-organize/tests/runs/` 下，被 git 忽略 |
| `tst_a_scan_must_registry.py --write` 和 `tag_must_registry_checks.py` | MUST 清单，一个已提交的文件 |
| `spec.py` | `docs/features/` 下的文档和 `docs/INDEX.md`；git 没有忽略草稿时，还有本机的 `.git/info/exclude`。归 SDD 管 |
| `sdd_tracker.py` | tracker 里的 issue 或本地文件；`raw/state/` 下的工单对照表；通过 `ww` 写交接，并把总 issue 记进 feature 的记录。归 spec-ticket 管 |
| `pre-push` 钩子 | 结论全部通过时，一个只含两个结论文件的提交；有条目没通过时，把两个文件放进工作目录，不提交 |
| 生成网站和给 skill 盖版本戳的脚本 | 归 SDD 管；闸门只调用它们的只读模式 |

## Testing Decisions

这些工具由放在它们旁边的样例和 pytest 文件测试，这是 SDD 给它所有测试定的做法（[SDD 的 ARD-Q](../../../decision-history/spec-driven-development-decision-history.md#ard-q)）。
本 feature 各条需求的用例在 [test-plan](../test-plan/spec-checks-test-plan.md) 和它的[工具分篇](../test-plan/spec-checks-test-plan-tooling.md)里。

有两个做法决定了这些测试的样子。
第一，没有测试调用模型。
第二，需要 git 仓库的测试在临时目录里自己建一个，不会碰到真的仓库，做法和原因见 [ARD-E](../decision-history/spec-checks-decision-history.md#ard-e)。

## Further Notes

有子问题的 design 通常带一张「子问题归属」表，写明每个子问题由谁定。
本 feature 每一件没定的事都是[设计入口的 Open Questions 表](spec-checks-design.md#open-questions)里的一行，每行有负责人，依据在这一行引用的条款里；SDD 允许用问题清单代替那张表（SDD 的 ARD-AY）。

## Alternatives Considered

决策记录和 git 历史里能找到这些被放弃的方案：

- 只把提交前的两条规则写在 skill 的文字里。SDD 发现这样执行得不稳定，才改成由钩子检查；它放弃的另一个方案是钩子只提醒不拦（SDD 的 ARD-CQ）。
- 判分跑 3 次。同样的内容出现过一次结论翻转，SDD 改成 5 次；它放弃的方案是 5 次都一致才算通过，以及换更贵的模型（SDD 的 ARD-CJ）。
- 判分换成别家的模型，或者去掉判分。SDD 选了经 `claude` CLI 调用 Claude Haiku（SDD 的 ARD-DG）。
- 每个用到检查脚本和建站脚本的仓库各复制一份。SDD 放弃了它，改为运行随 plugin 安装的那一份（SDD 的 ARD-CP、ARD-DU）。
- 沿用旧的 skill 测试 shell 脚本。skill-factory 的子 feature skill-builder 放弃了它，因为它指向一个已经不存在的目录（那里的 ARD-K）。
- 继续用 GitHub Pages 发布网站。SDD 放弃了它（SDD 的 ARD-DA）。

有三个做法是这一块自己的：CI 和开发者共用一个闸门脚本、用问题个数做基线、在 pre-push 钩子里刷新结论。引入它们的提交都没有写放弃了什么方案：UNKNOWN，要问 cicidi 当时比较过哪些做法。

## Drawbacks

- 每次改了判分语料里的文件（哪些文件，见评测分篇的 [DSGN-M](spec-checks-design-evaluation.md#dsgn-m--判分脚本)），pre-push 钩子都要做 10 次模型调用，还会加一个不是作者写的提交（闸门分篇的 [DSGN-T](spec-checks-design-gates.md#dsgn-t--pre-push-钩子)）。
- 写文档的和判分的是同一家的模型，换一家模型来复核的好处没有了，见 [SDD 的 ARD-DG](../../../decision-history/spec-driven-development-decision-history.md#ard-dg)。
- 钩子要每个克隆自己打开。没打开的克隆，提交和 push 都没有闸门，见闸门分篇的 [DSGN-S](spec-checks-design-gates.md#dsgn-s--提交时的两个钩子)。
- 机械闸门一次运行只露出一个失败，见闸门分篇的 [DSGN-R](spec-checks-design-gates.md#dsgn-r--机械闸门)。
- 基线比的是个数。修掉一个问题、又新出一个问题，个数不变。
- 有几个工具按名字绑在 SDD 这个 feature 上：打分的默认目标和可读性运行的术语表。不改代码就不能让它们指向别的 feature。

## Risks and Mitigations

| 风险 | 后果 | 现在怎么应对 |
|---|---|---|
| 内容被发给模型服务 | 判分脚本发出 SDD 的文档、skill 正文和工具源码；可读性运行发出交给它的任何文件 | 调用只从运行者自己机器上的 `claude` 命令行发出，CI 里不调用。没有检查确认一个文件适不适合发 |
| 本机开关 `judge-strict` 改了提示，结论文件却不记录 | 两个人对同一份语料判出不同的结论，从文件上看不出原因；这是从代码推断的，没有实际遇到 | 没有应对（QUES-M） |
| 有人用 `--no-verify` 绕过闸门 | 一个缺那两行的 spec 提交到了服务器，服务器不重查那两行 | CI 里的机械闸门仍然能发现过期的结论和检查问题，不过就不能合并到 `master`（ARD-F）。提交说明的两行不会被重查 |
| MUST 清单的工具重写了手工改过的内容 | 手工设的标签被换掉（spec 检查分篇的 DSGN-E） | 清单是已提交的文件，`git diff` 看得到改动，git 也能恢复 |
| 10 条标注的结论里有没通过的 | CI 仍然是绿的，因为 `score_eval.py` 只在 MUST 规则没通过时失败 | pre-push 钩子刷新结论时会停下，让人核对（闸门分篇的 DSGN-T） |

还有三种风险，后果和应对写在讲它们的地方：

- 文档没有列进 `docs/INDEX.md`，SDD 目录的问题个数上涨：spec 检查分篇的 [DSGN-G](spec-checks-design-rules.md#dsgn-g--真实目录的基线)。
- 从 linked worktree 里运行的钩子作用到真的仓库上：[ARD-E](../decision-history/spec-checks-decision-history.md#ard-e)。
- 内容没有变，模型的结论在两次运行之间变了：[SDD 的 ARD-CJ](../../../decision-history/spec-driven-development-decision-history.md#ard-cj)。

## Reversibility

- 一个克隆里的钩子用 `git config --unset core.hooksPath` 关掉；别的仓库里用 `enable_commit_hook.sh` 打开的钩子，删掉它写的那个文件就关掉；用 `git commit --no-verify` 或 `git push --no-verify` 跳过一次。
- 一个 workflow 可以通过删掉或停用 `.github/workflows/` 下它的文件来停掉。
- pre-push 钩子建的结论提交是一个普通的提交：可以 revert，结论文件也可以重新运行判分脚本生成。
- MUST 清单和基线是已提交的文本文件，git 能恢复到以前的版本。
- 在仓库之外，这些工具只留下它们自己会删掉的临时目录，和用户用 `--out` 点名的文件。已经发给模型的调用收不回来。

## Change Log

| Version | Date | Description |
|---|---|---|
| 0.1 | 2026-12-25 | 新建：DSGN-X、几个共同的章节，以及 QUES-B 到 QUES-O |
| 0.2 | 2026-12-25 | 未决问题清单搬到入口 design（SDD 的 ARD-DJ）；本篇不再有 Open Questions 一节 |
| 0.3 | 2026-12-25 | 跟上 QUES-D、QUES-J 的回答（agent 定的） |
| 0.4 | 2026-12-26 | 去掉 PRD 入口里已删的几条需求，spec-review 一行链到它自己的 spec（SDD 的 ARD-DL） |
| 0.5.0 | 2026-12-26 | 工具怎么找仓库、别的仓库怎么用和怎么关钩子（SDD 的 ARD-DU） |
| 0.5.1 | 2026-12-26 | 机械闸门跑全部测试、看 MUST 结论以后，改掉两处过时的话 |
| 0.5.2 | 2026-12-26 | 会写文件的工具和需要 PyYAML 的工具各加上 `run_judged_cases.py` |
| 0.5.3 | 2026-12-26 | 绕过闸门那一条：CI 不过就不能合并（ARD-F） |
| 0.5.4 | 2026-12-27 | Drawbacks 第一条不再写出语料的文件和每次调用的字数，改为引用评测分篇的 DSGN-M 和闸门分篇的 DSGN-T；DSGN-X 的表和 Implementation Decisions 里代替规则的编号补上链接（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.5.5 | 2026-12-27 | DSGN-X 里的编号带上链接或锚点 |
| 0.5.6 | 2026-12-27 | 别处已经写全的话改成引用：DSGN-X 的第三栏、几条缺点、三种风险、测试的做法；去掉过时的 PyYAML 名单、指纹那条缺点（DSGN-M 已写）、「生成的文件可以删」一条，以及 Further Notes 里两段在别处已有的话；又删掉脚本内部的做法：Implementation Decisions 里打印在哪个通道，Testing Decisions 里测试用的替身和什么时候跳过（SDD 的 ARD-EK）。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.5.7 | 2026-12-28 | 会写文件的名单补上 `run_semantic_cases.py --keep` |
| 0.5.8 | 2026-12-28 | DSGN-X 的表：`build_spec_skills.py` 也复制文档标准（SDD 的 ARD-EL） |
| 0.6.0 | 2026-12-28 | DSGN-X 和会写文件的名单加上 `spec.py`、`sdd_tracker.py`，DSGN-X 加上 `build_sdd_site.py --check`；退出码 2 和「默认作用在当前仓库」的名单补全；Drawbacks 去掉两项：追溯检查和划掉链接的检查现在查每个 feature（SDD 的 ARD-EM）。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.6.1 | 2026-12-28 | 改掉读起来别扭或指代不清的句子，意思没有变 |
| 0.6.2 | 2026-12-28 | 解释 TST-V 报出来的词，意思没有变 |
