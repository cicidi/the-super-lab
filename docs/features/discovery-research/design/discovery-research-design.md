---
feature: discovery-research
type: design
state: draft
final_date: 2026-11-04
health: active
owner: cicidi
last_verified: 2026-11-04
---

# Discovery & Research Skills — Design

## Problem Statement

Specs fail when problems and vocabulary are undefined.

## Solution

Skill bundle: `skills/research/SKILL.md` and `import-skills/{wayfinder,domain-modeling}/SKILL.md` ([skill chain](discovery-research-design-skill-chain.md), DSGN-C; the directory split is [skill-factory ARD-G](../../skill-factory/decision-history/skill-factory-decision-history.md#ard-g)). The interview that was grill-with-docs is `skills/research/INTERVIEW.md`.

## User Stories

See `## User Stories` in the [PRD](../prd/discovery-research-prd.md).

## Implementation Decisions

See `## Design` below: DSGN-A fixes the pipeline position and DSGN-B the pairing with spec-organize.

## Design

### DSGN-A — Pipeline position

These skills serve the first two phases of the SDD pipeline: Create names the feature and collects background; Map finds what is known and what is still undecided.
Research notes land in the feature's `raw/` and terms in `CONTEXT.md`; the map and its briefs (wayfinder's planning issues) are kept in the tracker ([SDD ARD-CT](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-ct)).
Each handoff is DSGN-D and DSGN-E of the [skill chain](discovery-research-design-skill-chain.md).

### DSGN-B — Dependencies

Pairs with **spec-organize** for placement after synthesis.

## Testing Decisions

See `## Test Cases` in the [test plan](../test-plan/discovery-research-test-plan.md).

## Out of Scope

Automated web crawling infrastructure

## Further Notes

The shipped skills and the open work are in the [implementation plan](../impl-plan/discovery-research-impl-plan.md).

## Alternatives Considered

Rejected options are recorded with each decision in the feature that owns it; the table that links them closes the [decision history](../decision-history/discovery-research-decision-history.md).

## Drawbacks

UNKNOWN: this feature's docs record no drawbacks of the chosen design.

## Risks and Mitigations

UNKNOWN: this feature's docs record no risks or mitigations.

## Open Questions

| ID | Question | Answer so far | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | PRD-F1 和第一条用户故事要 wayfinder「读入杂乱的材料、把对话对应到文档」，wayfinder 两样都不做。这条需求是保留、改写，还是移到 spec-ingest？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：改写。PRD-F1 和第一条用户故事改成 wayfinder 现在做的事；分拣材料的需求已经是 downstream-delivery 的 PRD-F1。依据：wayfinder 把待定的问题记成 tracker 上的 issue。把对话或本地文件分拣成规格条目是 spec-ingest 做的事，它属于 downstream-delivery | cicidi | no |
| QUES-B | PRD 的 Overview 说这些 skill 都在 `skills/` 下，并且没有提 prototype。现在 wayfinder 和 domain-modeling 在 `import-skills/` 下，链上还用到 prototype（DSGN-C）。PRD 要不要跟着改？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：跟着改。PRD 的 Overview 写明两个目录，并点名 prototype。依据：目录是 2026-12-14 分开的（[skill-factory 的 ARD-G](../../skill-factory/decision-history/skill-factory-decision-history.md#ard-g)）。prototype 从导入起就是 wayfinder 的 prototype 接口的默认实现（prototype 的 decision-history 的 ARD-D） | cicidi | no |
| QUES-C | PRD-N1 要求 skill「能干净地复制到别的项目」。现在 skill 由 walter-worker 安装，不再由人复制。这条需求是改成「能作为 plugin 安装」，还是仍然要求手工复制也能用？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：改成经安装来用。PRD-N1 写成「作为 plugin 安装到别的项目，引用的路径都在自己的包里」，不再要求手工复制。依据：本仓库有静态检查：`tools/check_skills.py` 查 skill 引用的路径在包里存在，并且不跨包 | cicidi | no |
| QUES-D | discovery-research 还要不要作为一个独立的 feature 留着？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：留着，和相邻的 downstream-delivery 一样。删除一个 feature 仍然要用户自己提出。依据：每一次交接都已经写在 skill 文件里，调用关系也在 skill catalog 的 DSGN-AH 里；[skill 链分篇](discovery-research-design-skill-chain.md)只是把它们连起来。相邻的 downstream-delivery 在 2026-11-24 定过「原地改写，不删除」（spec-ingest 的 decision-history 的 ARD-N），那次没有说到本 feature 的去留 | cicidi | no |
| QUES-E | 用户不经 wayfinder、直接用 research 的访谈方法时，访谈得出的结论下一步交给哪个 skill？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不改 `INTERVIEW.md`，它不点名下一个 skill。用户选择写进规格时，由 spec-ingest 接，因为它自己的 `SKILL.md` 写着接收有结论的对话。依据：`INTERVIEW.md` 的 Phase A3 只说问用户要不要接着写设计或开始实现，没有点名任何 skill。spec-ingest 的 `SKILL.md` 说它接收「已经有结论的对话」，所以它可以接；这是推断，两个文件都没有写这次交接 | cicidi | no |

这张表是 discovery-research 这个 feature 唯一的未决问题清单，放在入口文件里（SDD 的 [ARD-DJ](../../spec-driven-development/decision-history/spec-driven-development-decision-history.md#ard-dj)）。Blocking 一列写 yes，表示这个问题不解决，就不能为本 feature 写实现计划、测试计划和开工单。

## Reversibility

UNKNOWN: this feature's docs record no undo or rollback path.

## Change Log

| Version | Date | Description |
|---|---|---|
| 0.1 | 2026-11-04 | Initial design |
| 0.2 | 2026-11-24 | Added the standard's required sections (pointers only, no new facts) |
| 0.2 | 2026-12-12 | grill-with-docs merged into research: sentences that described it as current are updated |
| 0.3 | 2026-12-25 | Checked against `660a6b1`: Solution paths follow skill-factory ARD-G; DSGN-A says what the two phases are and where outputs land (SDD ARD-CT); Further Notes, Alternatives Considered and Open Questions link the new impl-plan, decision history and skill-chain part |
| 0.4 | 2026-12-25 | 未决问题清单从 skill-chain 分篇搬到本篇（SDD 的 ARD-DJ：清单放入口 design） |
| 0.5 | 2026-12-25 | QUES-A 到 QUES-E 已定：PRD-F1、PRD-N1 和 Overview 跟上现状，feature 留着，访谈不点名下一个 skill。都是 agent 的选择，不是用户定的 |
