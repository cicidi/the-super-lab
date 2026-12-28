---
feature: implement
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-27
---

# implement — 按 spec 和 ticket 实现

本篇说明 `implement` 这个 skill 现在怎么工作。
源文件：`import-skills/implement/SKILL.md`（commit 12c7dce 导入，f67df5b 加了 Skill Dependencies 一节）。

## Problem Statement

wayfinder、spec-write、spec-ticket 产出的是决策、spec 和工单，还缺一步把它们变成经过测试和审查的代码（PRD-A）。
写代码时，spec 和代码还容易悄悄走偏：改了行为却不改 spec，或者看到不一致就随手改掉一边（PRD-F、PRD-G）。

## Solution

一份 SKILL.md，正文沿用原作者的五句话（PRD-C），其中 TDD 和审查两句改为指向本仓库的 skill（ARD-F、ARD-G）。做法是照 spec 或 ticket 实现，用 auto-tdd 做 TDD，勤跑类型检查和单个测试，最后跑全量，审查后提交。
后加的 Skill Dependencies 一节管动手前的分类和冲突处理（PRD-F、PRD-G）。

## User Stories

- 作为开发者，ticket 定好后，我说"implement tickets"，agent 就按工单写代码、跑测试、审查、提交。
- 作为维护者，agent 发现代码和 spec 不一致时，我想先看到两边的证据，再由我决定。

## Implementation Decisions

整个 skill 只有 `import-skills/implement/` 下的一个 SKILL.md 和原作者的 LICENSE，没有脚本、模板或附属文件。
触发词是 implement、build、implement tickets；`compatibility` 写的是 claude-code 和 opencode。
正文的执行步骤全部委托给别的 skill：TDD 交给 `/auto-tdd`（DSGN-C），审查先交给 `/matt-code-review`（DSGN-E）；分类规则交给 spec-organize 的两份参考文件（DSGN-B）。
仓库版改过以后，装出去的副本要更新安装才同步（skill-factory 的 [DSGN-AA](../../../design/skill-factory-design-verify-upgrade.md)）。
在 Claude Code 里它属于 `mattpocock-skills` 这个 plugin，和 the-super-lab 自己的 skill 不在一个 plugin 里（skill-factory 的 ARD-I，见[分篇](../../../design/skill-factory-design-namespace.md)）。

## Design

**DSGN-A 什么时候用。** spec 和 ticket 已经备好，验收标准清楚，测试接入点也事先商量好（PRD-A）。
spec 还含糊或决定还没做完时先用 wayfinder 或 research 的访谈方法；没有 ticket 时不用。

**DSGN-L 先认清工单。** 用户给了工单的编号或链接时，先从 tracker 读出工单和它写明的 spec，报出工单标题再动手；说不清是哪一张就问用户（ARD-I）。

**DSGN-B 动手前先分类。** 先判断这次改动是行为改动还是只改实现（PRD-F）。
行为改动指外部能观察到的行为变了，要同时改 spec；重构、改名、内部优化、换框架都不用改 spec。
例外：改的是 design 里写了的名字时，design 跟着改（SDD document-standard 的 [DSGN-H](../../../../spec-driven-development/features/document-standard/design/document-standard-design.md#dsgn-h--design-写什么不写什么)，ARD-EG）。
SKILL.md 按 skill 名和文件名指向 spec-organize 的 `CONTENT-PRIORITY.md` 和 `AUTHORITY-BY-CONCERN.md`，不写路径，因为两个 skill 不在一个 plugin 里（commit 18ba336，QUES-A）。
要改 spec 时，用 `/spec-write` 去改。

**DSGN-C 在约定的接入点做 TDD。** TDD 指先写一个会失败的测试，再写刚好让它通过的代码（PRD-C）。
seam（接入点）指测试能插进去观察行为的位置，例如一个公开函数或一个接口；SKILL.md 要求只在事先商量好的接入点上做。
这一步转调 `/auto-tdd`，由 auto-tdd 问用户用基本模式还是自动模式（ARD-F）。
原版的 `/tdd` 已在 commit 6086424 并入 auto-tdd。

**DSGN-D 测试节奏。** 类型检查和单个测试文件要经常跑；全量测试只在最后跑一次（PRD-C）。
这样每一步都能很快得到反馈，中途也不用反复花时间跑全量测试。

**DSGN-E 做完先审查。** 全部完成后先用 `/matt-code-review` 审查这次的改动（PRD-E、ARD-G）。
没装 matt-code-review 时，退回通用的 `/code-review`。

**DSGN-F 提交到当前分支。** 审查之后，把工作提交到当前所在的分支，不另开分支（PRD-C）。

**DSGN-G 冲突先报告。** 代码和 spec 说法不一致时，两边都不悄悄改（PRD-G）。
agent 报告冲突，列出两边的证据，然后问用户以哪边为准。

**DSGN-H 和 auto-tdd 的关系。** wayfinder 流水线各步的顺序见 wayfinder design 的 [DSGN-L](../../wayfinder/design/wayfinder-design.md)，最后一步是 implement（skill-factory design 的 QUES-M）。
implement 的 TDD 一步转调 auto-tdd，所以代码最终由 auto-tdd 写（PRD-D、ARD-F）。

**DSGN-I 出处。** frontmatter 的 `source_author` 是 mattpocock，`source_url` 指向原仓库的 engineering/implement/SKILL.md（PRD-B）。
README 把它列在导入的 skill 表里，注明来自 mattpocock/skills。

**DSGN-J 认领和交接。** 做 ticket 前，用 spec-ticket 的 `claim` 认领。测试通过、审查完成、工作已提交之后，用它的 `done` 关闭 ticket（`done` 的评论要写 commit，spec-ticket `SKILL.md` 的 done 一节）。交接用它的 `handoff` 写，什么时候写见 SDD pipeline design 的 [PIPE-H-L](../../../../spec-driven-development/features/pipeline/design/pipeline-design-feature-context.md#pipe-h-l--交接什么时候读什么时候写)（spec-driven-development 的 ARD-CT、ARD-DC）。
两份进度记录各管什么、哪些规则有程序把关，见分篇 [ticket 状态](implement-design-ticket-status.md)；需求是 PRD-H，决策是 ARD-H。

**DSGN-K 代码和 spec 一起交付。** 改了行为、决定、任务或测试，同一个 PR 里用 `/spec-write` 改 design、impl-plan、test-plan（spec-driven-development 的 ARD-CZ）。任务状态和测试结果两种标记由本 skill 直接写，是 DSGN-B 里用 `/spec-write` 的唯一例外（spec-driven-development 的 ARD-CY）。
SKILL.md 里给出了任务做完时状态行和测试结果的原样写法，因为缺日期或者把日期写进括号里，检查脚本 `marks.py` 都会报错。这两种标记也可以由命令 `tools/spec.py mark` 写（SDD document-standard 的 [DSGN-P](../../../../spec-driven-development/features/document-standard/design/document-standard-design.md#dsgn-p--写固定格式的脚本)），日期自动填；到 2026-12-28 本 skill 还没有调用它。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 `import-skills/implement/SKILL.md` 和它旁边的方法文件画成（commit 98ae80f，2026-12-25 又按 `3e291d5` 核对）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

### 第一次编辑之前

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：实现 spec 或工单里<br/>描述的工作"])
  ref{"用户给了工单的编号<br/>或链接吗？"}
  which{"清楚指的是哪一张吗？"}
  askRef[/"问用户是哪一张工单"/]
  title["从 tracker 读出这张工单和它<br/>写明的 spec，报出工单标题"]
  tickets{"这项工作来自<br/>spec-ticket 建的工单吗？"}
  feature{"有 hook 因为 CLAUDE.local.md 没有写 feature<br/>而拒绝编辑吗（有没有工单都会查）？"}
  askWork[/"按它的提示做：<br/>问用户这是什么工作"/]
  activate["激活这个 feature，然后继续；<br/>绝不关掉这项检查"]
  fresh{"这是新的分支、<br/>worktree 或会话吗？"}
  resume[["先对这个 feature 运行<br/>spec-ticket resume，再做别的"]]
  pick["Pick：选一张工单"]
  blocked{"挡住它的工单都做完了吗？"}
  never["绝不开始一张被挡住的工单"]
  trk{"用的是哪个 tracker？"}
  claim[["第一次编辑之前先认领：<br/>spec-ticket claim"]]
  held{"claim 因为另一个会话<br/>占着这张工单而拦住你吗？"}
  jira[["运行 spec-ticket claim<br/>（Jira 上没有测过）"]]
  plan{"这个 feature 在 docs/features 下<br/>有 impl-plan 吗？"}
  mark["一个任务第一次编辑之前：用 Edit 工具<br/>把它的 IMPL 条目的状态行改成<br/>Status: in progress"]
  toBuild(["转到：构建、审查和提交"])
  start --> ref
  ref -->|"是"| which
  ref -->|"否"| feature
  which -->|"清楚"| title
  which -->|"不清楚"| askRef
  askRef --> title
  title --> feature
  feature -->|"是"| askWork
  feature -->|"否"| tickets
  askWork --> activate
  activate --> tickets
  tickets -->|"否"| plan
  tickets -->|"是"| fresh
  fresh -->|"是"| resume
  fresh -->|"否"| pick
  resume --> pick
  pick --> blocked
  blocked -->|"否"| never
  blocked -->|"是"| trk
  never --> pick
  trk -->|"GitHub 或 local"| claim
  trk -->|"Jira"| jira
  claim --> held
  held -->|"是"| pick
  held -->|"否"| plan
  jira --> plan
  plan -->|"是"| mark
  plan -->|"否"| toBuild
  mark --> toBuild
```

### 构建、审查和提交

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：构建、审查和提交"])
  tdd[["把测试驱动的工作交给 auto-tdd，<br/>在事先商定的接缝（seam）处做；<br/>让它自己问用 basic 还是 auto 模式"]]
  regular["经常运行类型检查，<br/>经常运行单个测试文件"]
  full["最后运行一次完整的测试套件"]
  installed{"做完之后：装了 matt-code-review 吗？"}
  matt[["用 matt-code-review 审查这项工作"]]
  generic[["退回去用通用的 code-review"]]
  commit["把工作提交到当前分支"]
  toClose(["转到：收尾"])
  start --> tdd
  tdd --> regular
  regular --> full
  full --> installed
  installed -->|"是"| matt
  installed -->|"否"| generic
  matt --> commit
  generic --> commit
  commit --> toClose
```

### 收尾

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：收尾（测试通过，<br/>审查完成，工作已经提交）"])
  plan{"这个 feature 在 docs/features 下<br/>有 impl-plan 吗？"}
  setDone["把这个 IMPL 任务改成 Status: done，<br/>写上日期和那个 commit 或 PR"]
  results["最后一次测试运行之后：写下这次运行<br/>覆盖的每个 TST 用例的结果，失败也写；<br/>没有运行的用例绝不写结果<br/>（auto-tdd 自己跑过的，它已经写了）"]
  changed{"有没有哪个用例，你改了它的行为，<br/>但它还没有重新运行？"}
  notRun["把它改回 not run，<br/>直到它重新运行"]
  fails{"有用例现在失败了吗？"}
  back["把它的任务改回 in progress"]
  column{"表格里没有<br/>Result 这一列吗？"}
  addCol["加上 Result，放在最后一列"]
  commitMarks["把写好的标记一起提交，放在<br/>它们所指的那次工作提交之后"]
  hooks{"这是一个装了 SDD git hook 的仓库吗？"}
  line["这次提交要有 Tracker 行；只要它<br/>只改了标记，就不需要 Spec-Review 行，<br/>也不用问要不要审查"]
  tickets{"这项工作来自<br/>spec-ticket 建的工单吗？"}
  trk{"用的是哪个 tracker？"}
  done[["标记为完成：spec-ticket done<br/>（它会写上是哪个 commit）"]]
  jira[["运行 spec-ticket done<br/>（Jira 上没有测过）"]]
  finish(["结束"])
  start --> plan
  plan -->|"否"| tickets
  plan -->|"是"| setDone
  setDone --> results
  results --> changed
  changed -->|"是"| notRun
  changed -->|"否"| fails
  notRun --> fails
  fails -->|"是"| back
  fails -->|"否"| column
  back --> column
  column -->|"是"| addCol
  column -->|"否"| commitMarks
  addCol --> commitMarks
  commitMarks --> hooks
  hooks -->|"是"| line
  hooks -->|"否"| tickets
  line --> tickets
  tickets -->|"否"| finish
  tickets -->|"是"| trk
  trk -->|"GitHub 或 local"| done
  trk -->|"Jira"| jira
  done --> finish
  jira --> finish
```

### 用的是哪个 tracker

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：找出 tracker"])
  res{"按 spec-ticket 第 3 步运行 ww tracker resolve：<br/>它以 0 退出，并输出一个 JSON 对象吗？"}
  useRes(["结束：用它找到的 tracker"])
  local{"项目的 CLAUDE.local.md 里<br/>有 tracker 这一行吗？"}
  global{"home 目录下 .claude 文件夹里的<br/>CLAUDE.md 有这一行吗？"}
  useLocal(["结束：用这一行"])
  useGlobal(["结束：用这一行"])
  none(["结束：tracker 是 local"])
  start --> res
  res -->|"是"| useRes
  res -->|"否：ww 不在 PATH 上、没有 tracker 命令、<br/>退出码不是 0，或者没输出一个 JSON 对象"| local
  local -->|"是"| useLocal
  local -->|"否"| global
  global -->|"是"| useGlobal
  global -->|"否"| none
```

### 提前停下、PR 合并之后，或会话快结束时

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：提前停下、有 PR 合并了，<br/>或会话快结束"])
  trk{"用的是哪个 tracker？"}
  handoff[["运行 spec-ticket handoff：工单保持<br/>认领状态，交接里写明还剩什么"]]
  jira[["运行 spec-ticket handoff<br/>（Jira 上没有测过）"]]
  done(["结束"])
  start --> trk
  trk -->|"GitHub 或 local"| handoff
  trk -->|"Jira"| jira
  handoff --> done
  jira --> done
```

### The spec is part of the delivery：spec 是交付的一部分

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：动 spec 之前"])
  classify["给这次改动分类：spec-organize 这个 skill 的<br/>CONTENT-PRIORITY.md 和 AUTHORITY-BY-CONCERN.md<br/>规定了行为改动和只改实现的区别；<br/>加载那个 skill 来找到它的文件夹"]
  outside{"这项工作改了外面的人能看到的行为、<br/>一个决策、一个任务<br/>或一个测试吗？"}
  named{"改的是 design 里写了的名字吗：<br/>接口、接口上的方法、字段、错误码？"}
  rename[["在同一个 PR 里用 spec-write<br/>改 design 里写它的地方"]]
  none(["结束：不改 spec（重构、内部优化、<br/>框架迁移，或者改的名字<br/>design 里没写）"])
  write[["在同一个 PR 里用 spec-write 把三份<br/>都更新：design、impl-plan 和 test-plan"]]
  design["design：现在的行为是什么样"]
  impl["impl-plan：做这件事的任务"]
  test["test-plan：每个新增或改动的行为<br/>写一个用例，并写明运行它的<br/>自动化测试"]
  ui{"它是用户界面吗？"}
  browser["它需要在真实浏览器里测试，<br/>不能用只读页面源码的测试"]
  auto{"这个用例能自动化吗？"}
  byHand["写上 by hand 和操作步骤"]
  done(["结束：spec 和代码一起交付"])
  start --> classify
  classify --> outside
  outside -->|"否"| named
  named -->|"否"| none
  named -->|"是"| rename
  rename --> done
  outside -->|"是"| write
  write --> design
  design --> impl
  impl --> test
  test --> ui
  ui -->|"是"| browser
  ui -->|"否"| auto
  browser --> auto
  auto -->|"是"| done
  auto -->|"否"| byHand
  byHand --> done
```

### 没有标记的任务或用例

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：impl-plan 的一个任务或 test-plan<br/>的一个用例没有标记"])
  touch{"你动到它了吗？"}
  give(["结束：给它加上标记"])
  leave(["结束：不管它"])
  start --> touch
  touch -->|"是"| give
  touch -->|"否"| leave
```

### 工单和标记对不上时

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：工单和标记对不上"])
  check["查 commit 和测试"]
  fix["把两边都改对"]
  done(["结束"])
  start --> check
  check --> fix
  fix --> done
```

### 代码和 spec 对不上时

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：代码和 spec 对不上"])
  keep["两边都不要悄悄改写"]
  report["报告这个冲突，<br/>并给出两边的证据"]
  ask[/"问用户"/]
  done(["结束：用户回答"])
  start --> keep
  keep --> report
  report --> ask
  ask --> done
```

## Testing Decisions

本 skill 没有评测集。自动测试只有一个，查的是文字：SDD 的 TST-AF 检查 SKILL.md 里写着 tracker 和交接的五句话（见分篇 ticket 状态的 [DSGN-J-C](implement-design-ticket-status.md#dsgn-j-c--哪些规则有程序把关)）。
`import-skills/implement/` 下只有 SKILL.md 和 LICENSE 两个文件。
是否好用，目前只能在真实项目里跑一次再人工判断；没找到实际调用过它的会话记录。

## Out of Scope

spec 还含糊或决定未做完时不用本 skill；没有 ticket 可依据时也不用（SKILL.md 的 `when_not_to_use`）。
本 skill 不写 spec、不拆 ticket，这些分别是 spec-ingest / spec-write 和 spec-ticket 的事。

## Further Notes

需求见 [PRD](../prd/implement-prd.md)，决策见 [decision-history](../decision-history/implement-decision-history.md)。
用户指定的替代实现见 [auto-tdd design](../../auto-tdd/design/auto-tdd-design.md)；skill-factory 整体见 [parent design](../../../design/skill-factory-design.md)。

## Alternatives Considered

改写正文、换成自己的步骤：没有采用，导入时原样保留（ARD-C）。
流水线的 build 一步用 implement：2026-08-02 被否决，用户指定 auto-tdd（ARD-B）；2026-12-25 起最后一步改走 implement，由它转调 auto-tdd（skill-factory design 的 QUES-M）。
代码是唯一事实来源、冲突时直接改 spec：被否决，改为按关注点分权威、冲突先问（ARD-A）。

## Drawbacks

正文很短，几乎所有动作都委托给别的 skill；被委托的 skill 改名时，这里也要跟着改。
implement 的描述是按 spec 实现、用 TDD；auto-tdd 的描述是用 TDD 开发功能。两者范围重叠，agent 可能选错。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| 分类规则的两个路径失效，agent 读不到规则就跳过分类 | 已改成按 skill 名和文件名引用 spec-organize 的两份文件（QUES-A） |
| 调用 `/tdd` 找不到 skill，TDD 一步被省掉 | 已改为转调 auto-tdd（ARD-F） |
| 审查用的不是用户首选的 `matt-code-review` | 已写明先用 matt-code-review，没有再用通用的（ARD-G） |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | Skill Dependencies 里的 `doc-organize/` 路径要改成 `spec-organize/` 吗（PRD-F）？ | 已定：已改为 spec-organize；现在按 skill 名和文件名引用，不写路径（commit 18ba336）；改 spec 用 spec-write | cicidi | no |
| QUES-B | `/tdd` 要改成 auto-tdd 吗（PRD-C、PRD-D）？ | 已定：是，已改为 `/auto-tdd`（ARD-F） | cicidi | no |
| QUES-C | `/code-review` 指哪一个（PRD-E）？ | 已定：先用 matt-code-review，没装再用通用的 `/code-review`（ARD-G） | cicidi | no |
| QUES-D | 用户说替代是 auto-tdd 后，implement 该删除、改成转调 auto-tdd，还是加一个可替换的 build 接口（PRD-D）？ | 已定：改成转调 auto-tdd，implement 保留（ARD-F） | cicidi | no |
| QUES-E | walter-worker 会话开始时的 hook 还在旧目录 `raw/state/spec-ticket/issues/` 下数本机工单，要不要改到 `~/.coworker/tracker/`（PRD-H）？ | 已定（agent 按用户 2026-12-25「把剩下的几处小活也做完」定）：要改。改动在 cicidi/walter-worker#167，合并以后生效；它按会话的 feature 读 `~/.coworker/tracker/<f>/issues/` 下的 `IMPL-*` 和 `TICKET-*` | cicidi | no |
| QUES-F | tracker 是 Jira 时，新的分支、worktree 或会话怎么 resume？`import-skills/implement/SKILL.md:61-62` 写 "On a new branch, worktree or session, run spec-ticket `resume` for the feature before anything else"；`:72-74` 写 "spec-ticket's claim, done, handoff and resume cover GitHub and local. On Jira, move the issue to In Progress and then Done, and write the handoff as a comment by hand"，没有说 Jira 上的 resume。 | 已定：用户 2026-12-25 选了把 Jira 上的五个操作补全、不测（spec-ticket 的 ARD-W）；Jira 上也运行 spec-ticket `resume` | cicidi | no |

## Reversibility

所有改动都落在 git 跟踪的 `import-skills/implement/SKILL.md`，用 `git revert` 即可撤回；原始导入版可从 commit 12c7dce 取回。
已安装的副本要更新安装才同步（skill-factory 的 [DSGN-AA](../../../design/skill-factory-design-verify-upgrade.md)）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：按 SKILL.md 写出 implement 的 design，引用 PRD-A 到 PRD-G |
| — | 2026-11-24 | 转调 auto-tdd、先用 matt-code-review、修路径（ARD-F、ARD-G），QUES-A 到 D 已答 |
| — | 2026-11-24 | 现状里的 to-spec、to-tickets 改为 spec-ingest、spec-write、spec-ticket（wayfinder ARD-L） |
| — | 2026-12-07 | 加 DSGN-J：认领和交接交给 spec-ticket（spec-driven-development 的 ARD-CT） |
| — | 2026-12-12 | grill-with-docs 并入 research 后改掉把它当现状的句子（find-unknowns 的 IMPL-F） |
| — | 2026-12-13 | 加 DSGN-K：代码和 spec 一起交付，写状态和结果标记（spec-driven-development 的 ARD-CY、ARD-CZ） |
| — | 2026-12-14 | DSGN-J：PR 合并后也写交接（spec-driven-development 的 ARD-DC） |
| — | 2026-12-14 | 源文件搬到 `import-skills/`，加原作者的 LICENSE（skill-factory 的 ARD-G） |
| — | 2026-12-25 | 回退一节：副本靠更新安装同步，不再是重跑 `install.sh`（walter-worker 的 install-and-uninstall） |
| — | 2026-12-25 | 新增 Flow 一节，画出每一步和每个分支；改 skill 先改 spec |
| — | 2026-12-25 | Flow 一节按新的 SKILL.md 重画：找 tracker 先问 `coworker tracker resolve`，没有它才看 `tracker:` 一行；分类规则的文件写明属于 spec-organize |
| — | 2026-12-25 | DSGN-J 链接新分篇 ticket 状态，引用 PRD-H、ARD-H；加 QUES-E；Testing Decisions 写上 TST-AF |
| — | 2026-12-25 | DSGN-B、QUES-A 和风险表：两份分类文件按 skill 名引用，不写路径；写明属于 `mattpocock-skills` plugin（skill-factory 的 ARD-I） |
| — | 2026-12-25 | tracker #94：没有 feature 就拦编辑的 hook 不分有没有工单（pipeline design 的 PIPE-H-I、ARD-DB），Flow 第一张图把它移到「来自工单吗」之前，SKILL.md 把这一条移出 Ticket status |
| — | 2026-12-25 | tracker #94：DSGN-J 和 SKILL.md 写明工单在工作提交之后才标完成（spec-ticket 的 `done` 要写 commit）；「没有 coworker tracker resolve」按 spec-ticket 第 3 步的 Fallback 写出四种情况；新增 QUES-F（Jira 上的 resume），它指向 spec-ticket design 的 QUES-G |
| — | 2026-12-25 | QUES-F 已定：Jira 上也用 spec-ticket 的操作，不再手工做；Flow 三张图照改（spec-ticket 的 ARD-W） |
| — | 2026-12-25 | QUES-A 到 QUES-D 早已回答，答案前标上「已定」；QUES-E 按 walter-worker 的 commit `9261347` 重新核对，仍留着；分篇里 Jira 一行按 QUES-F 改（agent 核对，没有新的决定） |
| — | 2026-12-25 | QUES-E 已定：hook 改读本机 tracker 目录，改动在 cicidi/walter-worker#167 |
| — | 2026-12-26 | DSGN-K：SKILL.md 给出状态行的原样写法（skill-factory 的 TST-X 第一次跑，写出的格式不对） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-26 | Flow：状态和结果的关键字改用英文（SDD 的 ARD-DX） |
| 0.2.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.2.2 | 2026-12-27 | DSGN-K：SKILL.md 也给出测试结果的原样写法（实跑时小模型写的结果都缺日期） |
| 0.3.0 | 2026-12-27 | 新增 DSGN-L 和 Flow 的一段：给了工单引用时先读工单、报出标题（ARD-I） |
| 0.3.1 | 2026-12-27 | Implementation Decisions 和回退两处：副本怎么同步只留一句，规则引用 skill-factory 的 DSGN-AA（SDD 的 ARD-EF） |
| 0.3.2 | 2026-12-27 | DSGN-H 的流水线顺序、DSGN-J 的交接时机不再抄，改成引用 wayfinder 的 DSGN-L 和 SDD 的 PIPE-H-L；Implementation Decisions 注明 DSGN-C、DSGN-E、DSGN-B；Testing Decisions 的 DSGN-J-C 带上链接（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.4.0 | 2026-12-27 | 订正 DSGN-H、Alternatives Considered、DSGN-A：说法和出处、现在的实现对齐 |
| 0.5.0 | 2026-12-27 | DSGN-B 和 Flow：改的是 design 里写了的名字时，design 跟着改（SDD 的 ARD-EG） |
| 0.6.0 | 2026-12-27 | SKILL.md 不再写死 tracker 仓库（skill-factory 的 DSGN-B） |
| 0.7.0 | 2026-12-27 | Flow：找 tracker 改用 `ww tracker resolve`（walter-worker 的 ARD-Q） |
| 0.8.0 | 2026-12-28 | DSGN-K：指出两种标记现在有命令可写。按例外做（ARD-ED；这次改动是用户要求的） |
