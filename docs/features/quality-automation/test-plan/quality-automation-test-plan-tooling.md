---
feature: quality-automation
type: test-plan
state: draft
health: active
owner: cicidi
last_verified: 2026-12-25
---

# Quality Automation — 测试计划分篇：检查、评测和闸门

本篇是[测试计划入口](quality-automation-test-plan.md)的一个分篇。
入口有 TST-A 到 TST-C 三个用例；本篇的 TST-D 到 TST-V 对应 [PRD 工具分篇](../prd/quality-automation-prd-tooling.md)的 PRD-C 到 PRD-M，并在最后给出整个 feature 的需求和用例对照表。
被测的行为写在 [design](../design/quality-automation-design.md) 的各个分篇里。

这些工具很多是为了跑 spec-driven-development 这个 feature（下面叫 SDD）的用例而做的。
下面的用例和 SDD 的某个用例是同一件事时，会写明「SDD 的 TST-某某」，通过条件在 [SDD 的 test-plan](../../spec-driven-development/test-plan/spec-driven-development-test-plan.md) 里，不重复。
没写目录的测试文件都在 `skills/spec-organize/tests/` 下。

本篇用到的几个词：机械闸门是把所有不调用模型的检查按固定顺序跑一遍的脚本；CI 指 push 之后在 GitHub 服务器上自动运行的 workflow；git 钩子是 git 在提交或 push 时自己运行的脚本；反例是一个检查必须报出来的坏样本，正例是任何检查都不能报的好样本；复核结论文件记着模型对每条规则的结论，指纹是它判的那份内容的摘要。

## Test Cases

「结果」一栏的日期是实际跑的那一天，跑的是 commit `660a6b1` 的代码。
写着「临时副本」的步骤，要在仓库的一份临时副本里做，不碰工作区。

| ID | 覆盖 | 用例 | 测试或命令 | 结果 |
|---|---|---|---|---|
| TST-D | PRD-C、PRD-N1 | 规格检查器把每个问题打印成检查编号、路径和说明；违反 MUST 规则时退出码是 1，干净的目录上是 0，路径不存在时是 1 | 检查模块由 `test_checks.py` 和 `test_tst_b_fixtures.py` 测。命令自己的输出和退出码没有测试，手工运行 `tools/run_spec_checks.py`：对 SDD 目录、对一个反例目录、对一个不存在的路径 | 通过 2026-12-25 |
| TST-E | PRD-D、PRD-F4 | 每个反例都被它的检查报出来，没有正例被报；这是 SDD 的 TST-B | `tools/run_neg_fixtures.py`、`tools/run_pos_fixtures.py`；`test_tst_b_fixtures.py` 的 `test_pos_clean_feature_passes_every_check` | 通过 2026-12-25 |
| TST-F | PRD-D | 没有被任何运行器列出的样例目录或审查案例，让闸门失败 | `tools/check_neg_fixture_catalog.py`、`tools/check_pos_fixture_catalog.py`、`tools/check_review_case_catalog.py`。这三个工具自己没有测试；手工做：在临时副本里各加一个多余的目录，三个工具都应当以 1 退出并点出它 | 通过 2026-12-25 |
| TST-G | PRD-D、PRD-F3 | 十二个 spec-review 案例里埋的毛病，检查都能找到；这是 SDD 的 TST-H 里机械的那一半 | `skills/spec-review/tests/run_case_checks.py` | 通过 2026-12-25 |
| TST-H | PRD-E | 清单里一条规则写了不存在的检查模块，或者它的出处那一行已经不是原文，就失败 | `tools/must_registry_coverage.py`、`tools/tst_a_anchor_check.py`；`test_checks.py` 的 `test_must_registry_coverage_script`；`test_score_eval.py` 的 `test_coverage_every_module_mapped_or_helper`。失败的路径手工做：在临时副本里把一条规则的模块名改成不存在的名字，再把一条规则的出处行号加一，两个工具都应当以 1 退出 | 通过 2026-12-25 |
| TST-I | PRD-E | design 里的每一条 MUST 规则都在清单里 | `test_tst_a_registry.py` 的 `test_registry_holds_every_scanned_rule` 和 `test_every_part_of_the_two_designs_is_scanned`。CI 不跑这个文件（QUES-C） | 通过 2026-12-25 |
| TST-J | PRD-G | 问题个数和基线不一样，多了少了都失败 | `tools/tst_g_real_tree.py`。它没有单元测试；失败的路径手工做：在临时副本里把基线改成别的数字，工具应当以 1 退出 | 通过 2026-12-25 |
| TST-K | PRD-H | CI 的 workflow 运行闸门脚本，不另加自己的检查 | 没有测试；读 `.github/workflows/sdd-mechanical.yml` | 通过 2026-12-25 |
| TST-L | PRD-I、PRD-B | 改了 spec 文档却没有 `Tracker:` 一行或 `Spec-Review:` 一行的提交被拦下；不含 spec 文档的提交通过；只改任务状态和测试结果的提交不用第二行。这是 SDD 的 TST-AE | `test_commit_gates.py`，例如 `test_spec_doc_without_tracker_line_is_stopped`、`test_spec_doc_without_review_line_is_stopped`、`test_commit_without_spec_docs_passes_both_gates`、`test_marks_alone_need_a_tracker_line_and_no_review` | 通过 2026-12-25 |
| TST-M | PRD-I | 暂存了格式不对的 skill 文件的提交，被 `pre-commit` 钩子拦下 | 钩子没有测试，要在一次性的克隆里手工试。检查脚本自己的用例在 skill-factory 的 test-plan 里（那里的 TST-A 到 TST-C） | 未跑 |
| TST-N | PRD-I、PRD-K | 从 linked worktree 启动的 `pre-push` 钩子和测试，不作用到真的仓库上 | `test_commit_gates.py` 的 `test_pre_push_does_not_pass_git_dir_on` 和 `test_the_tests_leave_alone_the_repository_git_dir_points_at` | 通过 2026-12-25 |
| TST-O | PRD-I、PRD-K | 结论过期的 push 被拦下：没有 `claude` 命令行时钩子说出要运行什么；有的时候它重新判分，全部通过就提交两个结论文件并要求再 push 一次，有条目没通过就把文件留在工作目录里不提交 | 没有自动测试。引入钩子的 commit `d7211bf` 说当时在一个沙盒克隆里手工试过；那以后钩子改过（commit `6254d15`、`a20cb99`） | 未跑 |
| TST-P | PRD-K | 结论文件的指纹和现在的内容不一样就失败；票按 5 次里 4 次一致来算；只统计问到的编号 | `test_judge_freshness.py` 的 `test_judgments_match_current_corpus`；`test_judge_aggregate.py` 的 `test_four_of_five_pass_is_pass`、`test_three_of_five_is_disputed_and_needs_audit`、`test_only_asked_ids_are_kept` | 通过 2026-12-25 |
| TST-Q | PRD-J | 找不到 `claude` 命令行时，判分脚本、生成 gold 的脚本和可读性运行各报一句话就停，什么都不写 | 没有测试。在 PATH 里没有 `claude` 的环境下手工运行 `tools/judge_claude.py`（两个目标）、`tools/run_gold_eval.py` 和 `tools/run_readability.py` | 通过 2026-12-25 |
| TST-R | PRD-J | 没有任何 workflow、也没有机械闸门的任何一步调用模型；没有工具自己读 API 密钥 | 没有测试；读三个 workflow 和闸门脚本，并在 `tools/`、钩子和 workflow 里搜调用模型的两个模块名和密钥变量名 | 通过 2026-12-25 |
| TST-S | PRD-L | 生成的 spec 和报告被 git 忽略；五个准备检查不调用模型就能通过 | `git check-ignore` 对两个生成目录；`tools/` 下的 `eval_preflight.py`、`check_eval_config.py`、`check_gold_run_scaffold.py`、`check_eval_reports.py` 和 `test_gold_annotations.py` | 通过 2026-12-25 |
| TST-T | PRD-M | 工具索引里列的每个工具都存在 | `tools/verify_sdd_tools_manifest.py` | 通过 2026-12-25 |
| TST-U | PRD-M | design 的「谁写什么」那张表以外的工具，不改任何文件 | 没有测试 | 未跑 |
| TST-V | 无。现在没有哪条需求要求它，它记录的是 QUES-B 说的缺口 | 每个 feature 目录，不只是 SDD 的，都被某一道闸门检查 | 没有测试；读闸门脚本 | 未跑 |

上面引用的未决问题在 [design 的 Open Questions](../design/quality-automation-design.md#open-questions) 里。

没有任何用例覆盖的：`score_eval.py`、`score_run.py`、`render_eval_report.py` 和 `check_l1_delta.py` 的输出和退出码，超出 SDD 那几个已经用到它们的用例的部分；`run_gold_eval.py` 和 `judge_claude.py` 在命令行出错或超时时的行为；`tools/verify_gates.py` 整条命令；以及 `spec-site.yml` 这个 workflow 失败时的样子。

## Test Execution Order

1. 运行机械闸门 `./tools/run_sdd_mechanical.sh`。它覆盖 TST-E、TST-F、TST-G、TST-H、TST-J、TST-S 和 TST-T，并通过它的三个 pytest 文件覆盖 TST-L、TST-N，以及 TST-P 里指纹的那一半。它在第一个失败处停下，所以修掉以后要再跑。
2. 用 `python3 -m pytest -q skills/spec-organize/tests` 跑其余的测试文件，补上 TST-I 和 TST-P 里计票的那一半。CI 不做这一步（QUES-C）。
3. 改了规格检查器以后，手工做 TST-D；改了判分、生成或可读性的脚本以后，手工做 TST-Q。
4. 改了 workflow 或钩子以后，读文件做 TST-K 和 TST-R。
5. 改了钩子以后，在一次性的克隆里手工试 TST-M 和 TST-O。有 `claude` 命令行时，TST-O 大约要 10 次模型调用。

## Expected Pass Threshold

有测试或有命令的用例都必须通过，门槛是 100%。
TST-K、TST-M、TST-O、TST-Q、TST-R 和 TST-U 没有自动测试，所以 PRD-H、PRD-J 和 PRD-M 只靠读文件和手工运行来验证。
TST-V 不对应现在的任何需求，不算进门槛；QUES-B 已定要检查每个 feature，IMPL-K 做完时跑它，并补上对应的需求。

入口的门槛是「已提交的树上 0 个问题」，由入口的 TST-A 验证。

## Traceability

| 需求 | 用例 |
|---|---|
| PRD-A | 本 feature 不验证；auto-tdd 这个 skill 由 skill-factory 规定。入口的 TST-C 不适用（QUES-K） |
| PRD-B | TST-L 覆盖提交上的审查记录；TST-G 覆盖审查的机械案例 |
| PRD-C | TST-A、TST-D |
| PRD-D | TST-E、TST-F、TST-G |
| PRD-E | TST-H、TST-I |
| PRD-G | TST-J |
| PRD-H | TST-K |
| PRD-I | TST-L、TST-M、TST-N、TST-O |
| PRD-J | TST-Q、TST-R |
| PRD-K | TST-N、TST-O、TST-P |
| PRD-L | TST-S |
| PRD-M | TST-T、TST-U |
| PRD-F1 | 本 feature 不验证，由 skill-factory 规定（QUES-K） |
| PRD-F2 | 本 feature 不验证，由 skill-factory 规定（QUES-K） |
| PRD-F3 | TST-G |
| PRD-F4 | TST-B、TST-E |
| PRD-N1 | TST-A、TST-D |

## Change Log

| Version | Date | Description |
|---|---|---|
| 0.1 | 2026-12-25 | 新建，TST-D 到 TST-V，以及需求和用例的对照表 |
| 0.2 | 2026-12-25 | TST-V 和对照表跟上 QUES-B、QUES-J、QUES-K 的回答（agent 定的） |
