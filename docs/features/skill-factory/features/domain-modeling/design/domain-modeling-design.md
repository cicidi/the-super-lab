---
feature: domain-modeling
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-27
---

# domain-modeling — 领域模型与术语表

本篇说明 `domain-modeling` 这个 skill 现在怎么工作。
源文件：`import-skills/domain-modeling/` 下的 SKILL.md、CONTEXT-FORMAT.md、ADR-FORMAT.md。
这个 skill 由 commit f6255af 导入，93d4a4a 移动过位置，2026-12-14 又移到 `import-skills/`（skill-factory 的 ARD-G）。原版正文没有改写，2026-12-25 加了几句本仓库自己的规则。

## Problem Statement

设计讨论里，同一个词常被用来指不同的意思，例如 account 可能指客户，也可能指登录用户（SKILL.md 的例子）。
决定做了，几个月后没人记得为什么。
wayfinder 定方向时，需要一个能追问并记录的访谈步骤（PRD-A）。

## Solution

一个主动的 skill：讨论中追问术语，当场写进 `CONTEXT.md`；只在三个条件都满足时提议写 ADR（PRD-C）。
它很少单独使用，通常由 wayfinder 或 research 的访谈方法调起（原来是 grill-with-docs，PRD-D）。

## User Stories

- 作为开发者，我说出一个含糊的词时，agent 提出一个更准的叫法让我选。
- 作为开发者，我描述的规则和代码不一致时，agent 指出来，问哪个对。
- 作为后来的读者，我在 `CONTEXT.md` 里查到术语，在 ADR 里查到关键决定的原因。

## Implementation Decisions

全部行为写在 SKILL.md 里，没有脚本。
两个模板文件放在同一目录，SKILL.md 用相对链接引用它们（PRD-E）。
原版正文没有改写；本仓库改了 frontmatter，并在 `SKILL.md` 里加了几句自己的规则（PRD-C，decision-history 的 ARD-B）。原仓库后来的改动只采用了两条（ARD-E）。

## Design

**DSGN-A 主动，不是只读。** 本 skill 用于改动领域模型的时候：挑战术语、编边界场景、当场写下结论。
只是读 `CONTEXT.md` 取词汇，不需要调用它（PRD-C）。

**DSGN-B 文件结构。** context（上下文）指一块有自己术语的业务领域。大多数仓库只有一个。
只有一个 context 时，根目录放一个 `CONTEXT.md`，决策放 `docs/adr/`（PRD-C）。
根目录有 `CONTEXT-MAP.md` 时表示有多个 context，它列出每个 context 的位置和相互关系。
文件到用的时候才创建：第一个术语定下来才建 `CONTEXT.md`，需要写第一个 ADR 时才建 `docs/adr/`。

**DSGN-C 对照术语表挑战。** 用户用的词和 `CONTEXT.md` 的定义冲突时，立刻指出，问到底是哪个意思（PRD-C）。
用户回答之前，不改原来的定义，也不加建立在新意思上的术语：说法不同是一个要问的问题，不是已经定下来的答案。

**DSGN-D 收紧含糊的词。** 用户用了含糊或一词多义的说法时，提出一个精确的标准叫法（PRD-C）。

**DSGN-K 泛词带上归属。** 「状态」「事件」「动作」「类型」这类泛词，在同一个 context 里会有两个意思时，前面加上它所属的概念，例如写 Message Action，不写 Action。不同 context 之间不用加（ARD-E）。

**DSGN-E 用具体场景压测。** 讨论概念之间的关系时，agent 自己编边界场景，逼用户说清边界在哪里（PRD-C）。

**DSGN-F 与代码对照。** 用户说某件事怎么运作时，查代码是否一致；不一致就当面指出（PRD-C）。一致时不用说什么，会话继续。

**DSGN-G 当场更新 CONTEXT.md。** 术语一定下来就写，不攒着批量写（PRD-C）。
格式按 CONTEXT-FORMAT.md：每个术语一到两句定义，写它是什么；同义词列在 `_Avoid_` 下（PRD-E）。定义里提到另一个术语时，把它加粗（ARD-E）。
只收本项目特有的概念，不收超时、错误类型这类通用编程概念；文件里不放实现细节。

**DSGN-H ADR 少而精。** 三条同时成立才提议写 ADR（PRD-C）。
三条是：难以撤回；后来的人不知道背景会觉得意外；确实在几个方案之间做了取舍。
格式按 ADR-FORMAT.md：一段话即可；编号取 `docs/adr/` 里的最大编号加一，文件名形如 `0001-slug.md`（PRD-E）。
用户不接受提议时不写；决定没有变，这次会话里就不再提。
SDD 仓库（有 `docs/features/spec-driven-development/`）里不建 `docs/adr/`，交给 spec-write 写进 feature 的 decision-history（QUES-A）。

**DSGN-I 出处与部署。** frontmatter 的 `source_author: mattpocock` 和 `source_url` 指向原文（PRD-B）。
`compatibility: claude-code,opencode` 表示两种工具都能用；在 Claude Code 里它属于 `mattpocock-skills` 这个包（PRD-F）。

**DSGN-J 谁来调用。** wayfinder 的 interview 接口默认是 research 的访谈方法加 domain-modeling，安装时可换掉（PRD-A、PRD-D）。
wayfinder 在定目的地和处理 grilling 类 brief 时调用它。
原来的 grill-with-docs 正文只有一句：用 domain-modeling 跑一次 grilling。这句现在在 `skills/research/INTERVIEW.md`。
用户也可以直接输入 `/domain-modeling`，例如 2026-10-09 在另一个项目里用过一次（会话 26017f7a）。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 `import-skills/domain-modeling/SKILL.md` 和它旁边的方法文件画成（commit 98ae80f）。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

### 用哪些 context 文件

按 `SKILL.md`（File structure）和 `CONTEXT-FORMAT.md`（Single vs multi-context repos）画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：做设计时用到这个 skill"])
  map{"仓库根目录下有<br/>CONTEXT-MAP.md 吗？"}
  multi["仓库有多个 context：读这张 map，<br/>找到每个 context 放在哪里"]
  clear{"当前话题属于哪个 context，<br/>清楚吗？"}
  infer["用你推断出的那个 context"]
  ask[/"问用户是哪个 context"/]
  root{"根目录下有 CONTEXT.md 吗？"}
  single["只有一个 context：用根目录的 CONTEXT.md"]
  lazy["还没有文件：等第一个术语定下来时，<br/>再创建根目录的 CONTEXT.md"]
  session(["转到：During the session（会话进行中）"])
  start --> map
  map -->|"是"| multi
  map -->|"否"| root
  multi --> clear
  clear -->|"是"| infer
  clear -->|"否"| ask
  infer --> session
  ask --> session
  root -->|"是"| single
  root -->|"否"| lazy
  single --> session
  lazy --> session
```

### During the session：会话进行中

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：During the session（会话进行中）"])
  what{"对话里发生了什么？"}
  callOut[/"马上指出来：术语表把这个词定义为 X，<br/>你说的好像是 Y；<br/>到底是哪个？<br/>回答之前不改 CONTEXT.md"/]
  propose[/"提出一个准确的标准术语：<br/>你指的是这个还是那个？"/]
  qualify["加上它所属的概念：<br/>写 Message Action，不写 Action；<br/>不同 context 之间不用加"]
  scenario["用具体场景做压力测试：编出能探到<br/>边界情况的场景，逼出概念之间<br/>准确的界线"]
  check["核对代码是不是一致"]
  contra{"有矛盾吗？"}
  surface[/"把它摆出来：代码做的是 X，<br/>你说的是 Y；哪个对？"/]
  toContext(["转到：Update CONTEXT.md inline<br/>（当场更新 CONTEXT.md）"])
  toAdr(["转到：Offer ADRs sparingly（少量提议 ADR）"])
  on(["结束：会话继续"])
  start --> what
  what -->|"用户用的术语和 CONTEXT.md<br/>里的说法冲突"| callOut
  what -->|"用户用了含糊<br/>或一词多义的术语"| propose
  what -->|"一个泛词在同一个 context 里<br/>会有两个意思"| qualify
  what -->|"正在讨论领域里<br/>各概念的关系"| scenario
  what -->|"用户说明某件事<br/>是怎么运作的"| check
  what -->|"一个术语定下来了"| toContext
  what -->|"做出了一个决定"| toAdr
  callOut --> on
  propose --> on
  qualify --> on
  scenario --> on
  check --> contra
  contra -->|"是"| surface
  contra -->|"否：不用说什么"| on
  surface --> on
```

### Update CONTEXT.md inline：当场更新 CONTEXT.md

按 `SKILL.md` 和 `CONTEXT-FORMAT.md` 里的规则画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：一个术语定下来了"])
  kind{"它是实现细节、spec、<br/>草稿笔记或<br/>实现上的决定吗？"}
  out(["停止：不要写进 CONTEXT.md；<br/>它只是术语表，不放别的"])
  own{"这个概念是这个 context 特有的，<br/>还是通用的编程概念？"}
  skip(["停止：通用的编程概念<br/>不属于 CONTEXT.md"])
  exists{"CONTEXT.md 存在吗？"}
  create["现在就创建，写进第一个术语"]
  write["当场更新 CONTEXT.md，不要攒着：<br/>写下术语和一两句定义，<br/>说明它是什么；<br/>定义里提到的别的术语加粗"]
  many{"同一个概念<br/>有多个词吗？"}
  avoid["选最好的一个，<br/>其余的列在 Avoid 下面"]
  cluster{"术语自然地分成几组了吗？"}
  group["把术语分到各个小标题下面"]
  flat["平铺成一个列表就可以"]
  done(["结束：回到 During the session"])
  start --> kind
  kind -->|"是"| out
  kind -->|"否"| own
  own -->|"通用的"| skip
  own -->|"这个 context 特有的"| exists
  exists -->|"否"| create
  exists -->|"是"| write
  create --> write
  write --> many
  many -->|"是"| avoid
  many -->|"否"| cluster
  avoid --> cluster
  cluster -->|"是"| group
  cluster -->|"否"| flat
  group --> done
  flat --> done
```

### Offer ADRs sparingly：少量提议 ADR

按 `SKILL.md` 和 `ADR-FORMAT.md` 画成。

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：做出了一个决定"])
  hard{"1. 难以撤回：以后改主意的<br/>代价大吗？"}
  surprise{"2. 不知道背景会觉得意外：以后的读者<br/>会奇怪为什么这样做吗？"}
  trade{"3. 是真实取舍的结果：<br/>当时确实有别的方案吗？"}
  skip(["停止：不写 ADR"])
  offer[/"提议创建一份 ADR"/]
  taken{"用户接受这个提议吗？"}
  declined(["停止：不写；决定没有变，<br/>这次会话里不再提它"])
  sdd{"是 SDD 仓库吗？（有 docs/features/<br/>spec-driven-development/）"}
  sw[["交给 spec-write，写进 feature 的<br/>decision-history；不建 docs/adr"]]
  where{"有多个 context：这个决定<br/>只属于其中一个 context 吗？"}
  local["用那个 context 里面的 docs/adr"]
  system["用根目录下的 docs/adr"]
  dir{"那个 docs/adr 目录存在吗？"}
  mkdir["现在就创建，放第一份 ADR"]
  number["在目录里找到现有的最大编号，<br/>加一"]
  write["写 NNNN-slug.md：一个短标题，再用<br/>1 到 3 句写明背景、<br/>决定了什么、为什么"]
  revisit{"这个决定以后会被重新讨论吗？"}
  status["加上 Status frontmatter"]
  options{"被否决的方案<br/>值得记下来吗？"}
  considered["加上 Considered Options"]
  effects{"有不明显的后续影响<br/>需要点明吗？"}
  conseq["加上 Consequences"]
  done(["结束：回到 During the session"])
  start --> hard
  hard -->|"否"| skip
  hard -->|"是"| surprise
  surprise -->|"否"| skip
  surprise -->|"是"| trade
  trade -->|"否"| skip
  trade -->|"是"| offer
  offer --> taken
  taken -->|"是"| sdd
  taken -->|"否"| declined
  sdd -->|"是"| sw
  sdd -->|"否"| where
  sw --> done
  where -->|"是"| local
  where -->|"否"| system
  local --> dir
  system --> dir
  dir -->|"否"| mkdir
  dir -->|"是"| number
  mkdir --> number
  number --> write
  write --> revisit
  revisit -->|"是"| status
  revisit -->|"否"| options
  status --> options
  options -->|"是"| considered
  options -->|"否"| effects
  considered --> effects
  effects -->|"是"| conseq
  effects -->|"否"| done
  conseq --> done
```

## Testing Decisions

本 skill 没有自动测试或评测集，目录下只有三个 markdown 文件。
效果只能在真实的设计讨论里用一次，再人工看 `CONTEXT.md` 和 ADR 写得对不对。

## Out of Scope

只读术语、不改动领域模型的场合不用本 skill（DSGN-A；SKILL.md 的 `when_not_to_use`）。
`CONTEXT.md` 不是 spec，也不是草稿本，不放实现决定（SKILL.md 的 Update CONTEXT.md inline 一节）。

## Further Notes

需求见 [PRD](../prd/domain-modeling-prd.md)，决策见 [decision-history](../decision-history/domain-modeling-decision-history.md)。
docs/book/imported-skills.md 曾把导入日期写成 2026-07-25，2026-12-25 已照 commit f6255af 改成 2026-08-02。
本仓库的 spec 标准里，`CONTEXT.md` 不加 frontmatter，归本 skill 管（`skills/spec-organize/SPEC-STANDARD.md`）。
SDD 的 ARD-C 决定把标准细节放在 skill 目录的其他文件里，引的先例就是本 skill 的两个模板。

## Alternatives Considered

自己写一个术语表 skill：被否决，直接导入原版（ARD-D）。
像 wayfinder 那样改写正文：被否决，只改 frontmatter（ARD-B）。
在 wayfinder 里写死 skill 名：被否决，改为可替换的接口（ARD-C）。

## Drawbacks

是否调用全靠 agent 自己判断。用户当时就说"the passive way is not guaranteed"（d8d2da7f，12:06）。
用户还指出不同模型调用 skill 的能力不同（同一会话 12:07）；显式的触发点只有 wayfinder 和 research 的访谈方法（QUES-B）。
ADR 写到哪里要看仓库，规则见 DSGN-H（QUES-A）。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| 在本仓库按原样写 `docs/adr/`，与 spec 标准冲突 | SDD 仓库里交给 spec-write 写进 decision-history（DSGN-H、QUES-A） |
| grill-with-docs 和 wayfinder 引用的 `/grilling` 曾找不到 | 2026-11-24 已补导，见 QUES-C |
| 上游原版更新后，本地副本落后 | 每周的检查会提醒；要不要跟进由用户定（skill-builder 的 DSGN-F、QUES-D） |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 在本仓库用时，ADR 写到 `docs/adr/` 还是 feature 的 decision-history？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：SDD 仓库写进 feature 的 decision-history，由 spec-write 写，因为 spec-organize 把 `docs/adr/` 当作旧布局；其他仓库照旧写 `docs/adr/`。改了 DSGN-H 和 `SKILL.md` | cicidi | no |
| QUES-B | 被动触发不可靠，要不要在 wayfinder 之外加显式的触发点？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不再加。现在除了 wayfinder，research 的 `INTERVIEW.md` 也会在用户要求时调用它，术语明显在定下来时提议用它 | cicidi | no |
| QUES-C | `/grilling` 指哪个 skill？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：`/grilling` 已不是独立的 skill，内容并入 research 的 `INTERVIEW.md`（grill-with-docs 的 ARD-I）；wayfinder 也改成点名访谈方法 | cicidi | no |
| QUES-D | 要不要跟进上游更新？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：不自动跟进。用户要求时，再照 frontmatter 的 `source_url` 和上游比对 | cicidi | no |
| QUES-E | `CONTEXT.md` 每个项目一份，还是集中一份？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：保持现状：每个仓库一份；有 `CONTEXT-MAP.md` 时每个 context 一份。用户当时（d8d2da7f，10:24）的结论仍是 UNKNOWN | cicidi | no |

## Reversibility

所有改动都落在 git 跟踪的 `import-skills/domain-modeling/`，用 `git revert` 即可撤回。
它在别的项目写下的 `CONTEXT.md` 和 ADR 属于那些项目，要在那边撤回。
已安装的副本要更新安装才同步（skill-factory 的 [DSGN-AA](../../../design/skill-factory-design-verify-upgrade.md)）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：按 SKILL.md 写出 domain-modeling 的 design，引用 PRD-A 到 PRD-F |
| — | 2026-11-24 | QUES-C 有答案：`/grilling` 已补导（grill-with-docs 的 ARD-G） |
| — | 2026-12-12 | grill-with-docs 并入 research 后改掉把它当现状的句子（find-unknowns 的 IMPL-F） |
| — | 2026-12-13 | 跟着 skill-factory 总文档的更新，改一处过时的指向 |
| — | 2026-12-14 | 源文件搬到 `import-skills/`，加原作者的 LICENSE（skill-factory 的 ARD-G） |
| — | 2026-12-25 | 回退一节：副本靠更新安装同步，不再是重跑 `install.sh`（walter-worker 的 install-and-uninstall） |
| — | 2026-12-25 | 新增 Flow 一节，画出每一步和每个分支；改 skill 先改 spec |
| — | 2026-12-25 | Flow 补上 2 个「没有写」的分支：代码和说法一致、用户不接受 ADR 提议。QUES-A 到 QUES-E 已定，SDD 仓库的 ADR 改写进 decision-history。规则都加在 `SKILL.md`，两个模板没有改。都是 agent 的选择，不是用户定的 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-27 | DSGN-C：说法和术语表冲突时，用户回答之前不改术语表。试过：没有这一条时，小模型 7 次里有 6 次直接改了定义 |
| 0.1.2 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.2.0 | 2026-12-27 | 新增 DSGN-K：泛词带上归属；DSGN-G：定义里别的术语加粗；Flow 跟着改（ARD-E） |
| 0.2.1 | 2026-12-27 | 回退一节：副本怎么同步只留一句，规则引用 skill-factory 的 DSGN-AA（SDD 的 ARD-EF） |
| 0.2.2 | 2026-12-27 | Drawbacks：ADR 写到哪里不再抄一遍，改成引用 DSGN-H；Out of Scope 的第一句注明出处 DSGN-A（SDD 的 ARD-EF） |
| 0.3.0 | 2026-12-27 | 订正 Further Notes：说法和出处、现在的实现对齐 |
| 0.3.1 | 2026-12-28 | Further Notes 里 `CONTEXT.md` 那句的出处改成 `SPEC-STANDARD.md`，规则已经搬到那里（SDD 的 ARD-EL） |
