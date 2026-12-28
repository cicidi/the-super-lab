---
feature: doc-protect
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-11-24
---

# doc-protect — 锁住文档段落

本篇说明 `doc-protect` 这个 skill 现在怎么工作。
源文件：`personal-skills/doc-protect/SKILL.md`（3395648 改名，40a10e4 改正文标题）。

## Problem Statement

AI 编辑或合并文档时，可能顺手改掉人写下的关键决定，例如需求、架构选择、法律条款（PRD-B）。
AI 不知道这些决定背后的背景，所以不该替人改（decision-history 的 ARD-F）。

## Solution

用一对 HTML 注释把要锁的段落包起来，再写下 AI 必须遵守的规则（PRD-A、PRD-B）。
HTML 注释在 Markdown 渲染后看不见，不影响读者阅读。

## User Stories

- 作为文档作者，我说"保护架构决定这一节"，agent 就加上标记，不动内容。
- 作为文档作者，我让 agent 改一个含受保护块的文件，它只改块外的部分。

## Implementation Decisions

skill 只有一个 SKILL.md，全是给 agent 读的文字规则，没有脚本。
只有 spec-cleanup 的两个脚本用代码守住受保护块：文件里有这种块，就不清理（SDD spec-cleanup 的 [DSGN-E](../../../../spec-driven-development/features/spec-cleanup/design/spec-cleanup-design.md)）。
walter-worker 从 2026-12-16（`80e4465`）起不再合并 CLAUDE.md，它的 `semantic_merge.py` 没有命令在用。

## Design

**DSGN-A 何时用。** 用户要锁一段内容，或说"never change this""lock this section"时（PRD-E）。
内容本该自由编辑，或只是临时笔记时，不用。

**DSGN-B 加保护。** 先问用户要保护哪一段，再在段前加开始标记、段后加结束标记（PRD-A）。
然后给用户看 diff，问是否提交为 `docs: protect {section name}`；用户同意才提交（PRD-D、ARD-G）。

**DSGN-C 解除保护。** 只有用户明确说"unprotect this section"才做（PRD-C）。
去掉两行标记，块内文字不动；同样先给用户看 diff，同意后提交为 `docs: unprotect {section name}`（ARD-G）。

**DSGN-D AI 的规则。** 不得修改、移动、删除或重排块内内容；可以读它，可以在块外加内容（PRD-B）。
可以建议加保护，但不给用户没要求的内容加（PRD-E）。
反模式：没有用户指示就去掉标记；为了格式改动块内文字。

**DSGN-E 质量门。** MUST：任何编辑后受保护块保持原样；开始和结束标记成对出现。
每次编辑含受保护块的文件之后，agent 把块内文字和编辑前的比一比（QUES-B）。
如果块变了，或者标记不成对，agent 就把自己的改动改回去，不提交，并告诉用户。
改回去时不用 `git checkout` 或 `git restore`，因为文件里可能有用户没提交的内容。
NICE：找出值得保护的段落，如 PRD 需求、架构决定、法律条款、安全策略（PRD-E）。

**DSGN-F 标记写法与工具。** SKILL.md 教 `<!-- PROTECTED -->` 和 `<!-- END PROTECTED -->` 这种基本写法（PRD-A）。
SKILL.md 也写了带名字的写法，如 `<!-- PROTECTED:CRITICAL-RULES -->`，结束标记用同一个名字（ARD-H）。
没有工具核对标记成不成对，也不核对名字。

**DSGN-G 存放与命名。** 文件在 `personal-skills/doc-protect/`，属于个人 skill（PRD-F）。
`name` 字段和正文标题都是 `doc-protect`（PRD-H、ARD-C）；标题在 2026-12-25 之前是 `walter-worker-doc-protect`（ARD-B、QUES-E）。

**DSGN-H 内容来源。** a5dcc4e 迁来时，规则和流程与 c3f771f 原版几乎一致：只改成了 skill 的固定章节格式，建议保护的内容少了「团队约定和 SLA」一条（PRD-E、PRD-G）。
之后加了提交前询问（ARD-G）、带名字的标记（ARD-H）和编辑后比对（DSGN-E）。
用户要的是"通过 skill create 新建"，这次迁移更像搬运，见 QUES-D。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 `personal-skills/doc-protect/SKILL.md` 和它旁边的方法文件画成（commit 98ae80f）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

### 分流

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：skill 被调用"])
  which{"用户要做什么？"}
  toAdd(["转到：Adding Protection"])
  toRemove(["转到：Removing Protection"])
  start --> which
  which -->|"保护或锁定一个章节"| toAdd
  which -->|"取消一个章节的保护"| toRemove
```

### Adding Protection：加保护

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Adding Protection"])
  a1[/"1. 问：Which section should be protected?"/]
  several{"这个文件里有好几个保护块吗？"}
  a2["2. 在章节前加 PROTECTED 标记，<br/>在章节后加 END PROTECTED 标记"]
  a2n["2. 用带名字的标记：前面加 PROTECTED:NAME，<br/>后面加 END PROTECTED:NAME；<br/>结束标记一定用同一个名字"]
  paired{"MUST：标记成对（有开有关），<br/>而且被保护的内容没有被改动？"}
  a3[/"3. 给用户看 diff，并问：Commit this as<br/>docs: protect SECTION NAME?"/]
  yes{"4. 用户说 yes 了吗？"}
  commit["提交"]
  leave["不提交，改动留在工作区"]
  done(["结束"])
  undo["把自己的改动改回去<br/>（不用 git checkout 或 git restore）"]
  failed(["停止：不提交，<br/>告诉用户发生了什么"])
  start --> a1
  a1 --> several
  several -->|"否"| a2
  several -->|"是"| a2n
  a2 --> paired
  a2n --> paired
  paired -->|"是"| a3
  paired -->|"否"| undo
  undo --> failed
  a3 --> yes
  yes -->|"是"| commit
  yes -->|"其他情况"| leave
  commit --> done
  leave --> done
```

### Removing Protection：取消保护

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Removing Protection"])
  r1{"1. 用户明确说了<br/>unprotect this section 吗？"}
  stop(["停止：保留标记；<br/>只有人可以取消保护"])
  r2["2. 去掉标记<br/>（内容保持不变）"]
  r3[/"3. 给用户看 diff，并问：Commit this as<br/>docs: unprotect SECTION NAME?"/]
  yes{"4. 用户说 yes 了吗？"}
  commit["提交"]
  leave["不提交，改动留在工作区"]
  done(["结束"])
  start --> r1
  r1 -->|"否"| stop
  r1 -->|"是"| r2
  r2 --> r3
  r3 --> yes
  yes -->|"是"| commit
  yes -->|"其他情况"| leave
  commit --> done
  leave --> done
```

### 编辑带有保护块的文件

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：AI 编辑一个<br/>带有 PROTECTED 块的文件"])
  inside{"要改的内容在 PROTECTED 和<br/>END PROTECTED 两个标记之间吗？"}
  stop(["停止：不改动、不移动、不删除、不重排格式，<br/>只为调整格式也不行；<br/>可以读它来了解上下文"])
  edit["只在保护块之外<br/>修改或添加内容"]
  same{"MUST：编辑之后<br/>保护块没有被改动？"}
  done(["结束"])
  undo["把自己的改动改回去<br/>（不用 git checkout 或 git restore）"]
  failed(["停止：不提交，<br/>告诉用户发生了什么"])
  start --> inside
  inside -->|"是"| stop
  inside -->|"否"| edit
  edit --> same
  same -->|"是"| done
  same -->|"否"| undo
  undo --> failed
```

### 建议加保护

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：文档里加进了关键内容，<br/>比如业务规则"])
  suggest["AI 可以建议保护这个章节。<br/>适合保护的内容：PRD 需求、<br/>架构决策、法律条文、<br/>安全策略"]
  asked{"用户要求加保护了吗？"}
  toAdd(["转到：Adding Protection"])
  stop(["停止：用户没有要求的内容，<br/>不要加保护"])
  start --> suggest
  suggest --> asked
  asked -->|"是"| toAdd
  asked -->|"否"| stop
```

## Testing Decisions

本 skill 没有自动测试或评测集。SKILL.md 列了 4 个文字场景：加保护、编辑含受保护块的文件、解除保护、建议保护。
这些场景没有对应脚本，只能人工核对。2026-12-26 用 `claude-haiku-5-5` 在临时仓库各跑过一次：加保护、改块外的错字、解除保护、要求删掉受保护的一节，四次都照规则做了。

## Out of Scope

不该用本 skill 的情况见 DSGN-A（SKILL.md 的 When NOT to Use 一节）。
合并上游文档时怎么保留受保护块，原来归 doc-organize 的 merge 模式管；doc-organize 现在叫 spec-organize（[skill-factory 的 ARD-A](../../../decision-history/skill-factory-decision-history.md#ard-a)）。

## Further Notes

需求见 [PRD](../prd/doc-protect-prd.md)，决策见 [decision-history](../decision-history/doc-protect-decision-history.md)。
skill-factory 整体的设计见 [parent design](../../../design/skill-factory-design.md)。
原版在 walter-worker 的 c3f771f，路径 `templates/team-common/skills/doc-protection.md`。

## Alternatives Considered

以 `PROTECTED START`/`PROTECTED END` 为标准写法：被否决，现行写法用得多得多（ARD-A）。
保留 `ai-coworker-` 前缀：被否决，改成简短名字（ARD-C）。
留在 ai-coworker 仓库：被否决，迁到 skill factory（ARD-E）。

## Drawbacks

规则只靠 agent 自觉遵守；普通编辑时没有工具拦截对块内的修改，只由 agent 自己比对（QUES-B）。
每次加、减保护都要用户确认后才提交，多一步询问（ARD-G）。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| 结束标记写错或漏写，分不清保护到哪里 | SKILL.md 只教一种写法，加标记以后要看是否成对 |
| agent 为了统一格式，改了块内的空格或换行 | SKILL.md 把这列为反模式；普通编辑没有自动检查（QUES-B） |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 加、减保护后要不要自动提交（PRD-D）？ | 已定：先给用户看 diff，用户同意才提交（ARD-G） | cicidi | no |
| QUES-B | 要不要在普通编辑时也自动检查块内是否被改（PRD-B）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不加程序。agent 每次编辑后自己比对块内文字，不对就改回去（DSGN-E） | cicidi | no |
| QUES-C | 带名字的标记 `PROTECTED:名字` 要不要写进 SKILL.md（PRD-A）？ | 已定：写进 SKILL.md，结束标记用同一名字（ARD-H） | cicidi | no |
| QUES-D | 迁移时为什么没按"skill create 新建"重写（PRD-G）？ | UNKNOWN；a5dcc4e 基本是原版。留着：当时的原因只有用户知道，现在的做法不受影响 | cicidi | no |
| QUES-E | `name` 与正文标题不一致，要不要统一（PRD-H）？ | 已定：已统一成 `doc-protect`（2026-12-25）：名字不加前缀（skill-factory 的 ARD-G；0082 已被划掉），3395648 改了 `name`、漏了标题（ARD-C） | cicidi | no |
| QUES-F | 为什么留在个人目录，而不是公开的 `skills/`（PRD-F）？ | UNKNOWN（ARD-D、ARD-E）。留着：当时的原因只有用户知道；位置先不变 | cicidi | no |
| QUES-G | frontmatter 写 `compatibility: opencode`，它也装进 Claude Code，要不要改？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：要改，写成 `claude-code,opencode`，因为它也装进 Claude Code | cicidi | no |

## Reversibility

skill 的改动都在 git 跟踪的 `personal-skills/doc-protect/SKILL.md`，用 `git revert` 即可撤回。
已经加进各文档的标记属于那些文档自己的提交，撤回 skill 不会去掉这些标记。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：按 SKILL.md 写出 doc-protect 的 design，引用 PRD-A 到 PRD-H |
| — | 2026-11-24 | 按 ARD-G、ARD-H 改写 DSGN-B、C、F，Drawbacks，QUES-A、C |
| — | 2026-12-13 | 合并表移到 skill-factory 的 ARD-A，这里的指向跟着改 |
| — | 2026-12-25 | 新增 Flow 一节，画出每一步和每个分支；改 skill 先改 spec |
| — | 2026-12-25 | agent-job-tracker#94：正文标题改回 `doc-protect`，和 `name` 一致；DSGN-G 和 QUES-E 跟着改 |
| — | 2026-12-25 | 补上 Flow 里没有写的两个分支（检查不通过时改回自己的改动，不提交，告诉用户）；QUES-B、QUES-G 由 agent 按用户「别再问我了」定，SKILL.md 跟着改；QUES-D、QUES-F 留着 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-26 | 写明现在哪些代码守着受保护块；四个场景跑过一次 |
| 0.1.2 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.1.3 | 2026-12-27 | Out of Scope 不再抄「什么时候不用」，改成引用 DSGN-A；Implementation Decisions 里 spec-cleanup 的那一句注明出处 SDD spec-cleanup 的 DSGN-E（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.2.0 | 2026-12-27 | 订正 DSGN-H：说法和出处、现在的实现对齐 |
