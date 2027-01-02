---
feature: bug
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-26
---

# bug — 记录纠正与自愈

本篇说明 `bug` 这个 skill 现在怎么工作。
源文件：`skills/bug/SKILL.md`（commit 6086424 定稿，93d4a4a 移到现在的位置）。

## Problem Statement

用户纠正过的错误，agent 到下个会话又会犯；用来记录纠正的 self-heal 写好以后，从来没有被调用过（ses_1417bab9，2026-06-23；PRD-G）。

## Solution

本 skill 只做 Heal：记下纠正，并生成规则。
原来还有两条分支：Hunt（找根因并修好）2026-12-12 起搬到 research（PRD-K、ARD-O），Report（提 GitHub issue）2026-12-28 起搬到 github-issue-reporter（PRD-N、[ARD-P](../decision-history/bug-decision-history.md#ard-p)）。

## User Stories

- 作为开发者，遇到报错时用 research 找根因（原来的 Hunt 分支，PRD-K）。
- 作为开发者，要提 issue 时用 github-issue-reporter（原来的 Report 分支，PRD-N）。
- 作为用户，刚纠正过 AI 时用本 skill，让它记下来；攒够了再让它总结规则。

## Implementation Decisions

全部写在一份 SKILL.md 里，没有脚本，也不调用子 agent。
Heal 依赖的 hook 脚本不在本 skill 里。2026-12-13 查看时，本机已经没有 `~/.claude/hooks/on-self-heal.sh`；walter-worker 的 `on-correction.py` 也会记录纠正，但写到别的位置（[skill-factory 的 DSGN-AM](../../../design/skill-factory-design-skill-catalog.md)）。Heal 每次先检查，并告诉用户（ARD-M）。
`~/project` 下也找不到任何 `.self-healing/` 目录（2026-11-24 查看），所以 Heal 目前没有积累数据。

## Design

**DSGN-A 只有一条分支。** Codex 只能手动记录，不从其他客户端的配置推断自动记录。开始就是 Heal，不再问用户选哪条分支（PRD-A）。要找根因用 research（PRD-K），要提 issue 用 github-issue-reporter（PRD-N）。

**DSGN-B Hunt 收集证据。** 已搬到 research：见 research design 的 [DSGN-Q](../../research/design/research-design.md)。

**DSGN-C Hunt 假设与验证（PRD-B）。** 已搬到 research：见 research design 的 [DSGN-Q](../../research/design/research-design.md)。

**DSGN-D Hunt 修复与记录。** 已搬到 research：见 research design 的 [DSGN-Q](../../research/design/research-design.md)。快速调试现在只在被要求时提交（research 的 ARD-W）。

**DSGN-E Hunt 深挖模式。** 已搬到 research：见 research design 的 [DSGN-Q](../../research/design/research-design.md)。深入调查只出报告，用户要求时才提 issue（DSGN-K）。

**DSGN-F Report 写 issue（PRD-E、PRD-L）。** 已搬到 github-issue-reporter：见它的 [DSGN-A 到 DSGN-H](../../github-issue-reporter/design/github-issue-reporter-design.md)（ARD-P）。

**DSGN-G Heal 记录纠正。** 用户纠正 AI 时，写一条 trace（PRD-G）。
识别纠正靠关键词，如 no、don't、stop、wrong、never、"I told you"。
trace 追加到当前项目的 `.self-healing/traces/YYYY-MM-DD.yaml`，每天一个文件。
里面有用户的原话，不能提交（PRD-M）：写之前先确认 `.self-healing/` 被 git 忽略；没有的话，把它加进 `git rev-parse --git-path info/exclude` 打印出的那个文件。
字段有 id、timestamp、context（AI 做错了什么）、correction（用户说了什么）、category。
context 和 correction 用 YAML 的块文本（`|`）写，否则原话里的冒号会让文件读不出来。
category 五选一：code-conventions、workflow、security、architecture、tool-use。
记录之前先检查 Claude Code 和 OpenCode 的 hook 脚本在不在、有没有注册（PRD-H）。
再数一数 walter-worker 在 `~/.ww/analytics/traces/`（还没有搬家的机器上是 `~/.coworker/`）自动记下的疑似纠正。有的话，告诉用户一共几条、最新一条是哪个文件，并说明 Heal 不读这些记录。这些记录会误报，也没写属于哪个项目。
两边都没有时，才告诉用户"纠正只在手动跑 Heal 时记录"；用户没明确要求，不安装也不注册（ARD-M）。
用户明确要求时，先看脚本在不在。脚本在，就给用户看要加的那一条配置，确认后只加这一条。脚本不在，就告诉用户没有脚本，什么都不装，因为本 skill 不带 hook 脚本。

**DSGN-H Heal 分析规律。** 读所有 trace，按 category 分组，统计每条纠正出现的次数（PRD-I）。
同一条纠正出现 2 次及以上才算规律，单次纠正不生成规则（decision-history 的 ARD-H）。
把规则写成一段 markdown，放进项目共用的规则文件：写哪个文件，以及 Claude Code 读不到它时告诉用户什么，照 skill-factory 的 [DSGN-BV](../../../design/skill-factory-design.md)。那个文件里已有 SELF-ANALYZE 块就替换，没有就追加到末尾。
写之前给用户看三样：写哪个文件，git 会不会把它分享出去，那个块里有哪些旧规则会被去掉。用户同意才写。旧规则在本机没有对应的 trace 时保留，因为它可能是同事加的；用户说不要才去掉。
从不在文件之间移动或删除块。另一个文件里也有块时，不动它，用一句话告诉用户它在哪里。指向同一个文件的链接，或者引入它的 `CLAUDE.md`，算同一个文件。
最后报告分析了几条 trace、找到几个规律、写入几条规则、写进了哪个文件、Claude Code 读不读得到。

**DSGN-I 质量门。** MUST 会挡住交付：只要有一条没过，就不写 trace 或规则，全部通过才继续（`CONVENTIONS.md` 的 Quality Gate Policy：block until all pass）。Hunt 的质量门已搬到 research 的 `DEBUG.md`（DSGN-K）。
Heal 要求报告 hook 状态，trace 的类别合法（DSGN-G），并且只为出现 2 次以上的规律生成规则（DSGN-H）。
NICE 只提醒：积累后跑分析。

**DSGN-J 存放位置。** skill 在本仓库的 `skills/bug/SKILL.md`，不在 personal-skills（PRD-J）。

**DSGN-K Hunt 搬到 research。** DSGN-B 到 DSGN-E，以及 DSGN-I 里 Hunt 的质量门，搬到 research 的 `DEBUG.md`（PRD-K、ARD-O）。
已实现（2026-12-12）：这几条现在只指向 research 的 DSGN-Q。
DSGN-E 里提 issue 这一步不跟着搬：深入调查只出报告，用户要求时才提 issue（research 的 PRD-AB）。

## Flow

本节画出这个 skill 从开始到结束的每一步和每一个分支。图按 `skills/bug/SKILL.md` 画成。要改这个 skill 的流程，先改本节的图，再改 `SKILL.md`。

图例：圆角框是开始或结束，方框是一步，菱形是一个判断，斜边框是问用户的一句话，双边框是另一个 skill、脚本或命令行工具。步骤编号和 `SKILL.md` 里的一致。「没有写」表示 `SKILL.md` 没有说这个分支怎么走。

### Heal：记录纠正和分析模式

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 400}}}%%
flowchart TD
  start(["开始：Heal"])
  c0[["Phase C0：说明 Codex 仅手动记录，检查其他客户端的 hook，不要假定它已经生效：<br/>对 Claude Code 和 OpenCode 各查一次，<br/>on-self-heal.sh 存在吗，注册了吗？<br/>再数 walter-worker 自动记下的疑似纠正"]]
  miss{"有脚本不存在或没有注册吗？"}
  ww{"walter-worker 记下过<br/>疑似纠正吗？"}
  tellWw["告诉用户有几条、最新的是哪个文件，<br/>并说明 Heal 不读它们"]
  tell["告诉用户：Self-heal hook is not active<br/>for IDE；只有你自己运行 Heal 时，<br/>纠正才会被记录"]
  asks{"用户明确要求安装或注册 hook 吗？"}
  noInst["不要安装或注册 hook"]
  has{"那个 hook 脚本在吗？"}
  noScr["说明脚本不存在，什么都不装；<br/>这个 skill 不带 hook 脚本"]
  show[/"给用户看要加进配置文件的<br/>那一条，请用户确认"/]
  okReg{"用户确认了吗？"}
  reg["只加这一条，配置文件里<br/>别的都不动"]
  what{"现在是哪种情况？"}
  c1a["Phase C1：Record Correction（记录纠正）<br/>1. 识别出纠正（关键词：no、don't、stop、<br/>wrong、never、not like that、I told you）"]
  c1b["2. 先确认 .self-healing/ 被 git 忽略，<br/>没有就加进 info/exclude；再把一条 trace 写进 .self-healing/traces/<br/>YYYY-MM-DD.yaml：id、timestamp、<br/>context、correction、category"]
  cat{"MUST 门槛：category 有效吗？<br/>（code-conventions、workflow、security、<br/>architecture、tool-use）"}
  blocked(["挡住：有一条 MUST 门槛没有通过，<br/>通过之前不算记下"])
  c1c(["结束：3. 确认：Logged. Run bug, Heal,<br/>Analyze Patterns later to generate<br/>prevention rules"])
  c2a["Phase C2：Analyze Patterns（分析模式）<br/>1. 读所有 trace 的 yaml 文件，<br/>按 category 分组，数出现次数"]
  c2b["2. 找出模式：同一种纠正<br/>出现 2 次或更多"]
  once{"某种纠正只出现过一次吗？"}
  noRule["它不会产生规则"]
  c2c["3. 生成一段写有规则的 markdown<br/>（只包含重复出现的模式）"]
  c2d["4. 照 CONVENTIONS.md 的 Project Files<br/>选文件：AGENTS.md 或 CLAUDE.md"]
  blk{"5. 那个文件里已经有<br/>SELF-ANALYZE 这一段了吗？"}
  old["和新规则比一比；本机没有 trace 的<br/>旧规则保留，除非用户说不要"]
  ask[/"6. 给用户看：哪个文件，git 会不会分享它，<br/>新的一段，会去掉哪些旧规则"/]
  yes{"用户同意了吗？"}
  none(["结束：什么都不写"])
  rep["写进去：有这一段就替换，<br/>没有就加在末尾"]
  two{"7. 另一个文件里也有这一段吗？<br/>（链接或引入同一个文件的不算）"}
  one["不动它，用一句话告诉用户<br/>还有一段，在哪里"]
  load{"写进了 AGENTS.md，而 Claude Code<br/>默认读不到它吗？"}
  cure["告诉用户是哪个文件挡住的，<br/>以及两个办法"]
  c2e(["结束：8. 报告：分析了多少条 trace，<br/>找到多少个模式，写进了多少条规则、<br/>写进哪个文件、Claude Code 读不读得到"])
  start --> c0
  c0 --> miss
  miss -->|"是"| ww
  ww -->|"有"| tellWw
  ww -->|"没有"| tell
  tellWw --> asks
  miss -->|"否"| what
  tell --> asks
  asks -->|"是"| has
  has -->|"否"| noScr
  has -->|"是"| show
  noScr --> what
  show --> okReg
  okReg -->|"是"| reg
  okReg -->|"否"| noInst
  reg --> what
  asks -->|"否"| noInst
  noInst --> what
  what -->|"用户纠正了 AI"| c1a
  what -->|"用户想从积累的 trace<br/>生成预防规则"| c2a
  c1a --> c1b
  c1b --> cat
  cat -->|"是"| c1c
  cat -->|"否"| blocked
  c2a --> c2b
  c2b --> once
  once -->|"是"| noRule
  once -->|"否"| c2c
  noRule --> c2c
  c2c --> c2d
  c2d --> blk
  blk -->|"是"| old
  blk -->|"否"| ask
  old --> ask
  ask --> yes
  yes -->|"否"| none
  yes -->|"是"| rep
  rep --> two
  two -->|"是"| one
  two -->|"否"| load
  one --> load
  load -->|"是"| cure
  load -->|"否"| c2e
  cure --> c2e
```

## Testing Decisions

`tests/test_bug_skill_commands.py` 运行 SKILL.md 里写的命令，确认 trace 写完能读回来，疑似纠正的条数也数得对。Heal 的步骤本身没有自动测试或评测集。
旧 bug-report 曾有 4 个测试场景，例如"业务项目的 bug 应转去项目自己的 tracker"，合并时被删（6086424）。
skill 是否好用，目前只能在真实场景里用一次再人工判断。

## Out of Scope

提 GitHub issue 用 github-issue-reporter（DSGN-F）；管理 feature 的工作上下文用 `/feature`；当场修 walter-worker 自身用 `walter-worker-fix`；代码评审转到 `/spec-review` 的设计评审分支（由 doc-review 改名而来，ARD-N）；一般性提问直接问（SKILL.md 的 When NOT to Use 一节）。

## Further Notes

需求见 [PRD](../prd/bug-prd.md)，决策见 [decision-history](../decision-history/bug-decision-history.md)。
2026-08-02 的合并表见 [skill-factory 的 ARD-A](../../../decision-history/skill-factory-decision-history.md#ard-a)。
恢复 Hunt 时用的原文来自 walter-worker 历史，可用 `git show f8b7ffb:skills/bug-hunt/SKILL.md` 查看（ARD-K）。

## Alternatives Considered

保留四个独立 skill：被否决，2026-08-02 合成一个（ARD-A）。
bug-sleuth 单独保留：被否决，用户要求并入 Hunt（ARD-D）。
让 AI 每轮自查有没有被纠正、不用 hook：被否决，改为检查 hook（ARD-F）。

## Drawbacks

没有注册的 hook，Heal 的记录只能靠 agent 自己察觉被纠正；目前没有任何 trace 数据。
现有 hook 脚本写入的 context 为空，category 固定为 workflow，按类别分组的分析会失真。

## Risks and Mitigations

| 风险 | 缓解 |
|---|---|
| hook 按 no、never 等词匹配，普通句子也会被记成纠正 | 分析时只取出现 2 次以上的规律（ARD-H） |
| 2026-08-02 合并丢了用户 06-23 要的改动 | 2026-11-24 已按 walter-worker 原文恢复（ARD-K、ARD-L、ARD-M） |
| 自动写规则文件会改动用户的项目文件 | 只替换选定文件里 SELF-ANALYZE 注释块内的内容，块外和别的文件不动；写之前用户要同意 |

## Open Questions

| ID | 问题 | 目前答案 | Owner | Blocking |
|---|---|---|---|---|
| QUES-A | 要不要恢复"先收集一切、再推理并列证据"（PRD-C）？ | 已定：恢复，Collect 后 Reason 并列证据（ARD-K） | cicidi | no |
| QUES-B | 要不要恢复原因不明时的深挖模式（PRD-D）？ | 已定：恢复，含事故报告格式（ARD-K） | cicidi | no |
| QUES-C | Report 要不要恢复"先选仓库"，面向所有 GitHub 仓库（PRD-F）？ | 已定：默认当前仓库，可另选，提交前请用户确认（ARD-L） | cicidi | no |
| QUES-D | Heal 要不要恢复"先检查 hook、没有就提示安装"，并注册已有的 hook（PRD-H）？ | 已定：不替用户注册，只检查并告诉用户（ARD-M；用户 2026-11-24（会话 80291c19）"按照你的建议来吧"） | cicidi | no |
| QUES-E | "2 次以上才生成规则"这个阈值是用户定的吗（ARD-H）？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：沿用 2 次，不改。这个数是不是用户定的，仍是 UNKNOWN，对话里没有找到 | cicidi | no |
| QUES-F | Report 和全局 CLAUDE.md 里的 walter-worker-fix skill 怎么分工？ | 已定（agent 按用户 2026-12-25「别再问我了」定）：按用户要什么分：只想记下来，用 Report 提 issue；要当场修好，用 walter-worker-fix。写进了 DSGN-F 和 `SKILL.md` | cicidi | no |
| QUES-G | Report 管不管功能请求（tracker #94）？`skills/bug/SKILL.md:40` 写 "Feature requests or enhancement proposals → use /feature"；`:58` 到 `:59` 写 Report 开的 issue 包括 "feature requests that need discussion"，`:77` 给标题 "`feat: {desc}` for features"，`:79` 到 `:81` 给功能打 `enhancement`、`coworker-improvement` 标签 | 已定（agent 按用户 2026-12-25「别再问我了」定）：管。`/feature` 只管理 feature 的工作上下文，不收功能请求，所以改的是「When NOT to Use」那一行，Report 一节不动 | cicidi | no |

## Reversibility

所有改动都落在 git 跟踪的 `skills/bug/SKILL.md`，用 `git revert` 即可撤回。
Heal 写进规则文件的规则只在 SELF-ANALYZE 块里（DSGN-H），删掉这个块即可撤回。已安装的副本要更新安装才同步（skill-factory 的 [DSGN-AA](../../../design/skill-factory-design-verify-upgrade.md)）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：按 SKILL.md 写出 bug 的 design，引用 PRD-A 到 PRD-J |
| — | 2026-11-24 | 按 ARD-K 到 ARD-N 改写 DSGN-B、C、E、F、G、I；QUES-A 到 QUES-C 已答，QUES-D 部分答 |
| — | 2026-11-24 | QUES-D 已答：不注册 hook |
| — | 2026-12-12 | 加 DSGN-K：Hunt 搬到 research（ARD-O） |
| — | 2026-12-12 | spec-review 后：Solution 和 DSGN-K 注明 Hunt 的条款何时失效，以及提 issue 一步不跟着搬 |
| — | 2026-12-12 | find-unknowns 的 IMPL-C 实现：skill 只剩 Report 和 Heal；DSGN-B 到 DSGN-E 改成指向 find-unknowns 的 DSGN-Q |
| — | 2026-12-13 | 合并表移到 skill-factory 的 ARD-A，这里的指向跟着改 |
| — | 2026-12-13 | hook 的现状更新 |
| — | 2026-12-25 | 回退一节：副本靠更新安装同步，不再是重跑 `install.sh`（walter-worker 的 install-and-uninstall） |
| — | 2026-12-25 | 新增 Flow 一节，画出每一步和每个分支；改 skill 先改 spec |
| — | 2026-12-25 | 补上两处没说清的规则（tracker #94）：标签跟标题同一个划分（DSGN-F）；MUST 没过时挡住什么（DSGN-I） |
| — | 2026-12-25 | 新增 QUES-G：Report 管不管功能请求，SKILL.md 第 40 行和 Report 一节说法相反（tracker #94），先不改 |
| — | 2026-12-25 | Flow 补上 1 个「没有写」的分支：用户明确要求注册 hook（DSGN-G）。QUES-E、QUES-F、QUES-G 已定；已有答案的 QUES-A 到 QUES-D 标成已定。都是 agent 的选择，不是用户定的 |
| — | 2026-12-26 | DSGN-F：去掉不存在的标签，先查再带；DSGN-G：写 trace 前确认被 git 忽略（skill-factory 的 ARD-O） |
| — | 2026-12-26 | DSGN-F、DSGN-G 引用新的 PRD-L、PRD-M，DSGN-A 引用 PRD-A |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-26 | DSGN-F：issue 的文字从文件交给 `gh`；DSGN-G：块文本，并报告 walter-worker 记下的疑似纠正；Flow 和测试一节跟着改 |
| 0.1.2 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.1.3 | 2026-12-27 | 回退一节：副本怎么同步只留一句，规则引用 skill-factory 的 DSGN-AA（SDD 的 ARD-EF） |
| 0.1.4 | 2026-12-27 | DSGN-B 到 DSGN-E 的 research DSGN-Q 带上链接；DSGN-I、Out of Scope、回退一节注明出处 DSGN-F、DSGN-G、DSGN-H（SDD 的 ARD-EF；用户说这次是大规模改动，按例外做，ARD-ED） |
| 0.2.0 | 2026-12-27 | 命令改用 `ww`，文件夹先看 `~/.ww` 再看 `~/.coworker`（walter-worker 的 ARD-Q）；标题前缀改成 `[walter-worker]` |
| 0.3.0 | 2026-12-27 | DSGN-F 和图：离线开关打开时写成本地文件（skill-factory ARD-T） |
| 0.4.0 | 2026-12-28 | Report 搬到 github-issue-reporter：DSGN-A、DSGN-F、DSGN-I、Flow 和测试一节跟着改（ARD-P）。用户同意了拆分方案 (one edit over the limit, agreed by the user: SDD ARD-ED) |
| 0.5.0 | 2026-12-28 | DSGN-H 和图：规则写进 `AGENTS.md` 或旧的 `CLAUDE.md`，已有的块在原处替换（issue #138） |
| 0.6.0 | 2026-12-28 | DSGN-H 和图：只留一个块；Claude Code 读不到时告诉用户（issue #138） |
| 0.7.0 | 2026-12-28 | DSGN-H 和图：不在文件之间移动或删除块；写之前给用户看，同意才写（issue #138） |
