---
feature: english-grammar-fix
type: design
state: draft
health: stale
owner: cicidi
last_verified: 2026-11-24
---

# english-grammar-fix — 英文语法修正

本篇说明 `english-grammar-fix` 这个 skill 现在怎么工作。
源文件：`skills/english-grammar-fix/SKILL.md`（commit cca25cd 定稿，40a10e4 改了 audience 字段，93d4a4a 移到现在的位置）。
本 skill 已于 2026-12-26 移除（skill-factory 的 ARD-O），下文记的是移除前的样子。没有别的 skill 取代它，下面的未决问题也不再处理。

## Problem Statement

用户英语不是母语。AI 写的英文出现主谓不一致、冠词用错这类小错时，用户不一定看得出来（PRD-A）。
这些文字会进入 commit 历史、PR 和文档，被别人读到（PRD-E）。

## Solution

一个只有说明文字、没有脚本的 skill。它按扫描、分类、修改、审阅四步处理一段英文（PRD-B）。
语法小错直接改；风格改动标出来，由用户决定。

## User Stories

- 作为开发者，提交前我对一段 commit message 说"fix grammar"，拿回改好的版本。
- 作为开发者，我看到斜体标出的措辞建议和原文对照，逐条接受或拒绝。

## Implementation Decisions

整个 skill 只有一份 70 行的 SKILL.md，没有脚本、测试或 hook。
frontmatter 的 compatibility 写了 claude-code、opencode、gemini 三个工具。
触发词有三个：english-grammar-fix、fix grammar、correct english（frontmatter 的 triggers）。
audience 字段在 2026-08-02 从 ai-coworker 改为 walter-worker（commit 40a10e4）。

## Design

**DSGN-A 扫描。** 读目标文字，找出语法、风格和措辞问题（PRD-A）。
目标是 AI 写的英文；用户自己写的英文，只在用户指明那段文字时才改，规则相同（QUES-B）。

**DSGN-B 分类。** 每个问题归入两类之一：语法类直接改，不提示；风格类用斜体标出，等用户审阅（PRD-B）。

**DSGN-C 修改。** 修正直接写在原位置；小错的修正版替换原文，不加说明（PRD-B）。

**DSGN-D 审阅。** 风格改动和原文并排显示，用户逐条接受或拒绝（PRD-B）。
用户接受的改动替换原文；用户拒绝或没有回答的，原文不动。

**DSGN-E 语法检查项。** 主谓一致、冠词 a 和 an、同一句内时态一致、单复数一致（PRD-A）。
还查技术写作里常混的词：it's 和 its、affect 和 effect、关系从句里的 which 和 that。
Oxford comma 指列举三项以上时 and 前面的逗号，统一加上。
which 和 that、Oxford comma 算风格类，先给用户看，因为原文不算错（QUES-D）。

**DSGN-F commit message 规则。** 用祈使语气，用 Conventional Commits 格式，标题不超过 72 个字符（PRD-D）。
项目或它的 commit skill 另有规定时，以那边的规定为准（QUES-C）。

**DSGN-G 不改的内容。** 技术术语、变量名和函数名、故意简短的注释、正确但口语化的表达（PRD-C）。

**DSGN-H 触发方式。** 只在用户点名调用或说出触发词时运行；仓库里没有自动调用它的 hook（PRD-E）。
description 也写明只能手动调用（ARD-G）。

**DSGN-I 名字。** 目录名、name 字段和第一个触发词都是 english-grammar-fix，与用途一致（PRD-F）。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 `skills/english-grammar-fix/SKILL.md` 和它旁边的方法文件画成（commit 98ae80f）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

### 处理过程

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：用户对一段文字调用这个 skill<br/>（只能手动调用）"])
  s1["1. Scan：读目标文字，找出语法、<br/>文风和措辞上的问题"]
  commit{"这段文字是 commit message 吗？"}
  cm["commit message 的写法：用祈使语气，<br/>用 conventional commits 格式<br/>type(scope): description，<br/>标题行最多 72 个字符"]
  keep{"这一处是 skill 不改的内容吗？<br/>（技术术语、变量名或函数名、<br/>有意写得很短的代码注释、<br/>正确但口语化的说法）"}
  leave(["结束：保持原样，不改"])
  s2["2. Classify：给每个问题分类"]
  kind{"是语法问题还是文风问题？"}
  s3["3. Apply：直接在原文里改；改好的文字<br/>替换原文，不加说明<br/>（语法问题自动改，不提示）"]
  fixed(["结束：小修改已经做完"])
  s4[/"4. Review：用斜体显示文风上的改动，<br/>并附上原文供对比"/]
  ok{"用户对这一处<br/>确认还是拒绝？"}
  take(["结束：这处改动替换原文"])
  stay(["结束：原文不动"])
  start --> s1
  s1 --> commit
  commit -->|"是"| cm
  commit -->|"否"| keep
  cm --> keep
  keep -->|"是"| leave
  keep -->|"否"| s2
  s2 --> kind
  kind -->|"语法"| s3
  kind -->|"文风"| s4
  s3 --> fixed
  s4 --> ok
  ok -->|"确认"| take
  ok -->|"拒绝，<br/>或者没有回答"| stay
```

## Testing Decisions

本 skill 没有自动测试或评测集，`skills/english-grammar-fix/` 下只有 SKILL.md 一个文件。
是否好用，目前只能拿一段真实的英文跑一次，再人工判断。

## Out of Scope

不改代码，不改 DSGN-G 列出的内容；用户想自己审阅时不用本 skill（SKILL.md 的 When NOT to Use 一节）。

## Further Notes

需求见 [PRD](../prd/english-grammar-fix-prd.md)，决策见 [decision-history](../decision-history/english-grammar-fix-decision-history.md)。
2026-08-02 的合并没有动它，它仍是独立 skill，见 [skill-factory 的 ARD-A](../../../decision-history/skill-factory-decision-history.md#ard-a)。
最早的 auto-patches 版在 walter-worker 仓库，可用 `git show c3f771f:templates/personal/skills/dev-ai-tool-auto-patches.md` 查看。

## Alternatives Considered

并入某个合并后的 skill：被否决，2026-08-02 保持独立（ARD-A）。
叫 self-patch：被否决，约一小时后改成 english-grammar-fix（ARD-D、ARD-C）。
用 hook 自动运行：仓库里没有这样做，是否讨论过属于 UNKNOWN（ARD-F）。

## Drawbacks

本 skill 不会自己运行，用户忘了调用就没有效果（ARD-G）。
commit message 规则和 commit skill 都写了 Conventional Commits，两处说法不同时以 commit skill 为准（QUES-C）。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| 静默修改改掉了用户有意的写法 | 只静默改语法类；术语、代码名和口语表达不改（DSGN-G） |
| which/that、Oxford comma 这类偏风格的规则被当成语法静默改 | 它们算风格类，先给用户看（QUES-D） |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | AI 写完 commit message 或 PR 后要不要自动运行（PRD-E）？ | 已定：只能手动调用，description 已写明这一点（ARD-G） | cicidi | no |
| QUES-B | 要不要也修正用户自己写的英文（PRD-A）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：默认只改 AI 写的；用户指明要改自己写的一段时也改，规则相同。用户当初的原意仍是 UNKNOWN | cicidi | no |
| QUES-C | commit message 格式以本 skill 还是 commit skill 为准（PRD-D）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：以项目或它的 commit skill 的规定为准；没有规定时用本 skill 的格式 | cicidi | no |
| QUES-D | which/that 和 Oxford comma 算语法类还是风格类（PRD-B）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：算风格类，先给用户看，因为原文不算错 | cicidi | no |
| QUES-E | 语法小错要不要像蓝图说的那样用斜体标出（PRD-B）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不标，照 SKILL.md 现在的做法静默改（ARD-E） | cicidi | no |

## Reversibility

所有改动都落在 git 跟踪的 `skills/english-grammar-fix/SKILL.md`，用 `git revert` 即可撤回。
已安装的副本要更新安装才同步（skill-factory 的 [DSGN-AA](../../../design/skill-factory-design-verify-upgrade.md)）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：按 SKILL.md 写出 english-grammar-fix 的 design，引用 PRD-A 到 PRD-F |
| — | 2026-11-24 | 按 ARD-G 改写 DSGN-H、Drawbacks 和 QUES-A |
| — | 2026-12-13 | 合并表移到 skill-factory 的 ARD-A，这里的指向跟着改 |
| — | 2026-12-25 | 回退一节：副本靠更新安装同步，不再是重跑 `install.sh`（walter-worker 的 install-and-uninstall） |
| — | 2026-12-25 | 新增 Flow 一节，画出每一步和每个分支；改 skill 先改 spec |
| — | 2026-12-25 | 补上 Flow 里没有写的两个分支（确认就替换原文，拒绝就不动）；QUES-B 到 QUES-E 由 agent 按用户「别再问我了」定，SKILL.md 跟着改 |
| — | 2026-12-26 | 本 skill 已移除，本篇留作记录（skill-factory 的 ARD-O） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.1.2 | 2026-12-27 | 回退一节：副本怎么同步只留一句，规则引用 skill-factory 的 DSGN-AA（SDD 的 ARD-EF） |
