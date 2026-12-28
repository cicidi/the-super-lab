---
feature: github-issue-reporter
type: decision-history
state: draft
owner: cicidi
last_verified: 2026-12-28
---

# github-issue-reporter — Decision History

本篇按时间倒序记录 `github-issue-reporter` 这个 skill 的决策。
需求见 [PRD](../prd/github-issue-reporter-prd.md)，设计见 [design](../design/github-issue-reporter-design.md)。

## Decision Log

| ID | Date | Decision |
|---|---|---|
| ARD-A | 2026-12-28 | 从 `bug` 拆出 Report 分支，单独做成 `github-issue-reporter`；只提 issue，不写代码，不开 PR；`bug` 只留 Heal |

## Evidence Appendix

### ARD-A

**Depends on:** bug/ARD-L, skill-factory/ARD-T

理由：用户要一个只负责讨论和提 issue 的 skill，由另一个任务领取 issue 去实现，并要求从现有的 skill 改名而来（用户 2026-12-28，session_01E5ChWcUQyhLkfBDYALcRvj）。
`bug` 里还有 Heal 分支。Heal 记录用户对 AI 的纠正，和 GitHub issue 无关，所以拆开，而不是整个改名。agent 提出这个拆法，用户回答“OK”，并说“你先开个新的 skill 也行”。
被否决的方案：把 `bug` 整个改名为 `github-issue-reporter`，因为 Heal 会落在一个名不副实的 skill 里；保留 Report 再另建一个 skill，因为提 issue 会有两个入口，违背 bug 的 PRD-E。

## Change Log

| Version | Date | Change |
|---|---|---|
| 0.1.0 | 2026-12-28 | first version |
