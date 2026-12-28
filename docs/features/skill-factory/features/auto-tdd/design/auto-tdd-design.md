---
feature: auto-tdd
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-11-24
---

# auto-tdd — 测试驱动开发循环

本篇说明 `auto-tdd` 这个 skill 现在怎么工作。
源文件：`skills/auto-tdd/SKILL.md`（commit 6086424 定稿，93d4a4a 移到现在的位置）。

## Problem Statement

agent 写代码时，常在第一次测试全绿后就宣布完成，边界情况没测，质量没人评（PRD-D）。
2026-06-19 的项目里，用户反复追问"ft 为什么没跑""所有工作都干完了吗"（ses_122b36d0）。
ft 指 functional test，即功能测试。

## Solution

一个 skill，两种模式（PRD-A）。基本模式一次只写一个测试。
自动模式是四个角色组成的循环，完成标准全部满足才停。

## User Stories

- 作为开发者，我只想要 TDD 的纪律时，选基本模式。
- 作为开发者，任务复杂、需要多方把关时，选自动模式，之后不用盯着。

## Implementation Decisions

四个"agent"都写在同一份 SKILL.md 里，文中没有调用子 agent 的步骤。
2026-07-13 的一次分析认为，它是同一个 LLM 依次扮演各个角色（ses_0a0d1bce）；这个做法保留，用户要求时才用子 agent（QUES-E）。
写代码的规模上限（每个文件不超过 1000 行，每个方法不超过 50 行）来自用户给自己框架定的代码规范（ses_12801d33，2026-06-17）。

## Design

**DSGN-A 选模式。** 开头只问用户一句：基本 TDD 还是自动 TDD（PRD-A）。

**DSGN-B 基本模式。** 测试只通过公开接口验证行为，不测内部实现（PRD-B）。分四个阶段。
计划：确认要改的接口，给要测的行为排优先级，取得用户批准；用户不批准就按意见改计划再问，批准之前不写测试。
tracer bullet（曳光弹）：先为一个行为写一个测试并让它通过，证明从头到尾的路径能走通。
增量循环：每个剩下的行为都先写测试并确认失败，再写最少的代码让它通过，然后立刻提交一次（ARD-K）。
如果测试一写就过，就没人见过它失败。这时临时弄坏它管的那行代码，看测试失败一次，再把代码改回来；做不到就在提交信息里写明（ARD-N）。
质量门（DSGN-H）有一条没满足时先不提交，改好并重跑测试再提交。
重构：所有测试通过后才去掉重复、加深模块，每步重构后重跑测试；测试为红时不重构。
还有测试失败时先修到通过；修不好就告诉用户哪些还失败，然后停下。
开始前就失败的测试不算在内：基本模式不顺手修这些测试，在计划和报告里写出来，由用户决定（ARD-N）；自动模式把它们记成任务（DSGN-C）。
SKILL.md 把"先写完全部测试再写全部代码"列为反模式，要求一个测试、一段实现地交替推进。

**DSGN-C Agent-A 写代码。** 遵守框架约定和上面的规模上限（PRD-C）。
防停滞：发现已有的 bug，立即变成任务，不以"不是我的活"跳过（PRD-D）。

**DSGN-D Agent-B 三层测试。** 三层严格按第一、第二、第三的顺序跑，前一层过了才跑下一层。
第一层是确定性测试：用 MockGateway（按固定规则回答的假 LLM 接口）跑固定场景，同样输入永远得到同样输出（PRD-F）。
每写一个测试，就只改一个维度再写 2 到 3 个变体，这就是举一反三（PRD-E）。
第二层由真实 LLM 扮演用户，至少用两个不同的模型，同样写变体（PRD-G）。
第二层要调真实模型，第一次跑之前先问用户一次；用户不同意就跳过并写进报告（ARD-M）。
第三层是质量评判，由 Agent-D 执行（DSGN-F；commit 7bfe010 原文是 "Tier 3: Quality Judge (Agent-D)"）：逐轮分析回复质量、找错误、看多轮对话是否连贯，打 1 到 10 分（PRD-H）。
被测对象没有对话（例如普通函数或 API）时，第二层跳过并写进报告；第三层照跑，按 spec 评输出和错误处理（QUES-D）。

**DSGN-E Agent-C 仲裁。** A 和 B 对测试失败的根因有分歧时，C 读失败的测试、实现代码和 spec 后裁定（PRD-C）。
优先级是 spec 高于框架约定，框架约定高于代码风格；裁定必须引用 spec 的具体章节。

**DSGN-F Agent-D 质量裁判。** 每次测试通过后都运行，跑的就是第三层（DSGN-D），输出带分数和具体建议的质量报告。
没有它的签字，不能算完成（PRD-H）。

**DSGN-G 完成标准。** 最后的报告要给下面四条标准各写一行证据；哪一条没有证据，就先去做，不能只在报告里说没做（ARD-N）。四条同时满足才停：todo 清单为空；跑过的测试层都通过（用户拒绝或被测对象没有对话时第二层跳过，不算没通过，ARD-M、QUES-D）；Agent-D 签字；
contrarian review（挑毛病的对抗式审查）报告里没有 CRITICAL 和 HIGH 两个最高级别的问题（PRD-D、PRD-J）。
contrarian review 现在就是 `/spec-review` 的 Quick Scan，5 级算 CRITICAL，4 级算 HIGH（ARD-L）。
闭环规则：修代码时，也要修当初放过这个 bug 的 spec 和 skill（PRD-K）。

**DSGN-H 质量门。** 基本模式：测试描述行为而非实现，只用公开接口，写的是让当前测试通过的最少代码，测试为红时不重构（DSGN-B）。
自动模式：不提前停（DSGN-G），测试层按序跑（DSGN-D），C 的裁定引用 spec（DSGN-E），每个失败都变成要跟踪的任务，每次测试通过后都运行 Agent-D（DSGN-F）。
两种模式都要求每个绿步单独提交；自动模式还要求每 30 分钟自查（DSGN-J，ARD-K）。

**DSGN-I 存放位置。** 完整 skill 就在本仓库的 `skills/auto-tdd/SKILL.md`，业务项目只引用它（PRD-L）。

**DSGN-J 逐次提交与自查。** 两种模式每个绿步都提交，提交信息带通过的测试数，自动模式再带层号（PRD-I、ARD-K）。
第一次提交前先看分支：在默认分支上就建一个 `<type>/<短名>` 分支，除非用户或仓库的规则说直接提交在这里（ARD-N）。
只提交自己改的文件，按路径写出来；要改的文件里有用户没提交的改动时，先问用户。不是 git 仓库就不提交，并在报告里写明。
自动模式每 30 分钟自查做没做完：做完了就去对照完成标准（DSGN-G）；一段时间没进展，就分析原因并加纠正任务（PRD-D、ARD-K）。

**DSGN-K 测试计划。** feature 有 test-plan 时，每个要测的行为要先有一条 `TST-*`，里面写明它的测试；最后一次跑完后用 `spec.py mark` 写上结果（spec-driven-development 的 ARD-CY、ARD-CZ、ARD-EM）。没有 test-plan 时跳过这一节。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 `skills/auto-tdd/SKILL.md` 和它旁边的方法文件画成（commit 98ae80f）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

### 分流

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：skill 被调用"])
  s0[/"Step 0：只问用户一个问题：用 Basic TDD<br/>（red-green-refactor，一次一个测试），<br/>还是 auto TDD（多个 agent 连续循环，<br/>带质量评判）？"/]
  which{"哪种模式？"}
  toBasic(["转到：Basic TDD"])
  toAuto(["转到：Auto TDD"])
  start --> s0
  s0 --> which
  which -->|"basic"| toBasic
  which -->|"auto"| toAuto
```

### Basic TDD（基本模式）

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Basic TDD"])
  base["先跑一遍现有的测试，记下<br/>开始前就失败的"]
  p1a["Phase 1: Plan（计划）<br/>1. 确认需要改哪些接口"]
  p1b["2. 给要测的行为排优先级"]
  p1c["3. 把接口设计得便于测试"]
  p1d[/"4. 请用户批准"/]
  ok{"用户批准了吗？"}
  change["按用户的意见改计划；<br/>批准之前不写测试"]
  p2a["Phase 2: Tracer Bullet（先打通一条路）<br/>1. 只为一个行为写一个测试：<br/>RED，测试失败"]
  p2b["2. 写刚好能通过的最少代码：GREEN"]
  p2c["3. 这证明从头到尾的路径是通的"]
  more{"还有没测的行为吗？"}
  p3a["Phase 3: Incremental Loop（逐步循环）<br/>1. RED：写下一个测试，<br/>确认它失败"]
  red{"它失败了吗？"}
  breakIt["临时弄坏它管的那行代码，看它失败，<br/>再改回来；做不到就在提交信息里写明"]
  p3b["2. GREEN：写刚好能通过的最少代码，<br/>一次只过一个测试"]
  gate{"MUST 的几条都满足吗？测试描述的是行为，<br/>不是实现；测试只用公开接口；<br/>代码对这个测试来说是最少的"}
  fixGate["先不提交：把没满足的那条改好，<br/>再跑一次测试"]
  p3c["3. COMMIT：现在就提交这个绿步<br/>（不攒在一起提交）"]
  p3d["4. 不为以后的测试提前写代码<br/>5. 测试只盯看得见的行为"]
  all{"除了开始前就失败的，<br/>所有测试都通过了吗？"}
  green["先不重构：修失败的测试"]
  fixed{"修好了吗？"}
  stuck(["停止：告诉用户<br/>哪些测试还失败"])
  p4a["Phase 4: Refactor（重构）<br/>1. 提取重复的代码"]
  p4b["2. 把模块做深（SOLID）"]
  p4c["3. 每重构一步就跑一次测试"]
  p4d["4. 测试是 RED 时不重构"]
  done(["结束"])
  start --> base
  base --> p1a
  p1a --> p1b
  p1b --> p1c
  p1c --> p1d
  p1d --> ok
  ok -->|"是"| p2a
  ok -->|"否"| change
  change --> p1a
  p2a --> p2b
  p2b --> p2c
  p2c --> more
  more -->|"是"| p3a
  more -->|"否"| all
  p3a --> red
  red -->|"是"| p3b
  red -->|"否，一写就过"| breakIt
  breakIt --> gate
  p3b --> gate
  gate -->|"是"| p3c
  gate -->|"否"| fixGate
  fixGate --> gate
  p3c --> p3d
  p3d --> more
  all -->|"是"| p4a
  all -->|"否"| green
  green --> fixed
  fixed -->|"是"| all
  fixed -->|"否"| stuck
  p4a --> p4b
  p4b --> p4c
  p4c --> p4d
  p4d --> done
```

### Auto TDD（自动模式）

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Auto TDD，或循环继续；<br/>第一次先跑一遍现有的测试"])
  a["Agent A（Implementation，写实现）：写代码或<br/>改进代码（遵守框架惯例，每个文件最多<br/>1000 行，每个方法最多 50 行）"]
  pre{"碰到原来就有的 bug 了吗？"}
  preTask["Anti-stall（防卡住）：马上把它记成一个任务"]
  t1["Agent B，Tier 1 Deterministic（确定性测试）：<br/>用 MockGateway 跑固定场景的测试；每个测试<br/>再写 2-3 个变体，每个只改一个维度"]
  conv{"被测对象有对话吗？<br/>（普通函数或 API 没有）"}
  asked{"Tier 2 要调用真实模型，要花钱：<br/>问过用户了吗？"}
  ask[/"在第一次跑 Tier 2 之前，<br/>问用户一次"/]
  decl{"用户拒绝吗？"}
  skip["跳过 Tier 2，并在报告里说明"]
  t2["Tier 2 Simulated LLM（模拟用户）：由真实的<br/>LLM 扮演用户；至少用 2 个不同的模型；<br/>变体的做法和 Tier 1 相同"]
  t3["Tier 3 Quality Judge（质量评判），由 Agent D 执行：逐轮分析<br/>回答质量、错误检测、多轮连贯性<br/>（没有对话时，按 spec 评输出和错误处理）；<br/>打分 1-10"]
  fail{"有失败吗？"}
  task["每个失败都记成一个要跟踪的任务"]
  dis{"A 和 B 对根因的看法不一致吗？"}
  c["Agent C（Arbitration Judge，仲裁）：读失败的<br/>测试、实现和 spec；优先级：先 spec，<br/>再框架惯例，最后风格；<br/>裁决要引用 spec 的章节"]
  closed["Closed-loop rule（闭环规则）：修代码时，<br/>也要修放过这个 bug 的 spec 和 skill"]
  d["Agent D（Quality Judge，质量评判）：按刚跑完的<br/>Tier 3 出一份质量报告，带分数和具体建议；<br/>完成要有它的签字"]
  toDone(["转到：Auto TDD：完成标准"])
  start --> a
  a --> pre
  pre -->|"是"| preTask
  pre -->|"否"| t1
  preTask --> t1
  t1 --> conv
  conv -->|"有"| asked
  conv -->|"没有"| skip
  asked -->|"还没有"| ask
  asked -->|"问过，用户同意"| t2
  asked -->|"问过，用户拒绝"| skip
  ask --> decl
  decl -->|"是"| skip
  decl -->|"否"| t2
  skip --> t3
  t2 --> t3
  t3 --> fail
  fail -->|"是"| task
  fail -->|"否"| d
  task --> dis
  dis -->|"是"| c
  dis -->|"否"| closed
  c --> closed
  closed --> a
  d --> toDone
```

### Auto TDD：完成标准

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Auto TDD：完成标准"])
  todo{"todo 列表空了吗？"}
  tiers{"跑过的测试层都通过了吗？<br/>（用户拒绝或没有对话时 Tier 2 跳过）"}
  sign{"质量评判 Agent D 签字了吗？"}
  rev[["Contrarian review（反方审查）：运行<br/>spec-review 的 Quick Scan"]]
  gaps{"有 level 5（Critical）或 level 4（Important）<br/>的问题吗？它们算作 CRITICAL<br/>和 HIGH 缺口"}
  newTask["每一个都记成新任务"]
  back(["转到：Auto TDD；循环继续，<br/>没完成就不停"])
  proof["报告给四条标准各写一行证据；<br/>没有证据的一条先去做"]
  done(["结束：完成"])
  start --> todo
  todo -->|"是"| tiers
  todo -->|"否"| back
  tiers -->|"是"| sign
  tiers -->|"否"| back
  sign -->|"是"| rev
  sign -->|"否"| back
  rev --> gaps
  gaps -->|"是"| newTask
  gaps -->|"否"| proof
  proof --> done
  newTask --> back
```

### Auto TDD：自查

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：在 Auto TDD 循环里<br/>每 30 分钟一次"])
  audit["Self-audit（自查）：检查工作做完了没有"]
  isDone{"工作做完了吗？"}
  prog{"上一个间隔里有进展吗？"}
  fix["分析原因并加上纠正任务（agent 可以<br/>给自己的 todo 列表加任务）"]
  keep(["结束：继续做"])
  toDone(["转到：Auto TDD：完成标准"])
  start --> audit
  audit --> isDone
  isDone -->|"是"| toDone
  isDone -->|"否"| prog
  prog -->|"是"| keep
  prog -->|"否"| fix
  fix --> keep
```

### Incremental Commits：逐步提交（两种模式）

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：做了一处有意义的改动<br/>（一个绿步、一次 bug 修复、加了一个测试、<br/>一次重构）"])
  repo{"这里是 git 仓库吗？"}
  noGit(["结束：不提交，在报告里写明"])
  branch{"在默认分支上，而且没有人说过<br/>可以直接提交在这里吗？"}
  newBranch["建一个 TYPE/短名 分支"]
  commit["现在就提交；只提交自己改的文件，<br/>按路径写出来；不要把不相关的改动<br/>攒进一次提交"]
  mode{"哪种模式？"}
  basic["提交信息里写上<br/>通过的测试数"]
  auto["提交信息里写上通过的测试数<br/>和当前的 tier"]
  done(["结束：PR 可以在最后<br/>把所有提交合在一起"])
  start --> repo
  repo -->|"否"| noGit
  repo -->|"是"| branch
  branch -->|"是"| newBranch
  branch -->|"否"| commit
  newBranch --> commit
  commit --> mode
  mode -->|"basic"| basic
  mode -->|"auto"| auto
  basic --> done
  auto --> done
```

### The test-plan：测试计划（两种模式）

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：两种模式都适用"])
  has{"这个 feature 在 docs/features 下<br/>有 test-plan 吗？"}
  noPlan(["结束：没有 test-plan，<br/>跳过这一节"])
  plan["Plan（计划）：每个要测的行为都有一条<br/>TST 用例，用例里写明它的测试"]
  miss{"缺用例吗？"}
  add[["用 spec-write 补上缺的用例"]]
  after["最后一次运行之后，对每条用例<br/>（计划中的 RED 不写）"]
  ran{"这条用例跑过吗？"}
  none["绝不给它写结果"]
  pass{"它的测试全部通过了吗？"}
  w1["spec.py mark 把结果和日期写进用例：<br/>pass DATE"]
  w2["spec.py mark 把结果和日期写进用例：<br/>fail DATE: REASON"]
  commit["结果在最后一起提交，<br/>不跟着每个绿步提交"]
  done(["结束"])
  start --> has
  has -->|"是"| plan
  has -->|"否"| noPlan
  plan --> miss
  miss -->|"是"| add
  miss -->|"否"| after
  add --> after
  after --> ran
  ran -->|"否"| none
  ran -->|"是"| pass
  pass -->|"是"| w1
  pass -->|"否"| w2
  none --> commit
  w1 --> commit
  w2 --> commit
  commit --> done
```

## Testing Decisions

本 skill 没有自动测试或评测集，`skills/auto-tdd/` 下只有 SKILL.md 一个文件。
7bfe010 版曾有 5 个 Given/When/Then 形式的测试场景，合并时被删（ARD-B）。
2026-12-27 用小模型在一次性仓库里试过两种模式，结果见 decision-history 的 [ARD-N](../decision-history/auto-tdd-decision-history.md#ard-n)。

## Out of Scope

一行且不改行为的小改动、纯配置或文档改动、会被丢弃的原型，都不用本 skill（SKILL.md 的 When NOT to Use 一节）。

## Further Notes

需求见 [PRD](../prd/auto-tdd-prd.md)，决策见 [decision-history](../decision-history/auto-tdd-decision-history.md)。
skill-factory 整体的设计见 [parent design](../../../design/skill-factory-design.md)，2026-08-02 的合并表见 [skill-factory 的 ARD-A](../../../decision-history/skill-factory-decision-history.md#ard-a)。
完整的 7bfe010 版（约 350 行）含房贷场景的举一反三示例，可用 `git show 7bfe010` 查看。

## Alternatives Considered

保留 auto-tdd 和 tdd 两个独立 skill：被否决，2026-08-02 合成一个（ARD-A）。
只跑 mock 测试，或一开始就用真实 LLM 跑：被否决，改为三层按序（ARD-G）。
测试全绿就算完成：被否决，改为 Agent-D 签字加 contrarian review 验收（ARD-E、ARD-H）。

## Drawbacks

第二、三层假定被测对象是对话式 LLM agent；普通函数或 API 没有"用户"可扮演，第二层只能跳过（QUES-D）。
四个角色由同一个 LLM 扮演时，仲裁和质量评判的独立性有限，见 QUES-E。
"不完成就不停"没有写时间或花费上限。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| 第二层每次都调真实 LLM，耗费 token 和钱 | 用户原意是 mock 优先、用户同意才真跑（PRD-F）；第一次跑前先问用户一次（ARD-M、QUES-C） |
| 循环不收敛，一直跑下去 | 每 30 分钟自查，没进展就分析原因（ARD-K）；仍没有时间或花费上限 |
| 基本模式的原作者出处丢失 | d98ed8d 删掉过 `source` 字段；2026-12-14 补回出处和原作者的版权声明（QUES-F） |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 要不要恢复"每做一点就提交"（PRD-I）？ | 已定：恢复，每个绿步提交（ARD-K） | cicidi | no |
| QUES-B | 要不要恢复每 30 分钟自查一次（PRD-D）？ | 已定：恢复（ARD-K） | cicidi | no |
| QUES-C | 第二层的真实 LLM 测试，要不要先得到用户同意再跑（PRD-F、PRD-G）？ | 已定：第一次跑前先问用户一次，不同意就跳过并写进报告（ARD-M） | cicidi | no |
| QUES-D | 被测对象不是对话 agent 时，第二、三层怎么做？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：没有对话的被测对象，第二层跳过并写进报告；第三层照跑，按 spec 评输出和错误处理，仍打 1 到 10 分并签字。改了 DSGN-D、DSGN-G 和 `SKILL.md` | cicidi | no |
| QUES-E | 四个角色要不要用真正的子 agent 分别执行？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不用，保持现状：同一个 LLM 依次扮演（ses_0a0d1bce，2026-07-13）；用户要求时才用子 agent。`SKILL.md` 写明了这一点 | cicidi | no |
| QUES-F | 基本模式要不要注明来自 mattpocock/skills？ | 已定：注明：`metadata.source` 和文末的 Upstream notice，MIT 许可要求保留 | cicidi | no |
| QUES-G | 完成标准里的 contrarian review 现在指哪个 skill？ | 已定：`/spec-review` 的 Quick Scan（ARD-L） | cicidi | no |

## Reversibility

所有改动都落在 git 跟踪的 `skills/auto-tdd/SKILL.md`，用 `git revert` 即可撤回。
被删的完整版可从 commit 7bfe010 取回。已安装的副本要更新安装才同步（skill-factory 的 [DSGN-AA](../../../design/skill-factory-design-verify-upgrade.md)）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：按 SKILL.md 写出 auto-tdd 的 design，引用 PRD-A 到 PRD-L |
| — | 2026-11-24 | 按 ARD-K、ARD-L 改写 DSGN-B、G、J；QUES-A、B、G 已答；QUES-C 不动 |
| — | 2026-11-24 | QUES-C 已答（ARD-M） |
| — | 2026-12-13 | 加 DSGN-K：新行为写进 test-plan，跑完测试写结果（spec-driven-development 的 ARD-CY、ARD-CZ） |
| — | 2026-12-13 | 合并表移到 skill-factory 的 ARD-A，这里的指向跟着改 |
| — | 2026-12-14 | QUES-F 已答：补上出处和原作者的版权声明 |
| — | 2026-12-25 | 回退一节：副本靠更新安装同步，不再是重跑 `install.sh`（walter-worker 的 install-and-uninstall） |
| — | 2026-12-25 | 新增 Flow 一节，画出每一步和每个分支；改 skill 先改 spec |
| — | 2026-12-25 | 消除自相矛盾（tracker #94）：第三层由 Agent-D 执行；第二层被跳过不挡完成（ARD-M）；循环出口指向四条完成标准（DSGN-G）。Flow 里第三层只跑一次（Tier 3 那一框），Agent D 那一框是质量报告和签字；SKILL.md 开头的「never stops until all tiers pass」也改指完成标准 |
| — | 2026-12-25 | Flow 补上 5 个「没有写」的分支：计划没批准、质量门没过、还有测试失败、自查时已做完、没有 test-plan。QUES-D、QUES-E 已定；已有答案的 QUES-A、B、C、F、G 标成已定。都是 agent 的选择，不是用户定的 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-27 | DSGN-B、G、J 和 Flow：默认分支上先建分支，开始前先跑测试，一写就过的测试看它失败一次，完成标准逐条写证据（ARD-N） |
| 0.2.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.2.2 | 2026-12-27 | 回退一节：副本怎么同步只留一句，规则引用 skill-factory 的 DSGN-AA（SDD 的 ARD-EF） |
| 0.2.3 | 2026-12-27 | DSGN-H 的各条注明出处 DSGN-B、DSGN-D、DSGN-E、DSGN-F、DSGN-G、DSGN-J；Testing Decisions 的 ARD-N 带上链接（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.3.0 | 2026-12-27 | 订正 DSGN-D：说法和出处、现在的实现对齐 |
| 0.4.0 | 2026-12-28 | DSGN-K 和 Flow：用例的结果用 `spec.py mark` 写（SDD 的 ARD-EM）。按例外做（ARD-ED；这次改动是用户要求的） |
