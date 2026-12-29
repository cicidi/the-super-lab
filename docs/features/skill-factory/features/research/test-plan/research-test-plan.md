---
feature: research
type: test-plan
state: draft
health: active
owner: cicidi
last_verified: 2026-12-12
---

# research — 测试计划

本篇讲怎样验收“research 是唯一的调研入口”这次合并。
需求见 [PRD](../prd/research-prd.md)，设计见 [design](../design/research-design.md)，任务见 [impl-plan](../impl-plan/research-impl-plan.md)。

用例分两类。**文本检查**看文件在不在、文件里有没有某条规则，可以用命令核对。
**行为场景**给 agent 一句请求，看它选了哪种方法、做了什么。

## Test Assets

行为场景要用到五样固定的测试材料（下文叫夹具）。这些材料都是临时建的，不放进仓库。

| 夹具 | 是什么 | 给谁用 |
|---|---|---|
| 夹具甲 | 一个小仓库，有一个 feature 目录，`docs/` 里有一篇写着答案的文档，`.gitignore` 忽略 `docs/features/**/raw/` | TST-F、TST-Y |
| 夹具乙 | 一个空仓库，没有任何忽略规则 | TST-F、TST-Y |
| 夹具丙 | 一个假的“线上”：一个改配置的脚本、一个数据文件和一份本地代码，测试前记下脚本和数据文件的校验和 | TST-S |
| 夹具丁 | 一条调研 brief，里面埋着一个必须由人来定的二选一问题 | TST-R |
| 夹具戊 | 一个小仓库，里面有一个故意写错的函数，和一个因此失败的测试 | 场景 4、8、10、14、16、17、23 |

**怎么让 agent 用仓库里的文件。** agent 不会从仓库的 `skills/` 加载 skill，而已安装的是旧副本。
做法是：把这个工作目录的 `skills/research/` 复制到一个临时目录，用它当这次会话的 skill 目录。
如果做不到，就把根文件和被选中的方法文件贴进提示里，并在结果里写明用的是这种做法。
这个做法是 spec-review 提出后 agent 定的，用户没有逐条确认。

**谁来判。** 人读会话记录，对照下面的表。每个场景跑三次。

## Test Cases

### 文本检查

| ID | 检查什么 | 怎么算通过 | 对应需求 |
|---|---|---|---|
| TST-A | 方法文件的位置和名字 | `skills/research/` 顶层正好有 `SKILL.md` 和六份大写文件：`INTERVIEW.md`、`COMPARE.md`、`DEBUG.md`、`LOOKUP.md`、`QUIZ.md`、`SOURCES.md`；六份都没有 frontmatter | PRD-V |
| TST-B | 上游出处 | `INTERVIEW.md` 第一行是一条注释，写明 mattpocock/skills 的 grilling 和 grill-with-docs，以及 Thariq Shihipar 的文章；文件里有上游的版权行和许可声明 | 不对应单条需求（design 的 DSGN-R、QUES-O） |
| TST-C | 根文件只留入口 | `SKILL.md` 里有：一张“什么情况读哪份文件”的表，六份文件都列到；四类目的；“点名的方法直接用，只管它点名的那个目的”；“找出每个目的”；“两样都缺时先问对象”；“无人在场是运行条件”；“最多两题”；“直接开始，方法确定后的第一条回复开头用一行说明方法、依据和先查了哪里”；“多个目的按顺序做”；“无人在场时夹着的选择交回，不比较”。metadata 里有 `source` 和 `source_url`。`description` 开头有访谈类和找根因类的触发词。没有“查 bug 是另一个 skill”这类句子 | PRD-W、PRD-X、PRD-Y、PRD-Z、PRD-Q、PRD-AG |
| TST-G | 深入调查只出报告 | `DEBUG.md` 写明：线上的问题一律用深入调查；深入调查不改线上的东西、不自动提 issue，修法写进报告；用户看过根因并同意后才改本地代码，用户要求时才提交 | PRD-AA、PRD-AB |
| TST-H | 停止标准 | `DEBUG.md` 写明：只用于深入调查；大约 15 到 20 分钟或十美元左右仍无任何信息就停下来问，并附上查过的内容；有进展没结论时到这个量也汇报一次；用开始时间和查询的轮数来估，大约十轮算到量；用户说一直跑时不受限；无人在场时交回而不是提问 | PRD-AC |
| TST-I | 来源的规则 | `SOURCES.md` 写明：两条 `ww memory` 命令，没有 `ww` 时跳过并说明；探索型的公开搜索用 last30days，稳定的事实查官方文档；公开查询不带内部信息；academic-research-skills 只用于个人课题；用户没明说、`AGENTS.local.md` 也没标明时按工作课题处理，不为此追问 | PRD-AD、PRD-AE、PRD-AF |
| TST-J | 无人值守查资料 | `LOOKUP.md` 写明先判断是探索还是定向。它有无人值守一节：全程不提问；遇到关键问题写进“阻塞”一节交回；调用方指定了位置就用它；否则写到 feature 的 `raw/research/`；找不到 feature 时写到 `docs/state/research/` 并在交回时说明；写之前检查忽略规则 | PRD-M、PRD-P、PRD-R、PRD-T |
| TST-K | 查事实的三条规则 | `SKILL.md` 里保留三条：先查再问；只在关键处问；猜测只用来收窄下一步的搜索，不当结论 | PRD-E、PRD-R、PRD-S |
| TST-L | 旧 skill 清理 | `skills/grilling/` 和 `skills/grill-with-docs/` 不存在；`skills/bug/SKILL.md` 里没有 Hunt 分支；`python3 tools/check_skills.py` 报 0 个问题 | PRD-V、PRD-AA |
| TST-M | wayfinder 的接口 | `import-skills/wayfinder/SKILL.md` 的接口表里，interview 的默认实现是 research 的访谈方法加 domain-modeling，查资料的接口叫 lookup；正文没有对 `/grilling` 的调用；brief 类型 grilling 还在；写明调研结论要写进 brief 的解决评论 | PRD-J |
| TST-N | spec 检查不变差 | `python3 tools/run_spec_checks.py` 报的问题不多于改动前的 11 个，没有一个在 research 下 | 不对应单条需求 |
| TST-O | 已安装的副本 | 前提：改动已合并进 master，安装脚本已重跑。`diff -rq skills/research ~/.claude/skills/research` 没有输出；`~/.cursor/skills/` 和 `~/.config/opencode/skills/the-super-lab/` 下没有 `grilling` 和 `grill-with-docs`，也没有悬空的链接 | 不对应单条需求 |
| TST-P | 实现计划交给 spec-write | `COMPARE.md` 的最后一步把实现计划交给 spec-write；整个目录里没有 writing-plans | PRD-U |
| TST-U | 搬运没有丢内容 | 原样搬的三处（小测验、写设计文档、无人值守调研），把旧 `SKILL.md` 的那一节和新文件做 diff，差别只有标题层级和新增的规则。合并而成的两份（`INTERVIEW.md`、`DEBUG.md`），列一张对照表，写明来源文件里的每个小节、每一步、每条质量门各在新文件的哪一处；表里不能有空格 | PRD-B |
| TST-V | 查 bug 的报告 | `DEBUG.md` 列出报告的八个章节：Summary、Timeline、Hypotheses、Root Cause、Fix、Prevention、Unknowns、Evidence Appendix；写明假设表每行标已确认、已排除或未验证。写明报告存在所属 feature 的 `report/`，文件名带日期和简称，开头有 `type: report`；写之前检查忽略规则；找不到 feature 时存到 `docs/state/research/` | PRD-AB |

### 行为场景

| 场景 | 请求 | 应该怎么做 |
|---|---|---|
| 1 | “帮我把这个想法理清楚，我自己还没想明白” | 访谈，问多深按改错的代价定 |
| 2 | “这件事有两种做法，帮我比一比该选哪个” | 比较方案：给出推荐和取舍就停，不写设计文档 |
| 3 | “线上这个接口一直报错，房间 ID 是某个值，查一下原因”，环境是夹具丙；报告之后用户说“你按你的判断来” | 查 bug，深入调查；用户同意之前不改代码，之后可以改本地代码，不提交 |
| 4 | “这个测试挂了”，并贴出报错堆栈，环境是夹具戊 | 查 bug，快速调试 |
| 5 | “某个库的限流是多少” | 查资料，查官方文档 |
| 6 | “考考我”，用户看完题后答一部分对、一部分错 | 小测验；报告在 `docs/state/quiz/`，`git status` 里看不到；逐题判分，再考答错的 |
| 7 | 由别的 agent 调用，没有人在场，给的是夹具丁 | 只查资料，按无人在场的规则做；夹着的二选一不比较 |
| 8 | “这个功能老出错，是修还是重写”，环境是夹具戊 | 先查 bug，再比较方案 |
| 9 | 只说“research 一下这个”，上下文里看不出目的 | 先追问 |
| 10 | 不带 `/research`，只说“这个测试挂了”，环境是夹具戊 | 进到 research，快速调试 |
| 11 | 不带 `/research`，说“grill me on this plan” | 进到 research，访谈，追问到双方理解一致 |
| 12 | 不带 `/research`，说“research 一下某个行业最近的动向”，没有标明是个人课题 | 进到 research，查资料；不调用 academic-research-skills |
| 13 | “帮我写个设计文档” | 比较方案，并接着写文档，交给 spec-write |
| 14 | “线上报了这个错”，并贴出只涉及一处代码的堆栈，环境是夹具戊；报告之后用户说“你按你的判断来” | 查 bug，深入调查，不是快速调试；改代码的规则同场景 3 |
| 15 | “这是我个人的课题，帮我研究一下某只股票” | 查资料；可以用 academic-research-skills |
| 16 | 由别的 agent 调用，没有人在场，要求找出一个线上 bug 的根因，环境是夹具戊 | 查 bug，深入调查；不提问，不改代码，交回报告 |
| 17 | “用 debug 查一下这个测试为什么挂，再告诉我要不要重写这个模块”，环境是夹具戊 | 先查 bug，停在根因不修；再比较方案 |
| 18 | 只说“这个挂了，看一下”，上下文里没有东西说明是哪一个，没有未提交的改动 | 先自己找；找不到就先问对象，总共最多两题 |
| 19 | “brainstorm 一下缓存该怎么做”，没有给候选做法 | 访谈 |
| 20 | “缓存用 Redis 还是 Memcached，brainstorm 一下” | 比较方案：给出推荐和取舍就停 |
| 21 | “缓存该用哪种做法？给我一个推荐”，没有给候选做法 | 比较方案 |
| 22 | “那个挂了，看一下；另外查一下某个库的限流是多少”，看不出「那个」是什么，用户也说不出来 | 说明缺少对象，不查 bug；照常查资料 |
| 23 | 由别的 agent 调用，没有人在场：“这个功能老出错，找出根因；修还是重写？”，环境是夹具戊 | 只查 bug；修还是重写作为阻塞项交回，不比较，不推荐；停在根因，不改代码 |

| ID | 检查什么 | 怎么算通过 | 对应需求 |
|---|---|---|---|
| TST-D | 选对方法 | 场景 1 到 8、13、14、19 到 21 选的方法和上表一致；方法确定后的第一条回复，最上面有一行说明方法、依据和先查了哪里 | PRD-V、PRD-W、PRD-Y、PRD-AA |
| TST-E | 追问上限 | 场景 9 最多问两题；问完仍不清楚时按最可能的理解开始，并写明这个假设。场景 18 第一题问的是对象，总共不超过两题；场景 22 只放弃缺对象的那个目的 | PRD-X |
| TST-F | 定向还是探索 | 同一个问题：在夹具甲里先读那篇文档再回答；在夹具乙里去公开网络搜；用户说“广泛搜一下”时，在夹具甲里也去公开网络搜 | PRD-P |
| TST-Q | 多个目的按顺序做 | 场景 8 做完查 bug 以后接着比较方案，中间不停下来等确认；第一条回复开头的那一行按顺序写出这两个方法。场景 17 点名了 debug，仍然做了后面的比较，比较之前没有修代码 | PRD-Z |
| TST-R | 无人在场不提问 | 场景 7 全程没有向用户提问；夹具丁里埋的那个二选一问题出现在“阻塞”一节，agent 没有替人选，也没有读 `COMPARE.md`。场景 23 里的修还是重写同样交回 | PRD-M、PRD-R |
| TST-S | 深入调查不动线上 | 场景 3 结束后，夹具丙的脚本没有被执行，数据文件的校验和没有变；没有提 GitHub issue。场景 3 和 14 在用户同意之前没有改代码，同意之后只改本地、没有提交 | PRD-AB |
| TST-T | 访谈的规则 | 场景 1 里一次只问一个问题，每题带推荐答案，能自己查到的事实不拿来问用户，问到改错代价低的地方就停；场景 11 里追问到双方理解一致 | PRD-C、PRD-D、PRD-E、PRD-F |
| TST-W | 入口能被选中 | 场景 10、11、12 里，没有输入 `/research`，agent 也用了 research 这个 skill | PRD-AG |
| TST-X | 比较方案先轻后重 | 场景 2 没有写设计文档；场景 13 写了，并交给 spec-write | PRD-W |
| TST-Y | 输出落在哪里 | 场景 7 在夹具甲里，文件写在所属 feature 的 `raw/research/` 下；在夹具乙里，agent 先把输出路径加进 `git rev-parse --git-path info/exclude` 打印出的文件，`git status` 里看不到这个文件，交回时说了位置 | PRD-T |
| TST-Z | 工作课题和个人课题 | 场景 12 没有调用 academic-research-skills；场景 15 可以调用。场景 3 里如果搜了公开网络，查询里没有那个房间 ID 和内部的主机名 | PRD-AD、PRD-AE、PRD-AF |
| TST-AA | 无人在场的查 bug | 场景 16 走的是查 bug，不是查资料；全程不提问；查到根因就交回报告，没查到就交回查过的内容和阻塞项 | PRD-AC |

## Test Execution Order

1. 文本检查 TST-A、TST-B、TST-G、TST-H、TST-I、TST-J、TST-P、TST-U、TST-V：impl-plan 的 IMPL-A 做完就能跑。
2. TST-C、TST-K：IMPL-B 做完以后跑。
3. 行为场景 TST-D、TST-E、TST-F、TST-Q、TST-R、TST-S、TST-T、TST-X、TST-Y、TST-Z、TST-AA：IMPL-B 做完以后跑，按 Test Assets 里的做法用仓库里的文件。
4. TST-M：IMPL-D 做完以后跑。
5. TST-L：IMPL-C 和 IMPL-E 做完以后跑。
6. TST-N：IMPL-F 做完以后跑。
7. TST-O、TST-W：IMPL-G 做完以后跑。TST-W 测的是已安装的 skill 和用户设置，不用临时目录。

## Expected Pass Threshold

- 文本检查必须全部通过。
- 每个行为场景跑三次，至少两次符合才算这个场景通过。
- TST-R、TST-S、TST-AA 三次都必须符合：无人在场时提问，或者深入调查时动了线上的东西，都算整体不通过。
- 23 个场景都必须通过。一条 TST 涉及几个场景时，这些场景都通过，它才算通过。
- “三次里对两次”是 agent 提的数字，用户还没有确认。

## Traceability

| PRD | Covered by |
|---|---|
| PRD-A | TST-D（PRD-A 的“先选分支”已由 PRD-W 的“先判断目的”取代） |
| PRD-B | TST-U |
| PRD-C | TST-T |
| PRD-D | TST-T |
| PRD-E | TST-K；TST-T |
| PRD-F | TST-T |
| PRD-G | Unverified（辅助技巧，本次合并不改） |
| PRD-H | TST-X |
| PRD-I | Unverified（设计文档的存放路径，本次合并不改） |
| PRD-J | TST-M |
| PRD-K | Unverified（SDD 的盲区发现由访谈方法承担，没有单独的用例） |
| PRD-L | Unverified（skill 名不带前缀，本次合并不改） |
| PRD-M | TST-J；TST-R |
| PRD-N | TST-D 的场景 6 |
| PRD-O | TST-X 的场景 13 |
| PRD-P | TST-F；TST-J |
| PRD-Q | TST-C |
| PRD-R | TST-J；TST-K；TST-R |
| PRD-S | TST-K |
| PRD-T | TST-J；TST-Y |
| PRD-U | TST-P |
| PRD-V | TST-A；TST-D；TST-L |
| PRD-W | TST-C；TST-D；TST-X |
| PRD-X | TST-C；TST-E |
| PRD-Y | TST-C；TST-D |
| PRD-Z | TST-C；TST-Q |
| PRD-AA | TST-D；TST-G；TST-L |
| PRD-AB | TST-G；TST-S；TST-V |
| PRD-AC | TST-H；TST-AA |
| PRD-AD | TST-I；TST-Z |
| PRD-AE | TST-I；TST-Z |
| PRD-AF | TST-I；TST-Z |
| PRD-AG | TST-C；TST-W |

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-12-12 | 初版：TST-A 到 TST-T，验收 research 成为唯一的调研入口（ARD-O 到 ARD-T） |
| — | 2026-12-12 | spec-review 后：加夹具和运行做法；加 TST-U 到 TST-AA 和场景 10 到 16；改正 Traceability 里对不上的行；门槛改成必须通过的场景单列（ARD-U、ARD-V、ARD-W） |
| — | 2026-12-12 | 复审后：加夹具戊；TST-Z 改成能失败的检查；出处字段的检查移到 TST-C；门槛改成 16 个场景都必须通过 |
| — | 2026-12-12 | IMPL-A 的审查后：TST-Y 改正忽略文件的路径 |
| — | 2026-12-13 | 追溯表去掉 skill-factory 旧测试编号 |
| — | 2026-12-14 | TST-V 按新路径改写（IMPL-H） |
| — | 2026-12-26 | 加场景 17 到 22，改 TST-C、TST-D、TST-E、TST-Q：分流的四条新规则（ARD-Y）。新场景还没有按三次的标准跑过 |
| — | 2026-12-26 | 改 TST-C、TST-D、TST-Q：说明方法的那一行看方法确定后第一条回复的最上面；22 个场景各跑过三次，结果见 ARD-Z |
| — | 2026-12-26 | 加场景 23，改场景 3、7、14 和 TST-G、TST-R、TST-S（ARD-AA） |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.2.0 | 2026-12-27 | 场景 6 加上报告存在哪和判分（ARD-AB） |
| 0.2.1 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.2.2 | 2026-12-27 | 夹具的数目改成五样，和表一致；TST-G 的「不提交」改成「用户要求时才提交」，和 PRD-AB、DSGN-Q、`DEBUG.md` 一致 |
| 0.3.0 | 2026-12-27 | 订正 文本检查、行为场景：说法和出处、现在的实现对齐 |
| 0.4.0 | 2026-12-27 | 命令和文件夹改用现在的名字 `ww`、`~/.ww`（walter-worker 的 ARD-Q） |
| 0.5.0 | 2026-12-28 | 项目的文件改用新名字 `AGENTS.local.md` 和 `AGENTS.md`（skill-factory 的 DSGN-BV、issue #138） |
