---
feature: grill-with-docs
type: design
state: draft
health: deprecated
owner: cicidi
last_verified: 2026-12-12
---

# grill-with-docs — 带文档的拷问式访谈

本篇说明 `grill-with-docs` 这个 skill 并入 research 之前怎么工作。
2026-12-12 起本 skill 并入 research 的访谈方法（ARD-I），skill 目录已在同一天删除（commit a202117），本篇只作历史。
源文件：`skills/grill-with-docs/SKILL.md`（commit 6835420 导入，93d4a4a 移到这个位置）。

## Problem Statement

计划或设计还含糊时，需要有人逐个追问，并把定下的术语和决策当场记下来（SKILL.md 的 `when_to_use`）。
wayfinder 的 interview（访谈）接口需要一个默认实现来做这件事（PRD-A、PRD-D）。

## Solution

一个只有一句正文的组合 skill：跑一次 `/grilling` 访谈，同时用 `/domain-modeling` 记录术语和决策（PRD-C）。
真正的追问和记录逻辑都在这两个被调用的 skill 里，本 skill 只负责把它们串起来。

## User Stories

- 作为开发者，我说"grill with docs"或"sharpen plan"，agent 就开始逐个追问我的计划。
- 作为用 wayfinder 的开发者，我定目的地时会自动用上这套访谈，不用另外配置。

## Implementation Decisions

正文按上游原样保留，只改 frontmatter（decision-history 的 ARD-D）。
`skills/grill-with-docs/` 下只有 SKILL.md 一个文件，没有模板或脚本。
模板（`CONTEXT-FORMAT.md`、`ADR-FORMAT.md`）放在被调用的 `import-skills/domain-modeling/` 里。

## Design

**DSGN-A 何时触发。** frontmatter 列了四个触发词：grill with docs、sharpen plan、grilling session、domain interview（PRD-A）。
适用场景是计划含糊、需要把术语写进 `CONTEXT.md` 和 ADR；需求已清楚或只要快速回答时不用。

**DSGN-B 正文只有一句。** 原文是"Run a `/grilling` session, using the `/domain-modeling` skill."（PRD-C）。
agent 读到后，应当用 `/grilling` 的方式追问，再按 `/domain-modeling` 的规则把结论写进文档。
文中没有步骤、轮数或结束条件，这些都交给两个被调用的 skill。

**DSGN-C `/grilling` 的来源。** `skills/grilling/` 是 2026-11-24 补导的上游 fa460cb 版（ARD-G），2026-12-12 已删除，内容并入 research 的 `INTERVIEW.md`（ARD-I）。
它要求一次问一个问题，每题附推荐答案，事实自己查，决定交给用户（PRD-A）。
wayfinder 对 grilling 的描述是"one question at a time"、必须有真人回答（import-skills/wayfinder/SKILL.md 的 Brief Types）。
上游 a4b2009（2026-07-16）起改为一轮问多个问题，与 wayfinder 不符，所以没取 HEAD（ARD-G）。

**DSGN-D 由 domain-modeling 负责记录。** `import-skills/domain-modeling/` 存在，负责收紧术语、写 `CONTEXT.md` 和 `docs/adr/`（PRD-A）。
它的行为见 [domain-modeling design](../../domain-modeling/design/domain-modeling-design.md)。

**DSGN-E 注明出处。** frontmatter 写了 `source_author: mattpocock`、`source_url`（上游原文链接）和 `license: MIT`（PRD-B）。

**DSGN-F 可替换的接口实现。** wayfinder 的 interview 接口默认是 grill-with-docs 加 domain-modeling（PRD-D）。
接口表的替换一栏写的是"(ask on install)"，即安装时问用户；没有程序会问，要靠 agent 读到 wayfinder 的 SKILL.md 后照做（QUES-D）。

**DSGN-G 其他调用方。** `skills/spec-ingest/` 在内容仍含糊、需要访谈时，让用户改用 grill-with-docs（其 `when_not_to_use`）。
SDD 流程在 Map 阶段把它列为可选的压力测试（当时写在 skills/spec-pipeline/INTEGRATIONS.md，2026-12-28 已删；decision-history 的 ARD-A）。
并入 research 以后，这两处都改指 research 的访谈方法（commit a202117；[ARD-I](../decision-history/grill-with-docs-decision-history.md#ard-i)）。

**DSGN-H 安装目标。** `compatibility` 写的是 `claude-code,opencode`（PRD-E）。
2026-11-24 那时，旧安装脚本的清单里记着本 skill 装到了 `~/.claude/skills/`、OpenCode 和 Cursor 三处。
那时装好的 `SKILL.md` 与仓库版本逐字相同（2026-11-24 比对）。

**DSGN-I 与上游的差异。** 上游现在的正文是"Call the Skill tool twice, for "grilling" and "domain-modeling"."（2026-11-24 查看）。
上游 frontmatter 还有 `disable-model-invocation: true`，即只能由用户手动调用；本仓库 2026-11-24 起也加上了（ARD-H）。正文仍未同步。
这两处差异是导入后上游改的，还是导入时就不同，属于 UNKNOWN，见 QUES-B。

## Testing Decisions

本 skill 没有自动测试。导入时只查 frontmatter 格式、出处字段、正文原样和能否部署（wayfinder-import-spec 的 9.2 节，commit 0f3ede7）。
SDD 评测矩阵 TST-J 有 grill-docs 一行，用来比较加不加本 skill 的效果；只报分数，不设门槛（TST-J-MATRIX.md）。
没有测试会发现 `/grilling` 缺失这类断链。

## Out of Scope

什么时候不用本 skill，见 DSGN-A（SKILL.md 的 `when_not_to_use`）。
改写原版正文不在范围内（PRD-C）。

## Further Notes

需求见 [PRD](../prd/grill-with-docs-prd.md)，决策见 [decision-history](../decision-history/grill-with-docs-decision-history.md)。
domain-modeling（其 QUES-C）和 wayfinder 同样调用 `/grilling`，三者都随 [ARD-G](../decision-history/grill-with-docs-decision-history.md#ard-g) 一起解决。

## Alternatives Considered

自己从头写一个访谈 skill：被否决，直接导入上游版本（ARD-F）。
在 wayfinder 里写死访谈 skill 的名字：被否决，改为可替换的接口（ARD-E）。
导入上游 HEAD 版 `/grilling`：被否决，它一轮问多个问题；改取 fa460cb 版（ARD-G）。

## Drawbacks

正文只有一句，行为完全取决于两个被调用的 skill；缺一个，本 skill 就只剩一个名字（DSGN-C）。
没有结束条件（DSGN-B），访谈何时停全凭 agent 和用户判断。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| `/grilling` 曾找不到，访谈没有固定规则 | 2026-11-24 已补导 fa460cb 版（ARD-G） |
| 与上游渐行渐远 | 调用方式已对齐（ARD-H）；正文没有同步机制，见 QUES-B |
| docs/book/imported-skills.md 曾把导入日期写成 2026-07-25 | 已照 commit 6835420 改成 2026-08-02（QUES-C） |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | `/grilling` 指哪个 skill？要导入上游的 grilling 吗？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：导入过上游 fa460cb 版（ARD-G），后来并入 research 的 `INTERVIEW.md`（ARD-I）；`skills/grilling/` 已不存在 | cicidi | no |
| QUES-B | 要不要按上游更新正文，并加 `disable-model-invocation: true`？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不同步正文。本 skill 的目录已删，`disable-model-invocation` 不再有对象；访谈的内容在 research 的 `INTERVIEW.md`，那里保持一次一问，不跟上游的一轮多问（ARD-G） | cicidi | no |
| QUES-C | 要不要把 docs/book/imported-skills.md 的导入日期改成 2026-08-02？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：已照 git 改成 2026-08-02 | cicidi | no |
| QUES-D | 安装时真的会问用户替换 interview 接口吗？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：没有程序会问。wayfinder 的 `SKILL.md` 有 Configuration 一节，写明第一次安装时每个接口问一句，要靠 agent 读到后照做；`tools/` 里没有实现它的脚本 | cicidi | no |
| QUES-E | skill 并入 research 以后，本子 feature 的三份文档是留作历史，还是连目录一起删掉（ARD-I）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：留作历史，不删目录 | cicidi | no |

## Reversibility

skill 目录已删除；要找回 `SKILL.md`，用 `git show 3591ea7:skills/grill-with-docs/SKILL.md`。
已安装的副本要更新安装才同步（skill-factory 的 [DSGN-AA](../../../design/skill-factory-design-verify-upgrade.md)）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：按 SKILL.md 写出 grill-with-docs 的 design，引用 PRD-A 到 PRD-E |
| — | 2026-11-24 | `/grilling` 已补导（ARD-G）：改写 DSGN-C，QUES-A 有答案 |
| — | 2026-11-24 | DSGN-G：to-spec 已移除，调用方改为 spec-ingest |
| — | 2026-11-24 | DSGN-I、QUES-B：已加 disable-model-invocation（ARD-H） |
| — | 2026-12-12 | 开头注明并入 research（ARD-I）；加 QUES-E |
| — | 2026-12-25 | 回退一节：副本靠更新安装同步，不再是重跑 `install.sh`（walter-worker 的 install-and-uninstall） |
| — | 2026-12-25 | QUES-A、QUES-B、QUES-D、QUES-E 已定，QUES-C 留着。都是 agent 的选择，不是用户定的 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.1.2 | 2026-12-27 | 开头、DSGN-C 和回退一节写明两个 skill 目录已删除；DSGN-F 和风险表跟上 QUES-D、QUES-C 的答案。更正 2026-12-25 一行：QUES-C 没有留着，同一天已定（commit 91081cf） |
| 0.1.3 | 2026-12-27 | 回退一节：副本怎么同步只留一句，规则引用 skill-factory 的 DSGN-AA（SDD 的 ARD-EF） |
| 0.1.4 | 2026-12-27 | Out of Scope 不再抄「什么时候不用」，改成引用 DSGN-A；Further Notes 的 ARD-G 带上链接；Drawbacks 的「没有结束条件」注明 DSGN-B（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.2.0 | 2026-12-27 | 订正 DSGN-G：说法和出处、现在的实现对齐 |
| 0.3.1 | 2026-12-28 | DSGN-G：注明引用的文件已经删掉（SDD 的 ARD-EM） |
