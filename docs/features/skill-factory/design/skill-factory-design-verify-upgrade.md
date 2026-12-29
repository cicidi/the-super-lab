---
feature: skill-factory
type: design
state: draft
health: active
owner: cicidi
last_verified: 2026-12-13
---

# skill-factory — 怎么验证 skill，怎么装进 AI 工具并升级

本篇是 [skill-factory 设计](skill-factory-design.md) 的一个分篇（part）。
13 个必备章节只在入口文件里，本篇只回答两个问题。
第一，skill-factory 怎样检查一个 skill 写得对不对，包括质量门、测试、评审和评测。
第二，skill 怎样被安装、分发和升级到 Claude Code、OpenCode 和 Cursor 这三个 AI 工具里。
每个问题都先写用户要过什么，再写现在有什么，最后用一张表对照差距。
skill 的组成和生命周期见 [为什么要做，一个 skill 怎么搭](skill-factory-design-why-and-anatomy.md)，本篇不重复。

## 证据从哪里来

用户的原话来自本机 opencode 会话库和 Claude Code 输入历史（`~/.claude/history.jsonl`）。
下文用会话 id 的前 8 位加日期引用，例如 ses_14aa890f（2026-06-10）。
本仓库的现状以提交 `58d6a97`（2026-12-13）为准。
walter-worker 是用户的另一个项目，负责安装和升级；它的现状以它 master 上的合并提交 `a443159`（2026-12-25）为准。
旧决策引用 [decision-history](../decision-history/skill-factory-decision-history.md) 的四位编号，例如第 0105 条。
文中"运行结果"都是 2026-12-13 在本机实际跑出来的，另写日期的除外。
找不到证据的地方写 UNKNOWN，不猜。

几个术语先说明。
质量门（quality gate）是一条检查规则，不满足就不许提交。
CI（持续集成）是每次推送代码时由 GitHub 自动运行的检查。
评测（eval）是让 skill 真的跑一遍任务，再按标准答案打分。
harness 指运行 skill 的 AI 工具，这里是 Claude Code、OpenCode 和 Cursor。
manifest（安装清单）是旧安装脚本写下的"我装了哪些文件"的记录，位置是 `~/.coworker/install-manifest.json`。新的安装方式不再写它。
prune（修剪）指删除上一次装过、这一次不再产出的文件。现在只有卸载旧安装时还用到它。

## 用户在验证方面要过什么

**DSGN-P 用多个 agent 互相评审，反复迭代。**
用户要求先用一个 agent 模拟用户、在 skill-create 引导下造出 skill-edit；再用另一个 agent 自评；再来一个 subagent 审查，找出 skill-create 哪里出了问题，然后重复（ses_14aa890f，2026-06-10）。
用户还说，skill 做得不好时要修 skill-create，重新生成，再评审，"如此迭代"（同一会话）。
这件事做过一轮。
commit `1d7bb7e` 提交了 Agent-A 造出的两个 skill，`d9baa43` 提交了 Agent-B 的评估报告，结论是两个都 PASS（第 0002 条）。
commit `33e48d2` 按这轮评审改进了 skill-create 的质量门（第 0001 条）。
这些评审记录放在 `docs/superpowers/rounds/round-01/`，2026-06-23 被移出 git（commit `add4f31`）。
此后再没有第二轮的记录，也没有可以重复运行的脚本。

**DSGN-Q 先写测试计划，再由另一个 agent 执行。**
用户要一个 work-review skill：第一个 agent 只写测试计划，不写测试代码；第二个 agent 执行计划，可以写代码、跑 Playwright（浏览器自动化工具）、跑开发者自己的单元测试（ses_145b2d79，2026-06-12）。
对应第 0122、0123 条。
work-review 后来并进 doc-review（commit `6086424`），doc-review 又在 2026-11-04 从 `skills/` 删除（commit `c44e983`）。
现在承担评审的是 `spec-review`，它审的是 spec 文档，不审 SKILL.md。

**DSGN-R 改 skill 时同时写测试，跑到通过为止。**
用户在本仓库说"现在开始 impl skill 或者修改 skill 然后同时写 test 跑 test 直到 test 过了"（2891600e，2026-11-04）。
用户还要一个循环：用 spec-review 审 spec，改 spec，"重新 train skill，验证 skill 好不好，跑一遍测试"，再审，直到找不出新问题（f62ad5e2，2026-11-23；14c9ad77，2026-11-24）。
在另一个项目里，用户也要求用 subagent 把同一个 skill 跑好几次，看产出有没有问题（eb214735，2026-10-09）。
这些话都是在做 spec-driven-development（SDD）相关 skill 时说的。
它们是否也要求其他 skill 有同样的测试，没有找到原话，记为 UNKNOWN。

**DSGN-S 安装和升级也要测，要有验收。**
用户要求检查"安装 upgrade 测试是否完整"（d4853c97，2026-07-14）。
同一天用户还要求"所有的完成都必须证据，安排一个验收的 subagent，实际考察验收"（84019fa1，2026-07-14）。

## 用户在安装和升级方面要过什么

**DSGN-T 同一份 skill 装进所有 AI 工具。**
2026-07-14 用户说，安装和升级都要覆盖两个 IDE，"script and skill 都要作"（6d322231，2026-07-14）。
2026-07-24 用户要求 skill 同时放进 Claude Code 和 OpenCode 的 skill 目录，并问两者能否共用一个目录（71979623，2026-07-24）。
2026-09-24 用户把规则定下来：the-super-lab 是唯一的源头，每次先改这里，再部署到 Claude Code、OpenCode 和 Cursor（ef7cf4dd，2026-09-24）。
2026-11-23 用户问 Claude Code 和 Cursor 的 skill 地址变没变，walter-worker 的安装还能不能用（00df8b66，2026-11-23）。
这一问直接引出了 walter-worker 的 commit `a3d08d7`。

**DSGN-U 升级由一个 skill 全包，修复也走升级。**
用户说 upgrade skill 要"全包"：安装 skill，更新 CLAUDE.md（7b214ca4，2026-07-17）。
用户还要求发现问题时先改 walter-worker 本身，再通过升级把修复带回来（6d322231，2026-07-14；e5b482e3，2026-07-17）。
这就是 `walter-worker-fix` 和 `walter-worker-upgrade` 两个 skill 的来历。前一个还在 walter-worker 仓库里，后一个已经删除（DSGN-AC）。

## 现在怎么验证

**DSGN-V 质量门只写在文字里，没有程序去执行。**
早期决策定过两级门：MUST 门不满足就挡住提交，NICE 门只给警告（第 0096、0105、0112 条）。
现在 `/skill-builder` 的创建、修改和导入流程在保存以后只跑 `check_skills.py`，不检查 `## Quality Gates` 里写的条目。
28 个 skill 里（2026-12-27 数），15 个有 `## Quality Gates` 一节，21 个文件超过 150 行。
所以这些门没有挡住过提交。它们只当作给 AI 看的清单。150 行的限制已经去掉，见入口的 [QUES-D](skill-factory-design.md#open-questions)。

**DSGN-W 通用的检查脚本是 `tools/check_skills.py`。**
它取代了过时的 `tests/test_skills.sh`（[skill-builder 的 ARD-K](../features/skill-builder/decision-history/skill-builder-decision-history.md#ard-k)，2026-11-24），查这些：

- 元数据能解析，`name` 等于文件夹名，`description` 不为空，以 "Use when" 开头（只供查阅的两个 skill 除外，见 [DSGN-I](skill-factory-design-why-and-anatomy.md)）；
- 反引号里的 `/名字` 都指向存在的 skill，包括从 git 历史里找出已经移除的旧名字；
- 相对链接指向存在的文件；
- 反引号里的仓库路径存在；
- 别人的 skill 都在 `import-skills/`，写了原作者和出处，出处写到提交号（skill-builder 的 ARD-O），带原作者的 `LICENSE`，正文有 When to Use 和 When NOT to Use 两节（skill-builder 的 ARD-P）；
- 没有留下没解决的合并冲突标记，代码块里的也算；
- 有 `Spec:` 一行，这一行指向的 design 存在，并且有 Flow 一节；导入的 skill 可以没有这一行（PRD-J）；
- `${CLAUDE_PLUGIN_ROOT}/` 开头的路径在它所属的包里存在，也不从 `skills/` 指进 `import-skills/`、`personal-skills/`（那是别的包，要写 skill 的名字）；相对链接不指到 skill 文件夹外面（PRD-W）；
- 没有只在某一台机器上才存在的 `/home/<用户>/` 路径；
- 没有重名，README 的表和实际文件夹一致（这两项只在查全部时做）。

它也查 `SKILL.md` 旁边的方法文件（PRD-J、skill-builder 的 ARD-M）。
它不查五个元数据字段是否齐全，也不查内容好坏；自己写的 skill 有没有必备章节，它也不查。
运行结果（2026-12-27）：28 个 skill，0 处问题。

**DSGN-X 三个 CI 工作流。**

| 工作流 | 什么时候跑 | 做什么 |
|---|---|---|
| `skills-check.yml` | 每个 pull request；推送到 master 时，改到 skill 或检查脚本才跑 | 对全部 skill 跑 `check_skills.py` |
| `sdd-mechanical.yml` | 每个 pull request；推送到 master 时，改到 skill、工具或 spec 文档才跑 | 跑 `tools/run_sdd_mechanical.sh`，查 spec 文档和 `spec-*` 系列 skill |
| `spec-site.yml` | 推送到 master 时 | 把文档构建成网站并检查，不部署 |

SDD 的 skill 和仓库工具有测试：`skills/` 下的 `spec-organize`、`spec-review`、`spec-ingest`、`spec-ticket` 各有 `tests/`，根目录的 `tests/` 查 `check_skills.py`、CI 工作流、评分工具和网站，也查 `CONVENTIONS.md` 在 git 里、没有被忽略（test-plan 的 [TST-AE](../test-plan/skill-factory-test-plan.md)）。
根目录的 `tests/` 还测另外八个 skill 的脚本或 `SKILL.md` 里的命令：bug、github-issue-reporter、wayfinder、import-media、pic-to-txt、luma-event-scout、tmux-status-bar、youtube-research-pipeline。agent 照不照 `SKILL.md` 做，这些测试不查。
结论是：其余 skill 有格式检查，没有行为测试。

**DSGN-Y 行为评测也只覆盖 SDD。**
SDD 的 skill 有一套评测：用标准答案（gold）和裁判模型（judge）给 skill 的产出打分，配置在 `skills/spec-organize/tests/eval.yaml`。
最近一次是 commit `58d6a97`（2026-12-13）：43 条 MUST 和 10 份标准答案全过。
这套评测的设计见 [SDD 的 test-plan](../../spec-driven-development/test-plan/spec-driven-development-test-plan.md)，本篇不重复。
`research` 有一份写在测试计划里的行为场景表，由人读会话记录来判断，2026-12-12 做过三次只读试跑（[research 的 test-plan](../features/research/test-plan/research-test-plan.md)）。
其他 skill 没有类似的评测，也没有标准答案。

**DSGN-Z walter-worker 那一侧有安装测试。**
walter-worker 的 `tests/python/test_opencode_cursor_script.py` 测 `setup/opencode-cursor.sh` 的安装、更新和卸载，`tests/python/test_plugin_packaging.py` 测 marketplace 里的四个包。
旧的 `tests/setup/test_install.bats` 随 `setup/install.sh` 一起删除了。
运行结果：2026-12-25 它的 CI 在合并前的提交 `45ad64b` 上全部通过，Linux 和 macOS 都跑（walter-worker 的 pull request 134）。

`tests/python/test_skill_factory_integration.py` 检查本仓库的 skill 存在、元数据能解析，walter-worker 自己的 skill 存在并且不是空的，共 11 个用例。
它不看装到机器上的副本。比较副本和源文件要用 test-plan 的 [TST-I](../test-plan/skill-factory-test-plan.md)。
它默认到 `~/project/the-super-lab` 找本仓库，找不到就全部跳过。现在主工作目录在 `~/project/the-super-lab-worktrees/the-super-lab`，所以直接运行会全部跳过；用 `THE_SUPER_LAB_DIR` 指过去以后，11 个全部通过。
它还要求本仓库里有 `CONVENTIONS.md`。

## 现在怎么安装和升级

**DSGN-AA 安装入口：Claude Code 用 plugin，OpenCode 和 Cursor 用 walter-worker 的 `setup/opencode-cursor.sh`。**
在 Claude Code 里装 `walter-worker` 这个 plugin，`the-super-lab` 和 `mattpocock-skills` 两个包作为依赖一起装上；个人包要另外装（walter-worker 的 install-and-uninstall DSGN-A）。
plugin 的内容默认取自 GitHub 上本仓库的 master，不看本机的工作目录。另外两个工具的脚本把本仓库克隆到 `~/.ww/src/the-super-lab`，默认也取 master。
所以装到机器上的总是已经合并进 master 的版本，功能分支上的改动要先合并。
脚本把 `skills/` 和 `import-skills/` 下的目录都链接出去，加 `--personal` 才链接 `personal-skills/`。
没有 `SKILL.md`、但有 `.md` 文件的目录（例如 `spec-html-standard/`）也一起链接，因为别的 skill 要读它。在 Claude Code 里它随 `the-super-lab` 包一起拷走。
`the-super-lab` 包以仓库根为根，所以 `CONVENTIONS.md`、`docs/` 和 `tools/` 也随它一起拷走。另外两个工具只链接 skill 的文件夹，`CONVENTIONS.md` 留在克隆的根目录（[ARD-R](../decision-history/skill-factory-decision-history.md#ard-r)）。

| 工具 | 装到哪里 | 形式 |
|---|---|---|
| Claude Code | `~/.claude/plugins/cache/walter-worker/<包名>/<版本>/` | Claude Code 拷的副本，每个包一份 |
| Cursor | `~/.cursor/skills/<name>` | 指回 `~/.ww/src/` 的符号链接 |
| OpenCode | `~/.config/opencode/skills/<name>`，不按包分目录（入口的 QUES-H） | 指回 `~/.ww/src/` 的符号链接 |

**DSGN-AB 更新和卸载只动自己装的东西。**
另外两个工具的脚本每次先删掉自己建的链接，也就是指向 `~/.ww/src/` 的那些，再照现在的目录重建。所以改名或删掉的 skill 不会留下旧链接。
不是脚本建的文件和链接，它不动。Claude Code 里的副本由 `claude plugin` 命令管，本仓库不管。
有两种情况要手工处理：

- 目标位置上已经有同名的文件，或者别人建的链接：脚本跳过它，并在结束时列出来。
- 旧安装脚本留下的副本：`setup/uninstall.sh` 只删旧 manifest 里记着的文件。manifest 里没记的文件（例如 `spec-html-standard/` 的副本）要手工删；没有 manifest 的机器也要手工删。

2026-11 在 `~/.claude/commands/` 里残留的两个旧副本，现在已经没有了。

**DSGN-AC 升级：Claude Code 用 `claude plugin update`，另外两个工具用脚本的 `update`。**
`walter-worker-upgrade` 这个 skill 已经删除（walter-worker 提交 `b40eaa4`）。
在 Claude Code 里，对装着的每个包各运行一次 `claude plugin update <包名>@walter-worker`，再开新会话。只更新 `walter-worker` 会不会带上两个依赖包没有验证，UNKNOWN。
另外两个工具运行 `sh ~/.ww/src/walter-worker/setup/opencode-cursor.sh update`，它把两个克隆更新到 master 再重建链接。

**DSGN-AD 修 walter-worker 自己用 `walter-worker-fix`。**
它 2026-12-05 改成走分支和 pull request，并去掉了不存在的试运行参数（walter-worker 提交 `742985a`）。
它只修 walter-worker。本仓库的 skill 出错时，就按普通改动处理：改源文件、检查、合并、重装。
要把纠正变成规则，用 [bug](../features/bug/design/bug-design.md) 的 Heal。

**DSGN-AE `/skill-builder list` 列出工厂里的 skill。**
它直接读 `skills/`、`import-skills/`、`personal-skills/` 下的 `SKILL.md`（ARD-O）。
它原来运行的是 `coworker skill list`，那条命令只列出 walter-worker 自己的 13 个 skill，没有一个来自本仓库。
要看本仓库有哪些 skill，看 README 或者[目录分篇](skill-factory-design-skill-catalog.md)。

## 目标与现状对照

下表并排列出用户要过的东西和现状。
"差距"一列只陈述事实，要不要改由用户决定。

| 用户要什么 | 现在有什么 | 差距 | 证据 |
|---|---|---|---|
| 多 agent 评审、反复迭代 skill-create（DSGN-P） | 2026-06-10 做过一轮，记录已移出 git | 只做过一次，没有可重复的流程 | ses_14aa890f；`d9baa43`；`add4f31` |
| MUST 质量门挡住提交（DSGN-V） | 门只写在文字里 | 15 个 skill 有这一节，但没有程序检查 | 第 0096、0105 条；`skills/skill-builder/SKILL.md` |
| 合并前跑格式校验（PRD-J） | `check_skills.py` 在本机、提交钩子和 CI 里都跑 | 不查字段是否齐全；必备章节只查导入的 skill | DSGN-W、DSGN-X |
| 改 skill 同时写测试、跑到通过（DSGN-R） | `spec-*` 有测试和评测；另有七个 skill 的脚本或命令有测试 | 其余 skill 没有行为测试 | 2891600e；DSGN-X、DSGN-Y |
| 导入时审查内容安全（PRD-M） | 导入前 agent 先读一遍内容，再补格式、记出处、查依赖 | 没有脚本查内容 | [skill-builder 的 DSGN-C](../features/skill-builder/design/skill-builder-design.md) |
| 装进 Claude Code、OpenCode、Cursor（DSGN-T） | Claude Code 用 plugin，另外两个用脚本 | 符合 | ef7cf4dd；DSGN-AA |
| 改名或删除后不留旧副本 | 脚本每次重建自己的链接 | 部分：Claude Code 更新以后旧版本怎么处理没有验证；旧安装留下的副本要另外删 | DSGN-AB |
| 升级由一个 skill 全包（DSGN-U） | 那个 skill 已删除，改成每个工具一条命令 | 已改 | DSGN-AC；`b40eaa4` |
| 安装和升级要测（DSGN-S） | 脚本和 marketplace 的清单各有 pytest 用例 | 部分：没有测试在 Claude Code 里真的更新一次（walter-worker 的 TST-K 未跑） | d4853c97；DSGN-Z |
| 先修 walter-worker 再升级分发（DSGN-U） | `walter-worker-fix` 已改好 | 符合 | 6d322231；`742985a` |
| 用本地 marketplace 安装（第 0012 条） | 2026-12-25 重新采用，清单放在 walter-worker，不在本仓库 | 已改 | [ARD-I](../decision-history/skill-factory-decision-history.md#ard-i) |

## 未知项

- 同一台机器上再装原作者自己的 `mattpocock-skills` plugin：两个都能装上（2026-12-25 试过），会话里同名的 skill 用哪一份是 UNKNOWN。
- 用户要的"写 skill 同时写测试"是否适用于 SDD 以外的 skill：UNKNOWN，见 DSGN-R 和入口的 [QUES-F](skill-factory-design.md#open-questions)。
- 第 0012 条的 marketplace 方案当初是何时、为何放弃的：没有找到记录，UNKNOWN。2026-12-25 它被重新采用（ARD-I）。

## Change Log

| Version | Date | Change |
|------|------|--------|
| — | 2026-11-24 | 初版：从会话、两个仓库的代码和本机运行结果整理 skill 的验证方式、安装与升级流程，以及目标与现状对照 |
| — | 2026-11-24 | 校验一行改为现状：test_skills.sh 已删，改用 check_skills.py |
| — | 2026-12-13 | DSGN-V 到 DSGN-AE 和对照表更新到现状：检查脚本和 CI、49 个安装用例、新的安装位置、重写过的升级和修复 skill（ARD-F） |
| — | 2026-12-13 | CI 表：网站 workflow 只检查、不部署（ARD-DA） |
| — | 2026-12-14 | DSGN-AA：也部署 `import-skills/`；DSGN-W 列全检查项；安装用例 51 个（ARD-G） |
| — | 2026-12-25 | DSGN-AA、DSGN-AB、DSGN-AC 和对照表改到 plugin 和新脚本的安装方式（ARD-I） |
| — | 2026-12-25 | `/skill` 改写成 `/skill-builder`，链接跟着改（ARD-K） |
| — | 2026-12-25 | DSGN-V：质量门只当清单、去掉 150 行限制（agent 定，入口的 QUES-D） |
| — | 2026-12-26 | 数目重数：加 devil-advocate（ARD-N），移除 english-grammar-fix（ARD-O） |
| — | 2026-12-26 | DSGN-W 补上 `Spec:` 一行和插件路径两项检查（PRD-J、PRD-W）；对照表的 PRD-M 一行按现状改 |
| 0.1.0 | 2026-12-26 | 开始用三段版本号（SDD 的 ARD-DN） |
| 0.1.1 | 2026-12-26 | DSGN-X：前两个工作流在每个 pull request 上都跑（spec-checks 的 ARD-F） |
| 0.1.2 | 2026-12-27 | 用 humanizer-zh 改顺措辞，意思不变 |
| 0.1.3 | 2026-12-27 | DSGN-X 和对照表的 DSGN-R 一行更正：根目录的 `tests/` 还测 `spec-*` 以外七个 skill 的脚本或命令；那里没有查 `spec-publish` 的测试 |
| 0.1.4 | 2026-12-27 | DSGN-Z 的 TST-I 和未知项的 QUES-F 带上链接（SDD 的 ARD-EF） |
| 0.2.0 | 2026-12-27 | 订正 DSGN-W、DSGN-V：说法和出处、现在的实现对齐 |
| 0.3.0 | 2026-12-27 | DSGN-AA：`CONVENTIONS.md` 随 `the-super-lab` 包部署；DSGN-X：有测试查它在 git 里（ARD-R） |
| 0.4.0 | 2026-12-27 | 命令和文件夹改用现在的名字 `ww`、`~/.ww`（walter-worker 的 ARD-Q） |
| 0.5.0 | 2026-12-28 | DSGN-W：也查从 `skills/` 指进别的包的路径 |
| 0.6.0 | 2026-12-28 | DSGN-W：导入的 skill 要有 When to Use 和 When NOT to Use 两节（skill-builder 的 ARD-P） |
| 0.6.1 | 2026-12-28 | 有命令测试的 skill 加 github-issue-reporter |
| 0.6.2 | 2026-12-28 | DSGN-W：也查 `description` 的开头（issue #145） |
