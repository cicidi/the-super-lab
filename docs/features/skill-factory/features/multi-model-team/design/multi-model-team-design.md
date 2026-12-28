---
feature: multi-model-team
type: design
state: draft
health: stale
owner: cicidi
last_verified: 2026-11-24
---

# multi-model-team — 多模型团队编排

本篇说明 `multi-model-team` 这个 skill 现在怎么工作。
源文件：`skills/multi-model-team/SKILL.md`（commit 56f3e00 创建，93d4a4a 移到现在的位置，内容未改）。
本 skill 已于 2026-12-25 移除（skill-factory 的 ARD-L），下文记的是移除前的样子；没有取代者，下面的未决问题不再处理。

## Problem Statement

一个大任务如果由一个 agent 从头做到尾，拆分、实现、审查都落在同一个模型上。
用户希望 GLM（现为 glm-5.4，ARD-K）只做分析、拆分和审查，DeepSeek v4 Pro 负责实现（PRD-A、PRD-B、PRD-C）。

SKILL.md 的说法是：架构师负责推理和判断，工人负责机械的实现。用户为何这样分工没有明说（decision-history 的 ARD-I）。

## Solution

一个 skill，五个阶段：分析、拆分、分派、审查、整合。
架构师是 opencode 里的主 agent，工人是它派生的子 agent，两者在配置里各配一个模型（PRD-D）。

## User Stories

- 作为开发者，我说"build a full feature"后，架构师先给我一份拆分方案，我批准后工人才开工。
- 作为开发者，任务很小时，我希望它不派工人，直接改。

## Implementation Decisions

两个角色靠 `opencode.json` 的 agent 配置实现。architect 是 primary（主 agent），模型 `zai-coding-plan/glm-5.4`，temperature 0.1（ARD-J、ARD-K）。
worker 是 subagent（子 agent），模型 `deepseek/deepseek-v4-pro`，temperature 0.2。

temperature 是控制输出随机性的参数，越低越稳定。架构师用 opencode 的 Task tool（开子 agent 的工具）分派工人。
SKILL.md 提醒模型 id 因 provider 而异，要用 `opencode models` 核对。

GLM 的 provider 是用户在用的 `zai-coding-plan`，用 `opencode auth login` 登录（ARD-J）。
两个 agent 不随 skill 安装生成；SKILL.md 给出配置块，要用户自己加进 opencode.json（ARD-J）。

## Design

**DSGN-A 检查前提。** 没有配好 architect 和 worker 两个 agent 时，不开工，而是告诉用户并给出配置块（PRD-D）。
这一条写在 When NOT to Use 和测试场景 5 里，Process 各阶段没有单独的步骤。

**DSGN-B 阶段一：分析。** 架构师找出目标和验收标准、子任务间的先后依赖、可以并行的部分（PRD-A）。
子任务数估计为 2 到 5 个，最多 8 个。

拆不出独立的子任务时，架构师自己直接做。分析不清楚时，只问用户一个问题。

**DSGN-C 阶段二：拆分。** 每个子任务写清描述、预期产出（改哪些文件、测试覆盖）、依赖和优先级（PRD-A）。
方案交用户批准后才继续；被否决就按反馈改一次，然后继续。

**DSGN-D 阶段三：分派。** 互不依赖的子任务用 Task tool 并行派给工人（PRD-B）。有依赖的，等前置子任务成功后再派。
每个工人的 prompt 自成一体，包含子任务描述和预期产出、相关文件路径。

prompt 还规定：不许改分配范围以外的文件，做完返回改动摘要和顾虑。

**DSGN-E 工人自我纠错。** 工人报告失败时，用同一个 prompt 重试，最多 3 次（PRD-F）。
第 3 次重试仍失败，就带着失败经过上报架构师（PRD-F：重试 3 次，然后上报）。架构师重新分析后，改写 prompt 再派，或自己接手。

**DSGN-F 阶段四：审查。** 架构师逐个核对产出是否符合描述，检查并行工人之间的冲突（PRD-C）。
然后跑项目的测试，以及 lint 和类型检查。lint 指检查代码风格和常见错误的工具。

小问题架构师自己修；中等问题带具体反馈重派工人一次；大问题上报用户。
3 个以上子任务都有问题时，说明是整体问题，架构师带着新信息回到阶段一。

**DSGN-G 阶段五：整合。** 架构师检查所有改动文件是否一致（import、命名、写法），再跑一次完整测试（PRD-C）。
最后向用户报告：做了什么、哪个工人做的、还有什么顾虑。

**DSGN-H 何时触发。** 任务涉及 3 个以上文件、跨多个关注点、或能拆成可并行的子任务时使用（PRD-E）。
触发语里有描述大任务的说法，也有"use the team""orchestrate this""break this down"等显式说法。

**DSGN-I 质量门。** 必须满足：拆分先批准、工人 prompt 自成一体、工人返回摘要、全量测试、向用户报告（PRD-G）。
建议满足：工人产出合并无冲突、测试覆盖率不降、lint 和类型检查一次通过。

**DSGN-J 存放和部署。** skill 放在本仓库的 `skills/multi-model-team/SKILL.md`，随 `the-super-lab` 这个包装到各 AI 工具（PRD-H）。
2026-07-14 首次部署时，复制到了 opencode 和 Claude Code 的配置目录（ses_0a0d1e98）。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 `skills/multi-model-team/SKILL.md` 和它旁边的方法文件画成（commit 98ae80f）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「不再适用」表示移除前的 `SKILL.md` 没有说这个分支怎么走，skill 已移除，不再补（skill-factory 的 ARD-L）。

### Phase 1 和 Phase 2：Analyze（分析）和 Split（拆分）

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：用户给出一个大任务，<br/>或者 Phase 4 把工作退回来"])
  agents{"Prerequisites：opencode 列出了 architect<br/>和 worker 这两个 agent 吗？"}
  stop(["停止：不开始，把 agent 的<br/>配置块给用户看"])
  p1a["Phase 1：Analyze（由 architect，GLM 5.4 来做）<br/>1. 弄清目标和验收标准"]
  p1b["2. 理清依赖关系：<br/>哪件事必须先做，哪件事后做"]
  p1c["3. 找出可以并行做的工作"]
  p1d["4. 估计子任务的数量<br/>（最好 2 到 5 个，最多 8 个）"]
  unclear{"分析的结果不清楚吗？"}
  askQ[/"问用户一个澄清问题"/]
  decomp{"这个任务能拆成<br/>互相独立的子任务吗？"}
  single{"拆出来只有一个很小的子任务吗？"}
  direct(["结束：退回到由 architect 直接实现"])
  p2a["Phase 2：Split：architect 写出任务拆分；<br/>每个子任务写明：描述、预期产出、<br/>依赖、优先级"]
  p2b[/"把拆分方案给用户批准；<br/>批准之前不往下走"/]
  ok{"批准了吗？"}
  iter["按用户的意见改一次，<br/>然后往下走"]
  toDispatch(["转到：Phase 3：Dispatch"])
  start --> agents
  agents -->|"否"| stop
  agents -->|"是"| p1a
  p1a --> p1b
  p1b --> p1c
  p1c --> p1d
  p1d --> unclear
  unclear -->|"是"| askQ
  unclear -->|"否"| decomp
  askQ --> decomp
  decomp -->|"否"| direct
  decomp -->|"是"| single
  single -->|"是"| direct
  single -->|"否"| p2a
  p2a --> p2b
  p2b --> ok
  ok -->|"是"| toDispatch
  ok -->|"否，被拒绝"| iter
  iter --> toDispatch
```

### Phase 3：Dispatch（派发）

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Phase 3：Dispatch"])
  take["取一个还没有派发的子任务"]
  dep{"它依赖别的子任务吗？"}
  pre{"它依赖的子任务<br/>都成功完成了吗？"}
  wait["先不派发它"]
  prompt["写给 worker 的 prompt：准确的子任务描述<br/>和预期产出；文件路径和背景；只在分配的<br/>范围内做；交回改动摘要和顾虑"]
  disp[["architect 用 Task 工具派发一个 worker<br/>（DeepSeek v4 Pro）；互相独立的<br/>子任务并行运行"]]
  fail{"worker 报告失败了吗？"}
  third{"3 次重试都失败了吗？"}
  retry["worker 用同一个 prompt 重试<br/>（最多 3 次）"]
  esc["带着失败的情况<br/>上报给 architect"]
  re["architect 重新分析这个子任务"]
  how{"重写 prompt，<br/>还是自己接手这个子任务？"}
  rew["architect 重写 prompt"]
  abs["architect 把这个子任务<br/>接过来自己做"]
  all{"所有子任务都完成了吗？"}
  toReview(["转到：Phase 4：Review"])
  open(["不再适用：这个 skill 已移除，<br/>移除前没有定下这一步"])
  start --> take
  take --> dep
  dep -->|"否"| prompt
  dep -->|"是"| pre
  pre -->|"是"| prompt
  pre -->|"否"| wait
  wait --> take
  prompt --> disp
  disp --> fail
  fail -->|"否"| all
  fail -->|"是"| third
  third -->|"否"| retry
  third -->|"是"| esc
  retry --> fail
  esc --> re
  re --> how
  how -->|"重写"| rew
  how -->|"接手"| abs
  rew --> open
  abs --> all
  all -->|"否"| take
  all -->|"是"| toReview
```

### Phase 4：Review（审查）

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Phase 4：Review"])
  r1["architect（GLM 5.4）审查所有 worker 的产出：<br/>1. 核对每个子任务的产出<br/>和预期的描述一致"]
  r2["2. 检查并行的 worker 之间<br/>有没有集成冲突"]
  r3[["3. 运行项目的测试套件"]]
  r4[["4. 运行项目的 lint 和<br/>typecheck 命令"]]
  sys{"系统性问题：有 3 个或更多<br/>子任务出问题吗？"}
  back(["转到：Phase 1 和 Phase 2：Analyze 和 Split；<br/>带着更新后的背景<br/>从 Phase 1 重新分析"])
  issue{"还有没处理的问题吗？"}
  sev{"这个问题有多大？"}
  minor["architect 直接修掉"]
  mod["带着具体的意见重新派发 worker<br/>（重试一次）"]
  major["带着发现的问题上报给用户"]
  open(["不再适用：这个 skill 已移除，<br/>移除前没有定下这一步"])
  toInt(["转到：Phase 5：Integrate"])
  start --> r1
  r1 --> r2
  r2 --> r3
  r3 --> r4
  r4 --> sys
  sys -->|"是"| back
  sys -->|"否"| issue
  issue -->|"是"| sev
  issue -->|"否"| toInt
  sev -->|"小"| minor
  sev -->|"中等"| mod
  sev -->|"大"| major
  minor --> issue
  mod --> issue
  major --> open
```

### Phase 5：Integrate（集成）

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Phase 5：Integrate"])
  i1["1. 核对所有改过的文件互相一致<br/>（import、命名、写法）"]
  i2[["2. 最后再完整运行<br/>一次测试套件"]]
  gate{"MUST 门槛都满足了吗？派发前拆分已获批准；<br/>worker 的 prompt 自成一体并写明预期产出；<br/>每个 worker 都交回了摘要；<br/>所有 worker 做完后运行了完整测试套件"}
  blocked(["停止：有一条 MUST 门槛没有通过，不能完成"])
  i3(["结束：3. 向用户报告：做了什么，<br/>由哪个 worker 做的，还有哪些顾虑"])
  start --> i1
  i1 --> i2
  i2 --> gate
  gate -->|"是"| i3
  gate -->|"否"| blocked
```

## Testing Decisions

SKILL.md 有 5 个文字测试场景：完整功能、单个小修、工人失败自我纠错、并行冲突、缺少模型配置。
没有自动测试或评测集，`skills/multi-model-team/` 下只有 SKILL.md 一个文件。

opencode.db 和 Claude 会话记录里，只找到创建它的那次会话，没有找到实际调用记录。

## Out of Scope

哪些任务不用本 skill，见 PRD 的 [REF-QCH](../prd/multi-model-team-prd.md#ref-qch)；没配好两个模型时也不用（DSGN-A）。

## Further Notes

需求见 [PRD](../prd/multi-model-team-prd.md)，决策见 [decision-history](../decision-history/multi-model-team-decision-history.md)。

SKILL.md 的 Sources 说：阶段一、二参考 subagent-driven-development，阶段四参考 verification-before-completion。
skill-factory 整体设计见 [parent design](../../../design/skill-factory-design.md)。

## Alternatives Considered

失败时由架构师重派、退回单 agent、或直接上报用户：用户没选，改为工人自己重试 3 次（ARD-E）。
所有任务默认走团队流程：用户没选，只在大任务时触发（ARD-G）。

并入别的 skill：2026-08-02 合并时被否决，保持独立（ARD-A）。

## Drawbacks

SKILL.md 只写了 opencode 的配置方法；它也被装进 Claude Code，但在那里怎么用没有说，见 QUES-D。
模型名写死在 description 和配置示例里，模型换代就要改 skill。

阶段三说工人用"同一个 prompt"重试，测试场景 3 却说"逐步调整做法"重试，两处不一致，见 QUES-E。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| 并行的工人改到同一个文件，互相冲突 | 按依赖错开分派；阶段四审查和测试会发现冲突（DSGN-D、DSGN-F） |
| 本机没配 architect 和 worker，skill 跑不起来 | 本机 opencode.json 目前没有这两个 agent；SKILL.md 要求先报告缺失配置（DSGN-A） |
| 重试、重派、回到阶段一层层叠加，花费失控 | 工人重试上限 3 次，重派一次；但没有总花费或总时长上限 |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 触发语要不要只留用户选的大任务一类（PRD-E）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不再适用：这个 skill 已移除（skill-factory 的 ARD-L）。原来的记录：SKILL.md 还列了"use the team"等显式说法 | cicidi | no |
| QUES-B | 失败处理只要工人重试（PRD-F），还是保留重派、接手、上报用户等多级后备？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不再适用：这个 skill 已移除（skill-factory 的 ARD-L）。原来的记录：SKILL.md 全都写了（ARD-E） | cicidi | no |
| QUES-C | 配置示例要不要改成用户实际用的 `zai-coding-plan/glm-5.2`？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不再适用：这个 skill 已移除（skill-factory 的 ARD-L）。原来的记录：已改为 `zai-coding-plan/glm-5.2`（ARD-J） | cicidi | no |
| QUES-D | 在 Claude Code 里怎么用这个 skill？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不再适用：这个 skill 已移除（skill-factory 的 ARD-L）。原来的记录：SKILL.md 只写了 opencode | cicidi | no |
| QUES-E | 工人重试时用同一个 prompt，还是调整做法？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不再适用：这个 skill 已移除（skill-factory 的 ARD-L）。原来的记录：阶段三和测试场景 3 说法不一致 | cicidi | no |
| QUES-F | 拆分后先让用户批准，是否符合用户意图？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不再适用：这个 skill 已移除（skill-factory 的 ARD-L）。原来的记录：agent 写入，用户没有逐条确认（ARD-C） | cicidi | no |
| QUES-G | 用什么可量化的指标判断这个 skill 好用？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不再适用：这个 skill 已移除（skill-factory 的 ARD-L）。原来的记录：UNKNOWN，也没有实际调用记录 | cicidi | no |
| QUES-H | 架构师模型要不要换成 glm-5.3 或 glm-5.4？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不再适用：这个 skill 已移除（skill-factory 的 ARD-L）。原来的记录：2026-11-24 的 `opencode models` 在 zai-coding-plan 下只列出 5.3、5.4，没有 5.2。已答：换成 glm-5.4，测试请求通过（ARD-K） | cicidi | no |
| QUES-I | 拆分被否决、改过一次后，还要不要再批准（tracker #94）？`skills/multi-model-team/SKILL.md:115` "Do not proceed until approved"；`:117` 到 `:118` "iterate once with their feedback, then proceed" | 已定（agent 按用户 2026-12-25「别再问我了」定）：不再适用：这个 skill 已移除（skill-factory 的 ARD-L）。原来的记录：未定，SKILL.md 不改。这道闸由 agent 写入，用户没有逐条确认（ARD-C，另见 QUES-F）。按 `:117`：改一次就分派，第二版不经批准；按 `:115`：一直改到用户批准才分派 | cicidi | no |

## Reversibility

所有改动都落在 git 跟踪的 `skills/multi-model-team/SKILL.md`，用 `git revert` 即可撤回。
已安装的副本要更新安装才同步（skill-factory 的 [DSGN-AA](../../../design/skill-factory-design-verify-upgrade.md)）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：按 SKILL.md 写出 multi-model-team 的 design，引用 PRD-A 到 PRD-H |
| — | 2026-11-24 | 按 ARD-J 改写 provider 和 agent 配置说明，QUES-C 已答，新增 QUES-H |
| — | 2026-11-24 | 按 ARD-K 改为 glm-5.4，QUES-H 已答 |
| — | 2026-12-25 | 回退一节：副本靠更新安装同步，不再是重跑 `install.sh`（walter-worker 的 install-and-uninstall） |
| — | 2026-12-25 | 新增 Flow 一节，画出每一步和每个分支；改 skill 先改 spec |
| — | 2026-12-25 | 消除自相矛盾（tracker #94）：3 次重试都失败才上报（PRD-F）。重试用不用同一个 prompt 仍是 QUES-E；拆分被否决后要不要再批准没有改，新增 QUES-I |
| — | 2026-12-25 | 写明 skill 已移除（skill-factory 的 ARD-L）；health 改为 stale |
| — | 2026-12-25 | QUES-A 到 QUES-I 都写成不再适用：skill 已移除（skill-factory 的 ARD-L）；Flow 里两个「没有写」的出口改为不再适用。这是 agent 的选择，不是用户逐条定的 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.1.2 | 2026-12-27 | 回退一节：副本怎么同步只留一句，规则引用 skill-factory 的 DSGN-AA（SDD 的 ARD-EF） |
| 0.1.3 | 2026-12-27 | Out of Scope：哪些任务不用本 skill 不再抄一遍，改成引用 PRD 的 [REF-QCH](../prd/multi-model-team-prd.md#ref-qch) 和 DSGN-A（SDD 的 ARD-EF） |
