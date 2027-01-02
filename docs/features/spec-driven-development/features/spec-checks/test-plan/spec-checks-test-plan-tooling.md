---
feature: spec-checks
type: test-plan
state: draft
health: active
owner: cicidi
last_verified: 2026-12-25
---

# Spec Checks — 测试计划分篇：检查、评测和闸门

本篇是[测试计划入口](spec-checks-test-plan.md)的一个分篇。
入口有 TST-A 到 TST-C 三个用例；本篇的用例对应 [PRD 工具分篇](../prd/spec-checks-prd-tooling.md)的 PRD-C 到 PRD-V。
被测的行为写在 [design](../design/spec-checks-design.md) 的各个分篇里。

这些工具很多是为了跑 spec-driven-development 这个 feature（下面叫 SDD）的用例而做的。
下面的用例和 SDD 的某个用例是同一件事时，会写明「SDD 的 TST-某某」，通过条件在 [SDD 的 test-plan](../../../test-plan/spec-driven-development-test-plan.md) 里，不重复。
没写目录的测试文件都在 `skills/spec-organize/tests/` 下。

本篇用到的几个词：机械闸门是把所有不调用模型的检查按固定顺序跑一遍的脚本；CI 指 push 之后在 GitHub 服务器上自动运行的 workflow；git 钩子是 git 在提交或 push 时自己运行的脚本；反例是一个检查必须报出来的坏样本，正例是任何检查都不能报的好样本；复核结论文件记着模型对每条规则的结论，指纹是它判的那份内容的摘要。

## Test Cases

「结果」一栏的日期是实际跑的那一天，2026-12-25 跑的是 commit `660a6b1` 的代码，2026-12-26 跑的是 commit `ab64b7d` 加上当天新写的测试。
写着「临时副本」的步骤，要在仓库的一份临时副本里做，不碰工作区。

| ID | 覆盖 | 用例 | 测试或命令 | 结果 |
|---|---|---|---|---|
| TST-D | PRD-C、PRD-N1 | spec 检查器把每个问题打印成检查编号、路径和说明；违反 MUST 规则时退出码是 1，干净的目录上是 0，路径不存在时是 1 | 检查模块由 `test_checks.py` 和 `test_tst_b_fixtures.py` 测。命令自己的输出和退出码由 SDD 的 TST-BF（`test_tst_bf_installed_tools.py`）在一个临时仓库里测：好目录、坏目录、没有 `docs/features/` 的目录 | 通过 2026-12-26 |
| TST-E | PRD-D、PRD-F4 | 每个反例都被它的检查报出来，没有正例被报；这是 SDD 的 TST-B | `tools/run_neg_fixtures.py`、`tools/run_pos_fixtures.py`；`test_tst_b_fixtures.py` 的 `test_pos_clean_feature_passes_every_check` | 通过 2026-12-25 |
| TST-F | PRD-D | 没有被任何运行器列出的样例目录或审查案例，让闸门失败 | `tools/check_neg_fixture_catalog.py`、`tools/check_pos_fixture_catalog.py`、`tools/check_review_case_catalog.py`。这三个工具自己没有测试；手工做：在临时副本里各加一个多余的目录，三个工具都应当以 1 退出并点出它 | 通过 2026-12-25 |
| TST-G | PRD-D | 十一个机械案例里埋的毛病，检查都能找到；干净的案例和语义案例的输入，检查都不报。这是 SDD 的 TST-H 里机械的那一半 | `skills/spec-review/tests/run_case_checks.py` | 通过 2026-12-27 |
| TST-AO | PRD-D、PRD-J | 语义案例的字段写漏或写错会被报出来；执行器读得懂判断的回答，原话不在报告里的不算；机械闸门不启动它；每个案例默认跑 3 次，按 SDD 的 TST-BP 算通过 | `tests/test_semantic_cases.py`，不调用模型 | 通过 2026-12-27 |
| TST-AP | PRD-C | 检查另一个仓库时，读的是那个仓库的 INDEX；它没有 INDEX 时不报 | `tests/test_run_spec_checks_other_repo.py` | 通过 2026-12-26 |
| TST-H | PRD-E | 清单里一条规则写了不存在的检查模块，或者它的出处那一行已经不是原文，就失败 | `tools/must_registry_coverage.py`、`tools/tst_a_anchor_check.py`；`test_checks.py` 的 `test_must_registry_coverage_script`；`test_score_eval.py` 的 `test_coverage_every_module_mapped_or_helper`。失败的路径手工做：在临时副本里把一条规则的模块名改成不存在的名字，再把一条规则的出处行号加一，两个工具都应当以 1 退出 | 通过 2026-12-25 |
| TST-I | PRD-E | 扫描到的每一条 MUST 规则都在清单里 | `test_tst_a_registry.py` 的 `test_registry_holds_every_scanned_rule` 和 `test_every_part_of_the_two_designs_is_scanned` | 通过 2026-12-26 |
| TST-J | PRD-G | 问题个数和基线不一样，多了少了都失败 | `tools/tst_g_real_tree.py`。它没有单元测试；失败的路径手工做：在临时副本里把基线改成别的数字，工具应当以 1 退出 | 通过 2026-12-25 |
| TST-K | PRD-H | CI 的 workflow 运行闸门脚本，不另加自己的检查 | 没有测试；读 `.github/workflows/sdd-mechanical.yml` | 通过 2026-12-25 |
| TST-AQ | PRD-I | 两个必过的检查在每个 pull request 上都会启动，检查的名字和分支保护里写的一样 | `tests/test_ci_workflows.py` | 通过 2026-12-26 |
| TST-AR | PRD-I | `master` 的分支保护开着：要求 `check-skills` 和 `mechanical`，对仓库主人也生效 | 手工：`gh api repos/cicidi/the-super-lab/branches/master/protection` | 通过 2026-12-26 |
| TST-L | PRD-I、PRD-B | 改了 spec 文档却没有 `Tracker:` 一行或 `Spec-Review:` 一行的提交被拦下；不含 spec 文档的提交通过；只改任务状态和测试结果的提交不用第二行；报告路径指到仓库外的也被拦下。这是 SDD 的 TST-AE | `test_commit_gates.py`，例如 `test_spec_doc_without_tracker_line_is_stopped`、`test_spec_doc_without_review_line_is_stopped`、`test_commit_without_spec_docs_passes_both_gates`、`test_marks_alone_need_a_tracker_line_and_no_review`、`test_review_line_that_names_no_review_report_is_stopped` | 通过 2026-12-26 |
| TST-M | PRD-I | 暂存了格式不对的 skill 文件的提交，被 `pre-commit` 钩子拦下 | 钩子没有测试，要在一次性的克隆里手工试。检查脚本自己的用例在 skill-factory 的 test-plan 里（那里的 TST-A 到 TST-C） | 未跑 |
| TST-N | PRD-I、PRD-K | 从 linked worktree 启动的 `pre-push` 钩子和测试，不作用到真的仓库上 | `test_commit_gates.py` 的 `test_pre_push_does_not_pass_git_dir_on` 和 `test_the_tests_leave_alone_the_repository_git_dir_points_at` | 通过 2026-12-25 |
| TST-O | PRD-I、PRD-K、PRD-O | 结论过期的 push 被拦下：没有 `claude` 命令行时钩子说出要运行什么；有的时候它重新判分，全部通过就提交两个结论文件并要求再 push 一次，有条目没通过就把文件留在工作目录里不提交 | 没有自动测试。手工做：在临时克隆里用一个假的 `claude` 命令把三条路各走一遍。最近一次就是这样跑的，没有真的调用模型 | 通过 2026-12-26 |
| TST-P | PRD-K、PRD-P | 结论文件的指纹和现在的内容不一样就失败；票按 5 次里 4 次一致来算；只统计问到的编号；文件头带行数 | `test_judge_freshness.py` 的 `test_judgments_match_current_corpus`；`test_judge_aggregate.py` 的 `test_four_of_five_pass_is_pass`、`test_three_of_five_is_disputed_and_needs_audit`、`test_missing_vote_counts_as_fail`、`test_only_asked_ids_are_kept`、`test_file_headers_carry_line_counts` | 通过 2026-12-25 |
| TST-Q | PRD-J | 找不到 `claude` 命令行时，判分脚本、生成 gold 的脚本和可读性运行各报一句话就停，什么都不写 | 没有测试。在 PATH 里没有 `claude` 的环境下手工运行 `tools/judge_claude.py`（两个目标）、`tools/run_gold_eval.py` 和 `tools/run_readability.py` | 通过 2026-12-25 |
| TST-R | PRD-J | 没有任何 workflow、也没有机械闸门的任何一步调用模型；没有工具自己读 API 密钥 | 没有测试；读三个 workflow 和闸门脚本，并在 `tools/`、钩子和 workflow 里搜调用模型的两个模块名和密钥变量名 | 通过 2026-12-25 |
| TST-S | PRD-L | 生成的 spec 和报告被 git 忽略；五个准备检查不调用模型就能通过 | `git check-ignore` 对两个生成目录；`tools/` 下的 `eval_preflight.py`、`check_eval_config.py`、`check_gold_run_scaffold.py`、`check_eval_reports.py` 和 `test_gold_annotations.py` | 通过 2026-12-25 |
| TST-T | PRD-M | 工具索引里列的每个工具都存在 | `tools/verify_sdd_tools_manifest.py` | 通过 2026-12-25 |
| TST-U | PRD-M | design 的「谁写什么」那张表以外的工具，不改任何文件 | 没有测试 | 未跑 |
| TST-AI | PRD-J | 判分材料里写明 `docs/INDEX.md` 只是节选，其他文件不写 | `test_judge_aggregate.py` 的 `test_the_judge_is_told_that_index_is_an_excerpt` | 通过 2026-12-26 |
| TST-V | PRD-U、PRD-H | 每个顶层 feature 目录都被机械闸门检查；MUST 结论里有没通过的条目时闸门失败 | 没有测试。在临时副本里手工做：把 skill-factory 的 PRD 改掉一个必备标题；再把一条 MUST 结论改成 `fail`。两次闸门都应当以非 0 退出 | 通过 2026-12-26 |
| TST-W | PRD-Q | 判分的提示带着每条规则的原文；没有条目列表的回答被拒绝，不写文件 | `test_judge_aggregate.py` 的 `test_the_prompt_carries_the_text_of_every_rule`、`test_an_answer_without_items_is_refused_and_writes_nothing` | 通过 2026-12-26 |
| TST-X | PRD-R | 严格模式（判分时用更严的提示，开关是 `judge-strict`）默认关，开关打开后提示才换成严格的 | `test_judge_aggregate.py` 的 `test_the_strict_mode_is_off_until_its_switch_is_on` | 通过 2026-12-26 |
| TST-Y | PRD-S | 生成样例 spec 的提示带着 spec-write，还有 `spec.py new` 的五份模板和「不能运行脚本」的说明，TST-F 的每种输入也一样；问题最多交回两轮 | `tests/test_run_gold_eval_grill.py` 的 `test_the_prompt_carries_the_skill_under_test`、`test_the_prompt_stands_in_for_the_scripts_the_model_cannot_run`、`test_findings_go_back_to_the_model_for_two_rounds_at_most`；`tests/test_run_judged_cases.py` 的 `test_every_writer_gets_the_templates_because_it_has_no_tools` | 通过 2026-12-28 |
| TST-Z | PRD-V | 状态和结果的写法合规就不报，不合规就报 | `test_checks.py` 的 `test_marks_every_form_of_the_standard_passes`、`test_marks_other_forms_are_flagged` | 通过 2026-12-26 |
| TST-AA | PRD-T | 别的 feature 的 INDEX 行变了，指纹不变 | `test_judge_aggregate.py` 的 `test_another_features_index_row_does_not_change_the_corpus` | 通过 2026-12-26 |
| TST-AM | PRD-J、PRD-L | 输入的预期只发给判的那一方；模型把只点名的文字或没依据的结论判成通过时，用例失败；审查报告漏报或多报一个检查结果时对比失败；`f` 的每种输入默认跑 3 次，按 SDD 的 TST-BP 算通过 | `tests/test_run_judged_cases.py`、`tests/test_compare_review_report.py`，用固定的回答，不调用模型 | 通过 2026-12-27 |
| TST-AN | PRD-J | 可读性运行去掉编号、文件名、引文对不上的词和解释过的词；对照文字里两个没解释的词都留下；发给模型的术语表有内容 | `test_tst_v_readability.py`，用固定的回答，不调用模型 | 通过 2026-12-26 |
| TST-AS | PRD-J、PRD-P、PRD-U | 没判过的不算通过：一次调用一票，试跑不写结论，别的 feature 不用 SDD 的结论，空目录报错，可读性的回答不全算不通过，删除只由讲它的决定放行 | `tests/test_scoring_tools.py` | 通过 2026-12-27 |
| TST-AT | PRD-J | 标着 `method: python` 的标注不发给判分模型；INDEX 漏登记时，结论文件写着通过也照样扣分 | `tests/test_scoring_tools.py` | 通过 2026-12-27 |
| TST-AU | PRD-C、SDD 的 PRD-AJ | `--ready` 点名阻塞的问题、缺的文档和五项里没写的；下级的阻塞问题算，上级和平级的不算；写着 `UNKNOWN` 的只列出来；研究类 feature 看它的三种文档；不是 feature 的目录被拒绝 | `tests/test_run_spec_checks_ready.py` | pass 2026-12-28 |
| TST-AV | PRD-C、PRD-D、SDD 的 PRD-AJ | 编号重复、需求没进 design、链到失效决定、正文删除线、归属表的值、放错目录都报出来；允许的写法不报；没有测试用例的需求、过期的预测等只提醒；别的仓库里也查每个 feature | `test_feature_checks.py`；`tests/test_run_spec_checks_ready.py` 的 `test_the_requirement_and_link_checks_read_every_feature_of_another_repository`；`tools/run_neg_fixtures.py` | pass 2026-12-28 |
| TST-AW | PRD-M、SDD 的 PRD-AJ | `build_sdd_site.py --check` 报出过期、缺少和多余的网页，不写文件；文件时间不同、build 号不同都不报 | `tests/test_build_sdd_site_check.py` | pass 2026-12-28 |
| TST-AX | PRD-B、SDD 的 PRD-AJ | `compare_review_report.py --finish`：正确的报告得到 `Spec-Review:` 一行；漏写和编造的结果、没有依据的行、对不上的个数和结论、说错的「不存在」都被点名；验收报告和 `raw/review/` 以外的文件被拒绝 | `tests/test_compare_review_report.py` | pass 2026-12-28 |
| TST-AY | PRD-C | 问题一节的状态：先看 Status 一行，再看答案一行；以已决的词开头才算已决，其余算未决 | `test_checks.py` 的 `test_tracker_status_of_a_field_value`、`test_a_closed_entry_is_closed_through_both_callers` | 通过 2027-01-02 |
| TST-AZ | PRD-C | `counts` 只从固定写法里读按状态的数量；覆盖有未知状态的行时合计过多、不足、恰好相等与只声明一种状态的情况 | `test_checks.py` 的 `test_tracker_count_*` 和 `test_a_row_without_a_status_leaves_the_possible_counts` | 通过 2027-01-02 |
| TST-BA | PRD-C | Change Log 在文末或后接其他章节时，日志表格都保留历史链接豁免，后续正文章节的表格报告废弃决定链接 | `test_struck_links.py` 的 `test_only_change_log_table_rows_are_historical` | 通过 2027-01-02 |

TST-BA 也覆盖后接 Setext 标题，以及行内代码中一对注释标记跨越章节标题的情形。

上面引用的未决问题在 [design 的 Open Questions](../design/spec-checks-design.md#open-questions) 里。

没有任何用例覆盖的：`score_run.py` 和 `render_eval_report.py` 的输出和退出码，超出 SDD 那几个已经用到它们的用例的部分；`run_gold_eval.py` 和 `judge_claude.py` 在命令行出错或超时时的行为；`tools/verify_gates.py` 整条命令；以及 `spec-site.yml` 这个 workflow 失败时的样子。

## Test Execution Order

1. 运行机械闸门 `./tools/run_sdd_mechanical.sh`。它覆盖 TST-E 到 TST-J、TST-L、TST-N、TST-P、TST-S、TST-T，TST-W 到 TST-AA、TST-AM、TST-AN，和 TST-AU 到 TST-BA。它在第一个失败处停下，所以修掉以后要再跑。
2. 闸门停在前面的命令时，测试还没跑到；可以单独运行 `python3 -m pytest -q skills/spec-organize/tests tests`。
3. 改了 spec 检查器以后，手工做 TST-D；改了判分、生成或可读性的脚本以后，手工做 TST-Q。
4. 改了 workflow 或钩子以后，读文件做 TST-K 和 TST-R；改了闸门脚本以后，手工做 TST-V。
5. 改了钩子以后，在一次性的克隆里手工试 TST-M 和 TST-O。有 `claude` 命令行时，TST-O 大约要 10 次模型调用。

## Expected Pass Threshold

有测试或有命令的用例都必须通过，门槛是 100%。
TST-K、TST-M、TST-O、TST-Q、TST-R、TST-U 和 TST-V 没有自动测试，所以 PRD-H、PRD-J、PRD-M、PRD-O 和 PRD-U 只靠读文件和手工运行来验证。

入口的门槛是「已提交的树上 0 个问题」，由入口的 TST-A 验证。

## Traceability

哪条需求由哪些用例覆盖，写在上面 [Test Cases](#test-cases) 每一行的「覆盖」一栏；[入口](spec-checks-test-plan.md#test-cases)的 TST-A 覆盖 PRD-C 和 PRD-N1，TST-B 覆盖 PRD-F4。

## Change Log

| Version | Date | Description |
|---|---|---|
| 0.1 | 2026-12-25 | 新建，TST-D 到 TST-V，以及需求和用例的对照表 |
| 0.2 | 2026-12-25 | TST-V 和对照表跟上 QUES-B、QUES-J、QUES-K 的回答（agent 定的） |
| 0.3 | 2026-12-26 | 去掉已删的 PRD-A、PRD-F1 到 PRD-F3（SDD 的 ARD-DL）；TST-G 只覆盖 PRD-D |
| 0.3.1 | 2026-12-26 | TST-D 写明命令的输出和退出码由 SDD 的 TST-BF 测 |
| 0.4.0 | 2026-12-26 | 新增 TST-AI：判分材料写明 INDEX 是节选 |
| 0.5.0 | 2026-12-26 | 新增 TST-W 到 TST-AA；TST-V 改为覆盖 PRD-U 并跑过；TST-O 用假的 `claude` 命令跑过；对照表加 PRD-O 到 PRD-V（tracker #156） |
| 0.6.0 | 2026-12-26 | 新增 TST-AM：TST-F、TST-S、TST-P 的执行器和审查报告的对比 |
| 0.7.0 | 2026-12-26 | 新增 TST-AN：可读性运行怎么去掉不算的词；TST-X 解释严格模式 |
| 0.8.0 | 2026-12-26 | 新增 TST-AO；TST-G 改为 17 个案例并重跑（SDD 的 IMPL-Y、IMPL-K） |
| 0.9.0 | 2026-12-26 | 新增 TST-AP：检查另一个仓库 |
| 0.10.0 | 2026-12-26 | 新增 TST-AQ、TST-AR：必过的检查和分支保护（ARD-F） |
| 0.11.0 | 2026-12-27 | 新增 TST-AS：打分工具不放过没判过的东西 |
| 0.11.1 | 2026-12-27 | TST-G：语义案例不再写个数（SDD 加了两个案例，IMPL-BG）；重跑，通过 |
| 0.12.0 | 2026-12-27 | 新增 TST-AT：BAD-A 由脚本判（ARD-G） |
| 0.13.0 | 2026-12-27 | TST-AO、TST-AM：两个执行器默认跑 3 次，怎样算通过由 SDD 的 TST-BP 测（SDD 的 ARD-EJ）；重跑，通过 |
| 0.13.1 | 2026-12-27 | TST-O 去掉以前几次怎么试的经过；需求和用例的对照表和「覆盖」一栏重复，改成一句话。用例、手工步骤和结果都没有动（SDD 的 ARD-EK）。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.14.0 | 2026-12-28 | 新增 TST-AU 到 TST-AX：`--ready`、新的检查、`build_sdd_site.py --check` 和 `compare_review_report.py --finish`，都跑过，通过；开头不再列用例的编号（SDD 的 ARD-EM）。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.15.0 | 2026-12-28 | TST-Y 加上模板和不能运行脚本的说明，重跑，通过（SDD 的 ARD-EM）。按例外做（ARD-ED；这次改动是用户要求的） |
| 0.16.0 | 2027-01-02 | 新增 TST-AY、TST-AZ：问题一节的状态和按状态的数量，跑过，通过（#158） |
| 0.16.1 | 2027-01-02 | TST-AZ 覆盖两项状态的合计不足及完整分配（#188） |
| 0.17.0 | 2027-01-02 | 新增 TST-BA，覆盖 Change Log 历史表格的章节边界（#193） |
| 0.17.1 | 2027-01-02 | TST-BA 补测 Setext 标题与行内代码中的注释标记（#193） |
