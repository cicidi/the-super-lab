---
feature: to-spec
type: design
state: draft
health: stale
owner: cicidi
last_verified: 2026-11-24
---

# to-spec — 把对话整理成 spec

本篇说明 `to-spec` 这个 skill 现在怎么工作。
源文件：`skills/to-spec/SKILL.md`（commit 212aab5 导入，f67df5b 最后一次修改）。
本 skill 已于 2026-11-24 移除（ARD-G），下文记的是移除前的样子；取代者见 [spec-ingest design](../../spec-ingest/design/spec-ingest-design.md)。

## Problem Statement

wayfinder 把大任务拆成多个决策逐个定下来后，结论散在各个 issue 和对话里（PRD-A）。
下游的 to-tickets 拆工单时，需要一份完整、可链接的 spec 作为依据（PRD-D）。

## Solution

一个只整理、不访谈的 skill：读对话和代码库，按固定模板写 spec，发布到 issue tracker（PRD-C）。
模板每一节标了内容级别，篇幅超了就按级别删减（PRD-F）。

## User Stories

- 作为开发者，wayfinder 的地图走完后，我调用 to-spec，得到一份 spec 和一个对应的 issue。
- 作为开发者，我只在测试接缝这一件事上被问一次，其余由 agent 自己整理。

## Implementation Decisions

`skills/to-spec/` 下只有一个 SKILL.md，没有脚本或其他文件；整个 skill 就是给 agent 读的说明。
"不访谈"和"确认测试接缝"并存：接缝是唯一的提问点（DSGN-D；SKILL.md Process 第 2 步）。
frontmatter 保留了原作者的 MIT 许可（`license: MIT`）。

## Design

**DSGN-A 触发与出处。** 对话已经足够清楚、决定需要记成 PRD 时触发；对话还含糊时，让用户改用 research 的访谈方法（原来的 grill-with-docs，PRD-C）。
frontmatter 的 `source_author: mattpocock` 和 `source_url` 注明原作者和原文地址（PRD-B）。

**DSGN-B 选 tracker。** tracker 的配置来自项目的 init 流程；没有配置时，用本地 markdown tracker（PRD-D）。

**DSGN-C 先读代码库。** 用项目术语表（glossary）里的词写 spec，并遵守相关的 ADR（architecture decision record，架构决策记录）（PRD-C）。

**DSGN-D 测试接缝。** 接缝（seam）指测试从外部接入、观察行为的位置。优先用已有的接缝，选最高的一层（PRD-C）。
接缝越少越好，理想是一个。画好后和用户确认，这是全程唯一一次提问。

**DSGN-E 按仓库分两路。** SDD 仓库（有 `docs/features/` 且装了 spec-write）：把整理结果和接缝交给 `/spec-write`，
由它决定写哪几篇 prd、design；再发一个链接这些文档的 issue（ARD-F、PRD-D）。
非 SDD 仓库按模板写 PRD 并发布。模板有八节：Problem Statement、Solution、User Stories、Implementation Decisions，
Alternatives Considered（可选）、Testing Decisions、Out of Scope、Further Notes。
User Stories 要写成很长的编号列表；Testing Decisions 要求只测外部行为。
写完发布到 tracker，打 `ready-for-agent` 标签，表示 agent 可以直接认领，不用再分诊（PRD-D）。

**DSGN-F 内容级别和篇幅。** 每节标了级别：L1 决定性，从不删；L2 是理由；L3 是被否决的方案；L4 是参考材料（PRD-F）。
超长时先删 L4，再删 L3，再压缩 L2。全文不超过 1000 行；超出就按 bounded context（业务边界）拆分（PRD-G）。

**DSGN-G 不写进 spec 的内容。** 不写文件路径和代码片段，它们很快会过时；类结构、私有方法、内部算法属于代码（PRD-F）。
例外：原型产出的状态机、schema 这类片段比文字更准时，可摘关键部分并注明来自原型。
重复别的文档里的事实，只放链接（PRD-H）。

**DSGN-H 依赖的文档标准。** SDD 仓库里，放在哪、frontmatter、必需章节由 spec-write 按 `skills/spec-organize/SPEC-STANDARD.md` 定（PRD-F）。
内容取舍看 `skills/spec-organize/` 下的 `AUTHORITY-BY-CONCERN.md` 和 `CONTENT-PRIORITY.md`（QUES-A）。

**DSGN-I 在流水线里的位置。** wayfinder 写的顺序是 wayfinder、to-spec、spec-review、to-tickets、auto-tdd（PRD-A）。
spec-review 是 to-spec 之后、to-tickets 之前的关口，必须通过才能拆工单；它写在 wayfinder 里，不在本 skill 里（PRD-E）。
本 skill 移除以后的顺序见 wayfinder 的 [DSGN-L](../../wayfinder/design/wayfinder-design.md)，关口见它的 [DSGN-K](../../wayfinder/design/wayfinder-design.md)。

## Testing Decisions

本 skill 没有自动测试或评测集，`skills/to-spec/` 下只有 SKILL.md 一个文件。
downstream-delivery 的 test-plan 当时列了 TST-A（这个 feature 2026-12-26 已删除，见 skill-factory 的 [ARD-M](../../../decision-history/skill-factory-decision-history.md#ard-m)；旧文在 commit 65c2634）：to-spec 的产出要通过 spec-organize 的检查；没找到运行记录，见 QUES-D。

## Out of Scope

不访谈用户补齐信息（那是 research 访谈方法的事）；不拆工单（to-tickets）；不写代码（auto-tdd 或 implement）。

## Further Notes

需求见 [PRD](../prd/to-spec-prd.md)，决策见 [decision-history](../decision-history/to-spec-decision-history.md)。
和 SDD 的关系：SDD 的 design 章节（清单见 SDD document-standard 的 [DSGN-E](../../../../spec-driven-development/features/document-standard/design/document-standard-design.md#dsgn-e--格式)）里，有八节来自 to-spec 的模板（`skills/spec-organize/SKILL.md` 的 Sources 一节）。
SDD 指 spec-driven-development，即从 spec 驱动开发；它定下写 spec 的入口只有 spec-write，审 spec 用 spec-review。
出处是 SDD decision-history 的 ARD-AJ（2026-11-07）和 ARD-BX（2026-11-20）；那份记录没有提到 to-spec。
导入前用户问过 spec 为什么记作 PRD，"从头到位我没有看到prd 讨论"（d8d2da7f，17:08）；当时的回答没有保留。

## Alternatives Considered

像 wayfinder 那样改写正文：没有采用，只加 frontmatter 和出处（ARD-D）。
spec 写完直接拆工单：被否决，改为先过 spec-review 关口（ARD-B）。
模板不分级、篇幅不设上限：被否决，2026-09-25 改为 L1 到 L4 分级加 1000 行上限（ARD-A）。

## Drawbacks

不访谈意味着对话里漏掉的内容会直接漏进 spec，只能靠后面的 spec-review 补。
模板的八节和现行标准里 prd、design 的章节（SDD document-standard 的 [DSGN-E](../../../../spec-driven-development/features/document-standard/design/document-standard-design.md#dsgn-e--格式)）都对不上，所以 SDD 仓库里不用模板，改交 spec-write（ARD-F）。
spec 发到 tracker，和写进 `docs/features/` 是两条路；同一份 spec 可能在两处各存一份。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| 引用的 `doc-organize/` 文件已不存在，agent 读不到标准 | 已改指 `skills/spec-organize/`（QUES-A） |
| to-spec 和 spec-write 都写 spec，规则可能分叉 | 写明两者分工，见 QUES-C |
| 没配置 tracker 时写到本地 markdown，但位置没写 | 见 QUES-E |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | Skill Dependencies 要不要改指 spec-organize（PRD-F）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不再适用：这个 skill 已移除（ARD-G）。原来的记录：是，已改指 `skills/spec-organize/` 下的文件 | cicidi | no |
| QUES-B | 产出应是哪种文档类型？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不再适用：这个 skill 已移除（ARD-G）。原来的记录：SDD 仓库交 spec-write 定 prd、design；非 SDD 仓库是 tracker 上的 PRD（ARD-F） | cicidi | no |
| QUES-C | to-spec 和 spec-write 怎么分工？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不再适用：这个 skill 已移除（ARD-G）。原来的记录：SDD 只把 spec-write 列为写 spec 的入口（ARD-AJ、ARD-BX），没提 to-spec | cicidi | no |
| QUES-D | downstream-delivery 的 TST-A 跑过吗？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不再适用：这个 skill 已移除（ARD-G）。原来的记录：没找到运行记录 | cicidi | no |
| QUES-E | 本地 markdown tracker 写到哪个目录（PRD-D）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不再适用：这个 skill 已移除（ARD-G）。原来的记录：SKILL.md 没写 | cicidi | no |
| QUES-F | 关口用 doc-review 还是 spec-review（PRD-E）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不再适用：这个 skill 已移除（ARD-G）。原来的记录：spec-review。688cace（2026-11-24）已把 wayfinder 里的 doc-review 改成 spec-review | cicidi | no |

## Reversibility

所有改动都落在 git 跟踪的 `skills/to-spec/SKILL.md`，用 `git revert` 即可撤回；导入时的原样可从 commit 212aab5 取回。
已安装的副本要更新安装才同步（skill-factory 的 [DSGN-AA](../../../design/skill-factory-design-verify-upgrade.md)）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：按 SKILL.md 写出 to-spec 的 design，引用 PRD-A 到 PRD-H |
| — | 2026-11-24 | QUES-F 有答案：wayfinder 已在 688cace 改用 spec-review |
| — | 2026-11-24 | DSGN-E、DSGN-H 改为按仓库分两路并修路径（ARD-F），QUES-A、QUES-B 已答 |
| — | 2026-11-24 | 正文里的 doc-review 改为 spec-review，跟上 688cace |
| — | 2026-11-24 | 开头注明本 skill 已移除，由 spec-ingest 取代（ARD-G）；health 改为 stale |
| — | 2026-12-12 | grill-with-docs 并入 research 后改掉把它当现状的句子（find-unknowns 的 IMPL-F） |
| — | 2026-12-25 | 回退一节：副本靠更新安装同步，不再是重跑 `install.sh`（walter-worker 的 install-and-uninstall） |
| — | 2026-12-25 | QUES-A 到 QUES-F 都写成不再适用：skill 已移除（ARD-G）。这是 agent 的选择，不是用户逐条定的 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-27 | 回退一节：副本怎么同步只留一句，规则引用 skill-factory 的 DSGN-AA（SDD 的 ARD-EF） |
| 0.1.2 | 2026-12-27 | Further Notes 和 Drawbacks 不再写 SDD 标准的章节数，改成引用 SDD document-standard 的 DSGN-E；Implementation Decisions 的「唯一的提问点」注明 DSGN-D（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.2.0 | 2026-12-27 | 订正 DSGN-I、Testing Decisions：说法和出处、现在的实现对齐 |
