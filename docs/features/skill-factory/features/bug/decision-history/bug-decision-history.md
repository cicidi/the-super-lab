---
feature: bug
type: decision-history
state: draft
health: active
owner: cicidi
last_verified: 2026-12-12
---

# bug — 决策记录

本篇按时间倒序记录 `bug` 这个 skill 的关键决策。
需求见 [PRD](../prd/bug-prd.md)，设计见 [design](../design/bug-design.md)。
skill-factory 层面的旧决策在 [parent decision history](../../../decision-history/skill-factory-decision-history.md)。
opencode 会话按会话 id 前缀引用，数据在本机 opencode.db。

## Decision Log

| ID | Date | Decision |
|---|---|---|
| ARD-P | 2026-12-28 | Report 分支搬到新的 skill github-issue-reporter；本 skill 只留 Heal，不再先问选哪个分支 |
| ARD-O | 2026-12-12 | Hunt 并进 research，成为查 bug 的方法；本 skill 只留 Report 和 Heal |
| ARD-N | 2026-11-24 | 改正失效引用：doc-review 改为 spec-review；self-analyze 改为 Heal 的 Analyze Patterns |
| ARD-M | 2026-11-24 | Heal 先检查 hook 是否存在、是否已注册；没注册就告诉用户，不替用户注册 |
| ARD-L | 2026-11-24 | Report 默认用当前仓库（gh repo view 或 git remote），提交前请用户确认目标仓库 |
| ARD-K | 2026-11-24 | 恢复 06-23 的 Hunt：先收集再推理并列证据；加回深挖模式和事故报告格式 |
| ARD-A | 2026-08-02 | 把 bug-hunt、bug-report、self-heal、self-analyze 合成一个三分支 skill；开头只问一个问题选分支 |
| ~~ARD-B~~ | ~~2026-08-02~~ | ~~合并时采用 skill-factory 里的旧版 bug-hunt 和 bug-report，没有带上 06-23 在 walter-worker 的改动~~ 已被 [ARD-K](#ard-k) 取代 |
| ARD-C | 2026-06-23 | debug 先收集一切可能相关的信息，不急着分析；再推理，并列出证据 |
| ARD-D | 2026-06-23 | bug-sleuth 并入 bug-hunt，分"已知代码 bug"和"原因不明的深挖"两种模式 |
| ARD-E | 2026-06-23 | bug-create 并入 bug-report，并改为可以向任意 GitHub 仓库提 issue |
| ARD-F | 2026-06-23 | hook 装在全局（Claude Code 和 OpenCode 各一份），trace 存在项目里；skill 触发时先检查 hook |
| ARD-G | 2026-06-23 | 分析结果写进项目 CLAUDE.md 的 SELF-ANALYZE 块；已有就替换，没有就追加 |
| ARD-H | 2026-06-23 | 同一条纠正出现 2 次及以上才生成规则，单次纠正不生成 |
| ARD-I | 2026-06-23 | self-heal 和 self-analyze 放进 skill-factory 的 ai-coworker-skills，从 personal-skills 删除 |
| ~~ARD-J~~ | ~~2026-06-11~~ | ~~self-analyze 和 self-healing-trace 迁到 personal 目录~~ 已被 [ARD-I](#ard-i) 取代 |

## Evidence Appendix

<a id="ard-p"></a>

### ARD-P — Report 分支搬到新的 skill github-issue-reporter；本 skill 只留 Heal，不再先问选哪个分支

**Changes.** ARD-O, this sentence: “本 skill 只留 Report 和 Heal”。现在只留 Heal。

**Reason.** 用户要一个只讨论和提 issue 的 skill，由另一个任务去实现（用户 2026-12-28）；Heal 记录纠正，和 GitHub issue 无关。全文见 [github-issue-reporter 的 ARD-A](../../github-issue-reporter/decision-history/github-issue-reporter-decision-history.md#ard-a)。

**Rejected.** 把本 skill 整个改名：Heal 会落在名不副实的 skill 里。

**Depends on:** ARD-M, github-issue-reporter/ARD-A

### ARD-A

理由：commit 6086424 的说明是，近似重复的 skill 合成一个，先问清问题，再分到对应流程（PRD-A）。
被否决的方案：保留四个独立 skill。同一天 walter-worker commit e964925 也换成同样的 `bug`。
出处：commit 6086424；parent design 合并表的 `/bug` 一行。发起合并的那段对话没有找到，属于 UNKNOWN。
**后来的修改。** 三条分支里的 Hunt 已由 [ARD-O](#ard-o) 搬到 research，本 skill 剩 Report 和 Heal。

### ARD-B

理由：UNKNOWN。6086424 合并的输入是本仓库 `ai-coworker-skills/` 里的旧版，最后改动在 3395648 和 cca25cd。
因此丢了：先收集后推理（ARD-C）、深挖模式（ARD-D）、任意仓库（ARD-E）、触发时检查 hook（ARD-F）。
这些改动当时只提交在 walter-worker（f8b7ffb、af88df6、6511f37、5138ea3），e964925 合并时也被同一份旧内容覆盖。
被否决的方案：以 walter-worker 的新版为输入。是有意取舍还是漏掉，属于 UNKNOWN，见 design 的 QUES-A 到 QUES-D。

### ARD-C

理由：用户说 debug 一个重要的地方是"收集所有信息，只要可能相关的，先不分析"，然后"推理，并列证据"（PRD-C）。
被否决的方案：UNKNOWN，对话里没有列出别的方案。出处：ses_1417bab9（2026-06-23）；walter-worker commit f8b7ffb。
6086424 合并时丢了这一条（ARD-B），2026-11-24 已恢复，见 ARD-K。

### ARD-D

理由：agent 解释了两者区别：bug-hunt 管已知代码 bug，bug-sleuth 管不知原因的多服务事故；用户回复"合并"（PRD-D）。
被否决的方案：保留两个独立 skill（agent 当时给的另一个选项）。出处：ses_1417bab9（2026-06-23）；walter-worker af88df6。
6086424 合并时丢了深挖模式和事故报告格式（ARD-B），2026-11-24 已恢复，见 ARD-K。

### ARD-E

理由：用户说 bug-create 和 bug-report"重复了， merge成一个"，又说要"对于所有github"（PRD-E、PRD-F）。
被否决的方案：只向 ai-coworker 一个仓库提 issue（旧 bug-report 的做法）。
出处：ses_1417bab9（2026-06-23）；walter-worker 4285718、6511f37。合并后曾回到只写 walter-worker，2026-11-24 改为先确认仓库，见 ARD-L。

### ARD-F

理由：agent 分析后认为，self-heal 从没被调用，是因为没有触发机制：Claude Code 不会自己按关键词调用 skill（PRD-H）。
用户随后定下：触发时检查 hook，hook 全局装在两个 IDE，数据存项目级（PRD-G）。
被否决的方案：在 CLAUDE.md 加规则让 AI 每轮自查有没有被纠正（agent 当时给的第二个方案）。
出处：ses_1417bab9（2026-06-23）；walter-worker 5138ea3、45e9edf。合并后曾没有检查 hook 的步骤，2026-11-24 加回，见 ARD-M。

### ARD-G

理由：用户要求 self-analyze 总结后"放到当前project level 的claude.md"（PRD-I）。
用 `<!-- SELF-ANALYZE -->` 注释包住、已有就替换，是 agent 写入的做法，用户没有逐条确认。
被否决的方案：UNKNOWN。出处：ses_1417bab9（2026-06-23）；commit dce0d79。

### ARD-H

理由：UNKNOWN。"2+ 次才算规律"在 2026-06-23 迁入的 personal-skills 版 self-analyze 里就有（commit 3395648）。
对话里没找到用户定这个阈值的原话。被否决的方案：UNKNOWN。见 design 的 QUES-E。

### ARD-I

理由：用户说"这个self healing move 到skill-factory/ai-coworker-skill factory 里面"（PRD-J）。
又问"怎么还在personal folder 里面"。被否决的方案：放在 personal-skills（ARD-J）。
出处：ses_1417bab9（2026-06-23）；commit dce0d79（加入）、bd9bb02（从 personal 删除）。

### ARD-J

理由：清理 ai-coworker 时，用户把 coworker-meta-self-analyze 和 coworker-meta-self-healing-trace 映射到 personal 目录。
同一条消息把 coworker-meta-report-issue 映射为 ai-coworker-issue-report，即后来的 bug-report。
被否决的方案：UNKNOWN。出处：ses_14a669c2（2026-06-11）。personal 的位置被 ARD-I 取代。

### ARD-K

理由：用户要求找回 6086424 合并丢掉的功能（ARD-B）。按 f8b7ffb 原文恢复 Collect、Reason 和深挖模式。
被否决的方案：保持合并后的精简版。出处：用户 2026-11-24 审阅回复；walter-worker f8b7ffb、af88df6。
**后来的修改。** 这里恢复的 Hunt 和深挖模式，已由 [ARD-O](#ard-o) 原样搬到 research 的 `DEBUG.md`。

### ARD-L

理由：原来写死 `cicidi/walter-worker`，别的仓库的问题会提错地方（PRD-F）。改为先检测当前仓库，再请用户确认。
被否决的方案：继续写死一个仓库；不经确认直接提交。出处：用户 2026-11-24 审阅回复；walter-worker 6511f37。

### ARD-M

理由：`~/.claude/hooks/on-self-heal.sh` 存在，但 settings.json 没注册它；要不要注册，用户还没决定。
所以 Heal 只检查并告诉用户。被否决的方案：照 45e9edf 原文提示安装并注册；假定 hook 已生效。
出处：用户 2026-11-24 审阅回复；walter-worker 45e9edf。

### ARD-N

理由：c44e983 用 spec-* 取代了 doc-review；self-analyze 在 6086424 并入本 skill 的 Heal。
被否决的方案：直接删掉这两处引用。出处：用户 2026-11-24 审阅回复；commit c44e983、6086424。

### ARD-O

理由：用户要求所有调研类的 skill 只留 research 一个入口，找根因也从那里进（find-unknowns 的 ARD-P）。
Report 和 Heal 留下，是因为它们是动作（提 issue、记录纠正），不是调研。Hunt 的两种模式原样搬到 research 的 `DEBUG.md`。
Hunt 里有三处指回本 skill：结尾建议运行 Heal、把报告交给 Report 提 issue、记一条 heal trace。搬走后深入调查不再自动提 issue（find-unknowns 的 PRD-AB）。
被否决的方案：Report 和 Heal 也并进 research；把它们拆到 spec-ticket 和一个新的小 skill。
出处：会话 8f2adb13（2026-12-12）；tracker cicidi/agent-job-tracker #17、#20、#23。

**后来的修改。** [ARD-P](#ard-p): Report 分支搬到新的 skill github-issue-reporter；本 skill 只留 Heal，不再先问选哪个分支

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：从过去的对话和提交记录反推 bug 的决策 |
| — | 2026-11-24 | 加 ARD-K 到 ARD-N：恢复 06-23 的 Hunt，Report 先确认仓库，Heal 检查 hook，修失效引用；ARD-B 被取代 |
| — | 2026-12-12 | 加 ARD-O：Hunt 并进 research |
| — | 2026-12-12 | spec-review 后：ARD-A、ARD-K 各加一行后来的修改 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.2.0 | 2026-12-28 | 加 ARD-P：Report 搬到 github-issue-reporter；ARD-O 加一行后来的修改 |
