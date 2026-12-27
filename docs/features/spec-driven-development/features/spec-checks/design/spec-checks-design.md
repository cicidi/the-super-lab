---
feature: spec-checks
type: design
state: draft
final_date: 2026-11-04
health: active
owner: cicidi
last_verified: 2026-12-25
---

# Spec Checks — Design

## Problem Statement

Specs and code drift without automated review and tests.

## Solution

Deterministic markdown linters (frontmatter, sections, IDs, size), evaluation tools, git hooks and a CI gate.

## User Stories

See the User Stories in the [PRD](../prd/spec-checks-prd.md). This design adds none.

## Implementation Decisions

The decisions are DSGN-A and DSGN-B under Design. 后来的决定和理由见[决策记录](../decision-history/spec-checks-decision-history.md)；各工具共同的做法见[范围分篇](spec-checks-design-scope-and-risks.md#implementation-decisions)。

## Design

细节在四个分篇里：

- [spec 检查和 MUST 清单](spec-checks-design-rules.md)，DSGN-C 到 DSGN-I
- [评测](spec-checks-design-evaluation.md)，DSGN-J 到 DSGN-Q、DSGN-Y
- [闸门和 CI](spec-checks-design-gates.md)，DSGN-R 到 DSGN-W
- [范围、共同做法和风险](spec-checks-design-scope-and-risks.md)，DSGN-X

### DSGN-A — spec checks

`tools/run_spec_checks.py` loads checks from `skills/spec-organize/tests/checks/`.

### DSGN-B — Human+agent review

A review record on every spec commit (PRD-B).
`commit-msg` 钩子（git 在提交时自己运行的脚本）要求每个改 spec 的提交带一行 `Spec-Review:`，写本仓库里审查报告的路径，或者 `skipped by user`；只改任务状态和测试结果的提交不用这一行。
细节见[闸门分篇](spec-checks-design-gates.md)的 DSGN-S；PRD-B 按 QUES-J 改写过。

## Testing Decisions

See the [test-plan](../test-plan/spec-checks-test-plan.md).
这些工具自己怎么被测试，见[范围分篇](spec-checks-design-scope-and-risks.md#testing-decisions)。

## Out of Scope

Full mkdocs build in check runner

## Further Notes

见[范围分篇](spec-checks-design-scope-and-risks.md#further-notes)。

## Alternatives Considered

见[范围分篇](spec-checks-design-scope-and-risks.md#alternatives-considered)。

## Drawbacks

见[范围分篇](spec-checks-design-scope-and-risks.md#drawbacks)。

## Risks and Mitigations

见[范围分篇](spec-checks-design-scope-and-risks.md#risks-and-mitigations)。

## Open Questions

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | Keep this feature, or fold it into the `auto-tdd` and `bug` features under skill-factory? | 已定（用户 2026-12-25，会话 bec6e8cd）：工具有用，留着；移到 SDD 下，改名 spec-checks，去掉和 auto-tdd、bug、spec-review 重复的需求（SDD 的 [ARD-DL](../../../decision-history/spec-driven-development-decision-history.md#ard-dl)） | cicidi | no |
| QUES-B | 机械闸门和基线只检查 `docs/features/spec-driven-development`；对整棵树运行时又不检查每个 feature 的文档类型齐不齐。test-plan 入口要求已提交的树上 0 个问题。要不要让每个 feature 都被检查、都进基线？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：要检查。机械闸门对每个顶层 feature 目录各运行一次检查器；基线仍然只记 SDD，因为 MUST 问题本来就会让检查器失败。依据：2026-12-25 用 `run_spec_checks.py --summary` 对五个顶层 feature 目录逐个运行，每个都是 0 个问题，所以现在加进闸门不会马上失败 | cicidi | no |
| QUES-C | CI 只跑 `skills/spec-organize/tests/` 下 30 个测试文件里的 3 个，`tests/` 下的 5 个一个不跑。`test_tst_a_registry.py`、`test_tst_x_l1_delta.py`、`tests/test_check_skills.py` 这些都只能手工跑。这是有意的吗？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：CI 要跑这两个目录的全部测试；当初只跑三个是不是有意的，没有记录。2026-12-25 本机一起运行，414 个通过、1 个跳过，用时 15 秒。依据：`tools/verify_gates.py` 跑那 30 个，但没有闸门调用它 | cicidi | no |
| QUES-D | `ids` 检查不报 `PRD-F1` 这样的编号，而标准不允许。要不要让它报？本 feature 的五个这样的编号要不要换掉，并留一张新旧对照表？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：旧编号原样保留，检查也不改，因为标准规定编号不能改名。新编号只用字母，由审查来看 | cicidi | no |
| QUES-E | 没有闸门运行 L1 内容检查（不调用模型）和可读性运行（调用模型）。L1 检查要不要进机械闸门或者某个钩子？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：都不进闸门，继续手工运行。L1 检查把 MUST 行变少也算失败，正常改写句子可能被误拦（推断）；可读性运行要花钱 | cicidi | no |
| QUES-F | `eval.yaml` 的大多数键，以及环境变量 `SDD_EVAL_REPO`，没有任何干活的工具读（评测分篇的 DSGN-J）。是让工具去读这个文件，还是把文件减到只剩被读的部分？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：文件保持现状，它是印在报告里的说明，不驱动工具。只改掉说 `SDD_EVAL_REPO` 能覆盖 `target.repo` 的那句注释 | cicidi | no |
| QUES-G | SDD 的 test-plan 说生成的 spec 放在以运行命名的分支上，报告放在 `reports/<run_id>.html`，`run_id` 是日期加分支名。工具把两样都写到 `skills/spec-organize/tests/runs/` 下，`run_id` 是 UTC 时间；手册又写了第三个目录。哪个对？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：以工具现在写的位置和 `run_id` 为准。SDD 的 test-plan 和手册在那边改。依据：默认路径上的报告，`check_eval_reports.py` 看不到 | cicidi | no |
| QUES-H | CI 检查结论文件新不新鲜，不检查结论是不是通过。`score_eval.py` 要不要进机械闸门？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：要进。闸门在最后加一条 `score_eval.py`，2026-12-25 运行它的退出码是 0。依据：按 commit `660a6b1`，所有结论都是通过 | cicidi | no |
| QUES-I | SDD 的 test-plan 写的评测里，有几部分没有工具：四种有坑的输入（那里的 TST-F）、外部参照里有问题的那个快照（那里的 TST-T）、对照 `gold/v1/annotations.yaml` 打分、建评测分支。这些是要补的缺口，还是本来就留给人做？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：后三项留给人做，不补工具；SDD 的 test-plan 在那边写明。第一项 2026-12-26 补了工具（agent 定，评测分篇的 DSGN-Y），因为 SDD 的 IMPL-E 要跑它 | cicidi | no |
| QUES-J | PRD-B 要求文档标成 `final` 之前过一遍 spec-review。没有任何东西盯着这个变化；钩子要求的是每次改 spec 的提交带一条审查记录，而记录可以是 `skipped by user`。PRD-B 要不要改写成实际执行的那条规则？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：改写。PRD-B 写成钩子实际执行的规则 | cicidi | no |
| QUES-K | test-plan 入口的 TST-C，也就是 auto-tdd 和 bug 两个 skill 的冒烟测试，没有实现。是写一个，还是把这个用例搬到 skill-factory？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：都不做。这两个 skill 归 skill-factory 规定，TST-C 标成不适用。依据：`check_skills.py` 只查格式 | cicidi | no |
| QUES-L | 2026-12-25 用 GitHub 的 API 查到 `master` 没有分支保护，仓库也没有 ruleset，所以红的检查不拦合并；钩子也要每个克隆自己打开。这两件事是有意这样，还是要加上保护？ | 已定（用户 2026-12-26）：加上保护，CI 不过就不能合并（ARD-F，闸门分篇的 DSGN-V）。钩子仍由每个克隆自己打开：git 不会替克隆打开钩子，合并前有 CI 再查一遍（后一句是 agent 定的） | cicidi | no |
| QUES-M | 判分的宽严由本机开关 `judge-strict` 决定，结论文件和指纹都不记录用的是哪一种（评测分篇的 DSGN-M）。要不要把开关的状态写进结论文件？ | 未定。这是核对代码时发现的，没有人提过。留着：改判分脚本以后要真的调用模型跑一次才能验证，这里不能跑 | cicidi | no |
| QUES-N | 本 feature 的文档只写「怎么运行、挡住什么」，规则留在 SDD；PRD 工具分篇的 PRD-C 到 PRD-M 是按代码倒推写下的。这样分工、这些需求，用户确认过吗？ | UNKNOWN：没有找到会话或提交记着用户对这件事的决定。要问 cicidi；它和QUES-A（这个 feature 要不要保留）是连着的。在 cicidi 确认之前，本 feature 的这些文档保持 `draft`。留着：只有用户能说自己确认过没有 | cicidi | no |
| QUES-O | 仓库根目录的 `tests/` 下有四个测试文件，不在 SDD 的 ARD-Q 定的位置（`skills/<skill>/tests/`）。是有意放在那里，还是该搬？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：留在那里。它们测的是 `tools/` 下的脚本和一个 personal skill 的脚本，不属于 `skills/` 下的某一个 skill。依据：在 `docs/features/` 下搜这四个文件名，只找到用到它们的测试用例，没有找到解释这个位置的决定 | cicidi | no |

这张表是 spec-checks 这个 feature 唯一的未决问题清单，放在入口文件里（SDD 的 [ARD-DJ](../../../decision-history/spec-driven-development-decision-history.md#ard-dj)）。Blocking 一栏写 no，意思是这个问题不挡住本 feature 这些文档的提交，也不挡住已经做完的任务（impl-plan 的 IMPL-A 到 IMPL-J）。缺口任务 IMPL-K 到 IMPL-P 等的问题都已有回答。

## Reversibility

见[范围分篇](spec-checks-design-scope-and-risks.md#reversibility)。

## Change Log

| Version | Date | Description |
|---|---|---|
| 0.1 | 2026-11-04 | Initial design |
| 0.2 | 2026-12-12 | Added the sections the standard requires; they point to existing content or say `UNKNOWN`, no new facts. QUES-A added |
| 0.3 | 2026-12-25 | 链到四个分篇和新的决策记录；原来写 `UNKNOWN` 的几节改为指向范围分篇；DSGN-B 下加了现在实际执行的规则 |
| 0.4 | 2026-12-25 | 未决问题清单从 scope-and-risks 分篇搬到本篇（SDD 的 ARD-DJ：清单放入口 design） |
| 0.5 | 2026-12-25 | QUES-O：`tests/` 下是四个测试文件（`test_spec_publish.py` 已删除） |
| 0.6 | 2026-12-25 | QUES-A 到 QUES-K 和 QUES-O 已定，QUES-L、QUES-M、QUES-N 写明为什么留着；DSGN-B 跟着 PRD-B 改。都是 agent 的选择，不是用户定的 |
| 0.7 | 2026-12-26 | 从顶层 feature quality-automation 移到 SDD 下，改名 spec-checks；QUES-A 由用户重新定下（SDD 的 ARD-DL） |
| 0.7.1 | 2026-12-26 | DSGN-B 跟上改过的 PRD-B |
| 0.7.2 | 2026-12-26 | QUES-I：四种有坑的输入现在有工具（评测分篇的 DSGN-Y，agent 定）；目录加上 DSGN-Y |
| 0.8.0 | 2026-12-26 | QUES-L 已定：`master` 加分支保护（ARD-F） |
