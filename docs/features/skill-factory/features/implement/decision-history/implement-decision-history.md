---
feature: implement
type: decision-history
state: draft
health: active
owner: cicidi
last_verified: 2026-12-27
---

# implement — 决策记录

本篇按时间倒序记录 `implement` 这个 skill 的关键决策。
需求见 [PRD](../prd/implement-prd.md)，设计见 [design](../design/implement-design.md)。
skill-factory 层面的旧决策在 [parent decision history](../../../decision-history/skill-factory-decision-history.md)。
会话按 `~/.claude/history.jsonl` 里的 id 前缀和时间引用。

## Decision Log

| ID | Date | Decision |
|---|---|---|
| ARD-I | 2026-12-27 | 跟进原仓库：给了工单引用就先读工单、报标题；不采用「先提交再审查」 |
| ARD-H | 2026-12-05 | 加一节 Ticket status，让 ticket 的状态跟着工作走：开工前认领，测试和审查过后标成完成，提前停下留交接 |
| ARD-G | 2026-11-24 | 审查先用 matt-code-review，没装时退回通用的 /code-review |
| ARD-F | 2026-11-24 | 保留 implement，TDD 一步改为转调 auto-tdd（用户决定 D5 = B） |
| ARD-A | 2026-09-25 | 加一节 Skill Dependencies：动手前先判断是行为改动还是实现改动；代码和 spec 冲突时报告证据并问人 |
| ARD-B | 2026-08-02 | 用户把 implement 的替代指定为 auto-tdd；wayfinder 流水线的 build 一步写成 auto-tdd |
| ARD-C | 2026-08-02 | 原样导入 mattpocock 的 implement：正文不改，只加 frontmatter 和作者出处 |
| ~~ARD-D~~ | ~~2026-08-02~~ | ~~implement 列为 wayfinder 导入的后续项，这次不导入~~ 已被 [ARD-C](#ard-c) 取代 |
| ARD-E | 2026-08-02 | 交付前所有代码都要审查：优先用 ai-coworker 的 code review，没有就用 Claude 自带的 |

## Evidence Appendix

<a id="ard-i"></a>

### ARD-I

**看过的版本。** mattpocock/skills 的 c00d7366。用户 2026-12-27 在会话 c6dbb676 里看过对比表后同意（「按建议改吧」）。

**采用。** 先读工单、报出标题，这样做错工单时用户一眼就能看出来。

**不采用。** 原仓库改成先提交、再审查、再补提交。用户要求交付前先审查（ARD-E），而且工单的「完成」要写上审查过的 commit，所以保持先审查后提交。

**同一天的后一版（a4351dd7）也不采用。** 它只改了怎么调用原仓库自己的 `tdd`；我们已经换成 `auto-tdd`（ARD-F），用不上。用户同意跳过。

**Depends on:** ARD-C, ARD-E, ARD-F

<a id="ard-h"></a>

### ARD-H

理由：spec-ticket 建好 ticket 之后，没有东西去更新这些 ticket，新会话看不出哪些已经做完（PR #7 的 Why 一段；需求是 PRD-H）。
被否决的方案：UNKNOWN，PR #7 和提交说明都没有写。出处：commit f1ceaf5（PR #7，2026-12-05 合并）。
**后来的修改。** 第一版由 implement 自己按 tracker 的种类写状态；commit 4d23576 起改为调用 spec-ticket 的操作，并且开工前先接手（SDD 的 ARD-CT）。现在的做法见 design 的 DSGN-J。

### ARD-F

理由：用户说"implement 我的替代是auto-tdd"（ARD-B）；`/tdd` 自 6086424 起已不存在。
被否决：删掉 implement；加可替换的 build 接口。出处：用户 2026-11-24 审阅回复（D5 = B）。

### ARD-G

理由：用户要先用 matt-code-review，没有再用 Claude 自带的（ARD-E、PRD-E）。
被否决：只写 `/code-review` 不点名。出处：用户 2026-11-24 审阅回复；d8d2da7f（17:27）。

### ARD-A

理由：commit f67df5b 把三处"代码是唯一事实来源"改成按关注点分权威：想要的行为以 spec 为准，当前实现以代码为准。
同一提交给 to-spec、implement 和 doc-review 都加了 Skill Dependencies 一节（PRD-F、PRD-G）。
被否决的方案：代码是唯一事实来源，冲突时以代码为准改 spec（commit f67df5b 的说明）。
出处：commit f67df5b；会话 631b8662（2026-09-25 08:58 贴入长文，原文没有保留，属于 UNKNOWN）。

### ARD-B

理由：用户要求 matt 的 skill 都是接口，可以换成自己的实现（PRD-D）；对 implement 说"implement 我的替代是auto-tdd"（d8d2da7f，18:37）。
被否决的方案：流水线的 build 一步用 matt 的 implement。
出处：d8d2da7f（17:22 第 4 条，18:37）；commit 43cb1ef（18:39）给 wayfinder 加了以 auto-tdd 结尾的流水线图。
implement 当时没有删，也没有改成转调 auto-tdd；2026-11-24 起改为转调，见 ARD-F。

### ARD-C

理由：用户要求注明作者（PRD-B），没有替换的接口"就用matt 的ksill"（PRD-C）。
被否决的方案：像 wayfinder 那样改写正文；wayfinder 改了术语和接口，implement 没有改。
出处：commit 12c7dce（18:36，加入 `source_author` 和 `source_url`）；d8d2da7f（17:22 第 1 条，17:27 第 4 条）。
正文后来多了几节：ARD-A 和 ARD-H 各加了一节，SDD 的 ARD-CY、ARD-CZ 又带来两节；TDD 和审查两句已按 ARD-F、ARD-G 改写（commit 21005c7）。

### ARD-D

理由：wayfinder 的导入 spec 只导入 wayfinder 直接依赖的四个 skill，把"to-spec、to-tickets、implement"列为后续导入。
被否决的方案：一次导入整条流水线。出处：commit 0f3ede7（18:21）的 wayfinder-import-spec，Out of Scope 一节。
13 分钟后（18:34）用户接着导入 to-spec 和 to-tickets，implement 随即导入（PRD-A），本决策被 ARD-C 取代。

### ARD-E

理由：用户说"每次delivery 以前，所有的代码都需要review 以下"，代码用 ai-coworker 的 code review，没有实现就用 Claude 自带的（PRD-E）。
wayfinder 据此在 task 类 brief 关闭前加了 Delivery Review Gate：代码文件交给 `matt-code-review`（import-skills/wayfinder/SKILL.md）。
被否决的方案：交付不经审查。出处：d8d2da7f（17:27 第 7 条）。
implement 正文原写 `/code-review`，没有点名 `matt-code-review`；2026-11-24 起点名，见 ARD-G。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：从过去的对话和提交记录反推 implement 的决策 |
| — | 2026-11-24 | 新增 ARD-F（转调 auto-tdd）和 ARD-G（先用 matt-code-review） |
| — | 2026-12-25 | 新增 ARD-H（ticket 状态，commit f1ceaf5）；ARD-C 末句按现状改写；ARD-E 里 wayfinder 的路径改为 `import-skills/` |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.2.0 | 2026-12-27 | 加 ARD-I：跟进原仓库到 c00d7366 |
| 0.2.1 | 2026-12-27 | ARD-I：原仓库的 a4351dd7 看过，不采用 |
