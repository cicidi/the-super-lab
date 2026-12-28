---
feature: devil-advocate
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-26
---

# devil-advocate — 让反方、正方、裁判辩一个结论

本篇是 `devil-advocate` 这个 skill 的权威 spec。源文件是 `skills/devil-advocate/SKILL.md`；两边不一致时以本篇为准，先改本篇，再改 `SKILL.md`。
需求见 [PRD](../prd/devil-advocate-prd.md)，决策见 [decision-history](../decision-history/devil-advocate-decision-history.md)。

## Problem Statement

写出一个结论的 agent 很难反对自己。让它自查，它多半会找理由证明自己是对的。
只有人挑错也不够：没有人替原来的做法辩护，不成立的反对意见也会被照单全收。

## Solution

三个新的 agent 各演一个角色。反方攻击，正方逐条回答，裁判按证据裁决。没有定论的进下一轮，最多五轮，最后投票（DSGN-C）。

## User Stories

见 [PRD](../prd/devil-advocate-prd.md) 的 `## User Stories` 一节。

## Implementation Decisions

没有脚本，全靠 agent 读 `SKILL.md` 执行。主 agent 数轮次、传递未决的问题、写文件；每一轮的三个 agent 都是新派的，不带上一轮的记忆，这样状态清楚，也好查错（旧决策 0116）。
用户要求辩论就要辩，主 agent 觉得答案很明显也不能自己代劳（ARD-C）。

## Design

**DSGN-A 契约。**

| 项 | 内容 |
|---|---|
| 什么时候用 | 用户要求唱反调、devil's advocate、杠精，或要挑战一个计划、推荐或调查结论（PRD-B） |
| 输入 | 一份文档，或对话里的一个结论，连同它引用的证据。对话里的结论只按用户说的话来审；仓库里同题的文档是证据，不是对象（ARD-C） |
| 产出 | 两个文件：辩论全文和报告（PRD-F）；在对话里给出结论和最重要的几条 |
| 不能做的事 | 改被审的对象、改代码、替用户决定接受哪些意见（PRD-G） |

**DSGN-B 三个角色（PRD-A、PRD-C、PRD-D）。**
反方从假设、完整、可行、风险、别的做法五个方面攻击，每条写主张、证据、影响（high、medium、low）。对象是调查结论时，还要问证据支不支持结论，有没有别的解释。
正方对每一条写 ACCEPT 或 REFUTE；反驳要有证据。真有道理的必须接受，这算一个发现，不算输。
裁判每条裁决一次：反方成立、正方成立，或暂缓。只有两边证据真的相当时才能暂缓。没有具体证据的主张直接驳回。
暂缓时裁判还要写要什么证据才能定，以及这个证据手边查不查得到。查不到的记为没有定论，不进下一轮（ARD-C）。

**DSGN-C 轮次（PRD-E、PRD-H）。** 第一轮审整个对象，后面几轮只辩暂缓的问题。
影响是 low 的不交给正方，直接列进报告。反方拿不出 high 或 medium 的意见时，不再往下辩；后面几轮里，反方不再坚持的暂缓问题算正方成立。
没有暂缓的问题了就结束；第五轮后还有，就投票：派三个新的 agent，每个对所有未决的问题投 CON、PRO 或 ABSTAIN，并各写一句理由。得票多的一边算赢；平手写「没有定论」。

**DSGN-D 输出放哪里（PRD-F）。** 所属 feature 的 `raw/review/` 下，两个文件：
`YYYY-MM-DD-devil-advocate-<topic>-discussion.md` 是全文：每个 agent 把自己的原话追加进去，下一个 agent 从这里读，主 agent 不转述。`YYYY-MM-DD-devil-advocate-<topic>.md` 是报告，用用户的语言写。交回时两个文件都写绝对路径。
找不到所属 feature 时写到 `docs/state/review/`。写之前先用 `git check-ignore` 确认路径被忽略；没被忽略时，把它加进 `git rev-parse --git-path info/exclude` 打印出的文件，并在交回时说明。不在 git 仓库里就不用查。同名文件已经存在时，在 topic 后加 `-2`、`-3`，因为以前的辩论不在 git 里，覆盖掉就没了。

**DSGN-E 报告的结论。** 三选一：站得住（没有反对意见成立）；改了才站得住（有意见成立，但主要主张还在）；站不住（有成立的意见推翻了主要主张）。
结论由最后一轮的裁判给出。这个裁判会拿到前面各轮的全部裁决，那些裁决仍然有效。投过票的，由主 agent 按票数更新结论，并写明依据哪几条。

**DSGN-F 出错时。** 每个 agent 回来后，主 agent 先看全文里有没有它那一节；没有就把它的原话逐字补进去，再派下一个。某个 agent 的输出缺了证据或漏答，重派一次；还是不行，就在全文里写明缺什么，那一条记为没有定论。
不能派子 agent 时，由主 agent 依次演三个角色，并在报告最上面写明「没有独立的 agent，可信度较低」。

**DSGN-G 证据和保密（PRD-I）。** 三个角色都可以查文件、git 历史和公开网络。发到外网的查询不带内部信息。
离线开关打开时，三个角色只查文件和 git 历史，报告里写明没有上网查（skill-factory 的 [DSGN-BU](../../../design/skill-factory-design.md)）。

**DSGN-H 记下谁反驳谁（PRD-J）。** 对象是文件，并且环境变量 `CLAUDE_CODE_SESSION_ID` 有值时，Step 1 最后跑一次 walter-worker 的命令 `ww session relate "$CLAUDE_CODE_SESSION_ID" --against-writer <文件的绝对路径>`。最后写这个文件的是哪个 session，由命令从数据库里查，agent 不猜；查不到，或者就是自己写的，它什么都不记。没有 `ww`、版本太旧或命令失败时直接往下走，不重试，也不告诉用户（[ARD-D](../decision-history/devil-advocate-decision-history.md#ard-d)）。三个角色是同一个 session 里的子 agent，不算 session，所以它们之间不记。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。要改流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话。步骤编号和 `SKILL.md` 里的一致。

### 主流程

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：skill 被调用"])
  s1["Step 1：准备<br/>（图在「Step 1：准备」）"]
  ready{"有对象可以审吗？"}
  stop(["结束：交回「缺少对象」<br/>和找过哪些地方"])
  off{"用户打开了离线开关吗？"}
  local["告诉每个 agent：只查文件和<br/>git 历史；报告里写明没有上网查"]
  s2["Step 2：辩一轮<br/>（图在「Step 2：一轮辩论」）"]
  left{"还有暂缓的问题吗？"}
  five{"已经第五轮了吗？"}
  s3["Step 3：投票。派三个新的 agent，<br/>每个对所有未决的问题投票；<br/>多数算赢，平手写「没有定论」"]
  s4["Step 4：先核对全文里每一轮三方都在，<br/>缺的补上；再写报告；在对话里给出结论、<br/>最重要的几条和文件路径"]
  done(["结束：不改被审的对象，<br/>由用户决定接受哪些意见"])
  start --> s1
  s1 --> ready
  ready -->|"否"| stop
  ready -->|"是"| off
  off -->|"是"| local
  off -->|"否"| s2
  local --> s2
  s2 --> left
  left -->|"否"| s4
  left -->|"是"| five
  five -->|"否：下一轮<br/>只辩暂缓的"| s2
  five -->|"是"| s3
  s3 --> s4
  s4 --> done
```

### Step 1：准备

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Step 1：准备"])
  look["找出要审的对象：用户点名的，<br/>或对话里最近的那个结论"]
  clear{"对象清楚吗？"}
  unatt{"你是无人值守吗？"}
  ask[/"问一个问题：<br/>要审哪一个？"/]
  answer{"现在清楚了吗？"}
  none(["回到主流程：没有对象"])
  file{"对象是一个文件吗？"}
  read["从头到尾读完，<br/>连同它引用的证据"]
  write["把用户说的结论写成编了号的主张，<br/>不加别的，放在全文的最上面；<br/>读它引用的证据"]
  path["选输出位置：所属 feature 的 raw/review/；<br/>没有 feature 就用 docs/state/review/"]
  ignored{"路径被 git 忽略了吗？<br/>（不在 git 仓库里算是）"}
  exclude["加进 git 的 info/exclude，<br/>交回时说明"]
  open["建好全文文件；告诉用户要审什么、<br/>最多五轮、写到哪里；不等确认就开始"]
  relate["对象是文件时跑一次 ww session relate，<br/>记下谁反驳谁；失败也往下走（DSGN-H）"]
  back(["回到主流程：有对象"])
  start --> look
  look --> clear
  clear -->|"否"| unatt
  clear -->|"是"| file
  unatt -->|"是"| none
  unatt -->|"否"| ask
  ask --> answer
  answer -->|"否"| none
  answer -->|"是"| file
  file -->|"是"| read
  file -->|"否"| write
  read --> path
  write --> path
  path --> ignored
  ignored -->|"否"| exclude
  ignored -->|"是"| open
  exclude --> open
  open --> relate
  relate --> back
```

### Step 2：一轮辩论

每个 agent 把自己的原话追加到全文，下一个从全文里读。每派出一个 agent，都先看它的输出全不全、写进去没有：缺了就重派一次，还缺就在全文里写明，那一条记为没有定论。不能派子 agent 时，主 agent 依次演三个角色，并在报告最上面写明。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Step 2：一轮辩论"])
  con["反方（新的 agent）：第一轮攻击整个对象，<br/>后面只攻击暂缓的问题；<br/>每条写主张、证据、影响"]
  low["影响是 low 的只列进报告，<br/>不辩论"]
  any{"有 high 或 medium 的<br/>意见吗？"}
  pro["正方（新的 agent）：每一条写<br/>ACCEPT，或拿证据 REFUTE"]
  judge["裁判（新的 agent）：拿到前面各轮的裁决，<br/>对每一条按证据裁决"]
  rule{"怎么裁？"}
  conwin["反方成立：<br/>记为一个发现"]
  prowin["正方成立：<br/>意见不算数"]
  within{"两边证据相当：要定它的证据<br/>手边查得到吗？"}
  defer["暂缓：<br/>留给下一轮或投票"]
  open["记为没有定论，<br/>写明要什么才能定"]
  append["核对三方的原话<br/>都在全文里，缺的补上"]
  back(["回到主流程：看还有没有<br/>暂缓的问题"])
  start --> con
  con --> low
  low --> any
  any -->|"没有：剩下的暂缓问题<br/>算正方成立"| append
  any -->|"有"| pro
  pro --> judge
  judge --> rule
  rule -->|"有实证，<br/>正方驳不倒"| conwin
  rule -->|"正方证据更强，<br/>或意见没有证据"| prowin
  rule -->|"证据相当"| within
  within -->|"查得到"| defer
  within -->|"查不到"| open
  open --> append
  conwin --> append
  prowin --> append
  defer --> append
  append --> back
```

## Testing Decisions

- `python3 tools/check_skills.py skills/devil-advocate`：格式、`Spec:` 一行和 Flow 一节。
- 2026-12-27 用小模型在一次性仓库里测过（ARD-C）。多于一轮的辩论和投票还没有测到。
- 2026-12-27 用两个真实的 session 测过 DSGN-H：一个写方案，另一个用本 skill 反驳它，walter-worker 的数据库里存下了一条对抗关系。
- 辩论的质量靠人看。每次改动辩论规则后，拿一个真实的结论跑一次，看报告里的每条意见有没有证据、回答和裁决。

## Out of Scope

见 [PRD](../prd/devil-advocate-prd.md#out-of-scope) 的 `## Out of Scope` 一节。

## Further Notes

原版全文：`git show 60864247^:ai-coworker-skills/devil-advocate/SKILL.md`。

## Alternatives Considered

让 agent 带着记忆跨轮辩论：否决，状态容易跑偏，不好查错（旧决策 0116）。只写一份报告：否决，全文和摘要的读者不同（旧决策 0118）。只改 spec-review 不恢复：用户选了单独的 skill（ARD-A）。

## Drawbacks

贵：一轮要派三个 agent，一次辩论最多十八个。三个角色通常是同一个模型，可能有同样的盲点。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| 反方为了反对而反对 | 没有证据的主张由裁判驳回；影响小的不辩 |
| 正方死不认错 | 真有道理的必须 ACCEPT，这算发现不算输 |
| 裁判什么都暂缓 | 只有证据真的相当才能暂缓；五轮后投票 |
| 和 spec-review 抢触发词 | spec-review 去掉了这几个词（ARD-A） |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 有别的模型可用时，要不要让反方用不同的模型？ | 没有定。原来的 contrarian-review 要求其中一个审查者换模型，本 skill 的原版没有这个要求 | cicidi | no |

## Reversibility

用 `git revert` 撤回本篇、`SKILL.md` 和 spec-review 的触发词。已安装的副本要更新安装才同步（skill-factory 的 [DSGN-AA](../../../design/skill-factory-design-verify-upgrade.md)）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-12-26 | 初版 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-27 | DSGN-A、DSGN-B、DSGN-D、DSGN-F 和两张图：各 agent 自己写全文、对象只是用户说的话、没有证据能定的不再辩（ARD-C） |
| 0.2.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.3.0 | 2026-12-27 | 新增 DSGN-H，Step 1 的图加一步：记下哪个 session 反驳哪个 session（ARD-D） |
| 0.3.1 | 2026-12-27 | 回退一节：副本怎么同步只留一句，规则引用 skill-factory 的 DSGN-AA（SDD 的 ARD-EF） |
| 0.3.2 | 2026-12-27 | Solution 里的「最多五轮」注明出处 DSGN-C（SDD 的 ARD-EF） |
| 0.3.3 | 2026-12-27 | Out of Scope 里的编号带上链接或锚点 |
| 0.4.0 | 2026-12-27 | DSGN-G 和图：离线开关（skill-factory ARD-T） |
