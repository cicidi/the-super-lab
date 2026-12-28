---
feature: spec-checks
type: test-plan
state: draft
final_date: 2026-11-04
health: active
owner: cicidi
last_verified: 2026-12-25
---

# Spec Checks — Test Plan

## Test Cases

| ID | Case | Oracle | 结果 |
|---|---|---|---|
| **TST-A** | `run_spec_checks.py` exit 0 on docs/features | 手工运行；机械闸门对每个顶层 feature 目录各跑一次（QUES-B）。覆盖 PRD-C、PRD-N1 | 通过 2026-12-25 |
| **TST-B** | spec-organize test_checks pytest | `skills/spec-organize/tests/test_checks.py`。覆盖 PRD-F4 | 通过 2026-12-25 |
| **TST-C** | auto-tdd + bug SKILL smoke | 不在本 feature 测，两个 skill 归 skill-factory 规定（QUES-K） | 不适用：由 skill-factory 规定 |

TST-D 往后的用例在[工具分篇](spec-checks-test-plan-tooling.md)里；QUES 在 design 里。

## Test Execution Order

1. `python3 tools/run_spec_checks.py`  
2. pytest spec-organize tests  

## Expected Pass Threshold

Zero mechanical spec findings on committed tree.

## Change Log

| Version | Date | Description |
|---|---|---|
| 0.1 | 2026-11-04 | Initial |
| 0.2 | 2026-12-25 | 加了结果一栏，改正了三个用例的出处，链到新的工具分篇 |
| 0.3 | 2026-12-25 | TST-C 标成不适用（QUES-K，agent 定的） |
| 0.3.1 | 2026-12-26 | TST-A 跟上现在的闸门；工具分篇的用例到 TST-AA |
| 0.3.2 | 2026-12-26 | 工具分篇的用例加上 TST-AM 和 TST-AN |
| 0.3.3 | 2026-12-27 | TST-A 写明也覆盖 PRD-C，因为工具分篇的需求对照表改成了一句引用（SDD 的 ARD-EK）。按例外做（ARD-ED；这次改动是用户要求的） |
