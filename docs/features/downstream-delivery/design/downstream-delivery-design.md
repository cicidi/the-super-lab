---
feature: downstream-delivery
type: design
state: draft
final_date: 2026-11-04
health: active
owner: cicidi
last_verified: 2026-11-04
---

# Downstream Delivery Skills — Design

## Problem Statement

Specs without delivery skills stall at markdown.

## Solution

Skills orchestrate spec-write → tickets → code changes, checked by the full test suite and a code review.
What the skills do today is DSGN-D of the [skill chain](downstream-delivery-design-skill-chain.md).

## User Stories

See `## User Stories` in the [PRD](../prd/downstream-delivery-prd.md).

## Implementation Decisions

See `## Design` below: DSGN-A fixes the skill chain and DSGN-B points to the phase gates.

## Design

### DSGN-A — Chain

The order is spec-ingest, then spec-write, then spec-review, then spec-ticket, then implement (skill-factory spec-ingest ARD-E, spec-ticket ARD-H).
implement hands the coding to auto-tdd (QUES-A), and spec-publish follows the merge ([SDD ARD-DA](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-da)): DSGN-G and DSGN-H of the [skill chain](downstream-delivery-design-skill-chain.md).

### DSGN-B — Integration

The checks between the steps are DSGN-E of the [skill chain](downstream-delivery-design-skill-chain.md).

## Testing Decisions

See `## Test Cases` in the [test plan](../test-plan/downstream-delivery-test-plan.md).

## Out of Scope

CI deploy automation

## Further Notes

The shipped skills and the open work are in the [implementation plan](../impl-plan/downstream-delivery-impl-plan.md).

## Alternatives Considered

Rejected options are recorded with each decision in the feature that owns it; the table that links them closes the [decision history](../decision-history/downstream-delivery-decision-history.md).

## Drawbacks

UNKNOWN: this feature's docs record no drawbacks of the chosen design.

## Risks and Mitigations

UNKNOWN: this feature's docs record no risks or mitigations.

## Open Questions

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 写代码这最后一步，是从 spec-ticket 进 implement，还是直接进 auto-tdd？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：走 implement，它把写代码转给 auto-tdd。wayfinder 的 Pipeline 一行改成以 implement 结尾，在 wayfinder 自己的规格里先改；auto-tdd 不加工单的步骤。依据：两种写法都在文件里（DSGN-G）。只有 implement 写了认领工单、标完成和改任务状态这几步，所以推断：要让工单和进度标记跟上工作，就得走 implement | cicidi | no |
| QUES-B | PRD-F3 说的 verification skill 指什么？入口 design 的 Solution 和 test plan 的 TST-B 点名 verification-before-completion，implement 的 `SKILL.md` 里没有这个词 | 已定（agent 按用户 2026-12-25「别再问我了」定）：需求改成现在的做法：最后跑一次全部测试，再做代码审查。PRD-F3、入口的 Solution 和 TST-B 都已改。依据：本仓库里只有 `skills/multi-model-team/SKILL.md` 提到过 verification-before-completion（2026-12-25 用 `git grep` 查过）；这个 skill 同一天已移除（skill-factory 的 ARD-L）。implement 现在的验证是全部测试加代码审查 | cicidi | no |
| QUES-C | PRD 的 Overview 只点了三个 skill 的名字，链上现在用七个（DSGN-C）。spec-write、spec-review、auto-tdd、spec-publish 算不算这个 feature 的范围？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：算。PRD 的 Overview 点名这四个，它们的规格留在原处。依据：spec-write 和 spec-review 的规格在 SDD，auto-tdd 和 spec-publish 的规格在 skill-factory 的子 feature 里。把它们算进来只是在 PRD 里点名，不搬规格 | cicidi | no |
| QUES-D | 入口 design 的 DSGN-B 指向 `skills/spec-pipeline/INTEGRATIONS.md` 找步骤之间的检查。这份文件里没有检查，也没有提 spec-ingest、spec-ticket、implement、auto-tdd 中的任何一个。它是更新、删掉，还是留着不管？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：留着不管。DSGN-B 改为指向 skill 链分篇的 DSGN-E，不再指向这份文件。依据：它是一张把 skill 对应到 pipeline 阶段的表，里面的编号还是旧的 PIPE-A4、PIPE-A5，进度状态还写在 `CLAUDE.local.md` 里。spec-pipeline 已经不是入口 skill（SDD 的 ARD-AJ） | cicidi | no |
| QUES-E | downstream-delivery 还要不要作为一个独立的 feature 留着？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：留着，照 2026-11-24 的决定。删除一个 feature 仍然要用户自己提出。依据：2026-11-24 定的是原地改写，不删除（[spec-ingest 的 ARD-N](../../skill-factory/features/spec-ingest/decision-history/spec-ingest-decision-history.md#ard-n)）。那以后每一次交接都已经写在 skill 文件里，调用关系在 skill catalog 的 DSGN-AI 里；[skill 链分篇](downstream-delivery-design-skill-chain.md)只是把它们连起来 | cicidi | no |
| QUES-F | spec-ticket 开工单之前只读入口文件 `<f>-design.md` 的 Open Questions 表。未决问题清单放在 design 的分篇里时，那里的阻塞问题它看不到。要不要让它跟着入口文件的链接去读，或者规定清单必须放在入口文件里？ | 已定（用户 2026-12-25，SDD 的 [ARD-DJ](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-dj)）：清单必须放在入口 design 里，检查脚本会报放在分篇里的清单。本表和 discovery-research、quality-automation 的表都已搬到入口文件 | cicidi | no |
| QUES-G | 不经 wayfinder 的交付，PR 合并以后由谁运行 spec-publish？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：由做完合并的那个会话运行，用户也可以自己叫。spec-publish 的 `SKILL.md` 的 When to Use 已经写着「分支刚合并」时使用，所以别的 skill 都不改 | cicidi | no |
| QUES-H | 入口 design 和 PRD 的标题是 Delivery Pipeline Skills，feature 的目录叫 downstream-delivery，test plan 的标题又是 Downstream Delivery。标题要不要改成和目录一致？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：标题改成 Downstream Delivery Skills，和目录、decision-history 一致；那一对例外留着，它不影响别的检查。依据：推断：这个 feature 原来叫 delivery-pipeline，在第一次提交（`65c2634`，2026-11-06）之前，因为和 SDD 的子 feature pipeline 名字太像而改了名。依据有两条。git 历史里没有叫 `docs/features/delivery-pipeline` 的目录。`tools/run_spec_checks.py` 里名字撞车检查的例外清单 `COLLISION_ALLOW` 仍然列着 `delivery-pipeline` 和 `pipeline` 这一对（提交 `660a6b1` 的第 34 行；这张清单是提交 `d9e2c04` 加的，2026-11-04）。改名是谁在哪一天定的，是 UNKNOWN | cicidi | no |
| QUES-I | 入口 design 的 DSGN-A 说这个顺序是「spec-pipeline 的 Downstream 阶段」跑的。这个说法还对不对？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：改成不提阶段，只写这几个 skill 的先后。依据：SDD pipeline design 把写规格分成四个阶段。其中 Downstream 只指从 design 写出 test-plan 和 impl-plan；打磨 PRD 和 design 属于前一个阶段 Converge，写代码不在这四个阶段里。spec-pipeline 也已经不是入口 skill（SDD 的 ARD-AJ）。skill 链分篇的 DSGN-D 按 skill 文件列出 13 步，没有用阶段的名字 | cicidi | no |

这张表是 downstream-delivery 这个 feature 唯一的未决问题清单，放在入口文件里（SDD 的 [ARD-DJ](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-dj)）。Blocking 一列写 yes，表示这个问题不解决，就不能为本 feature 写实现计划、测试计划和开工单。

## Reversibility

UNKNOWN: this feature's docs record no undo or rollback path.

## Change Log

| Version | Date | Description |
|---|---|---|
| 0.1 | 2026-11-04 | Initial design |
| 0.2 | 2026-11-24 | DSGN-A chain names spec-ingest, spec-ticket |
| 0.3 | 2026-11-24 | Added the standard's required sections (pointers only, no new facts) |
| 0.4 | 2026-12-25 | Checked against `660a6b1`: Solution, DSGN-A and DSGN-B keep their wording and each gain a pointer to the skill-chain part and its open question (QUES-A, QUES-B, QUES-D, QUES-I); Further Notes, Alternatives Considered and Open Questions link the new impl-plan, decision history and skill-chain part |
| 0.5 | 2026-12-25 | 未决问题清单从 skill-chain 分篇搬到本篇（SDD 的 ARD-DJ：清单放入口 design） |
| 0.6 | 2026-12-25 | QUES-B：提到那个词的 multi-model-team 已移除（skill-factory 的 ARD-L） |
| 0.7 | 2026-12-25 | QUES-A 到 QUES-E、QUES-G 到 QUES-I 已定；标题、Solution、DSGN-A、DSGN-B 跟着改。都是 agent 的选择，不是用户定的 |
