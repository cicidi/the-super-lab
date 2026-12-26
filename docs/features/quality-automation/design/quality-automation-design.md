---
feature: quality-automation
type: design
state: draft
final_date: 2026-11-04
health: active
owner: cicidi
last_verified: 2026-12-25
---

# Quality Automation Skills — Design

## Problem Statement

Specs and code drift without automated review and tests.

## Solution

Skill trio plus deterministic markdown linters (frontmatter, sections, IDs, size).

## User Stories

See the User Stories in the [PRD](../prd/quality-automation-prd.md). This design adds none.

## Implementation Decisions

The decisions are DSGN-A and DSGN-B under Design. 后来的决定和理由见[决策记录](../decision-history/quality-automation-decision-history.md)；各工具共同的做法见[范围分篇](quality-automation-design-scope-and-risks.md#implementation-decisions)。

## Design

细节在四个分篇里：

- [规格检查和 MUST 清单](quality-automation-design-checks.md)，DSGN-C 到 DSGN-I
- [评测](quality-automation-design-evaluation.md)，DSGN-J 到 DSGN-Q
- [闸门和 CI](quality-automation-design-gates.md)，DSGN-R 到 DSGN-W
- [范围、共同做法和风险](quality-automation-design-scope-and-risks.md)，DSGN-X

### DSGN-A — spec checks

`tools/run_spec_checks.py` loads checks from `skills/spec-organize/tests/checks/`.

### DSGN-B — Human+agent review

spec-review before marking docs `final`; auto-tdd during implement phase.
现在执行的规则不同：`commit-msg` 钩子（git 在提交时自己运行的脚本）要求每个改 spec 的提交带一行 `Spec-Review:`，可以写 `skipped by user`。
没有东西检查「标成 `final` 之前」这一步，见[闸门分篇](quality-automation-design-gates.md)的 DSGN-S 和 QUES-J。

## Testing Decisions

See the [test-plan](../test-plan/quality-automation-test-plan.md).
这些工具自己怎么被测试，见[范围分篇](quality-automation-design-scope-and-risks.md#testing-decisions)。

## Out of Scope

Full mkdocs build in check runner

## Further Notes

见[范围分篇](quality-automation-design-scope-and-risks.md#further-notes)。

## Alternatives Considered

见[范围分篇](quality-automation-design-scope-and-risks.md#alternatives-considered)。

## Drawbacks

见[范围分篇](quality-automation-design-scope-and-risks.md#drawbacks)。

## Risks and Mitigations

见[范围分篇](quality-automation-design-scope-and-risks.md#risks-and-mitigations)。

## Open Questions

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | Keep this feature, or fold it into the `auto-tdd` and `bug` features under skill-factory? | Open | cicidi | no |

QUES-B 到 QUES-O 在[范围分篇](quality-automation-design-scope-and-risks.md#open-questions)里，和 QUES-A 是同一张清单。

## Reversibility

见[范围分篇](quality-automation-design-scope-and-risks.md#reversibility)。

## Change Log

| Version | Date | Description |
|---|---|---|
| 0.1 | 2026-11-04 | Initial design |
| 0.2 | 2026-12-12 | Added the sections the standard requires; they point to existing content or say `UNKNOWN`, no new facts. QUES-A added |
| 0.3 | 2026-12-25 | 链到四个分篇和新的决策记录；原来写 `UNKNOWN` 的几节改为指向范围分篇；DSGN-B 下加了现在实际执行的规则 |
